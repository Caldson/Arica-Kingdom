import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            ui.text("TEST 开始", 80, 350, 26, (0, 1, 0, 1), shadow=False)''','''            ui.text("TEST 开始", 80, 350, 26, (0, 1, 0, 1), shadow=False)
            ui.text("开始游戏", 80, 400, 16, (1, 1, 0, 1), shadow=False)
            ui.text("开始游戏", 200, 400, 16, (1, 0, 1, 1), shadow=False)
            ui.text("画质：顶配", 320, 400, 16, (0, 1, 1, 1), shadow=False)''')
p.write_text(s, encoding="utf-8")
print("ok")
