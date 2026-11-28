import pathlib
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    # gravel yard
    b.road_i(cx, 0.12, cz, yw, yd, 0, 1, 2, 3.0)''','''    # gravel yard (solid slab, reliable at any distance)
    b.box_i(cx, -0.04, cz, yw, 0.12, yd, (0.40, 0.39, 0.36))
    b.box_i(gx + (cx - gx) * 0.12, 0.02, gz, 22.0, 0.10, 18.0, (0.50, 0.49, 0.46))''')
p.write_text(s, encoding="utf-8")
print("ok")
