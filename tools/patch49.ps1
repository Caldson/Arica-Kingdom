import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''                ui.text("开始游戏 ABC 123 ：↑↓ 米亚", 80, 300, 26, (1, 1, 1, 1), shadow=False)''','''                ui.text("TEST", 80, 300, 26, (1, 0, 0, 1), shadow=False)''')
s = s.replace('''            ui.text("开始游戏 ABC 123 ：↑↓ 米亚", 80, 350, 26, (1, 1, 1, 1), shadow=True)''','''            ui.text("TEST 开始", 80, 350, 26, (0, 1, 0, 1), shadow=False)''')
p.write_text(s, encoding="utf-8")
print("ok")
