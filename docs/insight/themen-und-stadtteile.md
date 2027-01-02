---
title: Themen und Stadtteile
description: Im Bürgerportal auf einen Blick sehen, was in deiner Kommune zu einem Thema wie Kita oder Radverkehr oder in deinem Stadtteil ansteht und was beschlossen wurde. Mit Feed zum Abonnieren.
---

# Themen und Stadtteile

Du willst nicht suchen, sondern sehen, was sich tut: bei den Schulen, beim Wohnen oder direkt vor deiner Haustür. Dafür gibt es ab Version 0.16 eigene Seiten je Thema und je Stadtteil.

## Themen { #themen }

Unter `/insight/k/<kommune>/themen/` stehen die Themen deiner Kommune, etwa Kita, Radverkehr, Wohnen oder Klima. Jede Themenseite zeigt

- **was ansteht**: Beratungen, die schon angesetzt sind,
- **was zuletzt war**: Vorgänge der letzten 24 Monate mit ihrem Ergebnis.

Zu den Themen kommst du über die Startseite deiner Kommune, am Handy über das Menü, und über die Angaben bei jedem Vorgang.

**So entsteht die Zuordnung:** Feste Regeln suchen im Titel nach passenden Wörtern, ohne KI. Beim Vorgang steht dabei, welches Wort den Ausschlag gab, etwa „Im Titel: Radweg“. Straßennamen wie „Schulstraße“ und Namen von Ausschüssen zählen nicht. Ein Vorgang ohne passendes Wort hat kein Thema; du findest ihn über die Suche.

Themenseiten gibt es, sobald mindestens drei Themen je fünf Vorgänge haben.

## Stadtteile { #stadtteile }

Unter `/insight/k/<kommune>/stadtteile/` wählst du deinen Stadtteil. Seine Seite zeigt angesetzte Beratungen, die Vorgänge der letzten 24 Monate, eine Karte mit den Orten und die nächsten Sitzungen der Bezirksvertretung oder des Ortsbeirats. Auch Startseite, Suche und Nachbarschaft führen dorthin.

**So entsteht die Zuordnung:** Ein Vorgang gehört zu einem Stadtteil, wenn der Titel ihn nennt oder ein Ort des Vorgangs darin liegt. Die Orte ermittelt mandari automatisch, einzelne können fehlen. Was die ganze Stadt betrifft, steht bei keinem Stadtteil.

Stadtteilseiten gibt es in ersten Kommunen. Voraussetzung sind die Grenzen der Stadtteile und genügend zugeordnete Vorgänge.

## Als Feed abonnieren { #feed }

Jede Themen- und jede Stadtteilseite gibt es als Atom-Feed. Mit einem Feed-Leser bekommst du Neues, ohne die Seite zu öffnen und ohne deine E-Mail-Adresse anzugeben.

## Für Betreiber { #betreiber }

Einen Schalter gibt es nicht: Seiten und Verweise erscheinen, sobald genug Vorgänge da sind, vorher antworten die Adressen mit 404. Stadtteile brauchen die Flächen, die `manage.py import_stadtteile` lädt; der erste Lauf danach macht die Verweise sichtbar. Beide Zuordnungen laufen stündlich als Zeitplan im [Worker](../betrieb/cron.md).
