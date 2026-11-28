import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''                    print("DBGB draw n", self.bottles.n, "cam", [round(float(v),1) for v in self.camera.pos],
                          "proj", None if nb is None else project_point(self.camera.vp, (nb[1], 0.3, nb[2]), 1280, 720))''','''                    print("DBGB draw n", self.bottles.n, "cam", [round(float(v),1) for v in self.camera.pos])
                    for b in self.bottles.visible[:12]:
                        print("  bottle", round(b[1], 1), round(b[2], 1), "proj",
                              project_point(self.camera.vp, (b[1], 0.3, b[2]), 1280, 720))''')
p.write_text(s, encoding="utf-8")
print("ok")
