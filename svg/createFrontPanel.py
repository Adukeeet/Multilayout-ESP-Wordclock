#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Parametrischer Generator fuer Wortuhr-Frontplatten:
   Front-SVG (Druck), Raster-SVG (2D-Vorlage) und OpenSCAD-Gitter (3D-Druck).
   LED-Pitch frei waehlbar, da je nach Matrix/Streifen unterschiedlich."""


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
