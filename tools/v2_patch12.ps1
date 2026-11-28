import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''                    print("  front", len(front), "of", len(self.bottles.visible),
                          "xs", sorted(round(b[1], 1) for b in front)[:10])''','''                    print("  front", len(front))
                    for b in front[:10]:
                        print("   fr", round(b[1], 1), round(b[2], 1), project_point(self.camera.vp, (b[1], 0.3, b[2]), 1280, 720))''')
p.write_text(s, encoding="utf-8")
print("ok")
