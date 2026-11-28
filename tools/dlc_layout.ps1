import pathlib
p = pathlib.Path("src/arica/ui.py")
s = p.read_text(encoding="utf-8")
s = s.replace("        pw, ph = 620, 520", "        pw, ph = 620, 600")
s = s.replace("        row_h = 44\n        max_rows = 8", "        row_h = 42\n        max_rows = 9")
p.write_text(s, encoding="utf-8")
print("ok")
