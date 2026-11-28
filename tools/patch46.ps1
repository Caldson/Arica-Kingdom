import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if self.help:
            self.draw_help()''','''        if CLI.get("debug_text"):
            ui.text("开始游戏 ABC 123 ：↑↓ 米亚", 80, 300, 26, (1, 1, 1, 1), shadow=False)
            ui.text("开始游戏 ABC 123 ：↑↓ 米亚", 80, 350, 26, (1, 1, 1, 1), shadow=True)
        if self.help:
            self.draw_help()''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
s = s.replace('    parser.add_argument("--screen", default="")', '    parser.add_argument("--screen", default="")\n    parser.add_argument("--debug-text", action="store_true")')
s = s.replace('    app.CLI["screen"] = args.screen', '    app.CLI["screen"] = args.screen\n    app.CLI["debug_text"] = args.debug_text')
p.write_text(s, encoding="utf-8")
print("ok")
