import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            else:
                self.prompt = "[E] %s · 物业购房 $100" % best.name
            else:
                self.prompt = "[E] %s · 大门" % best.name
            return''','''            else:
                self.prompt = "[E] %s · 物业购房 $100" % best.name
            return''')
p.write_text(s, encoding="utf-8")
print("fixed")
