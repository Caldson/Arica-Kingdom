import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")

# state flag near cache/misc init
s = s.replace('''        self.inventory = Inventory()
        self.bottles = BottleField(self.gfx)''','''        self.inventory = Inventory()
        self.bottles = BottleField(self.gfx)
        self.show_mouse = False''')

# replace one-time exclusivity setup with mode helper
s = s.replace('''        if not CLI["shot"]:
            try:
                self.wnd.mouse_exclusivity = True
            except Exception:
                pass''','''        if not CLI["shot"]:
            self._apply_mouse_mode()''')

# helper + early F10 handling
s = s.replace('''    def _toggle_fullscreen(self):''','''    def _apply_mouse_mode(self):
        try:
            # exclusive mode both hides and captures the cursor
            self.wnd.mouse_exclusivity = not self.show_mouse
            self.wnd.cursor = self.show_mouse
        except Exception:
            pass

    def _toggle_mouse(self):
        self.show_mouse = not self.show_mouse
        self._apply_mouse_mode()
        self.toast = "鼠标：显示（可点 UI，视角不跟随）" if self.show_mouse else "鼠标：隐藏（视角锁定）"
        self.toast_timer = 2.0
        print("MOUSE visible", self.show_mouse)

    def _toggle_fullscreen(self):''')
s = s.replace('''    def _on_press(self, key):
        K = self.wnd.keys
        if key == K.F11:''','''    def _on_press(self, key):
        K = self.wnd.keys
        if key == K.F10:
            self._toggle_mouse()
            return
        if key == K.F11:''')

# no camera look while the cursor is free
s = s.replace('''    def on_mouse_position_event(self, x, y, dx, dy):
        if CLI["shot"] or self.state != "play" or self.screens.is_open():
            return''','''    def on_mouse_position_event(self, x, y, dx, dy):
        if CLI["shot"] or self.show_mouse or self.state != "play" or self.screens.is_open():
            return''')

# help
s = s.replace('''            "F11 全屏 / 最大化 · 窗口任意缩放和 4K 分辨率都自动适配",''','''            "F11 全屏 / 最大化 · F10 显示/隐藏鼠标（默认隐藏）",
            "窗口任意缩放和 4K 分辨率都自动适配",''')
p.write_text(s, encoding="utf-8")
print("ok")
