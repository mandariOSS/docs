---
title: Termine auf der eigenen Webseite
description: Schritt für Schritt die nächsten öffentlichen Fraktionssitzungen automatisch auf der Fraktions-Webseite anzeigen, ohne Plugin und ohne Backend.
---

# Termine auf der eigenen Webseite

In zehn Minuten zeigt Ihre Webseite automatisch die nächsten öffentlichen Fraktionssitzungen. Ohne Plugin, ohne Backend, mit einem kleinen JavaScript-Snippet. Grundlage ist die [öffentliche Fraktions-API](fraktions-api.md).

## Schritt 1: API aktivieren

In Work unter **Einstellungen › Reiter „API“** die öffentliche API einschalten und die **Basis-URL** kopieren. Sie beginnt mit `https://mandari.de/api/mandari/v1/fraktionen/` und enthält Ihr Zugangs-Token.

!!! tip "Origins einschränken"
    Beschränken Sie dort die „Erlaubten Origins“ auf die Domain Ihrer Webseite. Dann kann niemand sonst die Daten per Browser einbetten.

## Schritt 2: Snippet einbauen

Diesen Block an die gewünschte Stelle Ihrer Webseite einfügen und `IHRE_BASIS_URL` durch die kopierte URL ersetzen. Der API-Reiter erzeugt das Snippet auch fertig ausgefüllt zum Kopieren.

```html
<div id="fraktions-termine">Termine werden geladen…</div>
<script>
(async () => {
  const el = document.getElementById("fraktions-termine");
  try {
    const sitzungen = [];
    for (let offset = 0; ; offset += 200) {
      const r = await fetch("IHRE_BASIS_URLsitzungen/?zeitraum=kommende&limit=200&offset=" + offset);
      if (!r.ok) throw new Error(r.status);
      const seite = await r.json();
      sitzungen.push(...seite.data);
      if (!seite.data.length || sitzungen.length >= seite.meta.total) break;
    }
    const kommende = sitzungen.filter(s => new Date(s.beginn) >= new Date() && !s.abgesagt);
    if (!kommende.length) { el.textContent = "Aktuell keine öffentlichen Termine."; return; }
    el.textContent = "";
    kommende.forEach(s => {
      const p = document.createElement("p");
      const zeit = document.createElement("strong");
      zeit.textContent = new Date(s.beginn).toLocaleString("de-DE", {dateStyle: "medium", timeStyle: "short"});
      p.append(zeit, " — " + s.titel + (s.ort ? " (" + s.ort + ")" : ""));
      el.appendChild(p);
    });
  } catch (fehler) {
    el.textContent = "Termine derzeit nicht verfügbar.";
  }
})();
</script>
```

!!! note "Snippet von vor Version 0.15?"
    Snippets mit einer Adresse unter `/api/public/v1/` funktionieren noch bis zum 30.06.2027. Ersetzen Sie sie bis dahin durch das neue Snippet aus dem Reiter „API“; was sich geändert hat, steht unter [Umstieg von der Fraktions-API v1](fraktions-api.md#umstieg-von-der-fraktions-api-v1).

## Schritt 3: Prüfen

Seite neu laden, die kommenden Termine erscheinen. Falls nicht:

| Symptom | Ursache und Lösung |
|---------|--------------------|
| „Termine derzeit nicht verfügbar“ | Basis-URL prüfen (endet auf `/`). Ist die API in Work wirklich eingeschaltet? |
| Leere Liste | Es gibt aktuell keine geplanten öffentlichen Sitzungen. Entwürfe und nicht-öffentliche Termine erscheinen nie. |
| CORS-Fehler in der Browser-Konsole | Ihre Domain unter „Erlaubte Origins“ eintragen, oder das Feld leeren, um alle Origins zuzulassen. |

## WordPress und andere Systeme

Das Snippet funktioniert überall, wo Sie HTML einfügen können. Bei WordPress zum Beispiel über einen „Custom HTML“-Block, bei TYPO3 über ein HTML-Inhaltselement. Für Systeme, die kein JavaScript erlauben, können Sie die JSON-Daten auch serverseitig abrufen und rendern. Die Details stehen in der [API-Referenz](fraktions-api.md).

## Tagesordnung mit anzeigen

Die Terminliste enthält keine Tagesordnung. Wenn Sie sie anzeigen wollen, rufen Sie je Sitzung die Adresse aus dem Feld `adresse` auf. Sie liefert das Feld `tagesordnung` mit Nummer, Titel und Unterpunkten der öffentlichen Punkte. Ob die Tagesordnung überhaupt ausgeliefert wird, entscheiden Sie im API-Reiter.
