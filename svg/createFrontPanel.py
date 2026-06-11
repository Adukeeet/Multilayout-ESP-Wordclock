#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Parametrischer Generator fuer Wortuhr-Frontplatten:
   Front-SVG (Druck), Raster-SVG (2D-Vorlage) und OpenSCAD-Gitter (3D-Druck).
   LED-Pitch frei waehlbar, da je nach Matrix/Streifen unterschiedlich."""


def panel_size_mm(num_cols, num_rows, pitch_mm, margin_mm):
    """Gesamtmasse der Frontplatte in mm: Zellen + Rand auf beiden Seiten."""
    width = num_cols * pitch_mm + 2 * margin_mm
    height = num_rows * pitch_mm + 2 * margin_mm
    return (width, height)
