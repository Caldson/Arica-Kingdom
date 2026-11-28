import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self._last_w_press = 0.0
        self.sprint_tap = False''','''        self._last_w_press = 0.0
        self.sprint_tap = False
        self.sprinting = False
        self._sprint_probe = {"start": None}''')
s = s.replace('''            elif self._sprint_probe.get("start") is not None and self.frames == 66:''','''            elif getattr(self, "_sprint_probe", {}).get("start") is not None and self.frames == 66:''')
p.write_text(s, encoding="utf-8")
print("ok")
