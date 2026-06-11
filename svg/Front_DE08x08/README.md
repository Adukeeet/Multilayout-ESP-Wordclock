# DE08x08 Frontplatte & LED-Gitter

Generiert mit `svg/createFrontPanel.py`. Pro Pitch-Variante (LED-Abstand
Mitte-Mitte) liegen vier Dateien bereit:

| Datei | Zweck |
|---|---|
| `front.svg` | Frontplatte mit Buchstaben (Text editierbar, z.B. Inkscape) |
| `front_paths.svg` | Frontplatte mit Buchstaben als Pfade (font-unabhaengig, fuer Druckdienste) |
| `raster.svg` | Gitterlinien als 2D-Druckvorlage / Schablone |
| `gitter_3d.scad` | LED-Trenngitter fuer den 3D-Drucker (OpenSCAD) |

Hinweis zu `front_paths.svg`: rsvg-convert schreibt die Masse in px bei
96 dpi (z.B. 279.685 px = 74 mm) — die physische Groesse ist identisch zu
`front.svg`. Beim Druck ggf. "tatsaechliche Groesse" waehlen und nachmessen.

## Welcher Pitch?

Abstand Mitte-zu-Mitte zweier benachbarter LEDs messen — oder von der
Mitte der ersten bis zur Mitte der letzten LED messen und durch 7 teilen
(8 LEDs haben nur 7 Zwischenraeume!):

| Ordner | Pitch | Matrixbreite | Typischer Aufbau |
|---|---|---|---|
| `pitch_8_0mm` | 8 mm | 64 mm | starre WS2812B-64-Platine |
| `pitch_10_0mm` | 10 mm | 80 mm | flexibles 8x8-Panel |
| `pitch_16_6mm` | 16,6 mm | ~133 mm | LED-Streifen 60 LED/m |
| `pitch_33_3mm` | 33,3 mm | ~267 mm | LED-Streifen 30 LED/m |

Anderer Pitch? Einfach neu generieren:

    cd svg
    python3 createFrontPanel.py --layout DE08x08 --pitch 12.5

## 3D-Druck des Gitters

1. `gitter_3d.scad` in OpenSCAD oeffnen (kostenlos, openscad.org)
2. F6 (Render), dann STL exportieren
3. Druckeinstellungen: 0,2 mm Schichthoehe, kein Support noetig,
   schwarzes oder weisses Filament (lichtdicht!)
4. Parameter (Wandstaerke, Hoehe) lassen sich direkt im .scad anpassen

## Druck der Frontplatte

- `front_paths.svg` in echter Groesse drucken (100 %, "tatsaechliche
  Groesse" — NICHT "an Seite anpassen")
- Auf Transparentfolie: Buchstaben bleiben hell, Rest abkleben/schwaerzen
- Negativ-Variante (Buchstaben ausgeschnitten): SVG in Inkscape oeffnen,
  Rechteck darueberlegen und Differenz bilden
