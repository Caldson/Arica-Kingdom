import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('self.train_ride["left"] = 0.15', 'self.train_ride["left"] = 0.01')
s = s.replace('''            elif self.frames == 12 and self.train_ride:
                print("RIDE arrive", self.train_ride)''','''            elif self.frames == 16 and self.train_ride:
                print("RIDE arrive", self.train_ride)''')
p.write_text(s, encoding="utf-8")
print("ok")
