---
title: Fehler
description: Wie die Schnittstelle von mandari Fehler meldet. Problem Details nach RFC 9457, WWW-Authenticate nach RFC 6750 und was eine Anwendung bei 401, 403, 404, 422 und 429 tun sollte.
---

# Fehler

Die Bereiche unter `/api/mandari/v1/`, die Session-API v1 und die Befehle melden Fehler als `application/problem+json` nach [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457):

```json
{
  "type": "https://docs.mandari.de/api/probleme/keine-berechtigung",
  "title": "Keine Berechtigung",
  "status": 403,
  "detail": "Dafür fehlt das Recht in dieser Organisation.",
  "instance": "/api/mandari/v1/work/fraktion-musterstadt/antraege/"
}
```

Werten Sie `status` und `type` aus, nicht den Text in `detail`. Jeder Typ ist auf der Seite [Fehlertypen der Schnittstellen](../api/probleme.md) beschrieben; die Adresse in `type` führt direkt zum Abschnitt.

Die OParl-Ausgaben bleiben beim Fehlerobjekt des Standards (`{"error", "status"}`), außer beim Änderungsfeed.

## Anmeldung

Fehlt die Anmeldung oder reicht sie nicht, nennt der Header `WWW-Authenticate` nach [RFC 6750](https://www.rfc-editor.org/rfc/rfc6750) den Grund:

```http
HTTP/1.1 403 Forbidden
WWW-Authenticate: Bearer realm="mandari", scope="work:lesen", error="insufficient_scope"
```

## Was tun

| Status | Bedeutung | Was tun |
|--------|-----------|---------|
| 401 `invalid_token` | Token unbekannt, abgelaufen oder widerrufen | genau einmal mit dem Refresh-Token erneuern; scheitert das, neu anmelden |
| 403 `insufficient_scope` | Scope fehlt; `scope` im Header nennt die Scopes der Operation | Person mit dem nötigen Scope neu anmelden |
| 403 | Person ohne Recht, Anwendung eines anderen Bereichs, Befehl nur für die Person selbst | nicht wiederholen; die Person oder der Bereich entscheidet |
| 404 | gibt es nicht oder die Person darf es nicht sehen | nicht unterscheiden: mandari verrät nicht, ob es einen Eintrag gibt |
| 410 | Cursor des Änderungsfeeds abgelaufen, Kommune zurückgenommen | siehe [Änderungsfeed](aenderungsfeed.md#cursor) |
| 422 | Parameter oder Inhalt ungültig | die Stellen in `errors` korrigieren |
| 429 | Grenze der Anwendung oder der Person erreicht | `Retry-After` abwarten, Anfragen verteilen |
| 5xx | Störung der Installation | später erneut, Befehle mit demselben `Idempotency-Key` |

## Abkündigungen

Eine abgekündigte Adresse antwortet bis zu ihrem Wegfall wie bisher und trägt drei Header:

| Header | Inhalt |
|--------|--------|
| `Deprecation` | Zeitpunkt der Abkündigung nach [RFC 9745](https://www.rfc-editor.org/rfc/rfc9745), etwa `@1797292800` |
| `Sunset` | Zeitpunkt des Wegfalls nach [RFC 8594](https://www.rfc-editor.org/rfc/rfc8594), etwa `Wed, 30 Jun 2027 00:00:00 GMT` |
| `Link` | der Nachfolger mit `rel="successor-version"` |

Werten Sie diese Header aus, etwa mit einer Warnung im Protokoll Ihrer Anwendung. Die Fristen stehen in der [Release- und Support-Politik](../entwicklung/release-politik.md).
