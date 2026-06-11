# -*- coding: utf-8 -*-
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from createFrontPanel import panel_size_mm, front_svg, grid_svg, grid_scad


def test_panel_size_8x8_pitch10_margin5():
    # 8 Zellen à 10 mm + 2×5 mm Rand = 90 mm
    assert panel_size_mm(num_cols=8, num_rows=8, pitch_mm=10.0, margin_mm=5.0) == (90.0, 90.0)


def test_panel_size_rechteckig():
    # 11 Spalten, 10 Zeilen, Pitch 8, Rand 0
    assert panel_size_mm(num_cols=11, num_rows=10, pitch_mm=8.0, margin_mm=0.0) == (88.0, 80.0)


GRID_2X3 = ["A B C", "D E F"]


def test_front_svg_hat_mm_masse():
    svg = front_svg(GRID_2X3, pitch_mm=10.0, margin_mm=5.0)
    # 3 Spalten à 10 + 10 Rand = 40 mm breit; 2 Zeilen à 10 + 10 = 30 mm hoch
    assert 'width="40.0mm"' in svg
    assert 'height="30.0mm"' in svg
    assert 'viewBox="0 0 40.0 30.0"' in svg


def test_front_svg_enthaelt_alle_buchstaben():
    svg = front_svg(GRID_2X3, pitch_mm=10.0, margin_mm=5.0)
    for letter in "ABCDEF":
        assert f">{letter}</text>" in svg


def test_front_svg_buchstabe_zentriert_in_zelle():
    svg = front_svg(GRID_2X3, pitch_mm=10.0, margin_mm=5.0)
    # Erster Buchstabe: Zellmitte bei margin + pitch/2 = 10.0
    assert 'x="10.0"' in svg and 'y="10.0"' in svg


def test_grid_svg_linienanzahl():
    svg = grid_svg(num_cols=8, num_rows=8, pitch_mm=10.0, margin_mm=5.0)
    # 9 vertikale + 9 horizontale Linien fuer ein 8x8-Gitter
    assert svg.count("<line ") == 18


def test_grid_svg_masse():
    svg = grid_svg(num_cols=8, num_rows=8, pitch_mm=10.0, margin_mm=5.0)
    assert 'width="90.0mm"' in svg
    assert 'height="90.0mm"' in svg


def test_grid_scad_enthaelt_parameter():
    scad = grid_scad(num_cols=8, num_rows=8, pitch_mm=10.0,
                     wall_mm=1.2, height_mm=12.0)
    assert "pitch = 10.0;" in scad
    assert "wall = 1.2;" in scad
    assert "grid_height = 12.0;" in scad
    assert "cols = 8;" in scad
    assert "rows = 8;" in scad


def test_grid_scad_ist_difference_konstruktion():
    scad = grid_scad(num_cols=8, num_rows=8, pitch_mm=10.0,
                     wall_mm=1.2, height_mm=12.0)
    assert "difference()" in scad
    assert "cube(" in scad


def test_panel_size_kein_float_rauschen():
    # Pitch 16.6 erzeugte vorher 192.60000000000002
    assert panel_size_mm(num_cols=8, num_rows=8, pitch_mm=16.6, margin_mm=5.0) == (142.8, 142.8)
