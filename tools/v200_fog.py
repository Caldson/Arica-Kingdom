import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            if self.interior is not None:
                self.interior.draw(self.camera)''','''            if self.interior is not None:
                old_fog = g.fog_density
                g.fog_density = min(old_fog, 0.0022)
                self.interior.draw(self.camera)
                g.fog_density = old_fog''')
p.write_text(s, encoding="utf-8")
print("interior fog lowered")
