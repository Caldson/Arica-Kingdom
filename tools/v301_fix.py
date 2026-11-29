import pathlib, re
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")

# A) remove HUD block wrongly injected into _on_press
start = s.index("        elif key == K.P:\n            if self.search_active:")
end = s.index("        elif key in self._NUMBER_KEYS:", start)
s = s[:start] + "        elif key == K.P:\n            if self.state == \"worldmap\":\n                self._close_map()\n" + s[end:]

# B) search keyboard branch at top of _on_press
s = s.replace('''    def _on_press(self, key):
        K = self.wnd.keys''','''    def _on_press(self, key):
        K = self.wnd.keys
        if self.search_active:
            if key == K.ESCAPE:
                self.search_active = False
            elif key == K.BACKSPACE:
                self.search_text = self.search_text[:-1]
                self._search_update()
            elif key == K.ENTER:
                self._search_choose()
            return''')

# C) remove bus HUD fragment from key handler
s = s.replace('''        elif key == K.V:
            if self.bus_ride:
                left = max(0, int(self.bus_ride["left"] + 1))
                ui.panel(w // 2 - 190, 96, 380, 34, (0.05, 0.07, 0.10, 0.82), 8)
                ui.text(f"公交前往 {self.bus_ride['name']} · {left} 秒", w // 2, 105, 13,
                        (0.85, 0.95, 1.0, 1.0), align="center", shadow=False)
            if self.vehicle:''','''        elif key == K.V:
            if self.vehicle:''')

# D) HUD overlays in draw_hud
s = s.replace('''        if self.state == "worldmap":
            self.draw_worldmap(ui, w, h)''','''        if self.search_active:
            pw2, ph2 = 560, 420
            px2, py2 = w / 2 - pw2 / 2, h / 2 - ph2 / 2
            ui.rect(0, 0, w, h, (0.01, 0.02, 0.04, 0.6))
            ui.panel(px2, py2, pw2, ph2, (0.03, 0.04, 0.06, 0.97), 14)
            ui.text("搜索地点（输入名称）", px2 + 24, py2 + 22, 20, (1.0, 0.92, 0.72, 1.0), bold=True, shadow=False)
            ui.rect(px2 + 24, py2 + 60, pw2 - 48, 44, (0.06, 0.08, 0.12, 1.0), 8)
            ui.text(self.search_text or "输入店名/站名/小区名…", px2 + 38, py2 + 72, 18,
                    (0.9, 0.95, 1.0, 1.0) if self.search_text else (0.45, 0.5, 0.58, 1.0), shadow=False)
            for i, poi in enumerate(self.search_results[:8]):
                yy = py2 + 120 + i * 32
                ui.text(poi.name, px2 + 30, yy, 15, (0.85, 0.9, 1.0, 1.0), shadow=False)
                ui.text(f"({poi.x:.0f}, {poi.z:.0f})", px2 + pw2 - 130, yy, 12, (0.6, 0.7, 0.85, 0.9), shadow=False)
            ui.text("Enter 选中   Esc 关闭", px2 + 24, py2 + ph2 - 30, 12, (0.6, 0.68, 0.8, 0.9), shadow=False)
        if self.taxi_ride is not None:
            ui.rect(0, h - 150, w, 150, (0.03, 0.035, 0.05, 0.92))
            ui.rect(0, h - 150, w, 6, (0.2, 0.3, 0.45, 0.9))
            ui.text("出租车 · 第一人称", w / 2, h - 132, 14, (0.85, 0.9, 1.0, 0.95), align="center", shadow=False)
            ui.text(f"前往 {self.taxi_ride['name']} · {int(self.taxi_ride['left'] + 1)} 秒", w / 2, h - 110, 13,
                    (0.7, 0.85, 1.0, 0.95), align="center", shadow=False)
            for sx in (40, w - 40):
                ui.rect(sx - 8, 120, 8, h - 280, (0.08, 0.1, 0.14, 0.9))
        if self.state == "worldmap":
            self.draw_worldmap(ui, w, h)''')
p.write_text(s, encoding="utf-8")
print("repaired")
