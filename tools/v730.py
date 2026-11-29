import pathlib, json
# text renderer: real font + GUI scaling
p=pathlib.Path("src/arica/text.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        self.k = 1.0
        self.off = (0.0, 0.0)''','''        self.k = 1.0
        self.gui_scale = 1.0
        self.font_scale = 1.0
        self._fb = (1280, 720)
        self.off = (0.0, 0.0)''')
s=s.replace('''    def resize(self, fw, fh):
        fw, fh = max(1, fw), max(1, fh)
        self.k = max(0.35, min(4.0, min(fw / self.VW, fh / self.VH)))''','''    def set_gui_scale(self, scale):
        self.gui_scale = max(0.75, min(3.0, float(scale)))
        self.VW = 1280.0 / self.gui_scale
        self.VH = 720.0 / self.gui_scale
        self.resize(*self._fb)

    def set_font_scale(self, scale):
        self.font_scale = max(0.7, min(1.6, float(scale)))

    def resize(self, fw, fh):
        self._fb = (fw, fh)
        fw, fh = max(1, fw), max(1, fh)
        self.k = max(0.35, min(4.0, min(fw / self.VW, fh / self.VH)))''')
s=s.replace('''    def measure(self, text, size=16, bold=False):
        px = max(6, int(size * self.k))''','''    def measure(self, text, size=16, bold=False):
        px = max(6, int(size * self.font_scale * self.k))''')
s=s.replace('''    def wrap(self, text, max_width, size=16, bold=False):
        px = max(6, int(size * self.k))''','''    def wrap(self, text, max_width, size=16, bold=False):
        px = max(6, int(size * self.font_scale * self.k))''')
s=s.replace('''        if not text:
            return 0.0
        px = max(6, int(size * self.k))
        lh = line_height or (size * 1.38)''','''        if not text:
            return 0.0
        size = size * self.font_scale
        px = max(6, int(size * self.k))
        lh = line_height or (size * 1.38)''')
p.write_text(s,encoding="utf-8")

# app: real settings apply + render engine/AA fields
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        self.checkpoint_pass = False''','''        self.checkpoint_pass = False
        self.render_engine = "OpenGL"
        self.aa_mode = "自动"''')
s=s.replace('''        elif action == "cycle_font":
            _f = ["微", "小", "默认", "大", "巨"]
            self.font_size_label = _f[(_f.index(self.font_size_label) + 1) % len(_f)]
            self.screens.open(ui.settings_screen(self))''','''        elif action == "cycle_font":
            _f = ["微", "小", "默认", "大", "巨"]
            _sc = {"微": 0.8, "小": 0.9, "默认": 1.0, "大": 1.15, "巨": 1.3}
            self.font_size_label = _f[(_f.index(self.font_size_label) + 1) % len(_f)]
            self.ui.set_font_scale(_sc[self.font_size_label])
            self.screens.open(ui.settings_screen(self))''')
s=s.replace('''        elif action == "cycle_gui":
            _g = ["100%", "125%", "150%", "175%", "225%", "250%"]
            self.gui_scale_label = _g[(_g.index(self.gui_scale_label) + 1) % len(_g)]
            self.screens.open(ui.settings_screen(self))''','''        elif action == "cycle_gui":
            _g = ["100%", "125%", "150%", "175%", "225%", "250%"]
            _sc = {"100%": 1.0, "125%": 1.25, "150%": 1.5, "175%": 1.75, "225%": 2.25, "250%": 2.5}
            self.gui_scale_label = _g[(_g.index(self.gui_scale_label) + 1) % len(_g)]
            self.ui.set_gui_scale(_sc[self.gui_scale_label])
            self.screens.open(ui.settings_screen(self))''')
# render engine / AA actions + apply
s=s.replace('''        elif action == "phone_cities" or action == "travel_cities":''','''        elif action == "cycle_engine":
            _e = ["OpenGL", "Pixel Art", "Render Dragon"]
            self.render_engine = _e[(_e.index(self.render_engine) + 1) % len(_e)]
            self._apply_render_engine()
            self.screens.open(ui.settings_screen(self))
        elif action == "cycle_aa":
            _a = ["自动", "1", "2", "3"]
            self.aa_mode = _a[(_a.index(self.aa_mode) + 1) % len(_a)]
            self._apply_render_engine()
            self.screens.open(ui.settings_screen(self))
        elif action == "phone_cities" or action == "travel_cities":''')
s=s.replace('''    def _city_screen(self):''','''    def _apply_render_engine(self):
        base = float(config.QUALITY[self.preset]["render_scale"])
        if self.render_engine == "Pixel Art":
            self.gfx.set_render_scale(0.22)
            self.toast = "Pixel Art：低分辨率马赛克渲染，帧率大幅提升"
        elif self.render_engine == "Render Dragon":
            self.gfx.set_render_scale(base)
            self.toast = "Render Dragon 即将推出，已回退 OpenGL"
        else:
            _mult = {"自动": 1.0, "1": 1.25, "2": 1.5, "3": 2.0}.get(self.aa_mode, 1.0)
            self.gfx.set_render_scale(min(2.0, base * _mult))
            self.toast = f"OpenGL · 抗锯齿 {self.aa_mode}"
        self.toast_timer = 2.6

    def _city_screen(self):''')
p.write_text(s,encoding="utf-8")

# ui: settings screen add engine + AA
p=pathlib.Path("src/arica/ui.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        {"label": f"字体大小：{getattr(app,'font_size_label','默认')}", "action": "cycle_font"},''','''        {"label": f"渲染引擎：{getattr(app,'render_engine','OpenGL')}", "sub": "OpenGL / Pixel Art / Render Dragon", "action": "cycle_engine"},
        {"label": f"抗锯齿：{getattr(app,'aa_mode','自动')}", "action": "cycle_aa"},
        {"label": f"字体大小：{getattr(app,'font_size_label','默认')}", "action": "cycle_font"},''')
p.write_text(s,encoding="utf-8")
print("7.3.0 settings real")
