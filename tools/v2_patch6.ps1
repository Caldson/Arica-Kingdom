import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
anchor = "    def draw_help(self):"
methods = '''    def draw_hotbar(self, ui, w, h):
        n = config.INVENTORY_SLOTS
        size = 46
        gap = 6
        total = n * size + (n - 1) * gap
        x0 = w / 2 - total / 2
        y = h - size - 18
        ui.rect(x0 - 8, y - 7, total + 16, size + 16, (0.02, 0.03, 0.05, 0.62), 10)
        for i in range(n):
            x = x0 + i * (size + gap)
            slot = self.inventory.slots[i]
            selected = i == self.inventory.selected
            bg = (0.10, 0.18, 0.30, 0.96) if selected else (0.05, 0.06, 0.09, 0.9)
            ui.rect(x, y, size, size, bg, 7)
            if selected:
                ui.rect(x, y, size, 2, (0.40, 0.78, 1.0, 1.0), 1)
            ui.text(str(i + 1), x + 4, y + 2, 10, (0.70, 0.78, 0.9, 0.75), shadow=False)
            if slot is None:
                ui.text("·", x + size / 2, y + 16, 14, (0.30, 0.34, 0.40, 1), align="center", shadow=False)
                continue
            ui.rect(x + 7, y + 7, size - 14, 6, (*slot["color"], 1.0), 3)
            ui.text(slot["label"], x + size / 2, y + 18, 13, (0.95, 0.95, 0.9, 1), align="center",
                    shadow=False)
            ui.text(f"×{slot['count']}", x + size - 4, y + size - 14, 10, (0.85, 0.9, 0.8, 1),
                    align="right", shadow=False)

    def draw_minimap(self, ui, w, h):
        size = 208
        mx = w - size - 16
        my = 92
        ui.panel(mx, my, size, size, (0.015, 0.02, 0.035, 0.78), 10)
        ui.rect(mx, my, size, 2, (0.30, 0.55, 0.85, 0.8), 1)
        px, pz = self.player.pos[0], self.player.pos[2]
        cx, cy = mx + size / 2, my + size / 2
        radius_m = 220.0
        scale = (size / 2 - 6) / radius_m
        inner = 5

        def hline(zw, a, b, thick, color):
            dz = zw - pz
            if abs(dz) > radius_m:
                return
            sy = cy - dz * scale
            xa = max(cx + (a - px) * scale, mx + inner)
            xb = min(cx + (b - px) * scale, mx + size - inner)
            if xb > xa:
                ui.rect(xa, sy - thick / 2, xb - xa, max(2.0, thick), color, 0)

        def vline(xw, a, b, thick, color):
            dx = xw - px
            if abs(dx) > radius_m:
                return
            sx = cx + dx * scale
            ya = cy - (a - pz) * scale
            yb = cy - (b - pz) * scale
            y0, y1 = min(ya, yb), max(ya, yb)
            y0 = max(y0, my + inner)
            y1 = min(y1, my + size - inner)
            if y1 > y0:
                ui.rect(sx - thick / 2, y0, max(2.0, thick), y1 - y0, color, 0)

        road_col = (0.55, 0.58, 0.62, 0.85)
        for road in W.ROADS:
            thick = max(2.0, W.W(road.width) * scale)
            if road.axis == "x":
                hline(W.W(road.coord), W.W(road.a), W.W(road.b), thick, road_col)
            else:
                vline(W.W(road.coord), W.W(road.a), W.W(road.b), thick, road_col)
        for road in getattr(W, "ACCESS_ROADS", ()):
            thick = max(1.5, W.W(road["width"]) * scale * 0.8)
            if road["axis"] == "x":
                hline(W.W(road["coord"]), W.W(road["a"]), W.W(road["b"]), thick, (0.40, 0.44, 0.48, 0.8))
            else:
                vline(W.W(road["coord"]), W.W(road["a"]), W.W(road["b"]), thick, (0.40, 0.44, 0.48, 0.8))

        colors = {
            "shop": (1.0, 0.84, 0.32), "metro_entrance": (0.35, 0.65, 1.0),
            "bike": (0.35, 0.95, 0.85), "recycle": (0.45, 1.0, 0.52),
            "office": (0.95, 0.55, 0.75), "compound": (0.95, 0.55, 0.75),
            "park": (0.45, 0.9, 0.5), "university": (0.75, 0.75, 1.0),
            "school": (0.75, 0.75, 1.0), "plaza": (0.95, 0.7, 0.4),
            "scenic": (0.45, 0.85, 0.45), "recruitment": (1.0, 0.6, 0.3),
            "construction": (0.9, 0.55, 0.2),
        }
        for poi in W.POIS:
            wx_, wz_ = W.W(poi.x), W.W(poi.z)
            dx, dz = wx_ - px, wz_ - pz
            col = colors.get(poi.kind, (0.8, 0.8, 0.85))
            if math.hypot(dx, dz) <= radius_m:
                sx = cx + dx * scale
                sy = cy - dz * scale
                d = 4 if poi.kind == "recycle" else 3
                ui.rect(sx - d / 2, sy - d / 2, d, d, (*col, 1.0), 1.5 if d > 3 else 0)
            elif poi.kind == "recycle":
                # clamp the recycling station marker to the map border
                ang = math.atan2(dz, dx)
                r = size / 2 - 10
                sx = cx + math.cos(ang) * r
                sy = cy - math.sin(ang) * r
                ui.rect(sx - 2, sy - 2, 4, 4, (*col, 0.85), 1)

        for (uid, bx, bz) in self.bottles.visible[:60]:
            dx, dz = bx - px, bz - pz
            if math.hypot(dx, dz) <= radius_m:
                ui.rect(cx + dx * scale - 1, cy - dz * scale - 1, 2, 2, (0.95, 0.75, 0.25, 0.8), 0)

        # player arrow (dot + heading tick)
        ui.rect(cx - 4, cy - 4, 8, 8, (1.0, 0.25, 0.25, 1.0), 3)
        hx = cx + math.sin(self.player.cam_yaw) * 11
        hy = cy - math.cos(self.player.cam_yaw) * 11
        ui.rect(hx - 1.5, hy - 1.5, 3, 3, (1.0, 0.9, 0.6, 1.0), 1)

        ui.text("N", cx, my + 3, 11, (0.85, 0.9, 1.0, 0.9), align="center", shadow=False)
        ui.text("小地图 · P", mx + 8, my + size - 18, 11, (0.72, 0.80, 0.92, 0.9), shadow=False)
        ui.text("220m", mx + size - 8, my + size - 18, 10, (0.6, 0.68, 0.8, 0.8), align="right", shadow=False)

'''
s = s.replace(anchor, methods + anchor)
p.write_text(s, encoding="utf-8")
print("ok")
