# Fejlesztési napló

## 2026-11-30

**Mit csináltam:**
- Elolvastam a feladatlapot, elkezdtem az 1. szakaszt (saját szerver).
- Döntés: a szerver WSL-ben (Ubuntu a Windowson belül) fut majd az asztali gépen. Indok: nincs hova kimenteni a gépen lévő adatokat, és a rendes Ubuntu-telepítés letörölné a lemezt. Ezt meg kell beszélnem a mentorral.
- SSH-kulcsot készítettem a Macen (ed25519), jelmondattal, és beállítottam, hogy a Mac kulcstartója megjegyezze a jelmondatot.
- Létrehoztam a GitHub-fiókomat (botondcsikos), bekapcsoltam a kétlépcsős azonosítást, és privátra állítottam az e-mail-címemet.

**Mit tanultam:**
- A privát kulcs a „kulcs”, ami soha nem hagyja el a gépet; a nyilvános kulcs a „lakat”, ami a szerverre kerül.
- A git a verziókat kezeli a gépen, a GitHub a weboldal, ahová feltöltöm.

**Mi nem ment / kérdések Claude-hoz:**
- Megkérdeztem, miért törlődik minden az Ubuntu telepítésekor (formázás: a Windows és a Linux más fájlrendszert használ).

**Jegyzet:**
- GitHub noreply e-mail (a git beállításához): 363041075+botondcsikos@users.noreply.github.com
Ubuntu telepítve a macre, virtuális gépként. Az ubuntura telepítve lett a claude,
amit már használtam is. Saját felhasználóm van, ssh kulcs, jelszavas belépés kikapcsolva. Tűzfal, automatikus frissítések bekapcsolva. Claude code és tmx műküdik


### Első program: `allapot.py`

**Mit csináltam:**
- Claude Code-dal megírtam az `allapot.py` programot, ami kiírja a szerver állapotát: gépnév, Ubuntu-verzió, üzemidő, memória, tárhely, és hogy kell-e újraindítani.
- Először csak tervet kértem, kód nélkül. A tisztázó kérdésekre ezt döntöttem: csak a `/` partíciót mutassa, 1024-es váltószámmal számoljon, és a kimenet legyen színes.
- Python 3, csak beépített könyvtárakkal, sudo nélkül fut.

**Mit tanultam:**
- Az adatok a `/proc` fájlokból jönnek (`/proc/uptime`, `/proc/meminfo`), a rendszer verziója pedig az `/etc/os-release` fájlból.
- A „szabad” memória félrevezető, mert a Linux a szabad memóriát gyorsítótárnak használja. A valóban használható mennyiséget a `MemAvailable` mutatja (a `free` parancs „available” oszlopa).
- A lemeznél a foglalt és a szabad összege kevesebb az összesnél, mert az ext4 kb. 5%-ot félretesz a root felhasználónak.
- A `df -h` felfelé kerekít, ezért 0,1 GB-tal többet mutathat, mint a program.
- A színkódokat csak terminálban érdemes kiírni, fájlba irányításnál nem.
