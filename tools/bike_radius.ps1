import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            elif kind == "bike":
                radius = 3.2''','''            elif kind == "bike":
                radius = 6.0''')
p.write_text(s, encoding="utf-8")
print("ok")
