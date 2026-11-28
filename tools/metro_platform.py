# -*- coding: utf-8 -*-
"""Metro usability: gates lead to the platform, visible trains, clear boarding prompts."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
INT = ROOT / "src" / "arica" / "interiors.py"
APP = ROOT / "src" / "arica" / "app.py"

src = INT.read_text(encoding="utf-8")

# --- StationPlatform: optional docked train
src = src.replace('''class StationPlatform(Interior):
    kind = "platform"

    def __init__(self, gfx, station, line=1):
        self.station = station
        self.line = line''', '''class StationPlatform(Interior):
    kind = "platform"

    def __init__(self, gfx, station, line=1, train_state=None):
        self.station = station
        self.line = line
        # None = no train, True = docked with doors open, False = doors closing
        self.train_state = train_state''')

src = src.replace('''        # tracks glow
        b.glow_i(0, 0.1, -4.0, w, 4.0, (0.6, 0.7, 1.0), 0.18)''', '''        # tracks glow
        b.glow_i(0, 0.1, -4.0, w, 4.0, (0.6, 0.7, 1.0), 0.18)
        # docked train
        if self.train_state is not None:
            doors_open = bool(self.train_state)
            b.box_i(0, 0.15, -4.7, 96.0, 2.55, 2.7, (0.80, 0.83, 0.87))
            b.box_i(0, 2.70, -4.7, 96.0, 0.18, 2.5, (0.50, 0.53, 0.58))
            b.box_i(0, 0.05, -4.7, 96.0, 0.15, 2.5, (0.25, 0.27, 0.30))
            b.box_i(0, 0.95, -3.32, 96.0, 0.28, 0.06, (0.18, 0.46, 0.86), emissive=0.35)
            for i in range(16):
                x = -43.5 + i * 5.8
                b.box_i(x, 1.45, -3.33, 3.6, 0.85, 0.05, (0.24, 0.38, 0.48), emissive=0.18)
            for i in range(9):
                x = -40.0 + i * 10.0
                if doors_open:
                    b.box_i(x, 0.12, -3.30, 2.2, 2.2, 0.10, (0.04, 0.05, 0.07))
                    b.box_i(x, 0.05, -3.05, 2.4, 0.05, 0.9, (0.85, 0.75, 0.30), emissive=0.4)
                else:
                    b.box_i(x, 0.12, -3.31, 2.2, 2.2, 0.06, (0.62, 0.66, 0.70))
                    b.box_i(x, 0.12, -3.27, 0.14, 2.2, 0.03, (0.30, 0.32, 0.35))
            b.box_i(0, 2.0, -3.34, 20.0, 0.35, 0.05, (0.95, 0.80, 0.30), emissive=0.5)''')

src = src.replace('''        self.add_point(0.0, -1.4, 3.0, "等待列车 · 车门开启时按 E 上车", "metro_wait")''', '''        self.add_point(0.0, 1.2, 10.0, "候车区 · 车门开启时按 E 上车", "metro_wait")''')

# --- station hall signage/arrow towards the platform (west stairs)
src = src.replace('''        self.add_point(-13.0, 4.2, 2.6, "楼梯 · 下到站台", "metro_stairs", to="platform")
        self.add_point(12.0, 5.4, 2.2, "电梯 · 下到站台", "metro_stairs", to="platform")''', '''        self.add_point(-13.0, 3.8, 3.6, "楼梯 · 下到站台", "metro_stairs", to="platform")
        self.add_point(12.0, 4.6, 3.2, "电梯 · 下到站台", "metro_stairs", to="platform")''')

INT.write_text(src, encoding="utf-8")

# --- app changes
src = APP.read_text(encoding="utf-8")

src = src.replace('''    def _exit_room(self):''', '''    def _enter_platform(self):
        station = self.current_station or "三奇站"
        tr = self.metro.train_at(station)
        state = None if tr is None else bool(tr.door_open)
        self._plat_train_state = state
        self._enter_room(interiors.build_platform(self.gfx, station, train_state=state),
                         f"{station} · 站台")
        self.toast = "站台 · 等列车进站，车门开启后按 E 上车"
        self.toast_timer = 3.0

    def _refresh_platform_train(self):
        station = self.current_station or "三奇站"
        tr = self.metro.train_at(station)
        state = None if tr is None else bool(tr.door_open)
        if state == getattr(self, "_plat_train_state", "unset"):
            return
        self._plat_train_state = state
        pos = self.player.pos.copy()
        self.interior = interiors.build_platform(self.gfx, station, train_state=state)
        self.interior_title = f"{station} · 站台"
        self.player.pos = pos

    def _exit_room(self):''')

# gate now really takes you down; stairs/elevator too
src = src.replace('''        elif action == "metro_gate":
            if self.ticket:
                self.toast = "请下到站台候车"
                self.toast_timer = 2.0
            else:
                self.toast = "请先在售票机买票（$1）"
                self.toast_timer = 2.2''', '''        elif action == "metro_gate":
            if self.ticket:
                self._enter_platform()
            else:
                self.toast = "请先在售票机买票（$1）"
                self.toast_timer = 2.2''')

src = src.replace('''        elif action == "metro_stairs":
            if not self.ticket:
                self.toast = "需要车票才能进站 · 请先在售票机买票"
                self.toast_timer = 2.4
                return
            station = self.current_station or "三奇站"
            self._enter_room(interiors.build_platform(self.gfx, station), f"{station} · 站台")''', '''        elif action == "metro_stairs":
            if not self.ticket:
                self.toast = "需要车票才能进站 · 请先在左侧售票机买票"
                self.toast_timer = 2.4
                return
            self._enter_platform()''')

# dynamic boarding prompt on the platform
src = src.replace('''        it = self.interior.nearest(p.pos)
        self.nearby_interior = it
        self.prompt = f"[E] {it['label']}" if it else ""''', '''        it = self.interior.nearest(p.pos)
        self.nearby_interior = it
        if it and it.get("action") == "metro_wait":
            station = self.current_station or "三奇站"
            tr = self.metro.train_at(station)
            if tr is None:
                self.prompt = self.metro.status_text(station) + " · 车门开启后按 E 上车"
                return
            if tr.door_open:
                dest = self.metro.ride_to(station)[0] or "下一站"
                self.prompt = f"[E] 上车 → {dest}"
            else:
                self.prompt = "车门即将关闭，请等下一班"
            return
        self.prompt = f"[E] {it['label']}" if it else ""''')

# refresh the visible train while standing on the platform
src = src.replace('''        else:
            self.tpcam.update(p, colliders, min(dt, 0.05))''', '''        else:
            if getattr(self.interior, "kind", "") == "platform":
                self._refresh_platform_train()
            self.tpcam.update(p, colliders, min(dt, 0.05))''')

# clearer platform HUD
src = src.replace('''                ui.panel(w - 400, h - 132, 384, 60, (0.02, 0.03, 0.05, 0.7), 10)
                ui.text(self.metro.status_text(station), w - 384, h - 120, 14, (0.8, 0.9, 1.0, 1.0), shadow=False)
                ui.text("三奇站 ⇄ 伊甸路站 · 票价 $1", w - 384, h - 98, 11, (0.65, 0.72, 0.8, 0.9), shadow=False)''', '''                ui.panel(w - 430, h - 150, 414, 78, (0.02, 0.03, 0.05, 0.78), 10)
                ui.text(self.metro.status_text(station), w - 414, h - 138, 15, (0.80, 0.92, 1.0, 1.0), shadow=False)
                tr = self.metro.train_at(station)
                if tr is not None and tr.door_open:
                    ui.text("车门开启 · 按 E 上车", w - 414, h - 114, 12, (0.55, 1.0, 0.65, 1.0), shadow=False)
                else:
                    ui.text("三奇站 ⇄ 伊甸路站 · 票价 $1", w - 414, h - 114, 11, (0.65, 0.72, 0.8, 0.9), shadow=False)
                ui.text("黄线外候车 · 上车后自动前往对向站", w - 414, h - 94, 11, (0.55, 0.62, 0.72, 0.9), shadow=False)''')

APP.write_text(src, encoding="utf-8")
print("metro platform ready")
