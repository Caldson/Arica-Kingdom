# -*- coding: utf-8 -*-
"""Metro line badges: coloured square + white line number (7-segment style)."""
from __future__ import annotations

from . import world as W

# digit -> segments a,b,c,d,e,f,g (7-seg)
SEGMENTS = {
    0: "abcdef",
    1: "bc",
    2: "abged",
    3: "abgcd",
    4: "fgbc",
    5: "afgcd",
    6: "afgedc",
    7: "abc",
    8: "abcdefg",
    9: "abfgcd",
}


def line_color(line: int):
    return W.LINE_COLORS.get(line, (0.5, 0.5, 0.55))


def add_line_badge(b, x, y, z, line=1, size=0.9, depth=0.08, color=None):
    """Draw a red/green/... square plate with the line number in white."""
    col = color or line_color(line)
    b.box_i(x, y, z, size, size, depth, col, emissive=0.75)
    segs = SEGMENTS.get(int(line) % 10, "abcdefg")
    sw = size * 0.11
    hw = size * 0.30
    hh = size * 0.22
    face = z - depth * 0.55
    boxes = {
        "a": (0.0, hh, hw, sw),
        "b": (hw * 0.85, hh * 0.5, sw, hh),
        "c": (hw * 0.85, -hh * 0.5, sw, hh),
        "d": (0.0, -hh, hw, sw),
        "e": (-hw * 0.85, -hh * 0.5, sw, hh),
        "f": (-hw * 0.85, hh * 0.5, sw, hh),
        "g": (0.0, 0.0, hw, sw),
    }
    for s in segs:
        dx, dy, w, h = boxes[s]
        b.box_i(x + dx, y + dy, face, w, h, depth * 0.45, (1.0, 1.0, 1.0), emissive=0.85)
