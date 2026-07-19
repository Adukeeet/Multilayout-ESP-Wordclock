# Wortuhr „Entdecken statt Anleitung" — Design

**Datum:** 2026-07-19
**Basis:** Eigener Fork `~/dev/wordclock (Klon des Forks Adukeeet/Multilayout-ESP-Wordclock, außerhalb iCloud)` (wird auf
aktuellen Upstream gebracht), Build-Target `ESP32C3`
**Aufbauend auf:** Geschenk-Edition (Setup-AP „Wortuhr-Einrichten",
`Ger08x08Viertel`, `MEANDER_ROWS false` — muss neu angewendet werden, die
damalige Arbeitskopie existiert nicht mehr; die 3 geflashten Uhren laufen mit
diesem Stand)

## Ziel

IT-Laien (konkret: Erdals BWL-Mentorin) sollen nach dem WLAN-Setup ohne
gedruckte Anleitung (a) die Einstellungsseite der Uhr wiederfinden und (b)
erfahren, welche Funktionen existieren. Kein Pflicht-Wizard: Die Uhr läuft
ohne jede Konfiguration perfekt; alles Weitere ist Entdeckung.

## Bausteine

### 0. Repo-Grundlage (Task 0)

- Fork aktualisieren: `git fetch upstream` + Merge von `upstream/main` in
  `main` (eigene SVG-Commits bleiben erhalten). Der Fork hat aktuell die
  veraltete Dateistruktur (`src/Wortuhr.cpp`, `include/config.h`); nach dem
  Merge gilt die neue (`src/WordClock.cpp`, `include/Config.h`).
- Branch `geschenk-edition` anlegen.
- Geschenk-Edition-Config neu anwenden: `CP_SSID "Wortuhr-Einrichten"`
  (offener AP), `DEFAULT_LAYOUT Ger08x08Viertel`, `MEANDER_ROWS false`.

### 1. Deutsche Erfolgsseite im Setup-Portal

- WiFiManager-Texte per Build-Flag `WM_STRINGS_FILE` durch eigene Datei
  ersetzen (Portal komplett deutsch). Erster Implementierungsschritt prüft, ob
  der gepinnte WiFiManager-Commit das Flag unterstützt; Fallback: angepasste
  Kopie der Strings-Datei im Repo einbinden.
- „Gespeichert"-Seite wird zur Erfolgsseite: „Geschafft! Deine Wortuhr
  verbindet sich jetzt selbst." mit zwei großen Link-Buttons
  `http://espwordclock.local` (iPhone/Bonjour) und `http://espwordclock`
  (Router-DNS, z. B. Fritzbox) sowie einem fest eingebetteten QR-Code
  (Inline-SVG, kodiert `http://espwordclock.local`).

### 2. Erststart-Tour im Webinterface

- Overlay in `webpage/index.html` + Logik in `webpage/script.js`,
  Texte als i18n-Keys in `webpage/language/de.js` und `en.js`.
- 4 Karten: ① „Das ist deine Wortuhr" ② „Farbe ändern" ③ „Helligkeit &
  Nachtmodus" ④ „Als App aufs Handy" — Buttons „Weiter" / „Überspringen".
- `localStorage`-Flag (`wortuhrTourDone`): Tour erscheint genau einmal;
  über einen „?"-Button jederzeit wieder abrufbar.
- Karte ④ erkennt die Plattform: iOS → Bildfolge „Teilen → Zum
  Home-Bildschirm"; Android → „Installieren"-Button über das
  `beforeinstallprompt`-Event, wo verfügbar.

### 3. App-Icon (PWA light)

- `manifest.json` (Name „Wortuhr", Farben, Display standalone) + ein kleines
  Icon (~3 KB PNG, 192×192, stilisiertes Wortuhr-Gitter) als zusätzliche
  PROGMEM-Routen im Webserver der Firmware.
- Bewusst kein Service Worker / kein Offline-Support.

## Constraints

- Flash zu ~89,5 % voll (~130 KB frei). Tour + Manifest + Icon gezippt
  ≤ 15 KB Ziel. Nach jedem Schritt Build-Größe prüfen; Überschreitung ist
  ein Stopp-Kriterium (dann Assets verkleinern).
- Keine Cloud, keine externen Dienste — alles läuft auf der Uhr.
- Web-Assets werden per Grunt (`Gruntfile.js`) nach
  `include/WebPageContent.gen.inc` gebaut (npm-Toolchain nötig).

## Fehlertoleranz

Jede Stufe degradiert sanft: `.local` scheitert → zweiter Button + QR;
Tour weggeklickt → Uhr läuft trotzdem; kein Icon angelegt → QR führt
jederzeit zurück; privater Browser-Modus → Tour erscheint erneut (harmlos).

## Test/Abnahme

- `pio run -e ESP32C3` erfolgreich, Flash-Auslastung dokumentiert.
- Portal-Durchlauf am Handy: deutsche Texte, Erfolgsseite mit Buttons + QR.
- Web-UI: Tour erscheint beim ersten Öffnen, nach Abschluss/Skip nie wieder,
  „?" holt sie zurück.
- „Zum Home-Bildschirm" erzeugt „Wortuhr"-Icon (iPhone manuell, Android
  per Install-Prompt).
- Eine der drei Uhren wird neu geflasht und komplett als Laie durchgespielt.
