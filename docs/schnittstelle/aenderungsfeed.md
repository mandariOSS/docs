---
title: Änderungsfeed
description: Öffentliche Ratsdaten mit Änderungsfeed und Snapshot nach kommParl abgleichen. Cursor, Operationen, Aufbewahrung und was bei einem abgelaufenen Cursor zu tun ist.
---

# Änderungsfeed

Wer öffentliche Ratsdaten in einer eigenen Anwendung vorhält, muss nicht regelmäßig alles neu laden. Jede Kommune bietet einen **Änderungsfeed** und einen **Snapshot** nach den Profilen von kommParl, der Weiterentwicklung von OParl. Beide sind öffentlich und brauchen keine Anmeldung.

## Wo Feed und Snapshot stehen

Die Körperschaft (`Body`) einer OParl-Ausgabe nennt beide Adressen:

| Eigenschaft | Inhalt |
|-------------|--------|
| `kommparl:snapshot` | der vollständige öffentliche Bestand der Kommune, mit einem Cursor für den Feed |
| `kommparl:changes` | was sich seit einem Cursor geändert hat |

Das gilt für den [OParl-Aggregator](../insight/oparl-api.md) und für die [OParl-API je Kommune](../session/oparl-api.md).

## Ablauf

1. **Einmal den Snapshot laden** und den Cursor aus der Antwort speichern.
2. **Regelmäßig den Feed abrufen:** `GET …/changes?after=<cursor>&limit=<n>`.
3. **Jeden Eintrag anwenden** und danach den neuen Cursor speichern. Der Feed nennt nur, was sich geändert hat; die Inhalte holt die Anwendung über die Adresse des Objekts (`id`).
4. **Weiter abrufen**, solange es eine nächste Seite gibt. Jede Antwort, auch eine leere, gibt einen frischen Cursor aus.

## Einträge

Jeder Eintrag nennt `cursor`, `operation`, `type`, `id`, `modified` und bei Bedarf `reason`.

| Operation | Bedeutung | Was tun |
|-----------|-----------|---------|
| `upsert` | neu oder geändert | Objekt über `id` abrufen und speichern |
| `delete` | entfernt oder nicht mehr öffentlich (`reason`: `quelle_geloescht`, `zurueckgenommen`, `nichtoeffentlich`) | aus der eigenen Kopie entfernen |
| `redact` | Inhalte sind aus Kopien zu entfernen (`reason`: `datenschutz`) | Inhalte entfernen, auch aus Sicherungen und Caches |

Ändert sich etwas ohne eigene Adresse, etwa eine Abstimmung, nennt der Eintrag das Objekt, das es ausgibt, zum Beispiel den Tagesordnungspunkt.

## Cursor

- Der Cursor ist undurchsichtig. Speichern Sie ihn unverändert; Folgenummern oder Lücken lassen sich aus ihm nicht ablesen.
- Er gilt eine begrenzte Zeit, mindestens 30 Tage. Ein Abruf mindestens einmal im Monat hält ihn gültig.
- Ein abgelaufener Cursor ergibt **410** mit dem Fehlertyp [cursor-abgelaufen](../api/probleme.md#cursor-abgelaufen) und der Adresse des Snapshots. Dann den Snapshot neu laden und mit dessen Cursor fortsetzen.
- Nimmt eine Kommune ihre Veröffentlichung dauerhaft zurück, antworten Feed und Snapshot mit **410** [kommune-zurueckgenommen](../api/probleme.md#kommune-zurueckgenommen). Entfernen Sie dann die Einträge der Kommune aus Ihrer Kopie.

## Nur Öffentliches

Der Feed enthält ausschließlich öffentliche Änderungen. Geschieht etwas Nichtöffentliches, bleibt die Antwort auf dieselbe Anfrage gleich, auch ihr `ETag`. Wer den Feed beobachtet, erkennt daran weder, dass etwas geschehen ist, noch wann.

## Ältere Form

Die ältere Form unter `mandari:changes` und `mandari:snapshot` ist abgekündigt und entfällt frühestens am 01.12.2027. Ihre Antworten tragen `Deprecation`, `Sunset` und im Header `Link` den Nachfolger. Ein Cursor gilt in beiden Formen.
