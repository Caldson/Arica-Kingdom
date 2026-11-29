import pathlib
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    for sz in (-0.5, 0.5):
        b.box_i(x, 0.0, z + sz * d, w, 2.0, 0.2, (0.55, 0.55, 0.58))''','''    # north fence (south side has a gate opening)
    b.box_i(x, 0.0, z + d * 0.5, w, 2.0, 0.2, (0.55, 0.55, 0.58))
    seg = w * 0.5 - 4.0
    b.box_i(x - (w * 0.5 + 4.0) * 0.5, 0.0, z - d * 0.5, seg, 2.0, 0.2, (0.55, 0.55, 0.58))
    b.box_i(x + (w * 0.5 + 4.0) * 0.5, 0.0, z - d * 0.5, seg, 2.0, 0.2, (0.55, 0.55, 0.58))''')
s = s.replace('''    # property office
    b.building(x + w * 0.33, z - d * 0.36, W.W(7), 4.2, W.W(6), 0.0, (0.90, 0.86, 0.70), 0.7, seed=8.0)
    b.box_i(x + w * 0.33, 4.2, z - d * 0.36, W.W(6.5), 0.8, 0.2, (0.35, 0.55, 0.9), emissive=0.5)''','''    # (property office is a separate street-side POI, not inside the fence)''')
p.write_text(s, encoding="utf-8")
print("compound fence gate + internal office removed")
