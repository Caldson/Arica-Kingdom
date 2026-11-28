import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if CLI.get("e_test") and self.frames == 8:''','''        if CLI.get("exit_test") and self.frames == 5:
            self.current_station = "伊甸路站"
            self.ticket = False
            self._enter_room(interiors.build_platform(self.gfx, "伊甸路站"), "伊甸路站 · 站台")
            self.player.pos = np.array([0.0, 0.0, 7.0], F32)
        if CLI.get("exit_test") and self.frames == 9:
            print("XIT prompt=%r near=%r mode=%s kind=%s" % (
                self.prompt, (self.nearby_interior or {}).get("action"), self.mode,
                getattr(self.interior, "kind", None)))
            self._on_press(self.wnd.keys.E)
            print("XIT after mode=%s kind=%s title=%s" % (
                self.mode, getattr(self.interior, "kind", None), getattr(self, "interior_title", None)))
        if CLI.get("e_test") and self.frames == 8:''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
if '"--exit-test"' not in s:
    s = s.replace('    parser.add_argument("--e-test", action="store_true")', '    parser.add_argument("--e-test", action="store_true")\n    parser.add_argument("--exit-test", action="store_true")')
    s = s.replace('    app.CLI["e_test"] = args.e_test', '    app.CLI["e_test"] = args.e_test\n    app.CLI["exit_test"] = args.exit_test')
    p.write_text(s, encoding="utf-8")
print("ok")
