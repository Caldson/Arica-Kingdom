import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if CLI.get("platform_shot"):
            from . import metro as metro_mod
            self.current_station''','''        if CLI.get("platform_shot"):
            self.current_station''')
s = s.replace('''            elif self.frames == 14 and getattr(self.interior, "kind", "") == "platform":
                from . import metro as metro_mod
                st''','''            elif self.frames == 14 and getattr(self.interior, "kind", "") == "platform":
                st''')
p.write_text(s, encoding="utf-8")
print("ok")
