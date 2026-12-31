---
title: Konto und Sicherheit
description: Passwort, Anmeldung mit Passkey, Zwei-Faktor-Anmeldung mit Authenticator-App und Backup-Codes, Sicherheitsschlüssel, aktive Sitzungen, Datenexport und das Beenden der Mitgliedschaft in mandari Work.
---

# Konto und Sicherheit

In Work arbeiten Sie mit vertraulichen Inhalten: Positionen, Antragsentwürfe, interne Protokolle. Diese Seite zeigt, wie Sie Ihr Konto schützen. Alle Einstellungen finden Sie unter *Profil → Sicherheit*.

## Passwort { #passwort }

Ein neues Passwort muss

- mindestens 12 Zeichen lang sein,
- Groß- und Kleinbuchstaben sowie mindestens eine Ziffer enthalten,
- sich deutlich von Ihrem Namen und Ihrer E-Mail-Adresse unterscheiden und
- darf kein verbreitetes oder rein aus Ziffern bestehendes Passwort sein.

**Ändern**: Unter *Profil → Sicherheit* geben Sie Ihr aktuelles Passwort und zweimal das neue ein. Sie bleiben danach angemeldet. Alle anderen Geräte und verbundenen Anwendungen meldet mandari ab Version 0.16 dabei ab.

**Vergessen**: Auf der Anmeldeseite führt „Passwort vergessen“ zu einem Formular. Sie bekommen einen Link per E-Mail, über den Sie ein neues Passwort festlegen. Der Link ist nur begrenzt gültig und nur einmal verwendbar.

!!! tip
    Ein Passwort-Manager erzeugt und merkt sich lange, zufällige Passwörter. Verwenden Sie Ihr mandari-Passwort nirgendwo sonst.

## Zwei-Faktor-Anmeldung { #zwei-faktor }

Mit der Zwei-Faktor-Anmeldung brauchen Sie beim Anmelden neben dem Passwort einen zweiten Nachweis: einen sechsstelligen Code aus einer Authenticator-App auf Ihrem Smartphone oder einen Sicherheitsschlüssel. Wer nur Ihr Passwort kennt, kommt so nicht in Ihr Konto.

### Einrichten { #zwei-faktor-einrichten }

1. Installieren Sie eine Authenticator-App, zum Beispiel die App Ihres Passwort-Managers oder eine der verbreiteten Authenticator-Apps für iOS und Android.
2. Öffnen Sie *Profil → Sicherheit* und wählen Sie **2FA einrichten**.
3. Scannen Sie den QR-Code mit der App. Alternativ geben Sie den angezeigten Schlüssel von Hand ein.
4. Geben Sie den sechsstelligen Code aus der App ein, um die Einrichtung zu bestätigen.
5. Speichern Sie die **Backup-Codes** sicher, etwa im Passwort-Manager oder ausgedruckt.

### Backup-Codes { #backup-codes }

Bei der Einrichtung bekommen Sie zehn Backup-Codes. Jeder funktioniert genau einmal anstelle des Codes aus der App, zum Beispiel wenn Sie Ihr Smartphone verloren haben. Unter *Profil → Sicherheit → Backup-Codes* erzeugen Sie mit Ihrem Passwort neue Codes, die alten werden dabei ungültig.

### Wann ist sie Pflicht? { #zwei-faktor-pflicht }

Die Zwei-Faktor-Anmeldung ist vorgeschrieben

- für die Administration Ihrer Organisation,
- für alle, die Mitglieder, Rollen, Einstellungen oder API-Zugänge der Organisation verwalten dürfen, also Mitglieder einladen, bearbeiten oder entfernen, Rollen zuweisen oder anlegen, die Organisationseinstellungen ändern oder API-Zugänge verwalten. Das betrifft in der Regel den Vorsitz, den stellvertretenden Vorsitz und die Geschäftsführung. Es gilt auch, wenn Sie ein solches Recht nicht über Ihre Rolle, sondern einzeln bekommen haben,
- für Rollen, bei denen Ihre Organisation „2FA erforderlich“ eingestellt hat, und
- für alle Mitglieder, wenn Ihre Organisation sie für alle verlangt.

Fehlt der zweite Faktor, führt Sie Work direkt zur Einrichtung, bei der Anmeldung oder beim nächsten Aufruf einer Seite, wenn Sie gerade ein solches Recht bekommen haben. Danach arbeiten Sie wie gewohnt weiter. Ist er für Sie vorgeschrieben, können Sie ihn nicht abschalten. Sonst lässt er sich unter *Profil → Sicherheit* mit Ihrem Passwort deaktivieren, wir raten aber davon ab.

Allen anderen empfehlen wir die Zwei-Faktor-Anmeldung: Solange Sie keinen zweiten Faktor eingerichtet haben, erscheint auf der Startseite der Hinweis „Schützen Sie Ihr Konto mit einem zweiten Faktor“. **Einrichten** führt zu *Profil → Sicherheit*, **Später** blendet den Hinweis für 30 Tage aus.

Die Administration Ihrer Organisation und wer die Organisationseinstellungen bearbeiten darf, sieht in der Mitgliederliste, wer einen zweiten Faktor eingerichtet hat.

### Kein Zugriff mehr auf die App? { #zwei-faktor-verloren }

Melden Sie sich mit einem Backup-Code an und richten Sie die App auf dem neuen Gerät neu ein. Haben Sie keine Backup-Codes mehr, schreiben Sie unserem Support an <support@mandari.de>. Nachdem wir geprüft haben, dass die Anfrage wirklich von Ihnen kommt, setzen wir den zweiten Faktor zurück. Sie bekommen darüber eine E-Mail.

## Passkeys und Sicherheitsschlüssel { #sicherheitsschluessel }

Mit einem Passkey melden Sie sich ab Version 0.16 ohne Passwort an: per Fingerabdruck, Gesicht oder Geräte-PIN. Auch Hardware-Schlüssel wie ein YubiKey lassen sich registrieren. Beide funktionieren nur auf der echten mandari-Adresse. Eine gefälschte Anmeldeseite kann sie deshalb nicht abgreifen.

### Einrichten { #passkey-einrichten }

1. Öffnen Sie *Profil → Sicherheit* und wählen Sie **Passkeys und Sicherheitsschlüssel**.
2. Ist Ihre E-Mail-Adresse noch nicht bestätigt, bestätigen Sie sie zuerst über den Link in der E-Mail.
3. Wählen Sie **Passkey oder Sicherheitsschlüssel hinzufügen** und folgen Sie Ihrem Gerät.
4. Registrieren Sie einen zweiten als Reserve.

Eine Authenticator-App brauchen Sie dafür nicht mehr. Wir empfehlen sie trotzdem: Mit ihr haben Sie Backup-Codes, falls ein Passkey verloren geht.

### Anmelden { #passkey-anmelden }

Wählen Sie auf der Anmeldeseite **Mit Passkey anmelden**.

- **Der Passkey ersetzt das Passwort, nicht den Code.** Nutzen Sie eine Authenticator-App, fragt mandari danach weiter nach ihrem Code.
- **Ihr Passwort gilt weiter.** Melden Sie sich damit an, verlangt mandari danach Ihren Passkey, Ihren Sicherheitsschlüssel oder den Code der App.
- **Ist die Zwei-Faktor-Anmeldung für Sie Pflicht,** brauchen Sie auch mit Passkey eine Authenticator-App.

## Aktive Sitzungen { #sitzungen }

Unter *Profil → Sicherheit* sehen Sie, auf welchen Geräten und Browsern Sie angemeldet sind. Einzelne Sitzungen beenden Sie dort, oder alle außer der aktuellen, etwa nach der Anmeldung an einem fremden Rechner. Ohne Abmeldung bleibt eine Sitzung bis zu 30 Tage bestehen.

**Kürzer für die Verwaltung der Organisation:** Wer Mitglieder, Rollen, Einstellungen oder API-Zugänge verwalten darf, wird ab Version 0.16 abgemeldet, wenn längere Zeit niemand arbeitet. Ab Werk sind das sieben Tage, Ihre Organisation wählt unter *Mitglieder und Rechte → Anmeldesicherheit* zwischen 30 Minuten und sieben Tagen. Zwei Minuten vorher fragt Work „Noch da?“. Melden Sie sich danach neu an, geht es auf derselben Seite weiter, Ihre Eingaben bleiben erhalten.

## Bestätigung vor heiklen Schritten { #bestaetigung }

Manche Schritte geben anderen Zugang oder geben Daten heraus: Rollen vergeben, Zugänge anlegen, die Anmeldesicherheit ändern, Daten exportieren. Liegt Ihre Anmeldung länger als 15 Minuten zurück, fragt mandari dafür ab Version 0.16 noch einmal nach Ihrem Passwort oder dem Code Ihrer App. Danach läuft der Schritt mit Ihren Eingaben weiter. Nach fünf falschen Eingaben endet die Sitzung.

## Sicherheitshinweise { #hinweise }

Wichtige Änderungen an Ihrem Konto melden wir Ihnen per E-Mail und auf der Sicherheitsseite: ein geändertes oder zurückgesetztes Passwort, ein ein- oder abgeschalteter zweiter Faktor und hinzugefügte oder entfernte Sicherheitsschlüssel. Ab Version 0.16 kommt eine E-Mail dazu, wenn sich jemand auf einem neuen Gerät mit Ihrem Konto anmeldet. Sie nennt Zeitpunkt und Gerät; waren Sie es nicht, beenden Sie über den Link alle Sitzungen und vergeben ein neues Passwort. Abstellen lässt sie sich unter *Profil → Sicherheit*. Haben Sie eine solche Änderung nicht selbst vorgenommen, ändern Sie sofort Ihr Passwort und wenden Sie sich an den Support.

## Ihre Daten { #daten }

Unter *Profil → Daten* gibt es zwei Aktionen:

- **Datenexport**: Sie lassen sich die Daten zusammenstellen, die in dieser Organisation zu Ihnen gespeichert sind, als JSON- oder PDF-Datei. Der Export läuft im Hintergrund, die Datei laden Sie anschließend auf derselben Seite herunter.
- **Mitgliedschaft beenden**: Nach Eingabe Ihres Passworts wird Ihre Mitgliedschaft in dieser Organisation deaktiviert. Sind Sie Eigentümerin oder Eigentümer der Organisation, übertragen Sie die Eigentümerschaft vorher an ein anderes Mitglied. Für die vollständige Löschung Ihres Kontos wenden Sie sich an den Support.

Den ganzen Datenbestand Ihrer Organisation nimmt die Administration mit dem **Gesamtexport** mit, kostenlos und so oft sie will. Wie das geht und was im Paket steht, beschreibt [Format des Gesamtexports](../exportformat.md#export-anstossen).

Was beim Löschen mit welchen Daten geschieht, beschreibt das [Löschkonzept](../datenschutz/loeschkonzept.md).
