---
title: Grenzen
description: Grenzen der Schnittstelle von mandari je Anwendung und Person, Lebensdauer der Tokens, Seitengrößen und das Prüfprotokoll je Token.
---

# Grenzen

Grenzen schützen die Installation und die Daten der Personen. Sie gelten je Anwendung über alle ihre Tokens, einige zusätzlich je Person.

| Grenze | Standard | Wirkung |
|--------|----------|---------|
| Anfragen je Minute und Anwendung | 600 | darüber 429 mit `Retry-After` bis zur nächsten Minute |
| Einträge je Seite | 100 | größere Seiten werden gekürzt; maßgeblich ist `meta.limit` der Antwort |
| Befehle je Minute und Person | 120 | darüber 429 |
| Anfragen je Minute und Person im Profil Einreichung | 120 | darüber 429 |
| Anfragen je Minute und Adresse an Token-Endpunkt, Widerruf, Introspektion | 30 | darüber 429 |
| Lebensdauer Access-Token | 15 Minuten | danach erneuern |
| Refresh-Token ungenutzt | 30 Tage | danach neu anmelden |
| Kette aus einer Anmeldung | 90 Tage | danach neu anmelden |
| Scopes zum Schreiben | 7 Tage nach der Anmeldung mit zweitem Faktor | danach 403, bis sich die Person erneut mit zweitem Faktor anmeldet |

Mehr Spielraum vergibt der Betreiber der Installation je Anwendung.

## Öffentliche Bereiche

Die Bereiche ohne Anmeldung (OParl, öffentliche Sitzungen der Fraktionen) haben keine Grenze je Anwendung. Sie antworten mit `Cache-Control` und, wo es passt, mit `ETag`; bitte beachten Sie beides und rufen Sie nicht häufiger ab als nötig.

## Prüfprotokoll je Token

Jeder Aufruf mit einem gültigen Access-Token steht im Protokoll: Zeit, Anwendung, Person, Kennung des Tokens, Methode, Pfad ohne Abfrageparameter, Status und Adresse. Auch abgewiesene Aufrufe (403, 404) stehen darin, nicht aber solche über der Grenze der Anwendung (429).

- **Die Person** sieht unter „Verbundene Anwendungen“, wann eine Anwendung zuletzt zugegriffen hat und was sie abgerufen hat.
- **Der Bereich**, der die Anwendung registriert hat, sieht auf der Seite „Anwendungen“ die letzten Zugriffe mit Person.
- Die Einträge werden nach 90 Tagen gelöscht.

Tokens und Secrets stehen nie im Protokoll.

## Gute Praxis

- Nur die Scopes anfordern, die die Anwendung braucht.
- Bei 429 `Retry-After` abwarten, bei 401 genau einmal erneuern, bei 403 nicht wiederholen.
- Listen mit `limit` und `offset` seitenweise lesen und für Abgleiche den [Änderungsfeed](aenderungsfeed.md) nutzen statt alles neu zu laden.
