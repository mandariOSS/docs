---
title: Abfragen
description: Lesen über die Schnittstelle von mandari. Abfragen von Work (Organisationen, Aufgaben, Anträge, Fraktionssitzungen, Termine), Session-API v1, OParl, öffentliche Sitzungen der Fraktionen, Seiten und Rechte.
---

# Abfragen

Gelesen wird mit `GET`. Jede Abfrage prüft bei jedem Aufruf die Rechte der Person genauso wie die Seite in der Oberfläche. Fehlt das Recht, antwortet sie mit 403; einen Eintrag, den es nicht gibt oder den die Person nicht sehen darf, beantwortet sie mit 404.

```bash
curl -H 'Authorization: Bearer mandari_at_…' https://mandari.example.org/api/mandari/v1/work/
```

## Work

Abfragen von Work verlangen den Scope `work:lesen`. `<organisation>` ist der Kurzname wie in `/work/<kurzname>/`.

| Abfrage | Adresse | Parameter |
|---------|---------|-----------|
| Meine Organisationen | `GET /api/mandari/v1/work/` | |
| Aufgaben | `GET /api/mandari/v1/work/<organisation>/aufgaben/` | `meine`, `erledigte`, `limit`, `offset` |
| Anträge und Anfragen | `GET …/<organisation>/antraege/`, `…/antraege/<id>/` mit Inhalt | `status`, `meine`, `limit`, `offset` |
| Fraktionssitzungen | `GET …/<organisation>/fraktionssitzungen/`, `…/fraktionssitzungen/<id>/` mit Tagesordnung | `zeitraum` (`kommende`, `vergangene`, `alle`), `status`, `limit`, `offset` |
| Termine | `GET …/<organisation>/termine/`, `…/termine/<id>/` | `von`, `bis`, `limit`, `offset` |

`GET /api/mandari/v1/work/` nennt je Organisation den Kurznamen, die Rollen und Rechte der Person und die Adressen der übrigen Abfragen und der Befehle. Eine Anwendung einer Fraktion sieht dort nur ihre eigene Organisation.

| Abfrage | Recht in Work | Was sie zeigt | Was nie |
|---------|---------------|---------------|---------|
| Aufgaben | Aufgaben anzeigen | eigene, zugewiesene, geteilte und organisationsweite Aufgaben | Aufgaben aus nichtöffentlichen Tagesordnungspunkten und Protokolleinträgen |
| Anträge und Anfragen | Anträge anzeigen | Dokumente wie in der Dokumentenliste; Entwürfe anderer nur mit „Entwürfe anzeigen“; der Einzelabruf mit dem Inhalt als HTML | Papierkorb, Ordner „Nichtöffentliche Vorgänge“, Kommentare |
| Fraktionssitzungen | Öffentlichen Teil der Fraktionssitzung anzeigen | Sitzungen, die die Person sehen darf; der Einzelabruf mit Beschreibung, Link zur Videokonferenz und Tagesordnung | nichtöffentliche Tagesordnungspunkte (auch nicht als Platzhalter), Vorschläge, Notizen, Protokoll, Beschlüsse, Anwesenheit |
| Termine | Öffentliche Sitzungen anzeigen | Termine der Organisation, die die Person sieht, mit ihrer Antwort auf die Einladung | private Termine anderer |

Gäste einer Organisation sehen nur, dass es sie gibt. Inhalte, die die Organisation auf dem Server verschlüsselt, kommen entschlüsselt wie in der Oberfläche. Ende-zu-Ende verschlüsselte Inhalte (Kommentare) kann der Server nicht lesen; sie gehören zu keiner Abfrage.

```bash
curl -H 'Authorization: Bearer mandari_at_…' \
  'https://mandari.example.org/api/mandari/v1/work/fraktion-musterstadt/fraktionssitzungen/?zeitraum=kommende&limit=5'
```

```json
{
  "data": [
    {
      "id": "6f1c0f7e-3b0a-4d62-9a52-0c3f1f8e2a10",
      "adresse": "https://mandari.example.org/api/mandari/v1/work/fraktion-musterstadt/fraktionssitzungen/6f1c0f7e-3b0a-4d62-9a52-0c3f1f8e2a10/",
      "titel": "Fraktionssitzung",
      "nummer": 42,
      "art": "Fraktionssitzung",
      "status": "invited",
      "beginn": "2026-12-14T18:00:00+01:00",
      "ende": "2026-12-14T20:00:00+01:00",
      "ort": "Rathaus, Raum 101",
      "online": false,
      "abgesagt": false,
      "absagegrund": "",
      "protokoll_genehmigt": false
    }
  ],
  "meta": {"total": 7, "limit": 5, "offset": 0}
}
```

## Session und Ratsdaten

| Abfrage | Adresse | Scope |
|---------|---------|-------|
| Sitzungen und Vorlagen einer Kommune | `GET /api/v1/session/<mandant>/meetings/`, `…/papers/` | `ratsdaten:lesen` oder `session:lesen` |
| Anträge bei einer Kommune | `GET /api/v1/session/<mandant>/applications/` | `session:lesen` |
| OParl je Kommune | `GET /session/<mandant>/api/oparl/` | keine |
| OParl-Aggregator | `GET /oparl/v1/system` | keine |

Die Session-API v1 beschreibt die Seite [Session-API v1](../session/api-v1.md), die OParl-Ausgaben die Seiten [OParl-API je Kommune](../session/oparl-api.md) und [OParl-Aggregations-API](../insight/oparl-api.md).

## Öffentliche Sitzungen der Fraktionen

Ohne Anmeldung liefert der Bereich „Fraktionen (öffentlich)“ die öffentlichen Sitzungstermine und Tagesordnungen einer Fraktion, für die eigene Webseite. Die Fraktion schaltet ihn frei und gibt das Token in der Adresse weiter:

```bash
curl 'https://mandari.example.org/api/mandari/v1/fraktionen/<token>/sitzungen/?zeitraum=kommende'
```

Einzelheiten auf der Seite [Öffentliche Fraktions-API](../work/fraktions-api.md).

## Seiten

Listen kommen in Seiten:

- **Abfragen von Work, öffentliche Sitzungen der Fraktionen und Session-API v1:** mit `limit` und `offset`; die Antwort trägt `data` und `meta` mit `total`, `limit` und `offset`.
- **OParl:** wie im Standard mit `data`, `pagination` und `links`; die nächste Seite steht in `links.next`.

Eine Anwendung bekommt höchstens so viele Einträge je Seite, wie ihre Grenze erlaubt (Standard 100, siehe [Grenzen](grenzen.md)). Fordert sie mehr an, kürzt mandari die Seite; maßgeblich ist `meta.limit` der Antwort.

## Zeitpunkte und Kennungen

- Zeitpunkte stehen nach ISO 8601 mit Zeitzone, etwa `2026-12-14T18:00:00+01:00`.
- Kennungen sind UUIDs. Jeder Eintrag nennt in `adresse` die Adresse seines Einzelabrufs; bauen Sie Adressen nicht selbst zusammen.
