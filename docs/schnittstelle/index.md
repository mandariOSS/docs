---
title: Schnittstelle für eigene Anwendungen
description: Die Schnittstelle von mandari im Überblick. Ein Einstieg, eine OpenAPI-Beschreibung, Anmeldung über mandari, Abfragen, Befehle, Änderungsfeed, Fehler und Grenzen.
---

# Schnittstelle für eigene Anwendungen

Mit der Schnittstelle bauen Kommunen, Fraktionen und Partner eigene Oberflächen und Dienste auf mandari: eine Rats-App, ein Dashboard für die Fraktion, die Termine auf der eigenen Webseite oder einen Abgleich mit einem Fachverfahren. Alles, was die Oberfläche von mandari kann, geht über dieselbe Schnittstelle. Es gibt keine zweite, interne API.

## Ein Einstieg, eine Beschreibung

| Adresse | Inhalt |
|---------|--------|
| `GET /api/` | Einstieg: alle Bereiche der Installation mit ihrer Adresse, dazu Verweise auf Beschreibung und Dokumentation |
| `GET /api/openapi.json` | eine OpenAPI-3.1-Beschreibung aller Bereiche, mit Scopes je Operation |
| `/api/docs/` | dieselbe Beschreibung zum Lesen im Browser |

Die Beschreibung ist der Vertrag. Welche Felder eine Antwort hat, welche Parameter eine Abfrage kennt und welchen Scope eine Operation verlangt, steht dort. Die Seiten hier erklären die Regeln, die für alle Bereiche gelten.

```bash
curl https://mandari.example.org/api/
```

Bei einer eigenen Installation ersetzen Sie `mandari.example.org` durch deren Adresse.

## Die Bereiche

| Bereich | Adressen | Anmeldung |
|---------|----------|-----------|
| OParl-Aggregator | `/oparl/` | keine |
| OParl je Kommune | `/session/<mandant>/api/oparl/` | keine, nach Freischaltung durch die Kommune |
| Fraktionen (öffentlich) | `/api/mandari/v1/fraktionen/<token>/` | keine, nach Freischaltung durch die Fraktion, siehe [Öffentliche Fraktions-API](../work/fraktions-api.md) |
| Session-API v1 | `/api/v1/session/<mandant>/` | Scopes `ratsdaten:lesen` oder `session:lesen` |
| Profil Einreichung | `/session/<mandant>/api/oparl/body/kommparl/submissions/` | Scope `einreichung:schreiben` |
| Abfragen von Work | `/api/mandari/v1/work/` | Scope `work:lesen` |
| Befehle | `/api/mandari/v1/<bereich>/<mandant>/befehle/` | Scope `sitzung:schreiben` (Session) oder `work:schreiben` (Work) |

## Was eine Anwendung braucht

1. **[Anmeldung](anmeldung.md):** Die Anwendung wird registriert und meldet Personen über mandari an (OpenID Connect, Code-Ablauf mit PKCE). Sie erhält ein Access-Token, das nie mehr darf als die angemeldete Person.
2. **[Abfragen](abfragen.md):** Lesen mit `GET`, in Seiten, mit denselben Rechten wie in der Oberfläche.
3. **[Befehle](befehle.md):** Jede Änderung ist ein Befehl mit `Idempotency-Key` und Quittung.
4. **[Änderungsfeed](aenderungsfeed.md):** Öffentliche Ratsdaten gleicht eine Anwendung über Feed und Snapshot ab, statt alles neu zu laden.
5. **[Fehler](fehler.md)** und **[Grenzen](grenzen.md):** Fehler nach RFC 9457, Grenzen je Anwendung, Prüfprotokoll je Token.
6. **[Beispiele](beispiele.md):** eine kleine, vollständige Fraktions-App in Python und Aufrufe mit `curl`.

## Grundsätze

- **Nie mehr als die Person.** Ein Token im Namen einer Person wirkt nur mit deren Rechten, und nur so weit, wie seine Scopes reichen.
- **Nie Nichtöffentliches über eigene Anwendungen.** Nichtöffentliche Tagesordnungspunkte, Unterlagen und Vorgänge liefert keine Abfrage für eigene Anwendungen, auch nicht für vereidigte Personen.
- **Nachvollziehbar.** Jeder Aufruf mit einem Token steht im Prüfprotokoll; die Person sieht, welche Anwendung wann was abgerufen hat, und widerruft sie jederzeit.
- **Verlässlich.** Brechende Änderungen kündigen wir mit Frist an, in der Antwort mit den Headern `Deprecation` und `Sunset`. Die Fristen stehen in der [Release- und Support-Politik](../entwicklung/release-politik.md).

!!! info "Voraussetzung"
    Die Anmeldung über mandari muss in der Installation eingeschaltet sein. Ob sie an ist, zeigt `https://<installation>/.well-known/openid-configuration`. Ohne sie antworten die Endpunkte der Anmeldung mit 404; die Bereiche ohne Anmeldung funktionieren trotzdem.
