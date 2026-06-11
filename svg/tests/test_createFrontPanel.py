# -*- coding: utf-8 -*-
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from createFrontPanel import panel_size_mm


def test_panel_size_8x8_pitch10_margin5():
    # 8 Zellen à 10 mm + 2×5 mm Rand = 90 mm
    assert panel_size_mm(num_cols=8, num_rows=8, pitch_mm=10.0, margin_mm=5.0) == (90.0, 90.0)


def test_panel_size_rechteckig():
    # 11 Spalten, 10 Zeilen, Pitch 8, Rand 0
    assert panel_size_mm(num_cols=11, num_rows=10, pitch_mm=8.0, margin_mm=0.0) == (88.0, 80.0)
