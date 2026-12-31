#!/usr/bin/env python3
"""Gleicht die Zeitpläne (docs/betrieb/cron.md) mit dem Code von mandari ab.

Die Seite erklärt jeden Zeitplan des Workers. Dieses Skript hält sie vollständig und findet Veraltetes.
Es braucht einen Checkout des Anwendungs-Repositorys mandariOSS/mandari, aber keine Installation:

    python tests/zeitplaene.py --mandari ../mandari          # prüfen, Exit-Code 1 bei Abweichungen
    python tests/zeitplaene.py --mandari ../mandari --liste  # alle Zeitpläne mit Fundstelle

Erfasst werden die Module ``schedules.py`` der Anwendung:

- Verwaltungsbefehle: ``befehl_als_zeitplan("<name>", …)``, auf der Seite ``befehl:<name>``
- Aufgaben mit ``@every(…)`` oder ``@cron(…)`` und nachträgliche Zuweisungen ``x = every(…)(x)``, auf der Seite
  mit vollem Pfad, etwa ``insight_core.schedules.themen_zuordnen``

Auch Zeitpläne, die nur mit einer Einstellung laufen, gehören auf die Seite, mit der Einstellung in der Beschreibung.
"""

from __future__ import annotations

import argparse
import ast
import re
import sys
from pathlib import Path

SEITE = Path(__file__).resolve().parent.parent / "docs" / "betrieb" / "cron.md"
AUSGESCHLOSSEN = {"tests", "node_modules", ".venv"}
TAKT = {"every", "cron"}


def aufrufname(knoten: ast.AST) -> str:
    if isinstance(knoten, ast.Call):
        knoten = knoten.func
    return knoten.id if isinstance(knoten, ast.Name) else ""


def aus_modul(datei: Path, modul: str) -> set[str]:
    namen: set[str] = set()
    for knoten in ast.walk(ast.parse(datei.read_text(encoding="utf-8"))):
        if isinstance(knoten, ast.FunctionDef):
            if any(isinstance(d, ast.Call) and aufrufname(d) in TAKT for d in knoten.decorator_list):
                namen.add(f"{modul}.{knoten.name}")
        elif isinstance(knoten, ast.Call):
            if aufrufname(knoten) == "befehl_als_zeitplan" and isinstance(knoten.args[0], ast.Constant):
                namen.add(f"befehl:{knoten.args[0].value}")
            elif isinstance(knoten.func, ast.Call) and aufrufname(knoten.func) in TAKT:
                namen.update(f"{modul}.{a.id}" for a in knoten.args if isinstance(a, ast.Name))
    return namen


def im_code(anwendung: Path) -> dict[str, str]:
    gefunden: dict[str, str] = {}
    for datei in sorted(anwendung.rglob("schedules.py")):
        pfad = datei.relative_to(anwendung)
        if AUSGESCHLOSSEN & set(pfad.parts):
            continue
        for name in aus_modul(datei, ".".join(pfad.with_suffix("").parts)):
            gefunden[name] = pfad.as_posix()
    return gefunden


def auf_der_seite(text: str) -> set[str]:
    return set(re.findall(r"^\| `(befehl:[a-z0-9_]+|[a-z0-9_.]+\.schedules\.[a-z0-9_]+)` \|", text, re.MULTILINE))


def main() -> int:
    argumente = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    argumente.add_argument("--mandari", type=Path, required=True, help="Checkout von mandariOSS/mandari")
    argumente.add_argument("--liste", action="store_true", help="alle Zeitpläne mit Fundstelle ausgeben")
    wahl = argumente.parse_args()

    code = im_code(wahl.mandari / "mandari")
    if not code:
        print(f"Keine Zeitpläne unter {wahl.mandari / 'mandari'} gefunden")
        return 1
    if wahl.liste:
        for name, fundstelle in sorted(code.items()):
            print(f"{name}\t{fundstelle}")
        return 0

    seite = auf_der_seite(SEITE.read_text(encoding="utf-8"))
    fehlend, veraltet = sorted(set(code) - seite), sorted(seite - set(code))
    for name in fehlend:
        print(f"fehlt auf der Seite: {name}")
    for name in veraltet:
        print(f"nicht mehr im Code: {name}")
    print(f"{len(code)} Zeitpläne geprüft, {len(fehlend)} fehlen, {len(veraltet)} veraltet")
    return 1 if fehlend or veraltet else 0


if __name__ == "__main__":
    sys.exit(main())
