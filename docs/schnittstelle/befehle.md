---
title: Befehle
description: Schreiben über die Schnittstelle von mandari. Jede Änderung ist ein Befehl mit Vertrag, Idempotency-Key und Quittung; Scopes, Rechte, Antworten und Fehler.
---

# Befehle

Jede Änderung an Daten ist in mandari ein **Befehl** an den Teil, dem die Daten gehören. Die Oberfläche von mandari ruft dieselben Befehle wie eine eigene Anwendung. Jeder freigegebene Befehl ist eine Operation der Schnittstelle:

```http
POST /api/mandari/v1/<bereich>/<mandant>/befehle/<befehl>/v<version>
Authorization: Bearer mandari_at_…
Idempotency-Key: 0f3c4a1e-2b5d-4c6e-8f70-9a1b2c3d4e5f
Content-Type: application/json

{ …Inhalt nach dem Vertrag des Befehls… }
```

| Bereich | Mandant in der Adresse | Scope |
|---------|------------------------|-------|
| `session` | Kurzname der Kommune, wie in `/session/<kurzname>/` | `sitzung:schreiben` |
| `work` | Kurzname der Organisation, wie in `/work/<kurzname>/` | `work:schreiben` |

Welche Befehle es gibt und welchen Inhalt jeder erwartet, steht in `/api/openapi.json`: je Befehl eine Operation mit dem Schema seines Vertrags und der Erweiterung `x-mandari-command`.

## Beispiel: eine Aufgabe abhaken

```bash
curl -X POST \
  -H 'Authorization: Bearer mandari_at_…' \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: 0f3c4a1e-2b5d-4c6e-8f70-9a1b2c3d4e5f' \
  -d '{"task": "<kennung der aufgabe>"}' \
  https://mandari.example.org/api/mandari/v1/work/fraktion-musterstadt/befehle/work.task.toggle_completion/v1
```

## Idempotency-Key

Jeder Befehl trägt den Header `Idempotency-Key`, am besten eine neue UUID je Vorgang. Wiederholt die Anwendung denselben Befehl mit demselben Schlüssel, etwa nach einem Netzwerkfehler, bekommt sie dieselbe Quittung, ohne dass etwas doppelt geschieht. Derselbe Schlüssel mit einem anderen Inhalt ergibt 422.

## Quittung

Ein angenommener Befehl antwortet mit `201` und einer Quittung:

| Feld | Bedeutung |
|------|-----------|
| `command`, `version` | Befehl und Version |
| `reference` | Kennung des Vorgangs, für Rückfragen |
| `received_at` | Zeitpunkt des Eingangs |
| `content_hash` | Prüfsumme des Inhalts |
| `aggregate_id` | Kennung des betroffenen Objekts |
| `data` | Ergebnis des Befehls, je nach Vertrag |

## Rechte

- Der Befehl prüft die Rechte der Person mit dem Rechtemodell des Bereichs, genauso wie in der Oberfläche.
- Die Scopes zum Schreiben wirken nur nach einer Anmeldung mit zweitem Faktor, höchstens sieben Tage zuvor.
- In Session braucht die Person im Mandanten zusätzlich das Recht „API-Zugang“.
- Befehle, die Zugänge, Rollen, Einladungen, Sicherheits- und Löscheinstellungen, Datenexporte oder Bankverbindungen ändern, nimmt mandari nie von einer Anwendung an (403).
- Höchstens 120 Befehle je Person und Minute; darüber 429 mit `Retry-After`.

## Fehler

| Status | Bedeutung |
|--------|-----------|
| 400 | `Idempotency-Key` fehlt, Inhalt ist kein JSON-Objekt |
| 401 | Token fehlt, ist abgelaufen oder widerrufen |
| 403 | Scope oder Recht fehlt, Anwendung eines anderen Bereichs, Befehl nur für die Person selbst |
| 404 | Befehl, Mandant oder Objekt unbekannt |
| 409 | fachlicher Konflikt, etwa ein inzwischen geänderter Stand |
| 413, 415 | Inhalt zu groß oder kein `application/json` |
| 422 | Inhalt passt nicht zum Vertrag (`errors` mit JSON-Pointer), Schlüssel mit anderem Inhalt verwendet |
| 429 | zu viele Befehle; `Retry-After` abwarten |

Die Fehlertypen beschreibt die Seite [Fehlertypen der Schnittstellen](../api/probleme.md#befehle-der-datendrehscheibe). Bei 409, 429, 502, 503 und 504 darf die Anwendung denselben Befehl mit demselben Schlüssel später wiederholen.

## Nachvollziehbar

Jeder Befehl steht im Protokoll der Kommune bzw. der Organisation, mit der Person, dem Weg „Schnittstelle“ und der Client-ID der Anwendung.
