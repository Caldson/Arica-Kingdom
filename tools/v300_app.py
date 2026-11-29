# -*- coding: utf-8 -*-
"""3.0.0 app: metro ride lock/auto-exit/visible train, minimap labels/tracks,
sprint hunger, direct vtx.pay top-up."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "src" / "arica" / "app.py"
src = APP.read_text(encoding="utf-8")

# 1) movement lock while inside the train
src = src.replace('''        if self.state == "play" and not self.screens.is_open():
            move_player(p, dt, fwd, strafe, sprint, jump, colliders)
            p.hunger = max(0.0, p.hunger - dt * 100.0 / (8 * 3600.0))''','''        if self.state == "play" and not self.screens.is_open():
            if self.mode != "train":
                move_player(p, dt, fwd, strafe, sprint, jump, colliders)
            drain = 2.4 if (sprint and fwd > 0) else 1.0
            p.hunger = max(0.0, p.hunger - dt * drain * 100.0 / (8 * 3600.0))''')

# 2) terminal: auto alight when no next station
src = src.replace('''                    nxt = self.metro.next_station(ride["station"], ride["line"], ride["dir"])
                    if nxt is None:
                        ride["dir"] = -ride["dir"]
                        nxt = self.metro.next_station(ride["station"], ride["line"], ride["dir"])''','''                    nxt = self.metro.next_station(ride["station"], ride["line"], ride["dir"])
                    if nxt is None:
                        self._alight()
                        return''')
src = src.replace('''                    nxt = self.metro.next_station(ride["station"], ride["line"], ride["dir"])
                    if nxt is None:
                        ride["dir"] = -ride["dir"]
                        nxt = self.metro.next_station(ride["station"], ride["line"], ride["dir"])''','''                    nxt = self.metro.next_station(ride["station"], ride["line"], ride["dir"])
                    if nxt is None:
                        self._alight()
                        return''')

# 3) keep the train visible on the platform for a few seconds after alighting
src = src.replace('''        self.train_ride = None
        self._enter_room(interiors.build_platform(self.gfx, station, line=line),
                         f"{station} · {line}号线站台")''','''        self.train_ride = None
        self._plat_hold = 10.0
        self._plat_train_state = True
        self._enter_room(interiors.build_platform(self.gfx, station, line=line, train_state=True),
                         f"{station} · {line}号线站台")''')
src = src.replace('''    def _refresh_platform_train(self):
        station = self.current_station or "三奇站"
        line = self.current_line
        tr = self.metro.train_at(station, line)
        state = None if tr is None else bool(tr.door_open)''','''    def _refresh_platform_train(self):
        station = self.current_station or "三奇站"
        line = self.current_line
        hold = getattr(self, "_plat_hold", 0.0)
        if hold > 0:
            self._plat_hold = max(0.0, hold - 0.016)
            tr = self.metro.train_at(station, line)
            state = True if tr is not None else bool(self._plat_train_state)
        else:
            tr = self.metro.train_at(station, line)
            state = None if tr is None else bool(tr.door_open)''')

# 4) minimap: all metro lines + nearby POI names
src = src.replace('''        # player marker''','''        # metro tracks of every line
        for _ln, _info in W.ALL_LINES.items():
            _track = _info.get("track") or []
            for _i in range(len(_track) - 1):
                x1, z1 = W.W(_track[_i][0]), W.W(_track[_i][1])
                x2, z2 = W.W(_track[_i + 1][0]), W.W(_track[_i + 1][1])
                if abs(z1 - pz) > radius_m * 1.5 and abs(z2 - pz) > radius_m * 1.5:
                    continue
                sx1 = cx + (x1 - px) * scale
                sy1 = cy - (z1 - pz) * scale
                sx2 = cx + (x2 - px) * scale
                sy2 = cy - (z2 - pz) * scale
                ui.line(sx1, sy1, sx2, sy2, 1.6, (0.35, 0.62, 1.0, 0.55))

        # player marker''')
src = src.replace('''        ui.text("小地图", mx + 8, my + size - 14, 10, (0.75, 0.82, 0.9, 0.8))''','''        # nearest POI names
        _near = []
        for _poi in W.POIS:
            _wx, _wz = W.W(_poi.x), W.W(_poi.z)
            _d = math.hypot(_wx - px, _wz - pz)
            if _d < radius_m:
                _near.append((_d, _poi))
        _near.sort(key=lambda t: t[0])
        for _d, _poi in _near[:6]:
            _sx = cx + (W.W(_poi.x) - px) * scale
            _sy = cy - (W.W(_poi.z) - pz) * scale
            ui.text(_poi.name, _sx + 4, _sy - 5, 8, (0.85, 0.9, 1.0, 0.85), shadow=False)
        ui.text("小地图", mx + 8, my + size - 14, 10, (0.75, 0.82, 0.9, 0.8))''')

# 5) top-up: direct vtx.pay instead of the web page
src = src.replace('''        self._topup_pending = {"usd": usd, "vtx": vtx, "before": self.vtx_balance,
                               "at": time.time()}
        self._topup_checked = time.time() + 1.0
        try:
            webbrowser.open(url)
            self.toast = f"已打开充值页：${usd} → {vtx:.2f} VTX · 支付后自动检测到账"
        except Exception as exc:
            self.toast = f"无法打开浏览器：{exc}"
        self.toast_timer = 3.2
        self._refresh_balance()''','''        self._topup_pending = {"usd": usd, "vtx": vtx, "before": self.vtx_balance,
                               "at": time.time()}
        self._topup_checked = time.time() + 1.0
        try:
            from . import vtx_sdk
            api = vtx_sdk.VTX("https://xsmmc.caldson.us.ci")
            api.set_token(self.vtx_token)
            api.pay(f"{vtx:.2f}", "XRing", f"Arica Kingdom ${usd} 充值",
                    name=(self.account or "player")[:20], password=pw)
            self.toast = f"充值已提交：${usd} → {vtx:.2f} VTX"
        except Exception as exc:
            self.toast = f"充值失败：{exc}"
        self.toast_timer = 3.5
        self._refresh_balance()''')
APP.write_text(src, encoding="utf-8")
print("3.0.0 app fixes done")
