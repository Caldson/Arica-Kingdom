import pathlib
p = pathlib.Path("src/arica/text.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.tex = ctx.texture((size, size), 1)
        self.tex.filter = (moderngl.LINEAR, moderngl.LINEAR)''','''        self.tex = ctx.texture((size, size), 1)
        self.tex.filter = (moderngl.NEAREST, moderngl.NEAREST)''')
p.write_text(s, encoding="utf-8")
print("ok")
