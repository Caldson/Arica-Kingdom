import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")

s = s.replace('''        fw, fh = self.ctx.screen.size''','''        fw, fh = self._fb_size()''', 1)

s = s.replace('''    def _sync_size(self):
        fw, fh = self.ctx.screen.size
        if (fw, fh) != (self.gfx.width, self.gfx.height):
            self.gfx.resize(fw, fh)
            self.ui.resize(fw, fh)
            self.camera.width, self.camera.height = fw, fh''','''    def _fb_size(self):
        """Real framebuffer size (updates on maximize / fullscreen / DPI change)."""
        try:
            fw, fh = int(self.wnd.buffer_width), int(self.wnd.buffer_height)
            if fw > 0 and fh > 0:
                return fw, fh
        except Exception:
            pass
        return self.ctx.screen.size

    def _sync_size(self):
        fw, fh = self._fb_size()
        if (fw, fh) != (self.gfx.width, self.gfx.height):
            self.gfx.resize(fw, fh)
            self.ui.resize(fw, fh)
            self.camera.width, self.camera.height = fw, fh
            # make sure the default framebuffer viewport matches right away
            self.ctx.viewport = (0, 0, fw, fh)''')

s = s.replace('''        cam.width, cam.height = self.ctx.screen.size''','''        cam.width, cam.height = self._fb_size()''')

s = s.replace('''    def _ui_mouse(self, x, y):
        fw, fh = self.ctx.screen.size''','''    def _ui_mouse(self, x, y):
        fw, fh = self._fb_size()''')

s = s.replace('''    def save_shot(self):
        data = self.ctx.screen.read(components=3, alignment=1)
        from PIL import Image
        img = Image.frombytes("RGB", (self.wnd.width, self.wnd.height), data)''','''    def save_shot(self):
        fw, fh = self._fb_size()
        data = self.ctx.screen.read(components=3, alignment=1)
        from PIL import Image
        img = Image.frombytes("RGB", (fw, fh), data)''')
p.write_text(s, encoding="utf-8")

# CLI fullscreen for verification
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
s = s.replace('    parser.add_argument("--login-screen", action="store_true")', '    parser.add_argument("--login-screen", action="store_true")\n    parser.add_argument("--fullscreen", action="store_true")')
s = s.replace('    app.CLI["login_screen"] = args.login_screen', '    app.CLI["login_screen"] = args.login_screen\n    app.CLI["fullscreen"] = args.fullscreen')
p.write_text(s, encoding="utf-8")

p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if not CLI["shot"]:
            self._apply_mouse_mode()''','''        if not CLI["shot"]:
            self._apply_mouse_mode()
        if CLI.get("fullscreen"):
            try:
                self.wnd.fullscreen = True
            except Exception:
                pass''')
p.write_text(s, encoding="utf-8")
print("ok")
