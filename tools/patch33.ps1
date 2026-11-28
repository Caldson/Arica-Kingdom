import pathlib
p = pathlib.Path("src/arica/actors.py")
s = p.read_text(encoding="utf-8")
s = s.replace('        self.arr["model"][i] = m.astype("f4").reshape(16)', '        self.arr["model"][i] = m.astype("f4").flatten(order="F")')
p.write_text(s, encoding="utf-8")
print("ok")
