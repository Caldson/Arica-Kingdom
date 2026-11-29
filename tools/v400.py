import pathlib
# 1) minimap track clipping
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''            for _i in range(len(_track) - 1):
                x1, z1 = W.W(_track[_i][0]), W.W(_track[_i][1])
                x2, z2 = W.W(_track[_i + 1][0]), W.W(_track[_i + 1][1])
                if abs(z1 - pz) > radius_m * 2 and abs(z2 - pz) > radius_m * 2:
                    continue
                ui.line(cx + (x1 - px) * scale, cy - (z1 - pz) * scale,
                        cx + (x2 - px) * scale, cy - (z2 - pz) * scale, 1.5, (0.35, 0.62, 1.0, 0.5))''','''            for _i in range(len(_track) - 1):
                x1, z1 = W.W(_track[_i][0]), W.W(_track[_i][1])
                x2, z2 = W.W(_track[_i + 1][0]), W.W(_track[_i + 1][1])
                xa, ya = cx + (x1 - px) * scale, cy - (z1 - pz) * scale
                xb, yb = cx + (x2 - px) * scale, cy - (z2 - pz) * scale
                x0, y0, x3, y3 = mx + 5, my + 5, mx + size - 5, my + size - 5
                t0, t1 = 0.0, 1.0
                dx, dy = xb - xa, yb - ya
                ok = True
                for pp, qq in ((-dx, xa - x0), (dx, x3 - xa), (-dy, ya - y0), (dy, y3 - ya)):
                    if abs(pp) < 1e-9:
                        if qq < 0:
                            ok = False
                            break
                    else:
                        t = qq / pp
                        if pp < 0:
                            t0 = max(t0, t)
                        else:
                            t1 = min(t1, t)
                        if t0 > t1:
                            ok = False
                            break
                if ok:
                    ui.line(xa + t0 * dx, ya + t0 * dy, xa + t1 * dx, ya + t1 * dy,
                            1.5, (0.35, 0.62, 1.0, 0.5))''')
# 4) vehicle parameter to traffic draw
s=s.replace('''                self.traffic.draw(self.camera, g.night)''','''                _veh = None
                if self.vehicle and self.riding and self.mode == "city":
                    _veh = (self.player.pos, self.player.yaw, "电动车" in self.vehicle.get("name", ""))
                self.traffic.draw(self.camera, g.night, _veh)''')
p.write_text(s,encoding="utf-8")

# 2) remove far recycle POIs and access roads
p=pathlib.Path("src/arica/world.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''    # four large yards on the map edge
    _rec = [("东", 1709, 0, "E"), ("西", -1709, 0, "W"), ("北", 0, 1709, "N"), ("南", 0, -1709, "S")]
    for tag, rx, rz, rd in _rec:
        out.append(POI("recycle", f"废品回收站·{tag}", rx, rz, 44, 36, 0, {"dir": rd}))''','''''')
s=s.replace('''ACCESS_ROADS = [
    {"axis": "x", "coord": 0, "a": 320, "b": 1709, "width": 8},
    {"axis": "x", "coord": 0, "a": -1709, "b": -240, "width": 8},
    {"axis": "z", "coord": 0, "a": 340, "b": 1709, "width": 8},
    {"axis": "z", "coord": 0, "a": -1709, "b": -140, "width": 8},
]''','''ACCESS_ROADS = []''')
# 3) clearer bike shop names
s=s.replace('"东河机动车店"','"东河自行车·电动车店"').replace('"三奇机动车店"','"三奇自行车·电动车店"')
p.write_text(s,encoding="utf-8")

# 4) draw bike model
p=pathlib.Path("src/arica/traffic.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''    def draw(self, cam, night=0.0):''','''    def draw(self, cam, night=0.0, vehicle=None):''')
s=s.replace('''        self.draw_trains()''','''        self.draw_trains()
        if vehicle is not None:
            _p, _yaw, _ebike = vehicle
            _m = tx(float(_p[0]), 0.0, float(_p[2])) @ ry(float(_yaw))
            _col = (0.20, 0.55, 0.85) if _ebike else (0.85, 0.25, 0.25)
            self._add(_m @ tx(0, 0.45, 0) @ sc(1.15, 0.10, 0.10), _col)
            self._add(_m @ tx(0, 0.75, 0) @ sc(0.75, 0.08, 0.08), _col)
            self._add(_m @ tx(0.45, 0.55, 0) @ sc(0.08, 0.6, 0.08), _col)
            self._add(_m @ tx(-0.05, 0.92, 0) @ sc(0.32, 0.08, 0.08), (0.15, 0.15, 0.17))
            self._add(_m @ tx(0.55, 0.95, 0) @ sc(0.06, 0.06, 0.55), (0.18, 0.18, 0.2))
            for _wx in (0.55, -0.55):
                self._add(_m @ tx(_wx, 0.34, 0) @ sc(0.10, 0.62, 0.62), (0.08, 0.08, 0.09))
            if _ebike:
                self._add(_m @ tx(-0.20, 0.55, 0) @ sc(0.45, 0.30, 0.22), (0.25, 0.30, 0.36))''')
p.write_text(s,encoding="utf-8")
print("4.0.0 fixes")
