# -*- coding: utf-8 -*-
"""0.3.2: multi-line metro in app (line 2-6 DLC gating, per-line tickets/rides)."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "src" / "arica" / "app.py"

src = APP.read_text(encoding="utf-8")

# state fields
src = src.replace('''        self.current_station = None''', '''        self.current_station = None
        self.current_line = 1
        self.ticket_line = 0''')

# line helpers before _enter_shop
src = src.replace('''    # ------------------------------------------------------------------ interior
    def _enter_shop(self, poi):''', '''    # ------------------------------------------------------------------ interior
    def _line_unlocked(self, line):
        if line <= 1:
            return True
        if "arica-kingdom-dlc-metro-collection" in self.owned_dlc:
            return True
        return f"arica-kingdom-dlc-metro-{line}" in self.owned_dlc

    def _enter_shop(self, poi):''')

# entering a station: line + DLC gate
src = src.replace('''    def _enter_station(self, poi):
        station = poi.data.get("station", "三奇站")
        self._save_return()
        self.current_station = station
        self._enter_room(interiors.build_station_hall(self.gfx, station), f"{station} · 站厅")
        self.toast = f"{station} · 1号线"
        self.toast_timer = 2.5''', '''    def _enter_station(self, poi):
        station = poi.data.get("station", "三奇站")
        line = int(poi.data.get("line", 1))
        if not self._line_unlocked(line):
            self.toast = f"{line}号线是「地铁号线集合」DLC 内容 · 需在 DLC 商店购买"
            self.toast_timer = 3.2
            self.screens.open(ui.dlc_screen(self))
            self.state = "dlc"
            return
        self._save_return()
        self.current_station = station
        self.current_line = line
        self._enter_room(interiors.build_station_hall(self.gfx, station, line),
                         f"{station} · {line}号线站厅")
        self.toast = f"{station} · {line}号线"
        self.toast_timer = 2.5''')

# platform build with line
src = src.replace('''    def _enter_platform(self):
        station = self.current_station or "三奇站"
        tr = self.metro.train_at(station)
        state = None if tr is None else bool(tr.door_open)
        self._plat_train_state = state
        self._enter_room(interiors.build_platform(self.gfx, station, train_state=state),
                         f"{station} · 站台")''', '''    def _enter_platform(self):
        station = self.current_station or "三奇站"
        line = self.current_line
        tr = self.metro.train_at(station, line)
        state = None if tr is None else bool(tr.door_open)
        self._plat_train_state = state
        self._enter_room(interiors.build_platform(self.gfx, station, train_state=state, line=line),
                         f"{station} · {line}号线站台")''')

src = src.replace('''    def _refresh_platform_train(self):
        station = self.current_station or "三奇站"
        tr = self.metro.train_at(station)''', '''    def _refresh_platform_train(self):
        station = self.current_station or "三奇站"
        line = self.current_line
        tr = self.metro.train_at(station, line)''')
src = src.replace('''        self.interior = interiors.build_platform(self.gfx, station, train_state=state)
        self.interior_title = f"{station} · 站台"''', '''        self.interior = interiors.build_platform(self.gfx, station, train_state=state, line=line)
        self.interior_title = f"{station} · {line}号线站台"''')

# exit/arrive keep line
src = src.replace('''            station = self.current_station or "三奇站"
            self._enter_room(interiors.build_station_hall(self.gfx, station), f"{station} · 站厅")''', '''            station = self.current_station or "三奇站"
            line = self.current_line
            self._enter_room(interiors.build_station_hall(self.gfx, station, line),
                             f"{station} · {line}号线站厅")''')

# ticket purchase records line
src = src.replace('''                self.ticket = True
                self.toast = "购票成功 · 请通过闸机前往站台"''', '''                self.ticket = True
                self.ticket_line = self.current_line
                self.toast = f"购票成功 · {self.current_line}号线 · 请通过闸机前往站台"''')

# gate/stairs check line
src = src.replace('''        elif action == "metro_gate":
            if self.ticket:
                self._enter_platform()
            else:
                self.toast = "请先在售票机买票（$1）"
                self.toast_timer = 2.2''', '''        elif action == "metro_gate":
            if self.ticket and self.ticket_line == self.current_line:
                self._enter_platform()
            elif self.ticket:
                self.toast = "这张票是其他线路的 · 请在售票机买本站的票"
                self.toast_timer = 2.4
            else:
                self.toast = "请先在售票机买票（$1）"
                self.toast_timer = 2.2''')
src = src.replace('''        elif action == "metro_stairs":
            if not self.ticket:
                self.toast = "需要车票才能进站 · 请先在左侧售票机买票"
                self.toast_timer = 2.4
                return
            self._enter_platform()''', '''        elif action == "metro_stairs":
            if not self.ticket or self.ticket_line != self.current_line:
                self.toast = "需要本站车票才能进站 · 请先在售票机买票"
                self.toast_timer = 2.4
                return
            self._enter_platform()''')

# boarding with line
src = src.replace('''    def _try_board(self):
        station = self.current_station or "三奇站"
        tr = self.metro.train_at(station)''', '''    def _try_board(self):
        station = self.current_station or "三奇站"
        line = self.current_line
        tr = self.metro.train_at(station, line)''')
src = src.replace('''        if not tr.door_open:
            self.toast = "车门即将关闭"
            self.toast_timer = 1.5
            return
        dest, mins = self.metro.ride_to(station)''', '''        if not tr.door_open:
            self.toast = "车门即将关闭"
            self.toast_timer = 1.5
            return
        dest, mins = self.metro.ride_to(station, line)''')
src = src.replace('''        self.ticket = False
        self.train_ride = {"dest": dest, "left": metro_mod.RIDE_SECONDS, "from": station, "mins": mins}
        self._enter_room(interiors.build_train(self.gfx), f"{station} → {dest} · 列车")''', '''        self.ticket = False
        self.ticket_line = 0
        self.train_ride = {"dest": dest, "left": metro_mod.RIDE_SECONDS, "from": station, "mins": mins,
                           "line": line}
        self._enter_room(interiors.build_train(self.gfx, line), f"{station} → {dest} · {line}号线")''')
src = src.replace('''        dest = self.train_ride["dest"]
        self.current_station = dest
        self._enter_room(interiors.build_platform(self.gfx, dest), f"{dest} · 站台")''', '''        dest = self.train_ride["dest"]
        line = self.train_ride.get("line", 1)
        self.current_station = dest
        self.current_line = line
        self._enter_room(interiors.build_platform(self.gfx, dest, line=line), f"{dest} · {line}号线站台")''')

# platform prompt uses line
src = src.replace('''        if it and it.get("action") == "metro_wait":
            station = self.current_station or "三奇站"
            tr = self.metro.train_at(station)
            if tr is None:
                self.prompt = self.metro.status_text(station) + " · 车门开启后按 E 上车"
                return
            if tr.door_open:
                dest = self.metro.ride_to(station)[0] or "下一站"''', '''        if it and it.get("action") == "metro_wait":
            station = self.current_station or "三奇站"
            line = self.current_line
            tr = self.metro.train_at(station, line)
            if tr is None:
                self.prompt = self.metro.status_text(station, line) + " · 车门开启后按 E 上车"
                return
            if tr.door_open:
                dest = self.metro.ride_to(station, line)[0] or "下一站"''')

# HUD platform status uses line
src = src.replace('''                station = self.current_station or "三奇站"
                ui.panel(w - 430, h - 150, 414, 78, (0.02, 0.03, 0.05, 0.78), 10)
                ui.text(self.metro.status_text(station), w - 414, h - 138, 15, (0.80, 0.92, 1.0, 1.0), shadow=False)
                tr = self.metro.train_at(station)''', '''                station = self.current_station or "三奇站"
                line = self.current_line
                ui.panel(w - 430, h - 150, 414, 78, (0.02, 0.03, 0.05, 0.78), 10)
                ui.text(self.metro.status_text(station, line), w - 414, h - 138, 15, (0.80, 0.92, 1.0, 1.0), shadow=False)
                tr = self.metro.train_at(station, line)''')
src = src.replace('''                    ui.text("三奇站 ⇄ 伊甸路站 · 票价 $1", w - 414, h - 114, 11, (0.65, 0.72, 0.8, 0.9), shadow=False)''', '''                    ui.text("票价 $1 · 下一站按 E 上车", w - 414, h - 114, 11, (0.65, 0.72, 0.8, 0.9), shadow=False)''')

# line badge in HUD with the line's colour
src = src.replace('''    def draw_line1_badge(self, ui, x, y, size=18.0):
        ui.rect(x, y, size, size, (0.86, 0.17, 0.13, 1.0), 3)
        ui.text("1", x + size * 0.5, y + size * 0.06, size * 0.78, (1.0, 1.0, 1.0, 1.0),
                bold=True, align="center", shadow=False)''', '''    def draw_line1_badge(self, ui, x, y, size=18.0, line=None):
        line = self.current_line if line is None else line
        col = W.LINE_COLORS.get(line, (0.86, 0.17, 0.13))
        ui.rect(x, y, size, size, (col[0], col[1], col[2], 1.0), 3)
        ui.text(str(line), x + size * 0.5, y + size * 0.06, size * 0.72, (1.0, 1.0, 1.0, 1.0),
                bold=True, align="center", shadow=False)''')

# metro entrance label shows line
src = src.replace('''            "metro_entrance": "[E] 进入 %s" % best.data.get("station", ""),''', '''            "metro_entrance": "[E] 进入 %s · %d号线" % (best.data.get("station", ""),
                                                          int(best.data.get("line", 1))),''')

# debug keys for new trains dict
src = src.replace('''            self.metro.trains["三奇站"] = metro_mod.Train("三奇站", 1)''', '''            self.metro.trains[("三奇站", 1)] = metro_mod.Train("三奇站", 1)''')
src = src.replace('''                self.metro.trains[st] = metro_mod.Train(st, 1)''', '''                self.metro.trains[(st, self.current_line)] = metro_mod.Train(st, self.current_line)''')
src = src.replace('''            if self.frames == 14 and getattr(self.interior, "kind", "") == "platform":''', '''            if self.frames == 14 and getattr(self.interior, "kind", "") == "platform":''')

APP.write_text(src, encoding="utf-8")
print("app multi-line metro ready")
