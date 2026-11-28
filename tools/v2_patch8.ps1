import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''                self.bottles.draw(self.camera, self.player.pos, g.night)''','''                self.bottles.draw(self.camera, self.player.pos, g.night)
                if self.frames == 32 and CLI["shot"]:
                    from .mathx import project_point
                    nb = self.bottles.nearest(self.player.pos, 99.0)
                    print("DBGB draw n", self.bottles.n, "cam", [round(float(v),1) for v in self.camera.pos],
                          "proj", None if nb is None else project_point(self.camera.vp, (nb[1], 0.3, nb[2]), 1280, 720))''')
p.write_text(s, encoding="utf-8")
print("ok")
