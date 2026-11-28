import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        g.render_post(self.exposure, 1.03)''','''        g.render_post(self.exposure, 1.03)
        if CLI.get("no_hud"):
            if self.fade > 0 and not CLI["shot"]:
                pass
            self.frames += 1
            if CLI["shot"]:
                self.loading_frames += 1
                if self.loading_frames >= CLI["frames"] and not self.shot_done:
                    self.shot_done = True
                    self.save_shot()
                    self.wnd.close()
            return''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
s = s.replace('    parser.add_argument("--debug-shadow", action="store_true")', '    parser.add_argument("--debug-shadow", action="store_true")\n    parser.add_argument("--no-hud", action="store_true")')
s = s.replace('    app.CLI["debug_shadow"] = args.debug_shadow', '    app.CLI["debug_shadow"] = args.debug_shadow\n    app.CLI["no_hud"] = args.no_hud')
p.write_text(s, encoding="utf-8")

p = pathlib.Path("tools/make_assets.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        d.rounded_rectangle([x, 400, x + tw + 34, 448], radius=24, fill=(255, 255, 255, 30),
                            outline=(255, 255, 255, 70), width=2)''','''        d.rounded_rectangle([x, 400, x + tw + 34, 448], radius=24, fill=(10, 14, 24, 170),
                            outline=(255, 255, 255, 80), width=2)''')
p.write_text(s, encoding="utf-8")
print("ok")
