import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        sw, sh = max(1, int(w * self.render_scale)), max(1, int(h * self.render_scale))''','''        sw, sh = max(1, int(w * self.render_scale)), max(1, int(h * self.render_scale))
        max_dim = 3200
        if max(sw, sh) > max_dim:
            f = max_dim / float(max(sw, sh))
            sw, sh = max(1, int(sw * f)), max(1, int(sh * f))''')
p.write_text(s, encoding="utf-8")

p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.gfx = Gfx(self.ctx, self.wnd.width, self.wnd.height)
        self.ui = UIRenderer(self.gfx)''','''        fw, fh = self.ctx.screen.size
        self.gfx = Gfx(self.ctx, fw, fh)
        self.ui = UIRenderer(self.gfx)
        self.ui.resize(fw, fh)''')
s = s.replace('''        self.camera = Camera(self.wnd.width, self.wnd.height)''','''        self.camera = Camera(fw, fh)''')

# per-frame framebuffer size sync
s = s.replace('''    def on_render(self, time_s, frametime):
        dt = min(frametime, 0.1)''','''    def _sync_size(self):
        fw, fh = self.ctx.screen.size
        if (fw, fh) != (self.gfx.width, self.gfx.height):
            self.gfx.resize(fw, fh)
            self.ui.resize(fw, fh)
            self.camera.width, self.camera.height = fw, fh

    def on_render(self, time_s, frametime):
        self._sync_size()
        dt = min(frametime, 0.1)''')

# camera aspect from framebuffer
s = s.replace('''        cam.width, cam.height = self.wnd.width, self.wnd.height''','''        cam.width, cam.height = self.ctx.screen.size''')

# mouse click mapping to virtual UI space
s = s.replace('''    def on_mouse_press_event(self, x, y, button):
        if self.screens.is_open():
            idx = self.screens.click(x, y)''','''    def _ui_mouse(self, x, y):
        fw, fh = self.ctx.screen.size
        ww, wh = max(1, self.wnd.width), max(1, self.wnd.height)
        sx = x * (fw / ww)
        sy = y * (fh / wh)
        k = self.ui.k
        return (sx / k - self.ui.off[0], sy / k - self.ui.off[1])

    def on_mouse_press_event(self, x, y, button):
        if self.screens.is_open():
            vx, vy = self._ui_mouse(x, y)
            idx = self.screens.click(vx, vy)''')

# F11 fullscreen + help
s = s.replace('''        elif key == K.F1:
            self.help = not self.help''','''        elif key == K.F11:
            try:
                self.wnd.fullscreen = not bool(self.wnd.fullscreen)
                self.toast = "全屏" if self.wnd.fullscreen else "窗口模式"
                self.toast_timer = 1.4
            except Exception as exc:
                self.toast = f"切换全屏失败：{exc}"
                self.toast_timer = 2.5
        elif key == K.F1:
            self.help = not self.help''')
s = s.replace('''            "F2 切换画质 · F4 DLC 商店 · F5 保存 · Esc 暂停",''','''            "F2 切换画质 · F4 DLC 商店 · F5 保存 · Esc 暂停",
            "F11 全屏 / 最大化 · 窗口任意缩放和 4K 分辨率都自动适配",''')
p.write_text(s, encoding="utf-8")
print("ok")
