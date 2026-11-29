# -*- coding: utf-8 -*-
"""1.0.0: zoomable / pannable world map + map mouse handling."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "src" / "arica" / "app.py"

NEW_MAP = '''    def _open_map(self):
        if self.state != "play":
            return
        self._map_prev_mouse = self.show_mouse
        self.show_mouse = True
        self._apply_mouse_mode()
        self.map_zoom = 1.0
        self.map_center = [0.0, 0.0]
        self.state = "worldmap"

    def _close_map(self):
        self.show_mouse = self._map_prev_mouse
        self._apply_mouse_mode()
        self.state = "play"

    def draw_worldmap(self, ui, w, h):
        ui.rect(0, 0, w, h, (0.010, 0.014, 0.024, 1.0))
        ui.text("伊吾市术枯区 · 全图", 56, 30, 24, (1.0, 0.93, 0.72, 1.0), bold=True, shadow=False)
        ui.text("154 km² · 北向上 · 滚轮缩放 · 左键拖动", w - 56, 34, 12, (0.65, 0.74, 0.88, 0.95),
                align="right", shadow=False)
        ui.text(f"缩放 {self.map_zoom:.2f}×   P / Esc 关闭", w - 56, 54, 11,
                (0.55, 0.64, 0.78, 0.9), align="right", shadow=False)

        HALF = W.MAP_EXTENT * W.S / max(0.4, min(12.0, self.map_zoom))
        cx, cz = self.map_center
        mx, my, size = 56.0, 96.0, 556.0
        ix, iy, isize = 648.0, 96.0, 384.0
        for (ox, oy, s) in ((mx, my, size), (ix, iy, isize)):
            ui.rect(ox, oy, s, s, (0.028, 0.045, 0.075, 0.98), 10)
            ui.rect(ox, oy, s, 2, (0.30, 0.55, 0.85, 0.85), 1)
        ui.text("市中心放大 · ±900 m", ix + 12, iy + 10, 12, (0.70, 0.80, 0.95, 0.95), shadow=False)
        ui.text("废品回收点遍布城区（橙色）", ix + 12, iy + 28, 10, (0.95, 0.72, 0.40, 0.95), shadow=False)

        def project(wx, wz, ox, oy, s, half, ccx, ccz):
            return (ox + s * 0.5 + (wx - ccx) * s / (2 * half),
                    oy + s * 0.5 - (wz - ccz) * s / (2 * half))

        def paint(ox, oy, s, half, detail, ccx=0.0, ccz=0.0):
            rect = (ox + 2, oy + 2, ox + s - 2, oy + s - 2)

            def seg(x0, y0, x1, y1, thick, color):
                t0, t1 = 0.0, 1.0
                dx, dy = x1 - x0, y1 - y0
                for p, q in ((-dx, x0 - rect[0]), (dx, rect[2] - x0),
                             (-dy, y0 - rect[1]), (dy, rect[3] - y0)):
                    if abs(p) < 1e-9:
                        if q < 0:
                            return
                    else:
                        t = q / p
                        if p < 0:
                            t0 = max(t0, t)
                        else:
                            t1 = min(t1, t)
                        if t0 > t1:
                            return
                ui.line(x0 + t0 * dx, y0 + t0 * dy, x0 + t1 * dx, y0 + t1 * dy, thick, color)

            def ts(wx, wz):
                return project(wx, wz, ox, oy, s, half, ccx, ccz)

            g = -half
            step = 2000.0 if detail else 250.0
            while g <= half:
                a, b = ts(g + ccx, -half + ccz), ts(g + ccx, half + ccz)
                seg(a[0], a[1], b[0], b[1], 1, (0.14, 0.20, 0.30, 0.6))
                a, b = ts(-half + ccx, g + ccz), ts(half + ccx, g + ccz)
                seg(a[0], a[1], b[0], b[1], 1, (0.14, 0.20, 0.30, 0.6))
                g += step
            for road in W.ROADS:
                if road.axis == "x":
                    a = ts(W.W(road.a), W.W(road.coord)); b = ts(W.W(road.b), W.W(road.coord))
                else:
                    a = ts(W.W(road.coord), W.W(road.a)); b = ts(W.W(road.coord), W.W(road.b))
                seg(a[0], a[1], b[0], b[1], 2.0 if detail else 3.2, (0.60, 0.65, 0.72, 0.92))
            for road in getattr(W, "ACCESS_ROADS", ()):
                if road["axis"] == "x":
                    a = ts(W.W(road["a"]), W.W(road["coord"])); b = ts(W.W(road["b"]), W.W(road["coord"]))
                else:
                    a = ts(W.W(road["coord"]), W.W(road["a"])); b = ts(W.W(road["coord"]), W.W(road["b"]))
                seg(a[0], a[1], b[0], b[1], 1.4, (0.40, 0.45, 0.52, 0.85))
            pts = [ts(W.W(x), W.W(z)) for (x, z) in W.LINE1_TRACK]
            for i in range(len(pts) - 1):
                seg(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 2.2, (0.32, 0.60, 1.0, 0.95))
            for st in W.LINE1_STATIONS:
                sx, sy = ts(W.W(st.x), W.W(st.z))
                if not (rect[0] <= sx <= rect[2] and rect[1] <= sy <= rect[3]):
                    continue
                ui.rect(sx - 4, sy - 4, 8, 8, (0.35, 1.0, 0.55, 1.0), 4)
            colors = {
                "shop": (1.0, 0.84, 0.32), "metro_entrance": (0.35, 0.65, 1.0),
                "bike": (0.35, 0.95, 0.85), "recycle": (1.0, 0.62, 0.15),
                "office": (0.95, 0.55, 0.75), "compound": (0.95, 0.55, 0.75),
                "park": (0.45, 0.9, 0.5), "university": (0.75, 0.78, 1.0),
                "school": (0.75, 0.78, 1.0), "plaza": (0.95, 0.7, 0.4),
                "scenic": (0.45, 0.85, 0.45), "recruitment": (1.0, 0.6, 0.3),
                "construction": (0.9, 0.55, 0.2), "vehicle": (0.95, 0.40, 0.30),
            }
            for poi in W.POIS:
                sx, sy = ts(W.W(poi.x), W.W(poi.z))
                if not (rect[0] <= sx <= rect[2] and rect[1] <= sy <= rect[3]):
                    continue
                col = colors.get(poi.kind, (0.8, 0.8, 0.85))
                d = 3.4 if poi.kind in ("recycle", "vehicle", "metro_entrance") else 2.0
                ui.rect(sx - d * 0.5, sy - d * 0.5, d, d, (*col, 1.0), d * 0.5)
            px_, pz_ = self.player.pos[0], self.player.pos[2]
            sx, sy = ts(px_, pz_)
            ui.rect(sx - 6, sy - 6, 12, 12, (1.0, 1.0, 1.0, 0.9), 6)
            ui.rect(sx - 4, sy - 4, 8, 8, (1.0, 0.22, 0.22, 1.0), 4)

        paint(mx, my, size, HALF, True, cx, cz)
        paint(ix, iy, isize, 900.0, False)

        bar = size / (2 * HALF) * 1000.0
        ui.rect(mx + 14, my + size - 24, bar, 3, (0.85, 0.9, 1.0, 0.95), 1)
        ui.text("1 km", mx + 14 + bar + 8, my + size - 32, 10, (0.85, 0.9, 1.0, 0.9), shadow=False)
        ui.text("滚轮缩放 · 拖动平移", mx + size - 14, my + size - 32, 10,
                (0.7, 0.78, 0.9, 0.95), align="right", shadow=False)
        lx, ly = 648, 500
        ui.text("图例", lx, ly, 12, (0.8, 0.88, 1.0, 1.0), bold=True, shadow=False)
        legend = [
            ((1.0, 0.84, 0.32), "商店 / 餐饮"),
            ((0.35, 0.65, 1.0), "地铁出入口"),
            ((1.0, 0.62, 0.15), "废品回收点 / 站"),
            ((0.95, 0.40, 0.30), "机动车店"),
            ((0.35, 0.95, 0.85), "共享单车"),
            ((0.45, 0.9, 0.5), "公园 / 景区"),
            ((1.0, 0.25, 0.25), "你的位置"),
        ]
        for i, (col, label) in enumerate(legend):
            yy = ly + 20 + i * 19
            ui.rect(lx, yy + 2, 9, 9, (*col, 1.0), 2)
            ui.text(label, lx + 16, yy - 1, 11, (0.78, 0.85, 0.95, 0.95), shadow=False)
        mp = self.player.map_pos
        ui.text("当前位置  x=%.0f  z=%.0f    视野中心 (%.0f, %.0f)" % (
            mp[0], mp[1], cx / W.S, cz / W.S), 56, 674, 12, (0.72, 0.82, 0.94, 0.95), shadow=False)
        ui.text("P / Esc 返回游戏", w - 56, 696, 11, (0.55, 0.64, 0.78, 0.9),
                align="right", shadow=False)

'''

src = APP.read_text(encoding="utf-8")
start = src.index("    def draw_worldmap(self, ui, w, h):")
end = src.index("    def draw_hotbar(self, ui, w, h):")
src = src[:start] + NEW_MAP + src[end:]

# P handling -> open/close helpers
src = src.replace('''        if self.state == "worldmap":
            if key in (K.P, K.ESCAPE):
                self.state = "play"
            return
        if key == K.P and self.playing and self.state == "play":
            self.state = "worldmap"
            return''','''        if self.state == "worldmap":
            if key in (K.P, K.ESCAPE):
                self._close_map()
            return
        if key == K.P and self.playing and self.state == "play":
            self._open_map()
            return''')
src = src.replace('''        elif key == K.P:
            if self.playing and self.state == "play":
                self.state = "worldmap"
            elif self.state == "worldmap":
                self.state = "play"''','''        elif key == K.P:
            if self.state == "worldmap":
                self._close_map()''')

# map mouse handling
src = src.replace('''    def on_mouse_position_event(self, x, y, dx, dy):
        if CLI["shot"] or self.show_mouse or self.state != "play" or self.screens.is_open():
            return''','''    def on_mouse_position_event(self, x, y, dx, dy):
        if self.state == "worldmap":
            if self._map_drag is not None:
                vx, vy = self._ui_mouse(x, y)
                px, py = self._map_drag
                self._map_drag = (x, y)
                half = W.MAP_EXTENT * W.S / max(0.4, min(12.0, self.map_zoom))
                scale = 556.0 / (2 * half)
                self.map_center[0] -= (vx - px) / scale
                self.map_center[1] += (vy - py) / scale
                lim = W.MAP_EXTENT * W.S
                self.map_center[0] = max(-lim, min(lim, self.map_center[0]))
                self.map_center[1] = max(-lim, min(lim, self.map_center[1]))
            return
        if CLI["shot"] or self.show_mouse or self.state != "play" or self.screens.is_open():
            return''')
src = src.replace('''    def on_mouse_press_event(self, x, y, button):
        if self.screens.is_open():''','''    def on_mouse_scroll_event(self, x, y, dx, dy):
        if self.state == "worldmap":
            f = 1.18 if dy > 0 else 1 / 1.18
            self.map_zoom = max(0.4, min(12.0, self.map_zoom * f))

    def on_mouse_release_event(self, x, y, button):
        if self.state == "worldmap":
            self._map_drag = None

    def on_mouse_press_event(self, x, y, button):
        if self.state == "worldmap":
            if button == 1:
                self._map_drag = (x, y)
            return
        if self.screens.is_open():''')

# debug screens
src = src.replace('''        elif name == "recycle":
            self.screens.open(ui.recycle_screen(self))''','''        elif name == "recycle":
            self.screens.open(ui.recycle_screen(self))
        elif name == "vehicle":
            self.screens.open(ui.vehicle_screen(self))
        elif name == "topup":
            self.screens.open(ui.topup_screen(self))
        elif name == "phone":
            self.screens.open(ui.phone_screen(self))''')

APP.write_text(src, encoding="utf-8")
print("map zoom/pan + mouse handlers patched")
