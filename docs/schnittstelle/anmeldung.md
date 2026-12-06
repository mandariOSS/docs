---
title: Anmeldung für Anwendungen
description: Anwendungen registrieren und Personen über mandari anmelden. OpenID Connect mit Code-Ablauf und PKCE, Scopes, Tokens, Erneuern und Widerruf.
---

# Anmeldung für Anwendungen

mandari ist Anbieter für OpenID Connect. Eine Anwendung schickt die Person zur Anmeldung an mandari, die Person meldet sich dort an (mit zweitem Faktor nach den Regeln ihres Kontos) und stimmt zu. Danach erhält die Anwendung ein begrenztes, widerrufbares Access-Token. Passwörter sieht die Anwendung nie.

## Endpunkte

Aussteller (`iss`) ist die Adresse der Installation, etwa `https://mandari.example.org`.

| Zweck | Pfad | Norm |
|-------|------|------|
| Discovery | `/.well-known/openid-configuration` | OpenID Connect Discovery 1.0 |
| Autorisierung | `/oauth/authorize/` | RFC 6749, RFC 7636 (PKCE), RFC 9207 (`iss`) |
| Token | `/oauth/token/` | RFC 6749 |
| Widerruf | `/oauth/revoke/` | RFC 7009 |
| Introspektion | `/oauth/introspect/` | RFC 7662 |
| Angaben zur Person | `/oauth/userinfo/` | OpenID Connect Core 1.0 |
| Schlüssel (JWKS) | `/oauth/jwks/` | RFC 7517 |

Implicit, Password-Grant und Hybrid sind abgeschaltet. Access-Tokens nimmt mandari nur im Header `Authorization: Bearer …` an, nie in der Adresse.

## Anwendung registrieren

| Wer | Wo | Gilt für |
|-----|----|----------|
| Kommune | Session › Einstellungen › Datenschutz und Zugänge › Anwendungen (Recht „Einstellungen verwalten“) | nur diese Kommune |
| Fraktion | Work › Einstellungen › Mitglieder und Rechte › Anwendungen (Recht „Organisation bearbeiten“) | nur diese Organisation |
| Partner, Dienste ohne Person | beim Betreiber der Installation | nach Absprache |

Beim Registrieren geben Sie an:

- **Name:** erscheint auf der Zustimmungsseite und bei den Personen unter „Verbundene Anwendungen“.
- **Art:** *vertraulich* für eine Anwendung auf einem Server (mit Client-Secret), *öffentlich* für eine App im Browser oder auf dem Telefon (ohne Secret, nur mit PKCE).
- **Redirect-URIs:** eine je Zeile, nur `https`, ohne Fragment. Sie müssen beim Aufruf genau übereinstimmen.
- **Scopes:** höchstens die, die der Bereich vergeben darf.

Client-ID und Client-Secret erscheinen **genau einmal**. Gespeichert ist nur ein Hash des Secrets. Geht es verloren, erzeugt „Neues Secret“ ein neues; das bisherige gilt dann sofort nicht mehr.

## Scopes

| Scope | Erlaubt | Kommune | Fraktion |
|-------|---------|---------|----------|
| `openid` | Anmeldung, ID-Token mit `sub` | ja | ja |
| `profile` | Name der Person | ja | ja |
| `email` | E-Mail-Adresse der Person | ja | ja |
| `ratsdaten:lesen` | Sitzungen und Vorlagen lesen (Session-API v1), nur Öffentliches | ja | ja |
| `session:lesen` | Session lesen, soweit die Person es darf, auch Anträge; nie Nichtöffentliches | ja | nein |
| `sitzung:schreiben` | Befehle von Session im Namen der Person | ja | nein |
| `einreichung:schreiben` | Profil Einreichung: einreichen, zurücknehmen, zur Ladung zurückmelden | ja | ja |
| `work:lesen` | Abfragen von Work: Organisationen, Aufgaben, Anträge und Anfragen, Fraktionssitzungen, Termine, soweit die Person sie sehen darf | nein | ja |
| `work:schreiben` | Befehle von Work im Namen der Person; zum Lesen braucht es zusätzlich `work:lesen` | nein | ja |

- Welche Operation welchen Scope verlangt, steht an der Operation in `/api/openapi.json` (Feld `security`). Jeder dort genannte Scope genügt.
- `sitzung:schreiben` und `work:schreiben` wirken nur, wenn sich die Person mit zweitem Faktor angemeldet hat, höchstens sieben Tage zuvor. Sonst antwortet jeder Befehl mit 403.
- Eine Anwendung einer Kommune gilt nur bei dieser Kommune, eine Anwendung einer Fraktion nur bei dieser Organisation. Bei einem anderen Bereich antwortet die Schnittstelle mit 403.
- Befehle, die Zugänge, Rollen, Einladungen oder die Sicherheit des Kontos ändern, nimmt mandari nie von einer Anwendung an, nur von der Person selbst (403). So kann sich keine Anwendung einen Zugang anlegen, der ihren Widerruf übersteht.

## Code-Ablauf mit PKCE

PKCE mit `S256` ist Pflicht, auch für vertrauliche Anwendungen.

**1. PKCE vorbereiten.** Einen zufälligen `code_verifier` (43 bis 128 Zeichen) erzeugen und daraus `code_challenge = BASE64URL(SHA-256(code_verifier))` ohne Auffüllzeichen.

**2. Zur Anmeldung weiterleiten:**

```text
GET https://mandari.example.org/oauth/authorize/
    ?response_type=code
    &client_id=<client-id>
    &redirect_uri=https://app.example.org/rueckweg
    &scope=openid%20profile%20work:lesen
    &state=<zufall>
    &nonce=<zufall>
    &code_challenge=<challenge>
    &code_challenge_method=S256
```

Die Person kommt zurück mit `code`, `state` und `iss` (RFC 9207). Prüfen Sie `state` und `iss`. Lehnt die Person ab, kommt `error=access_denied` zurück.

**3. Code einlösen** (gilt 60 Sekunden, nur einmal):

```bash
curl -u '<client-id>:<client-secret>' https://mandari.example.org/oauth/token/ \
  -d grant_type=authorization_code \
  -d code=<code> \
  -d redirect_uri=https://app.example.org/rueckweg \
  -d code_verifier=<verifier>
```

Öffentliche Anwendungen schicken statt `-u` den Parameter `client_id`. Die Antwort:

```json
{
  "access_token": "mandari_at_…",
  "token_type": "Bearer",
  "expires_in": 900,
  "refresh_token": "mandari_rt_…",
  "scope": "openid profile work:lesen",
  "id_token": "eyJ…"
}
```

**4. ID-Token prüfen:** Signatur RS256 mit dem Schlüssel aus `/oauth/jwks/` (passend zu `kid`), dazu `iss`, `aud` (die eigene Client-ID), `exp` und `nonce`. `sub` ist die dauerhafte Kennung der Person; die E-Mail-Adresse kann sich ändern.

Weitere Parameter: `prompt=login` oder `max_age=<sekunden>` verlangen eine erneute Anmeldung; der Zeitpunkt steht im ID-Token als `auth_time`. `prompt=none` gelingt nur ohne jede Anzeige, sonst kommt `login_required` oder `consent_required` zurück.

## Tokens

- **Access-Token** beginnen mit `mandari_at_` und gelten 15 Minuten.
- **Refresh-Token** beginnen mit `mandari_rt_` und werden bei jeder Nutzung ersetzt. Wird ein schon ersetztes Refresh-Token noch einmal benutzt, widerruft mandari die ganze Kette, und die Person meldet sich neu an. Erneuern Sie deshalb nacheinander, nie parallel (etwa aus mehreren Tabs).
- Ein Refresh-Token verfällt 30 Tage nach dem Ablauf seines letzten Access-Tokens. Jede Kette endet spätestens 90 Tage nach der Anmeldung.

```bash
# Erneuern
curl -u '<client-id>:<client-secret>' https://mandari.example.org/oauth/token/ \
  -d grant_type=refresh_token -d refresh_token=mandari_rt_…

# Abmelden: Refresh-Token widerrufen (das Access-Token gilt dann ebenfalls nicht mehr)
curl -u '<client-id>:<client-secret>' https://mandari.example.org/oauth/revoke/ -d token=mandari_rt_…
```

Halten Sie Access-Tokens nur im Speicher und Refresh-Tokens verschlüsselt, am besten auf dem Server. Im Browser sollten keine Tokens liegen.

## Widerruf durch Person und Bereich

- **Die Person** sieht ihre Anwendungen unter „Verbundene Anwendungen“ (Personenmenü in Work, Session und Insight) und widerruft jede einzeln. „Alle anderen Sitzungen beenden“ und ein Passwortwechsel widerrufen alle Anwendungen.
- **Der Bereich** (Kommune oder Fraktion) sperrt eine Anwendung oder löscht sie; alle ihre Tokens verlieren sofort ihre Gültigkeit.

## Dienste ohne Person

Dienste ohne Person bekommen ihr Token über Client Credentials, mit Client-Secret oder `private_key_jwt` (RFC 7523). Solche Anwendungen legt nur der Betreiber der Installation an. Einzelheiten stehen in der Anleitung [Anmeldung für Anwendungen](https://github.com/mandariOSS/mandari/blob/dev/docs/schnittstelle/anmeldung.md) im Repository.
