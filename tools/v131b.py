import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if CLI.get("bus_test"):''','''        if CLI.get("close_test"):
            if self.frames == 5:
                self.screens.open(ui.topup_screen(self))
                self.state = "topup"
            elif self.frames == 9:
                print("CLOSE before state", self.state, "playing", self.playing)
                self._on_press(self.wnd.keys.ESCAPE)
                print("CLOSE after state", self.state, "playing", self.playing,
                      "screen", self.screens.is_open())
        if CLI.get("bus_test"):''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
if '"--close-test"' not in s:
    s = s.replace('    parser.add_argument("--bus-test", action="store_true")', '    parser.add_argument("--bus-test", action="store_true")\n    parser.add_argument("--close-test", action="store_true")')
    s = s.replace('    app.CLI["bus_test"] = args.bus_test', '    app.CLI["bus_test"] = args.bus_test\n    app.CLI["close_test"] = args.close_test')
    p.write_text(s, encoding="utf-8")
print("ok")
