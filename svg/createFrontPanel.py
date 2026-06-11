#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Parametrischer Generator fuer Wortuhr-Frontplatten:
   Front-SVG (Druck), Raster-SVG (2D-Vorlage) und OpenSCAD-Gitter (3D-Druck).
   LED-Pitch frei waehlbar, da je nach Matrix/Streifen unterschiedlich."""

import argparse
import os
import subprocess
import sys

FONT_RATIO = 0.62  # Buchstabenhoehe relativ zum Pitch — fuellt die Zelle gut, ohne anzustossen


def panel_size_mm(num_cols, num_rows, pitch_mm, margin_mm):
    """Gesamtmasse der Frontplatte in mm: Zellen + Rand auf beiden Seiten."""
    width = num_cols * pitch_mm + 2 * margin_mm
    height = num_rows * pitch_mm + 2 * margin_mm
    return (round(width, 2), round(height, 2))


def front_svg(letter_grid, pitch_mm, margin_mm, font_family="sans-serif"):
    """Erzeugt das Frontplatten-SVG in echten mm-Massen.
    letter_grid: Liste von Zeilen-Strings, Buchstaben durch Leerzeichen getrennt."""
    rows = len(letter_grid)
    cols = len(letter_grid[0].split())
    width, height = panel_size_mm(cols, rows, pitch_mm, margin_mm)
    font_size = round(pitch_mm * FONT_RATIO, 2)

    parts = [
        '<?xml version="1.0" encoding="UTF-8" standalone="no"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}mm" '
        f'height="{height}mm" viewBox="0 0 {width} {height}">',
    ]
    for row_index, row_text in enumerate(letter_grid):
        for col_index, letter in enumerate(row_text.split()):
            x = round(margin_mm + col_index * pitch_mm + pitch_mm / 2, 2)
            y = round(margin_mm + row_index * pitch_mm + pitch_mm / 2, 2)
            parts.append(
                f'  <text x="{x}" y="{y}" font-family="{font_family}" '
                f'font-size="{font_size}" text-anchor="middle" '
                f'dominant-baseline="central" fill="#000000">{letter}</text>'
            )
    parts.append("</svg>")
    return "\n".join(parts)


def grid_svg(num_cols, num_rows, pitch_mm, margin_mm, line_width_mm=0.4):
    """Erzeugt das Raster-SVG (Gitterlinien) als 2D-Druckvorlage in mm."""
    width, height = panel_size_mm(num_cols, num_rows, pitch_mm, margin_mm)
    x0, y0 = margin_mm, margin_mm
    x1 = round(margin_mm + num_cols * pitch_mm, 2)
    y1 = round(margin_mm + num_rows * pitch_mm, 2)

    parts = [
        '<?xml version="1.0" encoding="UTF-8" standalone="no"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}mm" '
        f'height="{height}mm" viewBox="0 0 {width} {height}">',
    ]
    for c in range(num_cols + 1):
        x = round(x0 + c * pitch_mm, 2)
        parts.append(
            f'  <line x1="{x}" y1="{y0}" x2="{x}" y2="{y1}" '
            f'stroke="#000000" stroke-width="{line_width_mm}" />'
        )
    for r in range(num_rows + 1):
        y = round(y0 + r * pitch_mm, 2)
        parts.append(
            f'  <line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" '
            f'stroke="#000000" stroke-width="{line_width_mm}" />'
        )
    parts.append("</svg>")
    return "\n".join(parts)


def grid_scad(num_cols, num_rows, pitch_mm, wall_mm, height_mm):
    """Erzeugt ein parametrisches OpenSCAD-Modell des LED-Trenngitters.
    Die Wand sitzt mittig auf den Zellgrenzen; Aussenmass = cols*pitch + wall."""
    return f"""// LED-Trenngitter fuer Wortuhr — generiert von createFrontPanel.py
// Parameter bei Bedarf hier direkt anpassen und in OpenSCAD neu rendern.
pitch = {pitch_mm};        // LED-Abstand Mitte-Mitte in mm
cols = {num_cols};
rows = {num_rows};
wall = {wall_mm};         // Wandstaerke (1.2 = 3 Perimeter bei 0.4er Duese)
grid_height = {height_mm}; // Hoehe der Trennwaende

total_w = cols * pitch + wall;
total_h = rows * pitch + wall;
cell = pitch - wall;

difference() {{
    cube([total_w, total_h, grid_height]);
    for (cx = [0 : cols - 1])
        for (cy = [0 : rows - 1])
            translate([cx * pitch + wall, cy * pitch + wall, -1])
                cube([cell, cell, grid_height + 2]);
}}
"""


# Gaengige LED-Pitches: starre 8x8-Platine, flexibles Panel, 60 LED/m, 30 LED/m
COMMON_PITCHES = [8.0, 10.0, 16.6, 33.3]

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
UHRTYPES_DIR = os.path.normpath(
    os.path.join(SCRIPT_DIR, "..", "include", "Uhrtypes")
)


def convert_text_to_paths(svg_in, svg_out):
    """Wandelt Text in Pfade um (font-unabhaengig) via rsvg-convert."""
    try:
        subprocess.run(
            ["rsvg-convert", "-f", "svg", "-o", svg_out, svg_in],
            check=True, capture_output=True, text=True,
        )
        return True
    except (FileNotFoundError, subprocess.CalledProcessError) as exc:
        details = (getattr(exc, "stderr", "") or "").strip()
        suffix = f" [{details}]" if details else ""
        print(f"  WARNUNG: rsvg-convert fehlgeschlagen ({exc}){suffix} — "
              f"Pfad-SVG uebersprungen.")
        return False


def generate_for_pitch(layout_name, letter_grid, pitch_mm, margin_mm,
                       wall_mm, height_mm):
    rows = len(letter_grid)
    cols = len(letter_grid[0].split())
    out_dir = os.path.join(
        SCRIPT_DIR, f"Front_{layout_name}",
        f"pitch_{str(pitch_mm).replace('.', '_')}mm",
    )
    os.makedirs(out_dir, exist_ok=True)

    front_path = os.path.join(out_dir, "front.svg")
    with open(front_path, "w", encoding="utf-8") as fh:
        fh.write(front_svg(letter_grid, pitch_mm, margin_mm))

    paths_path = os.path.join(out_dir, "front_paths.svg")
    convert_text_to_paths(front_path, paths_path)

    with open(os.path.join(out_dir, "raster.svg"), "w", encoding="utf-8") as fh:
        fh.write(grid_svg(cols, rows, pitch_mm, margin_mm))

    with open(os.path.join(out_dir, "gitter_3d.scad"), "w", encoding="utf-8") as fh:
        fh.write(grid_scad(cols, rows, pitch_mm, wall_mm, height_mm))

    w, h = panel_size_mm(cols, rows, pitch_mm, margin_mm)
    print(f"  Pitch {pitch_mm} mm -> {out_dir}  (Frontplatte {w} x {h} mm)")


def main():
    parser = argparse.ArgumentParser(
        description="Generiert Frontplatten-SVG, Raster-SVG und "
                    "OpenSCAD-Gitter fuer ein Wortuhr-Layout.")
    parser.add_argument("--layout", default="DE08x08",
                        help="Layoutname, z.B. DE08x08 (Default)")
    parser.add_argument("--pitch", type=float, default=None,
                        help="LED-Abstand Mitte-Mitte in mm")
    parser.add_argument("--all-pitches", action="store_true",
                        help=f"Alle gaengigen Pitches generieren: {COMMON_PITCHES}")
    parser.add_argument("--margin", type=float, default=5.0,
                        help="Rand um das Buchstabenfeld in mm (Default 5)")
    parser.add_argument("--wall", type=float, default=1.2,
                        help="Wandstaerke 3D-Gitter in mm (Default 1.2)")
    parser.add_argument("--grid-height", type=float, default=12.0,
                        help="Hoehe der Trennwaende in mm (Default 12)")
    args = parser.parse_args()

    if args.pitch is None and not args.all_pitches:
        parser.error("Bitte --pitch <mm> oder --all-pitches angeben.")

    pitches = COMMON_PITCHES if args.all_pitches else [args.pitch]

    # Guard aus Task-4-Review: cell = pitch - wall darf nicht <= 0 werden
    for pitch in pitches:
        if args.wall >= pitch:
            parser.error(f"--wall ({args.wall}) muss kleiner sein als "
                         f"der Pitch ({pitch}).")

    hpp_path = os.path.join(UHRTYPES_DIR, f"{args.layout}.hpp")
    if not os.path.exists(hpp_path):
        print(f"FEHLER: Layout-Datei nicht gefunden: {hpp_path}", file=sys.stderr)
        sys.exit(1)

    # Import bewusst hier: pytest soll createFrontPanel ohne createFrontSVG laden koennen
    from createFrontSVG import parse_letter_grid_from_hpp
    letter_grid = parse_letter_grid_from_hpp(hpp_path)
    if not letter_grid:
        print(f"FEHLER: Konnte Letter-Grid aus {hpp_path} nicht parsen.", file=sys.stderr)
        sys.exit(1)

    print(f"Layout {args.layout}: {len(letter_grid)} Zeilen x "
          f"{len(letter_grid[0].split())} Spalten")

    for pitch in pitches:
        generate_for_pitch(args.layout, letter_grid, pitch,
                           args.margin, args.wall, args.grid_height)
    print("Fertig.")


if __name__ == "__main__":
    main()
