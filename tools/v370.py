import pathlib
# interiors: open-air train, escalator zones
p=pathlib.Path("src/arica/interiors.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''    def __init__(self, gfx, line=1):
        self.line = int(line)
        super().__init__(gfx)''','''    def __init__(self, gfx, line=1, open_air=False):
        self.line = int(line)
        self.open_air = bool(open_air)
        self.title = "列车车厢 · 露天观景段" if self.open_air else "列车车厢"
        super().__init__(gfx)''')
s=s.replace('''        b.box_i(0, h, 0, w, 0.12, d, (0.82, 0.83, 0.84))''','''        if not self.open_air:
            b.box_i(0, h, 0, w, 0.12, d, (0.82, 0.83, 0.84))
        else:
            b.box_i(0, h + 2.2, 0, w + 20.0, 0.3, d + 16.0, (0.55, 0.75, 0.95), emissive=0.9)''')
# hall escalator zone + make stairs non-teleport
s=s.replace('''        self.add_point(-13.0, 3.8, 3.6, "楼梯 · 下到站台", "metro_stairs", to="platform")''','''        self.add_point(-13.0, 3.8, 3.6, "扶梯 · 走上扶梯下站台", "metro_escalator")
        self.escalator_zone = (-16.0, 3.0, -10.0, 4.6, 1.0)''')
s=s.replace('''        self.add_point(12.0, 4.6, 3.2, "电梯 · 下到站台", "metro_stairs", to="platform")''','''        self.add_point(12.0, 4.6, 3.2, "电梯 · 下到站台", "metro_escalator")''')
# platform escalator zone
s=s.replace('''        self.add_point(-52.0, 1.6, 2.4, "楼梯 · 回到站厅", "metro_exit", to="hall")''','''        self.add_point(-52.0, 1.6, 2.4, "扶梯 · 走上扶梯回站厅", "metro_escalator")
        self.escalator_zone = (-56.0, 1.6, -48.0, -2.0, -1.0)''')
p.write_text(s,encoding="utf-8")

# app: open-air rebuild, escalator auto-walk, bus first-person
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        self._enter_room(interiors.build_train(self.gfx, line), f"{station} → {dest} · {line}号线")''','''        self._train_open_air = False
        self._enter_room(interiors.build_train(self.gfx, line), f"{station} → {dest} · {line}号线")''')
s=s.replace('''                    ride["phase"] = "move"
                    ride["left"] = metro_mod.RIDE_SECONDS
                    ride["display"] = nxt''','''                    ride["phase"] = "move"
                    ride["left"] = metro_mod.RIDE_SECONDS
                    ride["display"] = nxt
                if ride["phase"] == "move" and not getattr(self, "_train_open_air", False) and ride["left"] < metro_mod.RIDE_SECONDS * 0.55:
                    self._train_open_air = True
                    pos = self.player.pos.copy()
                    self.interior = interiors.build_train(self.gfx, ride["line"], open_air=True)
                    self.interior_title = f"{ride['station']} → {ride['display']} · 露天观景段"
                    self.player.pos = pos
                    self.toast = "列车驶入露天观景段 · 可以看窗外了"
                    self.toast_timer = 2.6''')
# escalator action + auto walk in interior update
s=s.replace('''        elif action == "metro_exit":''','''        elif action == "metro_escalator":
            self.toast = "直接走上扶梯，会自动下到站台/回到站厅"
            self.toast_timer = 2.2
        elif action == "metro_exit":''')
s=s.replace('''            if getattr(self.interior, "kind", "") == "platform":''','''            _zone = getattr(self.interior, "escalator_zone", None)
            if _zone is not None:
                _x0, _z0, _x1, _z1, _dir = _zone
                if _x0 <= p.pos[0] <= _x1 and min(_z0, _z1) <= p.pos[2] <= max(_z0, _z1):
                    p.pos[2] += _dir * 6.0 * dt
                    if _dir > 0 and p.pos[2] >= max(_z0, _z1):
                        if getattr(self.interior, "kind", "") == "station":
                            if self.ticket and self.ticket_line == self.current_line:
                                self._enter_platform()
                            else:
                                p.pos[2] = min(_z0, _z1)
                                self.toast = "需要本站车票 · 请先在售票机买票"
                                self.toast_timer = 2.2
                        else:
                            self._exit_room()
                    elif _dir < 0 and p.pos[2] <= min(_z0, _z1):
                        self._exit_room()
            if getattr(self.interior, "kind", "") == "platform":''')
# bus ride interpolate + first-person + HUD
s=s.replace('''            if self.bus_ride is not None:
                self.bus_ride["left"] -= dt
                if self.bus_ride["left"] <= 0:
                    p.pos = np.array([self.bus_ride["pos"][0], 0.0, self.bus_ride["pos"][1]], F32)
                    p.vel[:] = 0
                    self.toast = f"已到达 {self.bus_ride['name']}"
                    self.toast_timer = 2.6
                    self.bus_ride = None''','''            if self.bus_ride is not None:
                _br = self.bus_ride
                _br["left"] -= dt
                _t = 1.0 - max(0.0, _br["left"]) / max(0.1, _br.get("total", 1.0))
                _from = _br.get("from")
                if _from:
                    p.pos[0] = _from[0] + (_br["pos"][0] - _from[0]) * _t
                    p.pos[2] = _from[1] + (_br["pos"][1] - _from[1]) * _t
                    p.cam_yaw = math.atan2(_br["pos"][0] - p.pos[0], _br["pos"][1] - p.pos[2])
                if _br["left"] <= 0:
                    p.pos = np.array([_br["pos"][0], 0.0, _br["pos"][1]], F32)
                    p.vel[:] = 0
                    self.toast = f"已到达 {_br['name']}"
                    self.toast_timer = 2.6
                    self.bus_ride = None''')
s=s.replace('''        self.bus_ride = {"name": name, "pos": dest, "left": secs, "total": secs}''','''        self.bus_ride = {"name": name, "pos": dest, "left": secs, "total": secs,
                         "from": (p.pos[0], p.pos[2])}''')
# bus HUD windshield
s=s.replace('''        if self.taxi_ride is not None:
            ui.rect(0, h - 150, w, 150''','''        if self.bus_ride is not None:
            ui.rect(0, 0, w, 46, (0.04, 0.05, 0.07, 0.9))
            ui.rect(0, h - 170, w, 170, (0.05, 0.06, 0.08, 0.94))
            ui.rect(0, h - 170, w, 8, (0.35, 0.45, 0.55, 0.8))
            ui.text("公交车 · 车内第一人称", w / 2, 14, 14, (0.9, 0.95, 1.0, 0.95), align="center", shadow=False)
            ui.text(f"前往 {self.bus_ride['name']} · {int(self.bus_ride['left'] + 1)} 秒", w / 2, h - 150, 13,
                    (0.75, 0.88, 1.0, 0.95), align="center", shadow=False)
            for _sx in (w * 0.18, w * 0.82):
                ui.rect(_sx - 3, 46, 6, h - 216, (0.10, 0.12, 0.16, 0.9))
        if self.taxi_ride is not None:
            ui.rect(0, h - 150, w, 150''')
# first-person camera for bus too
s=s.replace('''        if self.taxi_ride is not None and self.mode == "city":''','''        if (self.taxi_ride is not None or self.bus_ride is not None) and self.mode == "city":''')
p.write_text(s,encoding="utf-8")
print("3.7.0 features")
