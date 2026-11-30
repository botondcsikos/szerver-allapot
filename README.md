# szerver-allapot

Parancssori program, ami egyetlen paranccsal kiírja egy Linux-szerver legfontosabb
állapotadatait: a gép nevét, az operációs rendszert, az üzemidőt, a memória- és
tárhelyhasználatot, és hogy kell-e újraindítani a gépet egy frissítés után.

Claude Code-dal készült, egy Linux/szerver-tanulási feladat részeként. A
fejlesztés menetét és a közben tanultakat a [NAPLO.md](NAPLO.md) fájl tartalmazza.

## Miért készült?

Egy szerver karbantartásánál ugyanazokat a kérdéseket tesszük fel újra és újra:

- Melyik gépen vagyok éppen? (Több szerver esetén ez nem mindig egyértelmű.)
- Milyen rendszer fut rajta, és mióta fut megszakítás nélkül?
- Van-e még elég memória és lemezhely?
- Telepített-e a rendszer olyan frissítést, ami után újra kell indítani?

Ezekre a kérdésekre külön-külön parancsok válaszolnak (`hostname`, `uptime`,
`free -h`, `df -h`, `cat /etc/os-release`, `ls /var/run/reboot-required`), de
ezeket mind észben tartani és egyenként lefuttatni lassú. Az `allapot.py` egy
helyre gyűjti az eredményt, egységes, könnyen olvasható formában, és színekkel
jelzi, ha valami figyelmet érdemel.

## Használat

### Követelmények

- Linux (a program a `/proc` fájlrendszerből olvas, ezért macOS-en és Windowson
  nem működik — WSL-ben viszont igen)
- Python 3.10 vagy újabb (Ubuntu 24.04-en ez alapból telepítve van)
- **Nincs szükség** külső csomagokra (`pip install` nem kell), és **nem kell
  hozzá `sudo`** sem: minden adat, amit olvas, sima felhasználóként is elérhető.

### Futtatás

```bash
git clone git@github.com:botondcsikos/szerver-allapot.git
cd szerver-allapot
./allapot.py
```

Ha a `./allapot.py` „Permission denied” hibát ad, a fájl nem futtatható; ilyenkor
vagy adjunk rá futtatási jogot (`chmod +x allapot.py`), vagy indítsuk így:

```bash
python3 allapot.py
```

### Példa kimenet

```
=== Szerver állapota ===

Gépnév:          gyakorlo
Rendszer:        Ubuntu 24.04.5 LTS
Üzemidő:         34 perc

Memória
  Összesen:      3,8 GB
  Foglalt:       550,3 MB (14%)
  Szabad:        3,3 GB

Tárhely (/)
  Összesen:      8,6 GB
  Foglalt:       2,6 GB   (30%)
  Szabad:        6,0 GB

Újraindítás:     nem szükséges
```

Terminálban a fejléc cián színű, a százalékok és az újraindítás állapota pedig
zöld, sárga vagy piros (lásd lent).

## Mit néz meg a program, és honnan?

A program minden adatot közvetlenül a rendszertől kérdez le, nem hív meg más
parancsokat. Az alábbi táblázat mutatja, melyik adat honnan származik:

| Adat         | Forrás                                   | Megfelelő parancs           |
|--------------|------------------------------------------|-----------------------------|
| Gépnév       | a rendszer gépneve (`socket.gethostname`)| `hostname`                  |
| Rendszer     | `/etc/os-release` (`PRETTY_NAME` sor)    | `cat /etc/os-release`       |
| Üzemidő      | `/proc/uptime`                           | `uptime -p`                 |
| Memória      | `/proc/meminfo`                          | `free -h`                   |
| Tárhely      | a `/` partíció adatai (`shutil.disk_usage`) | `df -h /`                |
| Újraindítás  | `/var/run/reboot-required` és `.pkgs`    | `ls /var/run/reboot-required` |

### Gépnév

A gép hálózati neve, ugyanaz, ami a parancssor elején is látszik
(`botond@gyakorlo:~$`). Akkor hasznos, ha több szerverre is be vagyunk lépve
SSH-n, és meg akarunk győződni róla, melyiken dolgozunk.

### Rendszer

Az operációs rendszer neve és pontos verziója, pl. `Ubuntu 24.04.5 LTS`. Ezt az
`/etc/os-release` fájlból olvassuk, amit szinte minden modern Linux-disztribúció
tartalmaz. Az `LTS` (Long Term Support) azt jelenti, hogy a verzió hosszú ideig
(Ubuntu esetén legalább 5 évig) kap biztonsági frissítéseket.

### Üzemidő

Mennyi ideje fut a gép a legutóbbi indítás óta, napokban, órákban és percekben.
Az érték a `/proc/uptime` fájl első számából jön, ami másodpercben adja meg az
időt. A `/proc` nem igazi fájlokat tartalmaz a lemezen: a Linux-kernel itt
„mutatja meg” a saját belső adatait szövegként, minden olvasáskor frissen.

Ha az üzemidő váratlanul rövid, a gép valószínűleg újraindult (pl. áramszünet
vagy összeomlás miatt) — ezt érdemes kivizsgálni.

### Memória

Három értéket mutat: az összes memóriát, a foglaltat (százalékkal) és a szabadot.

**Fontos részlet:** a „szabad” memóriát nem a `MemFree`, hanem a `MemAvailable`
értékből számoljuk. A Linux ugyanis a nem használt memóriát gyorsítótárnak
(cache) használja, például a nemrég olvasott fájlok tárolására. Ez a memória
technikailag „foglalt”, de ha egy programnak szüksége van rá, a rendszer azonnal
felszabadítja. A `MemFree` ezért félrevezetően kicsi számot mutatna, és azt
hihetnénk, hogy fogy a memória, holott nem. A `MemAvailable` megbecsüli, mennyi
memória használható fel valójában — ez ugyanaz, amit a `free` parancs
„available” oszlopa mutat.

A foglalt memória tehát: `MemTotal − MemAvailable`.

### Tárhely

A gyökérpartíció (`/`) mérete, foglalt és szabad része. Csak ezt az egy
partíciót nézzük, mert egy egyszerű szerveren általában minden ezen van.

Két dolog, ami elsőre furcsa lehet:

- **A foglalt és a szabad összege kevesebb, mint az összes.** Az ext4
  fájlrendszer alapból kb. 5%-ot félretesz a `root` felhasználónak, hogy egy
  teli lemez esetén is be tudjon lépni és rendet tudjon rakni. Ez a hely sem nem
  „foglalt”, sem nem „szabad” egy sima felhasználó számára.
- **A százalékot ezért a `df` parancshoz hasonlóan számoljuk:** a foglalt helyet
  a *foglalt + szabad* összegéhez viszonyítjuk, nem az összes mérethez. Így a
  százalék azt mutatja, mennyire telt meg a lemez a felhasználók szempontjából.

A `df -h` felfelé kerekít, ezért néha 0,1 GB-tal többet mutathat, mint ez a
program — ez nem hiba, csak eltérő kerekítés.

### Újraindítás

Ubuntun bizonyos frissítések (főleg a kernel és alapvető könyvtárak, pl. a
`libc`) csak újraindítás után lépnek életbe. Ilyenkor a csomagkezelő létrehozza
a `/var/run/reboot-required` fájlt, a `/var/run/reboot-required.pkgs` fájlba
pedig beírja, mely csomagok miatt kell újraindítani.

A program ezt a fájlt keresi:

- ha **nincs** ilyen fájl: zölden kiírja, hogy `nem szükséges`;
- ha **van**: pirosan, félkövéren kiírja, hogy `SZÜKSÉGES`, és zárójelben
  felsorolja az érintett csomagokat, ha ismertek.

Mivel a szerveren be vannak kapcsolva az automatikus biztonsági frissítések
(`unattended-upgrades`), ez a jelzés magától is megjelenhet — ilyenkor érdemes
egy alkalmas időpontban `sudo reboot`-tal újraindítani a gépet.

## Mértékegységek és formázás

- A méreteket **1024-es váltószámmal** számoljuk (1 KB = 1024 bájt, 1 MB =
  1024 KB stb.), ugyanúgy, mint a `free -h` és a `df -h`. Így az értékek
  összevethetők ezekkel a parancsokkal.
- A program a legnagyobb olyan egységet választja (B, KB, MB, GB, TB), amelyben
  a szám 1024 alatt marad, és egy tizedesjegyre kerekít.
- A tizedesjel **magyar tizedesvessző** (`3,8 GB`, nem `3.8 GB`).
- Az üzemidőnél a nulla értékű nagyobb egységek elmaradnak: `34 perc`,
  `2 óra, 5 perc`, `3 nap, 0 óra, 12 perc`.

## Színek

A százalékok színe azt jelzi, mennyire telt meg a memória vagy a lemez:

| Szín      | Telítettség | Jelentés                              |
|-----------|-------------|---------------------------------------|
| 🟢 zöld   | 80% alatt   | rendben van                           |
| 🟡 sárga  | 80–90%      | érdemes figyelni rá                   |
| 🔴 piros  | 90% fölött  | sürgősen foglalkozni kell vele        |

A színek csak akkor jelennek meg, ha a program **terminálba** ír. Ha a kimenetet
fájlba irányítjuk (`./allapot.py > allapot.txt`) vagy egy másik programnak adjuk
tovább (`./allapot.py | less`), a színkódok elmaradnak, így a fájlban nem lesznek
olvashatatlan `\033[32m`-szerű karakterek.

A színezés kézzel is kikapcsolható a [`NO_COLOR`](https://no-color.org/)
környezeti változóval, ami egy elterjedt szabvány parancssori programoknál:

```bash
NO_COLOR=1 ./allapot.py
```

## Hibatűrés

Ha valamelyik adat nem olvasható ki (pl. a program nem Ubuntun, hanem egy
konténerben fut, ahol hiányzik egy fájl), a program nem áll le hibával, hanem az
adott sorba azt írja, hogy `nem elérhető`, és a többi adatot ugyanúgy
megjeleníti.

## A program felépítése

Az egész program egyetlen fájl (`allapot.py`), négy részre tagolva:

1. **Színek** — a színkódok és a `szin()` függvény, ami csak akkor színez, ha
   kell; a `szazalek_szin()` választja ki a zöld/sárga/piros színt.
2. **Formázás** — a `meret()` a bájtokat alakítja olvasható méretté, az
   `idotartam()` a másodperceket napokká, órákká, percekké.
3. **Adatgyűjtés** — minden adatnak saját függvénye van (`gepnev()`,
   `rendszer()`, `uzemido()`, `memoria()`, `tarhely()`, `ujrainditas()`). Mind
   ugyanúgy működik: megpróbálja kiolvasni az adatot, és ha nem sikerül, a
   `nem elérhető` szöveget vagy `None`-t ad vissza.
4. **Kiírás** — a `sor()` egy címke–érték párt ír ki egymás alá igazítva, a
   `blokk()` a memória- és tárhely-blokkot, a `main()` pedig összerakja az
   egészet.

Csak a Python beépített könyvtárait használja (`os`, `platform`, `shutil`,
`socket`, `sys`), ezért bármelyik Linux-gépre átmásolva azonnal futtatható.

## Lehetséges továbbfejlesztések

- További partíciók megjelenítése (pl. `/home` vagy külső lemezek).
- A processzor terhelésének kiírása (`/proc/loadavg`).
- A függőben lévő frissítések száma.
- Automatikus futtatás belépéskor vagy időzítve (`cron`), és figyelmeztetés, ha
  valamelyik érték pirosba fordul.
