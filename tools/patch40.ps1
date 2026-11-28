import pathlib
p = pathlib.Path("src/arica/interiors.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        # floor
        b.road_i(0, 0.02, 0, w, d, 0, 1, 1 if tile else 2, 1.0)''','''        # floor: solid thin box (reliable indoors)
        b.box_i(0, -0.06, 0, w, 0.06, d, (0.62, 0.60, 0.56) if tile else (0.46, 0.45, 0.43))
        b.road_i(0, 0.02, 0, w, d, 0, 1, 1 if tile else 2, 1.0)''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if h >= 2.0 and w >= 1.0 and d >= 1.0:
            self.colliders.append((x, z, w, d, y + h))''','''        if h >= 1.0 and (w >= 0.8 or d >= 0.8) and emissive < 0.01:
            self.colliders.append((x, z, w, d, y + h))''')
p.write_text(s, encoding="utf-8")
print("ok")
