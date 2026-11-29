import pathlib, math
p=pathlib.Path("src/arica/interiors.py"); s=p.read_text(encoding="utf-8")
s=s.replace("        side = math.sqrt(self.area) * 100.0", "        side = math.sqrt(self.area) * 220.0")
s=s.replace("        self.room(side, side, 60.0,", "        self.side = side\n        self.room(side, side, 60.0,")
# more content for larger districts
s=s.replace("            for i in range(40):", "            for i in range(70):")
s=s.replace("            for i in range(16):", "            for i in range(24):")
s=s.replace("            for gx in range(9):\n                for gz in range(9):", "            for gx in range(13):\n                for gz in range(13):")
p.write_text(s,encoding="utf-8")
# district minimap branch
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''    def draw_minimap(self, ui, w, h):
        size = 208''','''    def draw_minimap(self, ui, w, h):
        size = 208
        if self.mode == "interior" and getattr(self.interior, "kind", "") == "district":
            mx = w - size - 16
            my = 92
            ui.panel(mx, my, size, size, (0.015, 0.02, 0.035, 0.82), 10)
            title = getattr(self.interior, "title", "地区")
            ui.text(title, mx + 10, my + 8, 11, (0.85, 0.92, 1.0, 0.95), shadow=False)
            for i in range(7):
                gx = mx + 12 + i * (size - 24) / 6
                gy = my + 32 + i * (size - 46) / 6
                ui.rect(gx, my + 30, 1, size - 44, (0.2, 0.28, 0.4, 0.6), 0)
                ui.rect(mx + 10, gy, size - 20, 1, (0.2, 0.28, 0.4, 0.6), 0)
            ui.rect(mx + size / 2 - 4, my + size / 2 - 4, 8, 8, (1.0, 0.25, 0.25, 1.0), 3)
            ui.text("地区地图", mx + 10, my + size - 16, 9, (0.7, 0.8, 0.95, 0.85), shadow=False)
            return''')
p.write_text(s,encoding="utf-8")
print("district terrain upgraded")
