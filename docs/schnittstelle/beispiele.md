---
title: Beispiele
description: Eine kleine, vollständige Fraktions-App auf der Schnittstelle von mandari in Python, dazu Aufrufe mit curl und eine Checkliste vor dem Start.
---

# Beispiele

## Eine Fraktions-App in Python

Im Repository liegt unter [`beispiele/eigene-anwendung/`](https://github.com/mandariOSS/mandari/tree/dev/beispiele/eigene-anwendung) eine kleine Fraktions-App, die nur die Schnittstelle nutzt. Sie braucht Python 3.12 oder neuer und keine weiteren Pakete.

| Schritt | Wie |
|---------|-----|
| Anmeldung | Code-Ablauf mit PKCE (S256), `state`, `nonce`, `iss` |
| ID-Token | `iss`, `aud`, `nonce`, `exp` prüfen |
| Lesen | Organisationen, offene Aufgaben, die nächsten Fraktionssitzungen und Termine, jeweils nur mit dem Recht, das die Seite in Work verlangt |
| Schreiben | Aufgabe abhaken mit dem Befehl `work.task.toggle_completion` und `Idempotency-Key` |
| Erneuern | bei Ablauf und bei 401 genau einmal, nie parallel |
| Abmelden | Refresh-Token widerrufen |

So probieren Sie sie aus:

1. In Work unter Einstellungen › Mitglieder und Rechte › Anwendungen eine Anwendung registrieren: Art *vertraulich*, Redirect-URI `https://app.example.org/rueckweg`, Scopes `openid`, `profile`, `work:lesen` und zum Abhaken `work:schreiben`.
2. Starten:

    ```bash
    export MANDARI_URL=https://mandari.example.org
    export MANDARI_CLIENT_ID=…
    export MANDARI_CLIENT_SECRET=…
    export APP_URL=https://app.example.org
    export MANDARI_SCOPES="openid profile work:lesen work:schreiben"
    python fraktions_app.py
    ```

3. Die Startseite der App verlinkt auf mandari. Nach der Anmeldung zeigt sie Organisationen, Aufgaben, Sitzungen und Termine.

Die Tests des Beispiels prüfen jede Operation gegen die Beschreibung der Schnittstelle; die CI von mandari lässt die App zusätzlich gegen einen laufenden Server laufen. Das Beispiel bleibt so auf dem Stand der Schnittstelle.

## Aufrufe mit curl

```bash
# Einstieg und Beschreibung, ohne Anmeldung
curl https://mandari.example.org/api/
curl https://mandari.example.org/api/openapi.json

# Meine Organisationen in Work
curl -H 'Authorization: Bearer mandari_at_…' https://mandari.example.org/api/mandari/v1/work/

# Meine offenen Aufgaben
curl -H 'Authorization: Bearer mandari_at_…' \
  'https://mandari.example.org/api/mandari/v1/work/fraktion-musterstadt/aufgaben/?meine=true'

# Die nächsten fünf Fraktionssitzungen
curl -H 'Authorization: Bearer mandari_at_…' \
  'https://mandari.example.org/api/mandari/v1/work/fraktion-musterstadt/fraktionssitzungen/?zeitraum=kommende&limit=5'

# Eine Aufgabe abhaken
curl -X POST -H 'Authorization: Bearer mandari_at_…' -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: 0f3c4a1e-2b5d-4c6e-8f70-9a1b2c3d4e5f' -d '{"task": "<kennung der aufgabe>"}' \
  https://mandari.example.org/api/mandari/v1/work/fraktion-musterstadt/befehle/work.task.toggle_completion/v1

# Öffentliche Sitzungen einer Fraktion, ohne Anmeldung
curl 'https://mandari.example.org/api/mandari/v1/fraktionen/<token>/sitzungen/?zeitraum=kommende'
```

## Termine auf der Fraktions-Webseite

Für die öffentlichen Termine braucht es keine Anmeldung und keinen Server: [Termine auf der eigenen Webseite](../work/termine-einbinden.md).

## Checkliste vor dem Start

- Redirect-URI genau so eintragen, wie die Anwendung sie schickt.
- PKCE mit `S256`, `state` und `nonce` prüfen, `iss` in der Rückleitung prüfen.
- Nur die Scopes anfordern, die die Anwendung braucht.
- Access-Tokens nur im Speicher halten, Refresh-Tokens verschlüsselt; nie parallel erneuern.
- Bei 429 `Retry-After` beachten, bei 401 erneuern, bei 403 nicht wiederholen.
- Header `Deprecation` und `Sunset` auswerten und rechtzeitig umstellen.
