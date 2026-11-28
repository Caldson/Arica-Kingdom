import pathlib
p = pathlib.Path("src/arica/text.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.k = max(0.35, min(4.0, fh / self.VH))''','''        self.k = max(0.35, min(4.0, min(fw / self.VW, fh / self.VH)))''')
p.write_text(s, encoding="utf-8")
print("ok")
