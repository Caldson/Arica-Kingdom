import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('emissive_col += warm * (0.75 + 0.55 * hash21(cell * 9.1 + seed));',
              'emissive_col += warm * (0.30 + 0.22 * hash21(cell * 9.1 + seed));')
s = s.replace('emissive_col += shoplight * band * (0.30 + 0.55 * u_night) * (1.1 + 0.35 * hash21(cell * 5.0));',
              'emissive_col += shoplight * band * (0.16 + 0.30 * u_night) * (1.0 + 0.3 * hash21(cell * 5.0));')
p.write_text(s, encoding="utf-8")

p = pathlib.Path("src/arica/systems.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    ground_amb = np.array([0.045, 0.048, 0.060], F32)''','''    ground_amb = np.array([0.085, 0.080, 0.080], F32)''')
s = s.replace('''    exposure = 1.25 - 0.35 * day + 0.25 * night''','''    exposure = 1.12 - 0.22 * day + 0.12 * night''')
p.write_text(s, encoding="utf-8")

p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        b.box_i(x + ax * 1.8, 6.4, z + az * 1.8, 0.42, 0.16, 0.42, (1.0, 0.86, 0.55), emissive=1.6)
        b.glow_i(x + ax * 1.8, 0.19, z + az * 1.8, 10.0, 10.0, (1.0, 0.75, 0.42), 0.6)''','''        b.box_i(x + ax * 1.8, 6.4, z + az * 1.8, 0.42, 0.16, 0.42, (1.0, 0.86, 0.55), emissive=1.1)
        b.glow_i(x + ax * 1.8, 0.19, z + az * 1.8, 16.0, 16.0, (1.0, 0.78, 0.46), 1.0)''')
p.write_text(s, encoding="utf-8")
print("ok")
