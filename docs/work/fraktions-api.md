---
title: Öffentliche Fraktions-API
description: Öffentliche Sitzungstermine und Tagesordnungen einer Fraktion ohne Anmeldung abrufen. Endpunkte unter /api/mandari/v1/fraktionen/, Einstellungen, Beispiele, Umstieg von der abgekündigten Fraktions-API v1.
---

# Öffentliche Fraktions-API

Mit der öffentlichen Fraktions-API zeigen Fraktionen die **öffentlichen** Termine und Tagesordnungen ihrer Fraktionssitzungen automatisch auf der eigenen Webseite. Sie ist der Bereich „Fraktionen (öffentlich)“ der [Schnittstelle von mandari](../schnittstelle/index.md) und steht mit allen anderen Bereichen in `/api/openapi.json`. Eine fertige Anleitung zum Einbau steht unter [Termine auf der eigenen Webseite](termine-einbinden.md).

!!! warning "Neue Adresse seit Version 0.15"
    Die bisherige Fraktions-API v1 unter `/api/public/v1/` ist abgekündigt und entfällt **frühestens am 30.06.2027**. Bis dahin behält sie Format und Felder. Stellen Sie Ihre Webseite bitte auf die neue Adresse um; das Token bleibt dasselbe, die Feldnamen ändern sich. Wie, steht unter [Umstieg von der Fraktions-API v1](#umstieg-von-der-fraktions-api-v1).

## Grundprinzipien

- **Freischaltung je Organisation**: Die API ist standardmäßig aus und wird bewusst eingeschaltet unter **Work › Einstellungen › Reiter „API“** (Recht „Fraktion verwalten“).
- **Token statt Kurzname**: Der Zugriff läuft über ein zufälliges Token in der Adresse. Organisationen sind dadurch nicht aufzählbar. Das Token lässt sich jederzeit erneuern; die bisherige Adresse gilt dann sofort nicht mehr.
- **Strikt öffentliche Inhalte**: ausschließlich Sitzungen öffentlicher Sitzungsarten und deren öffentliche, angenommene Tagesordnungspunkte (Nummer, Titel), dazu Datum, Ort und Status. Punkte mit Bezug zu einem nichtöffentlichen TOP des Rates fehlen, auch wenn die Fraktion sie in den öffentlichen Teil verschoben hat. Niemals: nichtöffentliche Punkte (auch nicht als Platzhalter), Entwürfe, Beschreibungen, Video-Links, Protokolle, Beschlüsse, Teilnehmende.
- **Nur lesen**: `GET`, dazu `OPTIONS` für den CORS-Preflight. Keine Anmeldung.
- **CORS**: Standardmäßig `Access-Control-Allow-Origin: *`. Optional schränkt die Fraktion die erlaubten Origins auf ihre Webseiten ein; dann wird nur ein gelisteter Origin gespiegelt.
- **Caching**: `Cache-Control: public, max-age=<einstellbar>`, Standard 300 Sekunden. Bitte nicht häufiger abrufen als nötig.

## Einstellungen im Reiter „API“

| Einstellung | Standard | Bedeutung |
|-------------|----------|-----------|
| Vergangenheit (Tage) | 90 | wie weit zurück Sitzungen erscheinen |
| Zukunft (Tage) | 365 | wie weit voraus |
| Sitzungsort ausliefern | an | ohne: `ort` ist leer |
| Tagesordnung ausliefern | an | ohne: `tagesordnung` ist `null` |
| Erlaubte Origins (CORS) | alle | kommagetrennte Liste mit `https://` |
| Cache (Sekunden) | 300 | Wert von `max-age` |

Der Reiter zeigt außerdem Abrufe gesamt und den letzten Abruf (keine IP-Adressen), die Basis-URL und ein fertiges Einbindungs-Snippet zum Kopieren.

## Endpunkte

Basis: `https://mandari.de/api/mandari/v1/fraktionen/<token>/`

| Methode | Pfad | Beschreibung |
|---------|------|--------------|
| GET | `…/fraktionen/<token>/` | Zugang: Name der Fraktion, Adresse der Sitzungen, eingestellter Zeitraum |
| GET | `…/fraktionen/<token>/sitzungen/` | Sitzungen im eingestellten Zeitraum |
| GET | `…/fraktionen/<token>/sitzungen/<id>/` | eine Sitzung mit öffentlicher Tagesordnung |

Parameter der Sitzungsliste:

| Parameter | Werte | Standard |
|-----------|-------|----------|
| `zeitraum` | `alle` (aufsteigend), `kommende` (ab heute, aufsteigend), `vergangene` (vor heute, absteigend), immer innerhalb des eingestellten Zeitraums | `alle` |
| `limit` | 1 bis 200 | 100 |
| `offset` | ab 0 | 0 |

Unbekannte oder abgeschaltete Zugänge antworten einheitlich mit **404** als `application/problem+json`. Die API verrät nicht, ob ein Token existiert. Eine Sitzungskennung, die keine UUID ist, ergibt **422**. Auch Fehler tragen die CORS-Header, damit Ihre Webseite sie lesen kann.

## Beispiel

```bash
curl 'https://mandari.de/api/mandari/v1/fraktionen/<token>/sitzungen/?zeitraum=kommende'
```

```json
{
  "organisation": {"name": "Fraktion Beispiel"},
  "data": [
    {
      "id": "6f0c2d1e-8a4b-4c3d-9e2f-1a2b3c4d5e6f",
      "adresse": "https://mandari.de/api/mandari/v1/fraktionen/<token>/sitzungen/6f0c2d1e-8a4b-4c3d-9e2f-1a2b3c4d5e6f/",
      "titel": "Fraktionssitzung März",
      "nummer": 12,
      "beginn": "2027-03-02T18:00:00+01:00",
      "ende": null,
      "ort": "Fraktionsbüro",
      "online": false,
      "status": "invited",
      "abgesagt": false
    }
  ],
  "meta": {"total": 1, "limit": 100, "offset": 0}
}
```

Die einzelne Sitzung (`adresse`) ergänzt `organisation` und `tagesordnung`; Unterpunkte stehen unter ihrem Tagesordnungspunkt:

```json
{
  "tagesordnung": [
    {
      "nummer": "1",
      "titel": "Tagesordnung festlegen und letztes Protokoll genehmigen",
      "unterpunkte": [{"nummer": "1.1", "titel": "Protokoll der Sitzung vom 02.02."}]
    },
    {"nummer": "2", "titel": "Spielplatz Musterstraße", "unterpunkte": []}
  ]
}
```

## Minimalbeispiel für die Einbindung

```html
<ul id="sitzungen"></ul>
<script>
fetch("https://mandari.de/api/mandari/v1/fraktionen/<token>/sitzungen/?zeitraum=kommende")
  .then((r) => r.json())
  .then((antwort) => {
    const liste = document.getElementById("sitzungen");
    for (const s of antwort.data) {
      const li = document.createElement("li");
      li.textContent = `${new Date(s.beginn).toLocaleString("de-DE")} – ${s.titel}`;
      liste.appendChild(li);
    }
  });
</script>
```

## Umstieg von der Fraktions-API v1

Die alte Fraktions-API unter `/api/public/v1/` liefert bis zum Wegfall dieselben Sitzungen und Tagesordnungspunkte wie die neue, nur im alten Format; beide wählen mit denselben Funktionen aus. Jede alte Antwort, auch 404 und der Preflight, trägt die Header `Deprecation`, `Sunset` (30.06.2027) und `Link` mit derselben Adresse beim Nachfolger. Für den Umstieg tauschen Sie Adresse und Feldnamen; bei mehr als 100 Sitzungen im Zeitraum laden Sie weitere Seiten mit `offset` (oder setzen `limit` bis 200):

| Fraktions-API v1 | Neu |
|------------------|-----|
| `/api/public/v1/fraktionen/<token>/` | `/api/mandari/v1/fraktionen/<token>/` |
| `…/sitzungen/` | `…/sitzungen/` (Seiten mit `limit` und `offset`, `?zeitraum=kommende` für die nächsten Termine) |
| `…/sitzungen/<id>/` | `…/sitzungen/<id>/` |
| `/api/public/v1/openapi.json` | `/api/openapi.json` |
| `meetings`, `count` | `data`, `meta.total` |
| `organization.name` | `organisation.name` |
| `title`, `number` | `titel`, `nummer` |
| `start`, `end` | `beginn`, `ende` |
| `location`, `is_virtual` | `ort`, `online` |
| `status`, `cancelled` | `status`, `abgesagt` |
| `agenda` (flache Liste mit `number`, `title`) | `tagesordnung` (je Punkt `nummer`, `titel`, `unterpunkte`) |
| 404 `{"error": "not_found"}` | 404 `application/problem+json` |

Das fertige Snippet im Reiter „API“ nutzt schon die neue Adresse; wer es eingebunden hat, ersetzt es einfach durch das neue.

## Sicherheit und Datenschutz

- Das Token gewährt nur Lesezugriff auf ohnehin öffentliche Inhalte. Trotzdem: bei Bedarf über „API-Token erneuern“ austauschen.
- Einschalten, Änderungen und Erneuern des Tokens stehen in der Änderungshistorie der Fraktionssitzungen.
- Die Auswahl auf öffentliche Inhalte erzwingt der Server; automatische Tests prüfen sie, auch die Gleichheit von alter und neuer Adresse.

## Eigene Installation

Bei einer selbst betriebenen Installation ersetzen Sie `mandari.de` durch Ihre Domain. Die Pfade bleiben gleich.
