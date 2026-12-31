#!/usr/bin/env python3
"""Gleicht „Was ist neu in Work“ mit den Neuigkeiten in der Anwendung ab (offline).

Quelle ist `mandari/apps/work/neuigkeiten.toml` im Repository mandariOSS/mandari, dieselbe Datei, aus der Work
„Was ist neu?“ zeigt. Die Dokumentation übernimmt Titel und Text unverändert.

    python tests/was_ist_neu.py --mandari ../mandari
        nennt veröffentlichte Neuigkeiten ab Version 0.14, die auf der Seite fehlen (Ende mit 1)

    python tests/was_ist_neu.py --mandari ../mandari --version 0.16
        gibt die Einträge dieser Version samt Zwischenüberschrift aus, zum Einfügen unter dem Monat;
        „--unveroeffentlicht“ nimmt Einträge ohne Version als diese Version dazu
"""

from __future__ import annotations

import argparse
import sys
import tomllib
from pathlib import Path

QUELLE = Path("mandari") / "apps" / "work" / "neuigkeiten.toml"
SEITE = Path(__file__).resolve().parent.parent / "docs" / "work" / "was-ist-neu.md"

AB = (0, 14)

#: Versionen, die in Work nichts Sichtbares geändert haben. Ihr Eintrag sagt nur das und fehlt hier absichtlich.
OHNE_NEUES = {"0.14.1", "0.14.2", "0.14.4", "0.15.2", "0.15.5", "0.15.6"}

#: Einträge, die nur die Seite „Was ist neu?“ in der Anwendung betreffen
NUR_IN_WORK = {"„Was ist neu?“ nennt jetzt jede Version."}


def nummer(version: str) -> tuple[int, ...]:
    return tuple(int(teil) for teil in version.split("."))


def eintraege(quelle: Path) -> list[dict]:
    with quelle.open("rb") as datei:
        alle = tomllib.load(datei)["eintrag"]
    return [
        eintrag
        for eintrag in alle
        if eintrag["version"] not in OHNE_NEUES and eintrag["titel"] not in NUR_IN_WORK
    ]


def ausgeben(alle: list[dict], version: str, unveroeffentlicht: bool) -> None:
    gesucht = nummer(version)  # „0.15“ meint die ganze Reihe, „0.15.8“ nur diese Version
    passend = [
        e
        for e in alle
        if (not e["version"] and unveroeffentlicht)
        or (e["version"] and nummer(e["version"])[: len(gesucht)] == gesucht)
    ]
    print(f"### Version {version} {{ #v{version.replace('.', '-')} }}")
    for eintrag in passend:
        print(f"\n**{eintrag['titel']}** {' '.join(eintrag['text'].split())}")


def fehlende(alle: list[dict], seite: str) -> list[dict]:
    return [
        e for e in alle if e["version"] and nummer(e["version"])[:2] >= AB and f"**{e['titel']}**" not in seite
    ]


def main() -> int:
    argumente = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    argumente.add_argument("--mandari", type=Path, required=True, help="Checkout von mandariOSS/mandari")
    argumente.add_argument("--version", help="Einträge dieser Version ausgeben, etwa 0.16")
    argumente.add_argument("--unveroeffentlicht", action="store_true", help="Einträge ohne Version mit ausgeben")
    wahl = argumente.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    alle = eintraege(wahl.mandari / QUELLE)
    if wahl.version:
        ausgeben(alle, wahl.version, wahl.unveroeffentlicht)
        return 0
    offen = fehlende(alle, SEITE.read_text(encoding="utf-8"))
    for eintrag in offen:
        print(f"fehlt: {eintrag['version']} {eintrag['titel']}")
    print(f"{len(offen)} Neuigkeiten fehlen auf der Seite." if offen else "Alle Neuigkeiten stehen auf der Seite.")
    return 1 if offen else 0


if __name__ == "__main__":
    raise SystemExit(main())
