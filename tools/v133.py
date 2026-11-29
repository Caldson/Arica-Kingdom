import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    def _close_screen(self):
        state = self.state
        self.screens.close()
        if state == "title":
            return''','''    def _close_screen(self):
        state = self.state
        if state == "title":
            # Esc on the title screen must not drop into a UI-less fly camera
            self.screens.open(ui.title_screen(self))
            return
        self.screens.close()''')
s = s.replace('''        if CLI.get("close_test"):''','''        if CLI.get("title_esc_test"):
            if self.frames == 5:
                self.state = "title"
                self.playing = False
                self.screens.open(ui.title_screen(self))
            elif self.frames == 9:
                print("TESC before state", self.state, "screen", self.screens.is_open())
                self._on_press(self.wnd.keys.ESCAPE)
                print("TESC after state", self.state, "screen", self.screens.is_open(),
                      "playing", self.playing)
        if CLI.get("close_test"):''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
if '"--title-esc-test"' not in s:
    s = s.replace('    parser.add_argument("--close-test", action="store_true")', '    parser.add_argument("--close-test", action="store_true")\n    parser.add_argument("--title-esc-test", action="store_true")')
    s = s.replace('    app.CLI["close_test"] = args.close_test', '    app.CLI["close_test"] = args.close_test\n    app.CLI["title_esc_test"] = args.title_esc_test')
    p.write_text(s, encoding="utf-8")
print("title esc fix")
