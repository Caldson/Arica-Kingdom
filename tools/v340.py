import pathlib, math
W=pathlib.Path("src/arica/world.py"); s=W.read_text(encoding="utf-8")
if "REPAVED_LINES" not in s:
    s=s.replace('''def _pois() -> list:''','''# 3.4.0: re-pave lines 2-6 with evenly spaced stations along the full track
def _repave_lines():
    for _ln in range(2, 7):
        _info = ALL_LINES[_ln]
        _raw = _info["track"]
        if _raw and not isinstance(_raw[0], (list, tuple)):
            _pts = [(_raw[i], _raw[i + 1]) for i in range(0, len(_raw) - 1, 2)]
        else:
            _pts = list(_raw)
        if len(_pts) < 2:
            continue
        _seglen = [math.hypot(_pts[i + 1][0] - _pts[i][0], _pts[i + 1][1] - _pts[i][1])
                   for i in range(len(_pts) - 1)]
        _total = sum(_seglen) or 1.0
        _n = max(7, len(_info["stations"]))
        _names = [st.name for st in _info["stations"]]
        _new = []
        for _k in range(_n):
            _target = _total * _k / (_n - 1)
            _acc = 0.0
            _x, _z = _pts[0]
            for _i, _sl in enumerate(_seglen):
                if _acc + _sl >= _target:
                    _t = (_target - _acc) / _sl if _sl else 0.0
                    _x = _pts[_i][0] + (_pts[_i + 1][0] - _pts[_i][0]) * _t
                    _z = _pts[_i][1] + (_pts[_i + 1][1] - _pts[_i][1]) * _t
                    break
                _acc += _sl
            _nm = _names[_k] if _k < len(_names) else f"{_ln}号线·{_k + 1}站"
            _new.append(MetroStation(_nm, _ln, round(_x, 1), round(_z, 1), True))
        _info["stations"] = _new


_repave_lines()
REPAVED_LINES = True


def _pois() -> list:''')
W.write_text(s,encoding="utf-8")

# resort hotels list
I=pathlib.Path("src/arica/interiors.py"); s=I.read_text(encoding="utf-8")
s=s.replace('''        for gx in range(10):
            for gz in range(5):
                hx = -420 + gx * 84.0
                hz = -300 + gz * 120.0''','''        self.hotels = []
        for gx in range(10):
            for gz in range(5):
                hx = -420 + gx * 84.0
                hz = -300 + gz * 120.0
                self.hotels.append((hx, hz))''')
I.write_text(s,encoding="utf-8")

# flag in traffic
T=pathlib.Path("src/arica/traffic.py"); s=T.read_text(encoding="utf-8")
s=s.replace('''    def update(self, dt, clock=None):
        self.time += dt''','''    def update(self, dt, clock=None):
        self.time += dt
        self.hour = clock.hour if clock is not None else 12.0''')
s=s.replace('''        if self.n == 0:
            return''','''        # Charters flag: raised at sunrise (6:00), lowered at sunset (18:00)
        fx, fz = W.W(260) + 12.0, W.W(120) - 8.0
        self._add(tx(fx, 0.0, fz) @ tx(0, 3.2, 0) @ sc(0.22, 6.4, 0.22), (0.72, 0.72, 0.74))
        raised = 6.0 <= getattr(self, "hour", 12.0) < 18.0
        fy = 5.6 if raised else 1.0
        self._add(tx(fx + 1.35, fy, fz) @ sc(2.5, 1.5, 0.08), (0.86, 0.17, 0.13))
        self._add(tx(fx + 2.2, fy + 0.45, fz) @ sc(0.5, 0.5, 0.1), (1.0, 0.95, 0.3))
        if self.n == 0:
            return''')
T.write_text(s,encoding="utf-8")

# resort minimap
A=pathlib.Path("src/arica/app.py"); s=A.read_text(encoding="utf-8")
s=s.replace('''        if self.mode == "interior" and getattr(self.interior, "kind", "") == "district":''','''        if self.mode == "interior" and getattr(self.interior, "kind", "") == "resort":
            mx = w - size - 16
            my = 92
            ui.panel(mx, my, size, size, (0.015, 0.02, 0.035, 0.82), 10)
            ui.text("APRICTRA 度假岛 · 酒店 50", mx + 10, my + 8, 10, (0.9, 0.95, 1.0, 0.95), shadow=False)
            px0, pz0 = self.player.pos[0], self.player.pos[2]
            for hx0, hz0 in getattr(self.interior, "hotels", []):
                ddx, ddz = hx0 - px0, hz0 - pz0
                if abs(ddx) < 700 and abs(ddz) < 700:
                    sx0 = mx + size / 2 + ddx * (size / 1400.0)
                    sy0 = my + size / 2 - ddz * (size / 1400.0)
                    ui.rect(sx0 - 2, sy0 - 2, 4, 4, (0.85, 0.55, 0.95, 0.95), 1)
            ui.rect(mx + size / 2 - 3, my + size / 2 - 3, 6, 6, (1.0, 0.25, 0.25, 1.0), 2)
            ui.text("酒店", mx + 10, my + size - 16, 9, (0.85, 0.75, 0.95, 0.9), shadow=False)
            return
        if self.mode == "interior" and getattr(self.interior, "kind", "") == "district":''')
A.write_text(s,encoding="utf-8")
print("3.4.0 features")
