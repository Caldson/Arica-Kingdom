import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''                    for b in self.bottles.visible[:12]:
                        print("  bottle", round(b[1], 1), round(b[2], 1), "proj",
                              project_point(self.camera.vp, (b[1], 0.3, b[2]), 1280, 720))''','''                    fw = self.camera.target - self.camera.pos
                    fw = fw / (np.linalg.norm(fw) + 1e-9)
                    front = [b for b in self.bottles.visible
                             if (np.array([b[1], 0.3, b[2]]) - self.camera.pos) @ fw > 0]
                    print("  front", len(front), "of", len(self.bottles.visible),
                          "xs", sorted(round(b[1], 1) for b in front)[:10])''')
p.write_text(s, encoding="utf-8")
print("ok")
