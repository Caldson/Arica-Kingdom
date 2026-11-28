import pathlib
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    # dark stair opening''','''    # big red line-1 banner on the canopy edge
    b.box_i(x, 3.30, z - 2.80, 7.4, 0.95, 0.14, (0.86, 0.17, 0.13), emissive=0.7)
    b.box_i(x + 0.02, 3.24, z - 2.90, 0.30, 0.58, 0.04, (1.0, 1.0, 1.0), emissive=0.85)
    b.box_i(x - 0.42, 3.58, z - 2.90, 0.60, 0.16, 0.04, (1.0, 1.0, 1.0), emissive=0.85)
    # dark stair opening''')
p.write_text(s, encoding="utf-8")

p = pathlib.Path("src/arica/interiors.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            b.box_i(0, 0.95, -3.32, 96.0, 0.28, 0.06, (0.18, 0.46, 0.86), emissive=0.35)''','''            b.box_i(0, 0.95, -3.32, 96.0, 0.28, 0.06, (0.18, 0.46, 0.86), emissive=0.35)
            for i in range(9):
                x = -40.0 + i * 10.0
                line1_badge(b, x - 2.2, 1.85, -3.30, 0.55, 0.05)''')
p.write_text(s, encoding="utf-8")

p = pathlib.Path("src/arica/ui.py")
s = p.read_text(encoding="utf-8")
s = s.replace('return Screen("ticket", "自动售票机",', 'return Screen("ticket", "1号线 · 自动售票机",')
p.write_text(s, encoding="utf-8")
print("ok")
