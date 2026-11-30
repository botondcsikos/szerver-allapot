#!/usr/bin/env python3
"""Kiírja a Linux-szerver állapotát: gépnév, rendszer, üzemidő, memória,
tárhely, és hogy kell-e újraindítani. Csak beépített könyvtárakat használ,
sudo nem kell hozzá."""

import os
import platform
import shutil
import socket
import sys

REBOOT_FILE = "/var/run/reboot-required"
REBOOT_PKGS_FILE = "/var/run/reboot-required.pkgs"
NEM_ELERHETO = "nem elérhető"

# --- Színek ---------------------------------------------------------------
# Csak akkor színezünk, ha terminálba írunk (fájlba irányítva tiszta marad),
# és a NO_COLOR környezeti változó nincs beállítva.
SZINES = sys.stdout.isatty() and "NO_COLOR" not in os.environ

FELKOVER = "\033[1m"
ZOLD = "\033[32m"
SARGA = "\033[33m"
PIROS = "\033[31m"
CIAN = "\033[36m"
ALAP = "\033[0m"


def szin(szoveg, kod):
    return f"{kod}{szoveg}{ALAP}" if SZINES else szoveg


def szazalek_szin(szazalek):
    """80% alatt zöld, 80-90% sárga, 90% fölött piros."""
    if szazalek >= 90:
        return PIROS
    if szazalek >= 80:
        return SARGA
    return ZOLD


# --- Formázás ---------------------------------------------------------------
def meret(bajt):
    """Bájtok olvasható alakban, 1024-es váltószámmal, magyar tizedesvesszővel."""
    ertek = float(bajt)
    for egyseg in ("B", "KB", "MB", "GB", "TB"):
        if ertek < 1024 or egyseg == "TB":
            break
        ertek /= 1024
    if egyseg == "B":
        return f"{int(ertek)} B"
    return f"{ertek:.1f} {egyseg}".replace(".", ",")


def idotartam(masodperc):
    masodperc = int(masodperc)
    nap, maradek = divmod(masodperc, 86400)
    ora, maradek = divmod(maradek, 3600)
    perc = maradek // 60
    reszek = []
    if nap:
        reszek.append(f"{nap} nap")
    if nap or ora:
        reszek.append(f"{ora} óra")
    reszek.append(f"{perc} perc")
    return ", ".join(reszek)


# --- Adatgyűjtés ------------------------------------------------------------
def gepnev():
    return socket.gethostname()


def rendszer():
    try:
        return platform.freedesktop_os_release().get("PRETTY_NAME", NEM_ELERHETO)
    except OSError:
        return NEM_ELERHETO


def uzemido():
    try:
        with open("/proc/uptime") as f:
            return idotartam(float(f.read().split()[0]))
    except (OSError, ValueError, IndexError):
        return NEM_ELERHETO


def memoria():
    """(összes, foglalt, szabad) bájtban, vagy None.
    Szabadnak a MemAvailable-t vesszük (mint a `free` „available” oszlopa)."""
    try:
        adatok = {}
        with open("/proc/meminfo") as f:
            for sor in f:
                kulcs, ertek = sor.split(":", 1)
                adatok[kulcs] = int(ertek.split()[0]) * 1024  # kB -> bájt
        osszes = adatok["MemTotal"]
        szabad = adatok["MemAvailable"]
        return osszes, osszes - szabad, szabad
    except (OSError, ValueError, KeyError):
        return None


def tarhely(utvonal="/"):
    """(összes, foglalt, szabad) bájtban, vagy None."""
    try:
        h = shutil.disk_usage(utvonal)
        return h.total, h.used, h.free
    except OSError:
        return None


def ujrainditas():
    """(kell-e, csomagok listája)."""
    if not os.path.exists(REBOOT_FILE):
        return False, []
    try:
        with open(REBOOT_PKGS_FILE) as f:
            csomagok = sorted({s.strip() for s in f if s.strip()})
    except OSError:
        csomagok = []
    return True, csomagok


# --- Kiírás -----------------------------------------------------------------
def sor(cimke, ertek, behuzas=0):
    print(f"{' ' * behuzas}{cimke + ':':<{17 - behuzas}}{ertek}")


def blokk(cim, adat):
    print()
    print(szin(cim, FELKOVER))
    if adat is None:
        sor("Adat", NEM_ELERHETO, 2)
        return
    osszes, foglalt, szabad = adat
    # A szabad helyhez viszonyítunk (foglalt + szabad), mint a `df`.
    szazalek = foglalt / (foglalt + szabad) * 100 if foglalt + szabad else 0
    sor("Összesen", meret(osszes), 2)
    szazalek_szoveg = szin(f"({szazalek:.0f}%)", szazalek_szin(szazalek))
    sor("Foglalt", f"{meret(foglalt):<9}{szazalek_szoveg}", 2)
    sor("Szabad", meret(szabad), 2)


def main():
    print(szin("=== Szerver állapota ===", FELKOVER + CIAN))
    print()
    sor("Gépnév", gepnev())
    sor("Rendszer", rendszer())
    sor("Üzemidő", uzemido())

    blokk("Memória", memoria())
    blokk("Tárhely (/)", tarhely("/"))

    print()
    kell, csomagok = ujrainditas()
    if kell:
        szoveg = "SZÜKSÉGES"
        if csomagok:
            szoveg += f" ({', '.join(csomagok)})"
        sor("Újraindítás", szin(szoveg, FELKOVER + PIROS))
    else:
        sor("Újraindítás", szin("nem szükséges", ZOLD))


if __name__ == "__main__":
    main()
