import pathlib
p = pathlib.Path("src/arica/interiors.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            # door frame + lit threshold
            b.box_i(door_x, 0.0, d * 0.5 - 0.05, door_w + 0.3, 2.9, 0.06, (0.10, 0.12, 0.16))
            b.box_i(door_x, 2.92, d * 0.5 - 0.32, door_w + 0.5, 0.18, 0.5, (0.95, 0.85, 0.5), emissive=1.0)''','''            # lit threshold sign, no opaque panel in the doorway
            b.box_i(door_x, 2.92, d * 0.5 - 0.32, door_w + 0.5, 0.18, 0.5, (0.95, 0.85, 0.5), emissive=1.0)''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/arica/actors.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''                allowed = min(allowed, max(1.2, hit * self.dist - 0.25))''','''                allowed = min(allowed, max(0.45, hit * self.dist - 0.4))''')
p.write_text(s, encoding="utf-8")
print("ok")
