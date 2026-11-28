import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        data = self.ctx.screen.read(components=3, alignment=1)''','''        data = self.ctx.screen.read(viewport=(0, 0, fw, fh), components=3, alignment=1)''')
p.write_text(s, encoding="utf-8")
print("ok")
