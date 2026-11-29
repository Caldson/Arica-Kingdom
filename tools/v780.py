import pathlib, json
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        elif action == "toggle_fullscreen":
            self.fullscreen = not self.fullscreen
            try:
                self.wnd.fullscreen = self.fullscreen
            except Exception:
                pass
            self.screens.open(ui.settings_screen(self))''','''        elif action == "toggle_fullscreen":
            self._toggle_fullscreen()
            self.fullscreen = bool(getattr(self.wnd, "fullscreen", False))
            self.screens.open(ui.settings_screen(self))''')
# CLI gui/font scale after ui creation
s=s.replace('''        self.ui = text.UIRenderer(g)''','''        self.ui = text.UIRenderer(g)
        if CLI.get("gui_scale"):
            self.ui.set_gui_scale(float(CLI["gui_scale"]))
        if CLI.get("font_scale"):
            self.ui.set_font_scale(float(CLI["font_scale"]))''')
p.write_text(s,encoding="utf-8")

p=pathlib.Path("src/main.py"); s=p.read_text(encoding="utf-8")
if '"--gui-scale"' not in s:
    s=s.replace('    parser.add_argument("--speed-test", action="store_true")','    parser.add_argument("--speed-test", action="store_true")\n    parser.add_argument("--gui-scale", type=float, default=0.0)\n    parser.add_argument("--font-scale", type=float, default=0.0)')
    s=s.replace('    app.CLI["speed_test"] = args.speed_test','    app.CLI["speed_test"] = args.speed_test\n    app.CLI["gui_scale"] = args.gui_scale\n    app.CLI["font_scale"] = args.font_scale')
    p.write_text(s,encoding="utf-8")
print("7.8.0 fullscreen/gui cli")
