import pathlib
p = pathlib.Path("src/arica/loot.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            self.arr["dim"][self.n] = (0.11, 0.26, 0.11)''','''            self.arr["dim"][self.n] = (1.5, 3.0, 1.5)''')
s = s.replace('''            self.arr["col"][self.n] = (0.35, 0.62, 0.30)''','''            self.arr["col"][self.n] = (1.0, 0.0, 1.0)''')
p.write_text(s, encoding="utf-8")
print("ok")
