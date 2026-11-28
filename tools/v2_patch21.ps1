import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        elif name == "map":
            self.screens.open(ui.map_screen(self))''','''        elif name == "map":
            self.screens.open(ui.map_screen(self))
        elif name == "recycle":
            self.screens.open(ui.recycle_screen(self))''')
s = s.replace('''        if CLI.get("screen"):
            self._debug_screen(CLI["screen"])''','''        if CLI.get("bottles"):
            self.inventory.add("空瓶子", "bottle", 0.0, int(CLI["bottles"]))
        if CLI.get("screen"):
            self._debug_screen(CLI["screen"])''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
s = s.replace('    parser.add_argument("--bottle-test", action="store_true")', '    parser.add_argument("--bottle-test", action="store_true")\n    parser.add_argument("--bottles", type=int, default=0)')
s = s.replace('    app.CLI["bottle_test"] = args.bottle_test', '    app.CLI["bottle_test"] = args.bottle_test\n    app.CLI["bottles"] = args.bottles')
p.write_text(s, encoding="utf-8")
print("ok")
