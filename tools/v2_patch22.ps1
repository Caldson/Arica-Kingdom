import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if CLI.get("bottles"):
            self.inventory.add("空瓶子", "bottle", 0.0, int(CLI["bottles"]))''','''        if CLI.get("bottles") and int(CLI["bottles"]) > 0:
            self.inventory.add("空瓶子", "bottle", 0.0, int(CLI["bottles"]))''')
p.write_text(s, encoding="utf-8")
print("ok")
