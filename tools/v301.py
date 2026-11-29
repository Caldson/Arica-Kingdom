# -*- coding: utf-8 -*-
"""3.0.1: minimap names/click/search, taxi app with first-person ride, ads, windows."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "src" / "arica" / "app.py"
UI = ROOT / "src" / "arica" / "ui.py"
CITY = ROOT / "src" / "arica" / "city.py"

# ---------------- UI: phone taxi + taxi screen
src = UI.read_text(encoding="utf-8")
if "def taxi_screen" not in src:
    src = src.replace('''def resort_screen(app):''','''def taxi_screen(app):
    p = app.player
    near = sorted(W.POIS, key=lambda q: (W.W(q.x) - p.pos[0]) ** 2 + (W.W(q.z) - p.pos[2]) ** 2)[:12]
    items = []
    for poi in near:
        items.append({"label": poi.name, "sub": "打车前往 · 按距离计价", "action": "taxi_start", "poi": poi})
    items.append({"label": "关闭", "action": "close"})
    return Screen("taxi", "打车", items, footer="↑↓ 选择   Enter 出发   Esc 关闭",
                  detail="选择目的地；没有想要的？先在地图上搜索地点（M）。")


def resort_screen(app):''')
    src = src.replace('''        {"label": "APRICTRA度假岛", "sub": "门票 / 酒店 / 岛屿信息", "action": "phone_resort"},''','''        {"label": "打车", "sub": "搜索/选择目的地，第一人称乘车", "action": "phone_taxi"},
        {"label": "APRICTRA度假岛", "sub": "门票 / 酒店 / 岛屿信息", "action": "phone_resort"},''')
UI.write_text(src, encoding="utf-8")

# ---------------- city: ads on plaza tower and mall
src = CITY.read_text(encoding="utf-8")
src = src.replace('''    # neon sign''','''    # 100m+ tower with billboards
    tx0, tz0 = x + w * 0.30, z + d * 0.34
    b.building(tx0, tz0, 60.0, 128.0, 50.0, 0.0, (0.80, 0.84, 0.90), 0.55, seed=21.0)
    ad_cols = [(0.95, 0.30, 0.25), (0.20, 0.55, 0.95), (0.98, 0.75, 0.20), (0.30, 0.85, 0.55)]
    for i in range(4):
        ay = 30.0 + i * 22.0
        b.box_i(tx0, ay, tz0 - 25.4, 46.0, 12.0, 0.8, ad_cols[i], emissive=0.75)
        b.box_i(tx0, ay + 2.0, tz0 - 25.8, 34.0, 1.2, 0.5, (1.0, 1.0, 1.0), emissive=0.9)
        b.box_i(tx0, ay - 3.0, tz0 - 25.8, 24.0, 0.8, 0.5, (1.0, 1.0, 1.0), emissive=0.9)
    for i in range(3):
        ax = x - w * 0.35 + i * w * 0.33
        b.box_i(ax, 27.0, z + d * 0.18 - d * 0.28, 22.0, 6.0, 0.6, ad_cols[i], emissive=0.7)
    # neon sign''')
CITY.write_text(src, encoding="utf-8")

# ---------------- app
src = APP.read_text(encoding="utf-8")

# fields
src = src.replace('''        self.taxi_dest = None''','''        self.taxi_dest = None''') if "self.taxi_dest" in src else src
src = src.replace('''        self.map_zoom = 1.0''','''        self.search_active = False
        self.search_text = ""
        self.search_results = []
        self.taxi_dest = None
        self.taxi_ride = None
        self.map_zoom = 1.0''')

# search helpers before update_play
src = src.replace('''    def update_play(self, dt):''','''    def _search_update(self):
        q = self.search_text.strip().lower()
        if not q:
            self.search_results = []
            return
        self.search_results = [p for p in W.POIS if q in p.name.lower()][:12]

    def _search_choose(self):
        if not self.search_results:
            return
        poi = self.search_results[0]
        self.taxi_dest = poi
        self.search_active = False
        self.toast = f"已选：{poi.name}（地图坐标 {poi.x:.0f}, {poi.z:.0f}）"
        self.toast_timer = 3.0

    def _start_taxi(self, poi):
        p = self.player
        dest = (W.W(poi.x), W.W(poi.z))
        dist = math.hypot(dest[0] - p.pos[0], dest[1] - p.pos[2])
        cost = round(2.0 + dist * 0.01, 2)
        if p.money < cost:
            self.toast = f"打车需要 ${cost:.2f}，钱不够"
            self.toast_timer = 2.0
            return
        p.money -= cost
        self.money = p.money
        self.taxi_ride = {"from": (p.pos[0], p.pos[2]), "to": dest, "left": max(3.0, min(30.0, dist / 14.0)),
                          "total": max(3.0, min(30.0, dist / 14.0)), "name": poi.name, "cost": cost}
        self.screens.close()
        self.state = "play"
        self.toast = f"已上车 · 前往 {poi.name}（${cost:.2f}）"
        self.toast_timer = 2.6

    def update_play(self, dt):''')

# phone/taxi actions
src = src.replace('''        elif action == "phone_resort":''','''        elif action == "phone_taxi":
            self.screens.open(ui.taxi_screen(self))
            self.state = "taxi"
        elif action == "taxi_start":
            self._start_taxi(item["poi"])
        elif action == "phone_resort":''')

# M key / search typing / enter
src = src.replace('''        elif key == K.E and self.state == "play":''','''        elif key == K.M and self.state == "play" and not self.screens.is_open():
            self.search_active = True
            self.search_text = ""
            self.search_results = []
        elif key == K.E and self.state == "play":''')
src = src.replace('''    def on_unicode_char_entered(self, char: str):
        if self.state != "login" or self.login["busy"]:
            return''','''    def on_unicode_char_entered(self, char: str):
        if self.search_active:
            for ch in char:
                if ord(ch) >= 32:
                    self.search_text += ch
            self._search_update()
            return
        if self.state != "login" or self.login["busy"]:
            return''')

# update: search backspace/enter/esc handled in key branch (before screens)
src = src.replace('''        if self.state == "worldmap":''','''        if self.search_active:
            if key == K.ESCAPE:
                self.search_active = False
            elif key == K.BACKSPACE:
                self.search_text = self.search_text[:-1]
                self._search_update()
            elif key == K.ENTER:
                self._search_choose()
            return
        if self.state == "worldmap":''')

# tax ride progress + movement lock + first-person camera
src = src.replace('''        if self.mode == "city":
            self.traffic.update(dt, self.clock)''','''        if self.taxi_ride is not None:
            ride = self.taxi_ride
            ride["left"] -= dt
            t = 1.0 - max(0.0, ride["left"]) / max(0.001, ride["total"])
            p.pos[0] = ride["from"][0] + (ride["to"][0] - ride["from"][0]) * t
            p.pos[2] = ride["from"][1] + (ride["to"][1] - ride["from"][1]) * t
            p.pos[1] = 0.0
            p.cam_yaw = math.atan2(ride["to"][0] - p.pos[0], ride["to"][1] - p.pos[2])
            if ride["left"] <= 0:
                self.toast = f"已到达 {ride['name']}"
                self.toast_timer = 2.4
                self.taxi_ride = None
        if self.mode == "city":
            self.traffic.update(dt, self.clock)''')
src = src.replace('''            if self.mode != "train":
                move_player(p, dt, fwd, strafe, sprint, jump, colliders)''','''            if self.mode != "train" and self.taxi_ride is None:
                move_player(p, dt, fwd, strafe, sprint, jump, colliders)''')

# minimap click + labels all
src = src.replace('''        _near.sort(key=lambda t: t[0])
        for _d, _poi in _near[:6]:''','''        _near.sort(key=lambda t: t[0])
        for _d, _poi in _near[:22]:''')
src = src.replace('''            ui.text(_poi.name, _sx + 4, _sy - 5, 8, (0.85, 0.9, 1.0, 0.85), shadow=False)''','''            ui.text(_poi.name, _sx + 3, _sy - 4, 7, (0.85, 0.9, 1.0, 0.8), shadow=False)''')

# click minimap hit-test
src = src.replace('''    def on_mouse_press_event(self, x, y, button):
        if self.state == "worldmap":''','''    def on_mouse_press_event(self, x, y, button):
        if self.state == "play" and not self.screens.is_open() and button == 1:
            vx, vy = self._ui_mouse(x, y)
            mx, my, size = self.ui.w - 208 - 16, 92, 208
            if mx <= vx <= mx + size and my <= vy <= my + size:
                cx, cy = mx + size / 2, my + size / 2
                scale = (size / 2 - 6) / 220.0
                wx = self.player.pos[0] + (vx - cx) / scale
                wz = self.player.pos[2] - (vy - cy) / scale
                best, best_d = None, 1e9
                for poi in W.POIS:
                    d = math.hypot(W.W(poi.x) - wx, W.W(poi.z) - wz)
                    if d < best_d:
                        best, best_d = poi, d
                if best is not None and best_d < 60:
                    dist = math.hypot(W.W(best.x) - self.player.pos[0], W.W(best.z) - self.player.pos[2])
                    self.toast = f"{best.name} · 坐标 ({best.x:.0f}, {best.z:.0f}) · 距离 {dist:.0f} m"
                    self.toast_timer = 3.4
                    self.taxi_dest = best
                return
        if self.state == "worldmap":''')

# HUD: search overlay + taxi dashboard
src = src.replace('''        if self.state == "worldmap":''','''        if self.search_active:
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
        if self.state == "worldmap":''')

# first-person camera during taxi
src = src.replace('''    def update_view(self, dt):''','''    def update_view(self, dt):''')
src = src.replace('''        self.camera.update()''','''        if self.taxi_ride is not None and self.mode == "city":
            p = self.player
            self.camera.pos = np.array([p.pos[0], 1.45, p.pos[2]], F32)
            self.camera.target = np.array([p.pos[0] + math.sin(p.cam_yaw) * 10.0, 1.3,
                                           p.pos[2] + math.cos(p.cam_yaw) * 10.0], F32)
        self.camera.update()''', 1)

APP.write_text(src, encoding="utf-8")
print("3.0.1 features patched")
