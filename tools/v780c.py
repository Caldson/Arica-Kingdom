import pathlib
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        self.ui = UIRenderer(self.gfx)''','''        self.ui = UIRenderer(self.gfx)
        if CLI.get("gui_scale"):
            self.ui.set_gui_scale(float(CLI["gui_scale"]))
        if CLI.get("font_scale"):
            self.ui.set_font_scale(float(CLI["font_scale"]))''')
p.write_text(s,encoding="utf-8")
print("cli scale applied")
