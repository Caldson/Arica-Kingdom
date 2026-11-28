import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            ui.text("开始游戏", 80, 400, 16, (1, 1, 0, 1), shadow=False)''','''            if self.frames == 4:
                _s = "开始游戏"
                print("DBGSTR", len(_s), [hex(ord(c)) for c in _s])
                print("DBGADV", [round(self.ui.measure(c, 16), 2) for c in _s])
                print("DBGGLY", [self.ui.atlas.glyph(c, 16, False) for c in _s])
            ui.text("开始游戏", 80, 400, 16, (1, 1, 0, 1), shadow=False)''')
p.write_text(s, encoding="utf-8")
print("ok")
