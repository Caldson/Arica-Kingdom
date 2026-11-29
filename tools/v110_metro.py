# -*- coding: utf-8 -*-
"""1.1.0: bidirectional metro, ride through stations, manual alighting, transfers."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
W = ROOT / "src" / "arica" / "world.py"
M = ROOT / "src" / "arica" / "metro.py"
INT = ROOT / "src" / "arica" / "interiors.py"
APP = ROOT / "src" / "arica" / "app.py"

# ---------------- world: transfer hubs -----------------------------------
src = W.read_text(encoding="utf-8")
if "TRANSFER_LINES" not in src:
    src = src.replace('''def _pois() -> list:''','''# transfer hubs: same station served by multiple lines
_HUB_SPECS = [
    ("米亚中央站", -33, -60, (2, 3)),
    ("东环站", 170, -60, (2, 6)),
    ("景区站", 170, 300, (5, 6)),
]
for _nm, _hx, _hz, _lines in _HUB_SPECS:
    for _ln in _lines:
        _sts = ALL_LINES[_ln]["stations"]
        if not any(st.name == _nm for st in _sts):
            _sts.append(MetroStation(_nm, _ln, _hx, _hz, True))

TRANSFER_LINES = {}
for _ln, _info in ALL_LINES.items():
    for _st in _info["stations"]:
        TRANSFER_LINES.setdefault(_st.name, set()).add(_ln)
TRANSFER_LINES = {k: sorted(v) for k, v in TRANSFER_LINES.items() if len(v) > 1}


def _pois() -> list:''')
W.write_text(src, encoding="utf-8")

# ---------------- metro: alternating directions + helpers ----------------
src = M.read_text(encoding="utf-8")
src = src.replace('''        self.trains = {}                  # (line, station) -> Train
        self.timers = {}''','''        self.trains = {}                  # (line, station) -> Train
        self.timers = {}
        self.dirs = {line: 1 for line in W.ALL_LINES}''')
src = src.replace('''                self.timers[key] = HEADWAY_SECONDS
                line, station = key
                self.trains[key] = Train(station, line)''','''                self.timers[key] = HEADWAY_SECONDS
                line, station = key
                d = self.dirs.get(line, 1)
                self.dirs[line] = -d
                self.trains[key] = Train(station, line, d)''')
src = src.replace('''    def ride_to(self, from_station, line=1):''','''    def next_station(self, station, line=1, direction=1):
        sts = [s.name for s in stations_of(line)]
        if station not in sts:
            return None
        i = sts.index(station) + (1 if direction > 0 else -1)
        if i < 0 or i >= len(sts):
            return None
        return sts[i]

    def terminal_name(self, line=1, direction=1):
        sts = [s.name for s in stations_of(line)]
        if not sts:
            return ""
        return sts[-1] if direction > 0 else sts[0]

    def ride_to(self, from_station, line=1):''')
M.write_text(src, encoding="utf-8")

# ---------------- interiors: transfer point in the hall ------------------
src = INT.read_text(encoding="utf-8")
src = src.replace('''        self.add_point(-13.0, 3.8, 3.6, "楼梯 · 下到站台", "metro_stairs", to="platform")''','''        for _other in W.TRANSFER_LINES.get(self.title.split(" · ")[0], []):
            if _other != self.line:
                self.add_point(6.0, 4.0, 5.0, f"换乘 {_other}号线", "metro_transfer", line=_other)
        self.add_point(-13.0, 3.8, 3.6, "楼梯 · 下到站台", "metro_stairs", to="platform")''')
INT.write_text(src, encoding="utf-8")

# ---------------- app: ride through, manual alight, transfer -------------
src = APP.read_text(encoding="utf-8")

# boarding starts a continuous ride
src = src.replace('''        self.ticket = False
        self.ticket_line = 0
        self.train_ride = {"dest": dest, "left": metro_mod.RIDE_SECONDS, "from": station, "mins": mins,
                           "line": line}
        self._enter_room(interiors.build_train(self.gfx, line), f"{station} → {dest} · {line}号线")
        self.mode = "train"
        self.toast = f"已上车 · 前往 {dest}（约{mins}分钟）"
        self.toast_timer = 3.0''','''        self.ticket = False
        self.ticket_line = 0
        self.train_ride = {"line": line, "station": station, "dir": tr.direction,
                           "phase": "move", "left": metro_mod.RIDE_SECONDS,
                           "display": dest}
        self._enter_room(interiors.build_train(self.gfx, line), f"{station} → {dest} · {line}号线")
        self.mode = "train"
        term = self.metro.terminal_name(line, tr.direction)
        self.toast = f"已上车 · 开往 {term} 方向 · 按 E 下车"
        self.toast_timer = 3.2''')

# riding progression replaces auto arrival
src = src.replace('''        if self.train_ride is not None:
            self.train_ride["left"] -= dt
            if self.train_ride["left"] <= 0:
                self._arrive_train()''','''        if self.train_ride is not None:
            ride = self.train_ride
            ride["left"] -= dt
            if ride["left"] <= 0:
                if ride["phase"] == "move":
                    nxt = self.metro.next_station(ride["station"], ride["line"], ride["dir"])
                    if nxt is None:
                        ride["dir"] = -ride["dir"]
                        nxt = self.metro.next_station(ride["station"], ride["line"], ride["dir"])
                    ride["station"] = nxt or ride["station"]
                    ride["phase"] = "dwell"
                    ride["left"] = metro_mod.DWELL_SECONDS
                    ride["display"] = nxt
                    self.current_station = ride["station"]
                    self.toast = f"到达 {ride['station']} · 按 E 下车（车门 26 秒后关闭）"
                    self.toast_timer = 3.0
                    self._write_save(silent=True)
                else:
                    nxt = self.metro.next_station(ride["station"], ride["line"], ride["dir"])
                    if nxt is None:
                        ride["dir"] = -ride["dir"]
                        nxt = self.metro.next_station(ride["station"], ride["line"], ride["dir"])
                    ride["station"] = nxt or ride["station"]
                    ride["phase"] = "move"
                    ride["left"] = metro_mod.RIDE_SECONDS
                    ride["display"] = nxt''')

# alight helper + transfer
src = src.replace('''    def _arrive_train(self):''','''    def _alight(self):
        ride = self.train_ride
        if ride is None:
            return
        line = ride["line"]
        station = ride["station"]
        self.current_line = line
        self.current_station = station
        self.train_ride = None
        self._enter_room(interiors.build_platform(self.gfx, station, line=line),
                         f"{station} · {line}号线站台")
        self.mode = "interior"
        self.toast = f"已在 {station} 下车"
        self.toast_timer = 2.4
        self._write_save(silent=True)

    def _arrive_train(self):''')

# E inside train: alight while dwelling
src = src.replace('''        elif action == "train_door":
            self.toast = "列车运行中 · 请等待到站"
            self.toast_timer = 1.5''','''        elif action == "train_door":
            if self.train_ride is not None:
                self._alight()
            else:
                self.toast = "列车运行中 · 请等待到站"
                self.toast_timer = 1.5''')
src = src.replace('''    def _try_board(self):''','''    def _try_board(self):''')

# transfer action in hall
src = src.replace('''        elif action == "metro_transfer":
            pass''','''''')
src = src.replace('''        elif action == "metro_exit":''','''        elif action == "metro_transfer":
            other = int(it.get("line", 1))
            station = self.current_station or "三奇站"
            self.current_line = other
            self._enter_room(interiors.build_station_hall(self.gfx, station, other),
                             f"{station} · {other}号线站厅")
            self.toast = f"换乘 {other}号线 · 买票后下站台"
            self.toast_timer = 2.8
        elif action == "metro_exit":''')

# platform boarding prompt shows direction / terminal
src = src.replace('''            if tr.door_open:
                dest = self.metro.ride_to(station, line)[0] or "下一站"
                self.prompt = f"[E] 上车 → {dest}"''','''            if tr.door_open:
                term = self.metro.terminal_name(line, tr.direction)
                nxt = self.metro.next_station(station, line, tr.direction) or term
                self.prompt = f"[E] 上车 · 开往 {term}（下一站 {nxt}）"''')

# HUD while riding
src = src.replace('''            if self.train_ride:
                ui.panel(w // 2 - 190, 58, 380, 46, (0.03, 0.05, 0.09, 0.8), 10)
                left = max(0, int(self.train_ride["left"] + 1))
                ui.text(f"前往 {self.train_ride['dest']} · 约 {left} 秒到站", w // 2, 70, 15,
                        (0.75, 0.9, 1.0, 1.0), align="center", shadow=False)''','''            if self.train_ride:
                ride = self.train_ride
                ui.panel(w // 2 - 250, 58, 500, 46, (0.03, 0.05, 0.09, 0.8), 10)
                left = max(0, int(ride["left"] + 1))
                if ride["phase"] == "dwell":
                    msg = f"已到 {ride['station']} · 按 E 下车 · 车门 {left} 秒后关闭"
                else:
                    nxt = self.metro.next_station(ride["station"], ride["line"], ride["dir"])
                    msg = f"{ride['line']}号线 → {nxt or '终点'} · 约 {left} 秒到站 · 到站后按 E 下车"
                ui.text(msg, w // 2, 70, 14, (0.80, 0.92, 1.0, 1.0), align="center", shadow=False)''')

# train interior platform departure hint
src = src.replace('''        self.add_point(-9.0, 0.0, 2.2, "车门", "train_door")''','''        self.add_point(-9.0, 0.0, 2.2, "车门 · 到站后按 E 下车", "train_door")''')

APP.write_text(src, encoding="utf-8")
print("1.1.0 metro directions/transfers patched")
