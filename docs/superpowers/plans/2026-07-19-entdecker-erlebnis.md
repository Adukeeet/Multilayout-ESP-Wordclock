# Entdecker-Erlebnis Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Nach dem WLAN-Setup finden Laien die Uhr wieder (Erfolgsseite mit Links + QR, App-Icon) und entdecken die Funktionen (Erststart-Tour) — ohne gedruckte Anleitung.

**Architecture:** (1) Fork auf Upstream-Stand mergen + Geschenk-Config. (2) WiFiManager-Strings per `WM_STRINGS_FILE`-Build-Flag durch deutsche Datei mit umgebauter „Gespeichert"-Seite ersetzen. (3) Tour als Overlay in `webpage/` (i18n, localStorage), per Grunt in die Firmware gebacken. (4) `manifest.json` + Icon als PROGMEM-Routen im WebServer.

**Tech Stack:** PlatformIO ESP32C3, WiFiManager (gepinnter Commit), Grunt/npm für Web-Assets, vanilla JS/i18next im Web-UI.

**Spec:** `docs/superpowers/specs/2026-07-19-entdecker-erlebnis-design.md`
**Repo:** `~/dev/wordclock` (NIE die iCloud-Kopie in `~/Documents/Dev` verwenden)

---

### Task 0: Fork aktualisieren + Geschenk-Config

- [ ] `git fetch upstream && git merge upstream/main` auf `main` (erwartet: fast-forward-artig, eigene Commits betreffen nur docs/svg — bei Konflikten: docs/svg gehören uns, Rest gehört Upstream)
- [ ] Branch: `git checkout -b geschenk-edition`
- [ ] `include/Config.h`: `CP_SSID "Wortuhr-Einrichten"`, `DEFAULT_LAYOUT Ger08x08Viertel` (einzige aktive Zeile), `MEANDER_ROWS false`
- [ ] Baseline-Build: `pio run -e ESP32C3` → SUCCESS, Flash-% notieren
- [ ] Commit `feat: Geschenk-Edition-Config auf aktuellem Upstream`

### Task 1: Deutsches Portal + Erfolgsseite

- [ ] Prüfen, ob der gepinnte WiFiManager-Commit `WM_STRINGS_FILE` unterstützt: `grep -rn "WM_STRINGS_FILE" ~/.platformio/.../WiFiManager/` bzw. im Quellcode auf GitHub. Fallback: eigene Kopie `include/wm_strings_de_custom.h`, die die Original-`wm_strings_en.h` inkludiert und danach die relevanten Makros per `#undef`/`#define` ersetzt — falls auch das nicht geht: WiFiManager-Fork als `lib/`-Kopie (letzter Ausweg).
- [ ] Datei `include/wm_strings_de_custom.h` anlegen: deutsche Portal-Texte (Titel „Wortuhr einrichten", Buttons „WLAN auswählen", „Speichern" usw.) und `HTTP_SAVED` ersetzen durch Erfolgsseite: Überschrift „Geschafft! 🎉", Text „Deine Wortuhr verbindet sich jetzt selbst mit deinem WLAN.", zwei Link-Buttons `http://espwordclock.local` und `http://espwordclock`, darunter QR-Code als Inline-SVG (kodiert `http://espwordclock.local`; SVG mit Python `segno`/`qrcode` einmalig generieren und einbetten)
- [ ] `platformio.ini` (env:ESP32C3): `-DWM_STRINGS_FILE='"wm_strings_de_custom.h"'` zu build_flags
- [ ] Build → SUCCESS, Flash-% notieren
- [ ] Commit `feat: deutsches Setup-Portal mit Erfolgsseite (Links + QR)`

### Task 2: Erststart-Tour im Web-UI

- [ ] `webpage/index.html`: Tour-Overlay (div mit 4 Karten, Punkte-Navigation, Buttons `data-i18next`-Keys) + „?"-Button im Menü
- [ ] `webpage/script.js`: Logik — zeigen wenn `!localStorage.getItem('wortuhrTourDone')`, Weiter/Zurück/Überspringen, bei Ende Flag setzen; Karte 4: `navigator.userAgent`-Weiche iOS (Bildfolge/Text „Teilen → Zum Home-Bildschirm") vs. Android (`beforeinstallprompt` abfangen → „Installieren"-Button, sonst Text)
- [ ] `webpage/language/de.js` + `en.js`: Keys `tour.card1..4.title/text`, `tour.next/back/skip/done`
- [ ] `npm ci && npx grunt` → regeneriert `include/WebPageContent.gen.inc`; Diff-Größe prüfen (Ziel ≤ 15 KB gzip Zuwachs)
- [ ] Build → SUCCESS, Flash-% notieren
- [ ] Commit `feat: Erststart-Tour (4 Karten, i18n, einmalig via localStorage)`

### Task 3: PWA light (Manifest + Icon)

- [ ] Icon 192×192 PNG generieren (Python/Pillow: dunkles Quadrat, 8×8-Punktraster, einige Punkte in Bernstein als „leuchtende Wörter"), auf < 4 KB optimieren
- [ ] `manifest.json`: name/short_name „Wortuhr", start_url `/`, display `standalone`, theme/background dunkel, Icon-Eintrag
- [ ] Firmware: im WebServer-Setup (`src/WordClock.cpp`, wo `httpServer` Routen bekommt) zwei Routen `server.on("/manifest.json")` und `server.on("/icon-192.png")` aus PROGMEM-Arrays (`tools/`-Skript oder xxd zum Einbetten); `<link rel="manifest">` + `apple-touch-icon` + `theme-color` in `webpage/index.html`-Head, Grunt neu laufen lassen
- [ ] Build → SUCCESS, Flash-% notieren (Stopp-Kriterium: > 98 %)
- [ ] Commit `feat: PWA-Manifest und App-Icon`

### Task 4: Flashen + Abnahme (Hardware nötig)

- [ ] `pio run -e ESP32C3 -t upload` auf eine der drei Uhren
- [ ] Handy-Test: Portal deutsch, Erfolgsseite mit Buttons/QR; Web-UI öffnen → Tour erscheint, danach nie wieder, „?" holt sie zurück; „Zum Home-Bildschirm" → „Wortuhr"-Icon
- [ ] Ergebnisse im Plan abhaken, `git push origin geschenk-edition`
