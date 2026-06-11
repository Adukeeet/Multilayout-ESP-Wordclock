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
    return (width, height)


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
