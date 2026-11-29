import pathlib, json
# gfx: pixelated toggle
p=pathlib.Path("src/arica/gfx.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''    def set_render_scale(self, scale):''','''    def set_pixelated(self, on):
        try:
            _f = moderngl.NEAREST if on else moderngl.LINEAR
            if getattr(self, "scene_tex", None) is not None:
                self.scene_tex.filter = (_f, _f)
            if getattr(self, "refl_tex", None) is not None:
                self.refl_tex.filter = (_f, _f)
        except Exception:
            pass

    def set_render_scale(self, scale):''')
p.write_text(s,encoding="utf-8")

# app: pixelated on engine switch + district world map
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        if self.render_engine == "Pixel Art":
            self.gfx.set_render_scale(0.22)''','''        if self.render_engine == "Pixel Art":
            self.gfx.set_render_scale(0.22)
            self.gfx.set_pixelated(True)''')
s=s.replace('''        else:
            _mult = {"自动": 1.0, "1": 1.25, "2": 1.5, "3": 2.0}.get(self.aa_mode, 1.0)''','''        else:
            self.gfx.set_pixelated(False)
            _mult = {"自动": 1.0, "1": 1.25, "2": 1.5, "3": 2.0}.get(self.aa_mode, 1.0)''')
s=s.replace('''    def draw_worldmap(self, ui, w, h):
        ui.rect(0, 0, w, h, (0.010, 0.014, 0.024, 1.0))''','''    def draw_worldmap(self, ui, w, h):
        ui.rect(0, 0, w, h, (0.010, 0.014, 0.024, 1.0))
        if self.mode == "interior" and getattr(self.interior, "kind", "") == "district":
            self._draw_district_map(ui, w, h)
            return''')
s=s.replace('''    def draw_hotbar(self, ui, w, h):''','''    def _draw_district_map(self, ui, w, h):
        inter = self.interior
        side = float(getattr(inter, "side", 1000.0))
        px, py = inter.spawn[0], inter.spawn[2]
        ui.text(str(getattr(inter, "title", "地区")) + " · 地区全图", 56, 30, 24,
                (1.0, 0.93, 0.72, 1.0), bold=True, shadow=False)
        pc = getattr(inter, "poi_counts", {})
        ui.text(f"小区 {pc.get('neighborhood',0)} · 学校 {pc.get('school',0)} · 商店 {pc.get('shop',0)} · 回收点 {pc.get('recycle',0)}",
                w - 56, 34, 12, (0.7, 0.8, 0.95, 0.95), align="right", shadow=False)
        mx, my, size = 56.0, 96.0, min(w - 112, h - 170)
        ui.panel(mx, my, size, size, (0.028, 0.045, 0.075, 0.98), 10)
        ui.rect(mx, my, size, 2, (0.30, 0.55, 0.85, 0.85), 1)
        half = max(1.0, side * 0.5)
        scale = (size * 0.5) / half

        def ts(wx, wz):
            return (mx + size * 0.5 + (wx - px) * scale,
                    my + size * 0.5 - (wz - py) * scale)

        for i in range(9):
            gx = mx + size * i / 8.0
            gy = my + size * i / 8.0
            ui.rect(gx, my, 1, size, (0.14, 0.20, 0.30, 0.7), 0)
            ui.rect(mx, gy, size, 1, (0.14, 0.20, 0.30, 0.7), 0)
        _pts = []
        for it in getattr(inter, "interactions", []):
            if it.get("action") == "exit":
                continue
            _pts.append(it)
        _pts.sort(key=lambda q: (q.get("x", 0) - px) ** 2 + (q.get("z", 0) - pz) ** 2 if False else 0)
        for it in _pts[:200]:
            sx, sy = ts(it.get("x", 0.0), it.get("z", 0.0))
            if mx + 2 <= sx <= mx + size - 2 and my + 2 <= sy <= my + size - 2:
                ui.rect(sx - 2, sy - 2, 4, 4, (0.95, 0.80, 0.35, 0.95), 1)
        for it in _pts[:70]:
            sx, sy = ts(it.get("x", 0.0), it.get("z", 0.0))
            if mx + 4 <= sx <= mx + size - 4 and my + 4 <= sy <= my + size - 4:
                ui.text(str(it.get("label", ""))[:12], sx + 3, sy - 3, 8,
                        (0.85, 0.90, 1.0, 0.85), shadow=False)
        psx, psy = ts(self.player.pos[0], self.player.pos[2])
        ui.rect(psx - 4, psy - 4, 8, 8, (1.0, 0.22, 0.22, 1.0), 3)
        ui.text("P / Esc 返回游戏", w - 56, h - 36, 12, (0.55, 0.64, 0.78, 0.9),
                align="right", shadow=False)

    def draw_hotbar(self, ui, w, h):''')
p.write_text(s,encoding="utf-8")
print("7.7.0 district map/pixel art")
