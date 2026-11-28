import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if self.frames == 30 and CLI["shot"]:''','''        if self.frames == 30 and CLI["shot"]:''')
# add auto-e debug right before HUD drawing (after interactions resolved)
s = s.replace('''        g.render_post(self.exposure, 1.03)''','''        if CLI.get("auto_e") and self.frames == 12:
            print("AUTOE prompt=", repr(self.prompt), "near=", getattr(self.nearby, "name", None),
                  "bottle=", self.near_bottle)
            self.interact()
            print("AUTOE after mode=", self.mode, "state=", self.state,
                  "interior=", getattr(self.interior, "title", None))
        g.render_post(self.exposure, 1.03)''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
s = s.replace('    parser.add_argument("--fullscreen", action="store_true")', '    parser.add_argument("--fullscreen", action="store_true")\n    parser.add_argument("--auto-e", action="store_true")')
s = s.replace('    app.CLI["fullscreen"] = args.fullscreen', '    app.CLI["fullscreen"] = args.fullscreen\n    app.CLI["auto_e"] = args.auto_e')
p.write_text(s, encoding="utf-8")
print("ok")
