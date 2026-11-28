import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if CLI.get("debug_text"):
            ui.text("开始游戏 ABC 123 ：↑↓ 米亚", 80, 300, 26, (1, 1, 1, 1), shadow=False)
            ui.text("开始游戏 ABC 123 ：↑↓ 米亚", 80, 350, 26, (1, 1, 1, 1), shadow=True)''','''        if CLI.get("debug_text"):
            if self.frames == 3:
                import numpy as _np
                ui.text("开始游戏 ABC 123 ：↑↓ 米亚", 80, 300, 26, (1, 1, 1, 1), shadow=False)
                rects = ui.text_arr[:ui.text_n]["rect"].copy()
                print("glyphs drawn:", ui.text_n)
                for r in rects:
                    print("  ", [round(float(v), 1) for v in r])
            ui.text("开始游戏 ABC 123 ：↑↓ 米亚", 80, 350, 26, (1, 1, 1, 1), shadow=True)''')
p.write_text(s, encoding="utf-8")
print("ok")
