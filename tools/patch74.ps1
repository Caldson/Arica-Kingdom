import pathlib
p = pathlib.Path("src/arica/interiors.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.spawn = (6.0, 0.0, 0.5)''','''        self.spawn = (4.0, 0.0, 0.5)
        self.spawn_yaw = math.pi * 0.5''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if self.frames == 10 and CLI["shot"]:
            glow_n = sum((c.vaos.get("glow", (0, 0, 0))[2] if c.vaos.get("glow") else 0) for c in self.visible_chunks)
            print("DEBUG night", round(float(g.night), 2), "glow", glow_n, "exposure", round(self.exposure, 2))
''', '')
p.write_text(s, encoding="utf-8")
print("ok")
