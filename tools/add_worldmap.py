# -*- coding: utf-8 -*-
"""0.2.0: P opens the full 154 km2 world map instead of toggling the minimap."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "src" / "arica" / "app.py"


def worldmap_method():
    return '''    def draw_worldmap(self, ui, w, h):
        ui.rect(0, 0, w, h, (0.008, 0.012, 0.022, 0.92))
        ui.text("伊吾市术枯区 · 全图", 56, 34, 24, (1.0, 0.93, 0.72, 1.0), bold=True, shadow=False)
        ui.text("154 km² · 北向上 · P / Esc 关闭", w - 56, 44, 12, (0.65, 0.74, 0.88, 0.95),
                align="right", shadow=False)

        HALF = W.MAP_EXTENT * W.S
        mx, my, size = 56.0, 92.0, 560.0
        ui.rect(mx, my, size, size, (0.03, 0.05, 0.08, 0.95), 10)
        ui.rect(mx, my, size, 2, (0.30, 0.55, 0.85, 0.8), 1)
        ix, iy, isize = 652.0, 92.0, 380.0
        ui.rect(ix, iy, isize, isize, (0.03, 0.05, 0.08, 0.95), 10)
        ui.rect(ix, iy, isize, 2, (0.30, 0.55, 0.85, 0.8), 1)
        ui.text("市中心放大 · ±900 m", ix + 12, iy + 10, 12, (0.70, 0.80, 0.95, 0.95), shadow=False)
        ui.text("回收站在四角 5.2 km 处", ix + 12, iy + 28, 11, (0.60, 0.70, 0.84, 0.9), shadow=False)

        def project(wx, wz, ox, oy, s, half):
            return (ox + s * 0.5 + wx * s / (2 * half), oy + s * 0.5 - wz * s / (2 * half))

        def paint(ox, oy, s, half, detail):
            # grid every 2 km (full) / 250 m (inset)
            step = 2000.0 if detail else 250.0
            g = -half
            while g <= half:
                x0, y0 = project(g, -half, ox, oy, s, half)
                x1, y1 = project(g, half, ox, oy, s, half)
                if detail:
                    ui.line(x0, y0, x1, y1, 1, (0.16, 0.22, 0.32, 0.55))
                x0, y0 = project(-half, g, ox, oy, s, half)
                x1, y1 = project(half, g, ox, oy, s, half)
                if detail:
                    ui.line(x0, y0, x1, y1, 1, (0.16, 0.22, 0.32, 0.55))
                g += step
            # roads
            for road in W.ROADS:
                if road.axis == "x":
                    ax_, az_ = W.W(road.a), W.W(road.coord)
                    bx_, bz_ = W.W(road.b), W.W(road.coord)
                else:
                    ax_, az_ = W.W(road.coord), W.W(road.a)
                    bx_, bz_ = W.W(road.coord), W.W(road.b)
                p0 = project(ax_, az_, ox, oy, s, half)
                p1 = project(bx_, bz_, ox, oy, s, half)
                thick = 2.4 if detail else max(3.0, W.W(road.width) * s / (2 * half) * 1.4)
                ui.line(p0[0], p0[1], p1[0], p1[1], thick, (0.62, 0.66, 0.72, 0.9))
            for road in getattr(W, "ACCESS_ROADS", ()):
                if road["axis"] == "x":
                    ax_, az_ = W.W(road["a"]), W.W(road["coord"])
                    bx_, bz_ = W.W(road["b"]), W.W(road["coord"])
                else:
                    ax_, az_ = W.W(road["coord"]), W.W(road["a"])
                    bx_, bz_ = W.W(road["coord"]), W.W(road["b"])
                p0 = project(ax_, az_, ox, oy, s, half)
                p1 = project(bx_, bz_, ox, oy, s, half)
                ui.line(p0[0], p0[1], p1[0], p1[1], 1.4, (0.42, 0.47, 0.54, 0.8))
            # metro line 1
            pts = [project(W.W(x), W.W(z), ox, oy, s, half) for (x, z) in W.LINE1_TRACK]
            for i in range(len(pts) - 1):
                ui.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 2.2, (0.30, 0.58, 1.0, 0.95))
            # stations
            for st in W.LINE1_STATIONS:
                sx, sy = project(W.W(st.x), W.W(st.z), ox, oy, s, half)
                col = (0.35, 1.0, 0.55, 1.0) if st.open else (0.95, 0.62, 0.25, 1.0)
                ui.rect(sx - 4, sy - 4, 8, 8, col, 4)
                if detail:
                    ui.text(st.name, sx + 9, sy - 7, 10, (0.85, 0.92, 1.0, 0.95), shadow=False)
            # POIs
            colors = {
                "shop": (1.0, 0.84, 0.32), "metro_entrance": (0.35, 0.65, 1.0),
                "bike": (0.35, 0.95, 0.85), "recycle": (0.45, 1.0, 0.52),
                "office": (0.95, 0.55, 0.75), "compound": (0.95, 0.55, 0.75),
                "park": (0.45, 0.9, 0.5), "university": (0.75, 0.78, 1.0),
                "school": (0.75, 0.78, 1.0), "plaza": (0.95, 0.7, 0.4),
                "scenic": (0.45, 0.85, 0.45), "recruitment": (1.0, 0.6, 0.3),
                "construction": (0.9, 0.55, 0.2),
            }
            for poi in W.POIS:
                sx, sy = project(W.W(poi.x), W.W(poi.z), ox, oy, s, half)
                col = colors.get(poi.kind, (0.8, 0.8, 0.85))
                d = 4 if poi.kind in ("recycle", "metro_entrance") else 2.4
                ui.rect(sx - d * 0.5, sy - d * 0.5, d, d, (*col, 1.0), d * 0.5)
                if detail and poi.kind in ("recycle", "university", "scenic", "plaza"):
                    ui.text(poi.name, sx + 7, sy - 6, 10, (*col, 1.0), shadow=False)
            # player
            px, pz = self.player.pos[0], self.player.pos[2]
            sx, sy = project(px, pz, ox, oy, s, half)
            ui.rect(sx - 4, sy - 4, 8, 8, (1.0, 0.25, 0.25, 1.0), 4)
            hx = sx + math.sin(self.player.cam_yaw) * 12
            hy = sy - math.cos(self.player.cam_yaw) * 12
            ui.line(sx, sy, hx, hy, 2.5, (1.0, 0.85, 0.4, 1.0))

        paint(mx, my, size, HALF, True)
        paint(ix, iy, isize, 900.0, False)

        # scale bar + info
        bar = size / (2 * HALF) * 1000.0
        ui.rect(mx + 14, my + size - 22, bar, 3, (0.85, 0.9, 1.0, 0.95), 1)
        ui.text("1 km", mx + 14 + bar + 8, my + size - 30, 10, (0.85, 0.9, 1.0, 0.9), shadow=False)
        ui.text("边界 = 154 km²", mx + size - 14, my + size - 30, 10, (0.6, 0.7, 0.85, 0.9),
                align="right", shadow=False)
        # legend
        lx, ly = 652, 500
        ui.text("图例", lx, ly, 12, (0.8, 0.88, 1.0, 1.0), bold=True, shadow=False)
        legend = [
            ((1.0, 0.84, 0.32), "商店 / 餐饮"),
            ((0.35, 0.65, 1.0), "地铁出入口"),
            ((0.45, 1.0, 0.52), "废品回收站（$1/瓶）"),
            ((0.35, 0.95, 0.85), "共享单车"),
            ((0.95, 0.55, 0.75), "小区 / 物业"),
            ((0.45, 0.9, 0.5), "公园 / 景区"),
            ((1.0, 0.25, 0.25), "你的位置"),
        ]
        for i, (col, label) in enumerate(legend):
            yy = ly + 20 + i * 19
            ui.rect(lx, yy + 2, 9, 9, (*col, 1.0), 2)
            ui.text(label, lx + 16, yy - 1, 11, (0.78, 0.85, 0.95, 0.95), shadow=False)
        mp = self.player.map_pos
        ui.text("当前位置  x=%.0f  z=%.0f   距离回收站约 %.1f km" % (
            mp[0], mp[1], min(math.hypot(mp[0] - p.x, mp[1] - p.z)
                              for p in W.POIS if p.kind == "recycle") * W.S / 1000.0),
                56, 680, 12, (0.7, 0.8, 0.92, 0.95), shadow=False)
        ui.text("P / Esc 返回游戏", 56, 702, 11, (0.55, 0.64, 0.78, 0.9), shadow=False)
        ui.text("鼠标滚轮无需缩放：这是一张全图", w - 56, 702, 11, (0.5, 0.58, 0.72, 0.8),
                align="right", shadow=False)

'''


def main():
    src = APP.read_text(encoding="utf-8")

    # 1. insert world map method before draw_hotbar
    if "def draw_worldmap(self, ui, w, h):" not in src:
        src = src.replace("    def draw_hotbar(self, ui, w, h):",
                          worldmap_method() + "    def draw_hotbar(self, ui, w, h):")
        print("inserted draw_worldmap")

    # 2. P key: replace old minimap toggle branch
    old_p = '''        elif key == K.P:
            self.minimap = not self.minimap
            self.toast = "小地图：开" if self.minimap else "小地图：关"
            self.toast_timer = 1.4'''
    if old_p in src:
        src = src.replace(old_p, '''        elif key == K.P:
            if self.playing and self.state == "play":
                self.state = "worldmap"
            elif self.state == "worldmap":
                self.state = "play"''')
        print("patched P branch")
    else:
        print("P branch not found; will add global handling")

    # 3. global P / Esc handling for the map state
    anchor = '''        if key == K.F10:'''
    src = src.replace(anchor, '''        if self.state == "worldmap":
            if key in (K.P, K.ESCAPE):
                self.state = "play"
            return
        if key == K.P and self.playing and self.state == "play":
            self.state = "worldmap"
            return
        if key == K.F10:''')

    # 4. minimap always visible while playing
    src = src.replace('''            self.draw_hotbar(ui, w, h)
            if self.minimap:
                self.draw_minimap(ui, w, h)''','''            self.draw_hotbar(ui, w, h)
            self.draw_minimap(ui, w, h)''')

    # 5. draw the full map overlay last
    src = src.replace('''        if self.state == "login":
            self.draw_login()''','''        if self.state == "login":
            self.draw_login()
        if self.state == "worldmap":
            self.draw_worldmap(ui, w, h)''')

    # 6. help line
    src = src.replace('''            "E 互动 / 捡瓶子 · 1-9 物品栏 · P 小地图 · F1 帮助",''','''            "E 互动 / 捡瓶子 · 1-9 物品栏 · P 全图 · F1 帮助",''')

    APP.write_text(src, encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main()
