import pathlib
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        elif kind == "plaza":
            self.toast = "查尔特广场 · 五区商业中心"
            self.toast_timer = 2.0''','''        elif kind == "plaza":
            self._enter_plaza()''')
p.write_text(s,encoding="utf-8")
print("plaza fixed")
