import pathlib
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
if "from .badges import add_line_badge" not in s:
    s = s.replace("from . import world as W", "from . import world as W\nfrom .badges import add_line_badge")
s = s.replace('''def build_metro_entrance(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)''','''def build_metro_entrance(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    line = int(poi.data.get("line", 1))
    col = W.LINE_COLORS.get(line, (0.86, 0.17, 0.13))''')
s = s.replace('''    # big red line-1 banner on the canopy edge
    b.box_i(x, 3.30, z - 2.80, 7.4, 0.95, 0.14, (0.86, 0.17, 0.13), emissive=0.7)
    b.box_i(x + 0.02, 3.24, z - 2.90, 0.30, 0.58, 0.04, (1.0, 1.0, 1.0), emissive=0.85)
    b.box_i(x - 0.42, 3.58, z - 2.90, 0.60, 0.16, 0.04, (1.0, 1.0, 1.0), emissive=0.85)''','''    # line-coloured banner with the line badge on the canopy edge
    b.box_i(x, 3.30, z - 2.80, 7.4, 0.95, 0.14, col, emissive=0.7)
    add_line_badge(b, x, 3.30, z - 2.90, line, 0.72, 0.05, color=col)''')
s = s.replace('''    b.box_i(x - 4.4, 0.0, z - 2.2, 0.9, 3.2, 0.3, (0.20, 0.20, 0.22))
    b.box_i(x - 4.4, 3.0, z - 2.2, 1.0, 0.9, 0.36, (0.86, 0.17, 0.13), emissive=0.75)
    b.box_i(x - 4.45, 3.02, z - 2.40, 0.36, 0.16, 0.03, (1.0, 1.0, 1.0), emissive=0.85)
    b.box_i(x - 4.40, 2.72, z - 2.40, 0.18, 0.46, 0.03, (1.0, 1.0, 1.0), emissive=0.85)
    b.box_i(x + 4.4, 0.0, z + 2.0, 0.9, 3.2, 0.3, (0.20, 0.20, 0.22))
    b.box_i(x + 4.4, 3.0, z + 2.0, 1.0, 0.9, 0.36, (0.86, 0.17, 0.13), emissive=0.75)
    b.box_i(x + 4.35, 3.02, z + 1.80, 0.36, 0.16, 0.03, (1.0, 1.0, 1.0), emissive=0.85)
    b.box_i(x + 4.40, 2.72, z + 1.80, 0.18, 0.46, 0.03, (1.0, 1.0, 1.0), emissive=0.85)''','''    b.box_i(x - 4.4, 0.0, z - 2.2, 0.9, 3.2, 0.3, (0.20, 0.20, 0.22))
    add_line_badge(b, x - 4.4, 3.35, z - 2.40, line, 0.85, 0.05, color=col)
    b.box_i(x + 4.4, 0.0, z + 2.0, 0.9, 3.2, 0.3, (0.20, 0.20, 0.22))
    add_line_badge(b, x + 4.4, 3.35, z + 1.80, line, 0.85, 0.05, color=col)''')
p.write_text(s, encoding="utf-8")
print("city entrances line-aware")
