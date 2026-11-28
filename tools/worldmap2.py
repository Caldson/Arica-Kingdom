# -*- coding: utf-8 -*-
"""Rewrite the full world map with clipping, labels and a hidden HUD behind it."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "src" / "arica" / "app.py"

METHOD = '''    def draw_worldmap(self, ui, w, h):
        ui.rect(0, 0, w, h, (0.010, 0.014, 0.024, 1.0))
        ui.text("伊吾市术枯区 · 全图", 56, 30, 24, (1.0, 0.93, 0.72, 1.0), bold=True, shadow=False)
        ui.text("154 km² · 北向上", w - 56, 34, 12, (0.65, 0.74, 0.88, 0.95),
                align="right", shadow=False)
        ui.text("P / Esc 关闭", w - 56, 54, 11, (0.55, 0.64, 0.78, 0.9),
                align="right", shadow=False)

        HALF = W.MAP_EXTENT * W.S
        mx, my, size = 56.0, 96.0, 556.0
        ix, iy, isize = 648.0, 96.0, 384.0
        for (ox, oy, s) in ((mx, my, size), (ix, iy, isize)):
            ui.rect(ox, oy, s, s, (0.028, 0.045, 0.075, 0.98), 10)
            ui.rect(ox, oy, s, 2, (0.30, 0.55, 0.85, 0.85), 1)
        ui.text("市中心放大 · ±900 m", ix + 12, iy + 10, 12, (0.70, 0.80, 0.95, 0.95), shadow=False)
        ui.text("废品回收站在地图四角，约 5.2 km", ix + 12, iy + 28, 10,
                (0.60, 0.70, 0.84, 0.9), shadow=False)

        def to_screen(wx, wz, ox, oy, s, half):
            return (ox + s * 0.5 + wx * s / (2 * half), oy + s * 0.5 - wz * s / (2 * half))

        def clip_line(x0, y0, x1, y1, rx0, ry0, rx1, ry1):
            t0, t1 = 0.0, 1.0
            dx, dy = x1 - x0, y1 - y0
            for p, q in ((-dx, x0 - rx0), (dx, rx1 - x0), (-dy, y0 - ry0), (dy, ry1 - y0)):
                if abs(p) < 1e-9:
                    if q < 0:
                        return None
                else:
                    t = q / p
                    if p < 0:
                        t0 = max(t0, t)
                    else:
                        t1 = min(t1, t)
                    if t0 > t1:
                        return None
            return (x0 + t0 * dx, y0 + t0 * dy, x0 + t1 * dx, y0 + t1 * dy)

        def paint(ox, oy, s, half, detail):
            rect = (ox + 2, oy + 2, ox + s - 2, oy + s - 2)

            def seg(x0, y0, x1, y1, thick, color):
                c = clip_line(x0, y0, x1, y1, *rect)
                if c:
                    ui.line(c[0], c[1], c[2], c[3], thick, color)

            # grid
            g = -half
            step = 2000.0 if detail else 250.0
            while g <= half:
                a = to_screen(g, -half, ox, oy, s, half)
                b = to_screen(g, half, ox, oy, s, half)
                seg(a[0], a[1], b[0], b[1], 1, (0.14, 0.20, 0.30, 0.6))
                a = to_screen(-half, g, ox, oy, s, half)
                b = to_screen(half, g, ox, oy, s, half)
                seg(a[0], a[1], b[0], b[1], 1, (0.14, 0.20, 0.30, 0.6))
                g += step
            # roads
            for road in W.ROADS:
                if road.axis == "x":
                    a = to_screen(W.W(road.a), W.W(road.coord), ox, oy, s, half)
                    b = to_screen(W.W(road.b), W.W(road.coord), ox, oy, s, half)
                else:
                    a = to_screen(W.W(road.coord), W.W(road.a), ox, oy, s, half)
                    b = to_screen(W.W(road.coord), W.W(road.b), ox, oy, s, half)
                seg(a[0], a[1], b[0], b[1], 2.0 if detail else 3.2, (0.60, 0.65, 0.72, 0.92))
            for road in getattr(W, "ACCESS_ROADS", ()):
                if road["axis"] == "x":
                    a = to_screen(W.W(road["a"]), W.W(road["coord"]), ox, oy, s, half)
                    b = to_screen(W.W(road["b"]), W.W(road["coord"]), ox, oy, s, half)
                else:
                    a = to_screen(W.W(road["coord"]), W.W(road["a"]), ox, oy, s, half)
                    b = to_screen(W.W(road["coord"]), W.W(road["b"]), ox, oy, s, half)
                seg(a[0], a[1], b[0], b[1], 1.4, (0.40, 0.45, 0.52, 0.85))
            # metro line 1
            pts = [to_screen(W.W(x), W.W(z), ox, oy, s, half) for (x, z) in W.LINE1_TRACK]
            for i in range(len(pts) - 1):
                seg(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 2.2, (0.32, 0.60, 1.0, 0.95))
            # stations
            for st in W.LINE1_STATIONS:
                sx, sy = to_screen(W.W(st.x), W.W(st.z), ox, oy, s, half)
                if not (rect[0] <= sx <= rect[2] and rect[1] <= sy <= rect[3]):
                    continue
                col = (0.35, 1.0, 0.55, 1.0) if st.open else (0.95, 0.62, 0.25, 1.0)
                ui.rect(sx - 4, sy - 4, 8, 8, col, 4)
                if detail:
                    ui.text(st.name, sx + 8, sy - 6, 10, (0.85, 0.92, 1.0, 0.95), shadow=False)
            # city core box
            cx0, cz0 = W.W(-240), W.W(-140)
            cx1, cz1 = W.W(320), W.W(340)
            for (ax_, az_, bx_, bz_) in ((cx0, cz0, cx1, cz0), (cx1, cz0, cx1, cz1),
                                         (cx1, cz1, cx0, cz1), (cx0, cz1, cx0, cz0)):
                a = to_screen(ax_, az_, ox, oy, s, half)
                b = to_screen(bx_, bz_, ox, oy, s, half)
                seg(a[0], a[1], b[0], b[1], 1.2, (0.85, 0.75, 0.35, 0.75))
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
                sx, sy = to_screen(W.W(poi.x), W.W(poi.z), ox, oy, s, half)
                if not (rect[0] <= sx <= rect[2] and rect[1] <= sy <= rect[3]):
                    continue
                col = colors.get(poi.kind, (0.8, 0.8, 0.85))
                d = 4.2 if poi.kind in ("recycle", "metro_entrance") else 2.4
                ui.rect(sx - d * 0.5, sy - d * 0.5, d, d, (*col, 1.0), d * 0.5)
            if detail:
                for poi in W.POIS:
                    if poi.kind != "recycle":
                        continue
                    sx, sy = to_screen(W.W(poi.x), W.W(poi.z), ox, oy, s, half)
                    if rect[0] <= sx <= rect[2] and rect[1] <= sy <= rect[3]:
                        ui.text(poi.name, sx + 8, sy - 6, 10, (0.6, 1.0, 0.65, 1.0), shadow=False)
            else:
                for poi in W.POIS:
                    if poi.kind not in ("university", "scenic", "plaza"):
                        continue
                    sx, sy = to_screen(W.W(poi.x), W.W(poi.z), ox, oy, s, half)
                    if rect[0] <= sx <= rect[2] and rect[1] <= sy <= rect[3]:
                        ui.text(poi.name, sx + 7, sy - 5, 9, (0.9, 0.92, 0.98, 0.95), shadow=False)
            # player
            px_, pz_ = self.player.pos[0], self.player.pos[2]
            sx, sy = to_screen(px_, pz_, ox, oy, s, half)
            ui.rect(sx - 4, sy - 4, 8, 8, (1.0, 0.25, 0.25, 1.0), 4)
            hx = sx + math.sin(self.player.cam_yaw) * 12
            hy = sy - math.cos(self.player.cam_yaw) * 12
            seg(sx, sy, hx, hy, 2.5, (1.0, 0.85, 0.4, 1.0))

        paint(mx, my, size, HALF, True)
        paint(ix, iy, isize, 900.0, False)

        # scale bar
        bar = size / (2 * HALF) * 1000.0
        ui.rect(mx + 14, my + size - 24, bar, 3, (0.85, 0.9, 1.0, 0.95), 1)
        ui.text("1 km", mx + 14 + bar + 8, my + size - 32, 10, (0.85, 0.9, 1.0, 0.9), shadow=False)
        ui.rect(ix + 14, iy + isize - 24, isize / (2 * 900.0) * 250.0, 3, (0.85, 0.9, 1.0, 0.95), 1)
        ui.text("250 m", ix + 14 + isize / (2 * 900.0) * 250.0 + 8, iy + isize - 32, 10,
                (0.85, 0.9, 1.0, 0.9), shadow=False)
        # legend
        lx, ly = 648, 500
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
        dist = min(math.hypot(mp[0] - p.x, mp[1] - p.z) for p in W.POIS if p.kind == "recycle") * W.S / 1000.0
        ui.text("当前位置  x=%.0f  z=%.0f    最近回收站 %.1f km" % (mp[0], mp[1], dist),
                56, 674, 12, (0.72, 0.82, 0.94, 0.95), shadow=False)
        ui.text("黄色方框 = 城区路网范围", 56, 696, 11, (0.60, 0.68, 0.80, 0.9), shadow=False)
        ui.text("P / Esc 返回游戏", w - 56, 696, 11, (0.55, 0.64, 0.78, 0.9),
                align="right", shadow=False)

'''


def main():
    src = APP.read_text(encoding="utf-8")
    start = src.index("    def draw_worldmap(self, ui, w, h):")
    end = src.index("    def draw_hotbar(self, ui, w, h):")
    src = src[:start] + METHOD + src[end:]
    APP.write_text(src, encoding="utf-8")
    print("rewrote world map")


if __name__ == "__main__":
    main()
