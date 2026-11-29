import pathlib
p=pathlib.Path("src/arica/world.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''    # bus stops''','''    # 38 vehicle shops + charging stations across the city
    _occ = [(q.x, q.z) for q in out]
    _shop_count = 2
    _charge_count = 0
    for _sp in (90.0, 70.0, 55.0, 40.0):
        for _road in ROADS:
            _len = abs(_road.b - _road.a)
            _n = max(2, int(_len // 55))
            for _i in range(_n):
                _t = _road.a + (_i + 0.5) * _len / _n
                for _side in (-1, 1):
                    _off = _road.width * 0.5 + 7.0
                    if _road.axis == "x":
                        _x, _z = _t, _road.coord + _side * _off
                    else:
                        _x, _z = _road.coord + _side * _off, _t
                    if any((_x - qx) ** 2 + (_z - qz) ** 2 < _sp * _sp for qx, qz in _occ):
                        continue
                    if _shop_count < 38:
                        _shop_count += 1
                        _occ.append((_x, _z))
                        out.append(POI("vehicle", f"机动车店·{_shop_count}号", _x, _z, 12, 9, 0, {}))
                    else:
                        _cx, _cz = _x + 3.0, _z + 3.0
                        if any((_cx - qx) ** 2 + (_cz - qz) ** 2 < 30.0 ** 2 for qx, qz in _occ):
                            continue
                        _charge_count += 1
                        _occ.append((_cx, _cz))
                        out.append(POI("vehicle_charge", f"机动车充电站·{_charge_count}号", _cx, _cz, 6, 4, 0, {}))
                        if _charge_count >= 40:
                            break
                if _charge_count >= 40 and _shop_count >= 38:
                    break
            if _charge_count >= 40 and _shop_count >= 38:
                break
        if _charge_count >= 40 and _shop_count >= 38:
            break
    # bus stops''')
p.write_text(s,encoding="utf-8")

p=pathlib.Path("src/arica/city.py"); s=p.read_text(encoding="utf-8")
if "def build_charger" not in s:
    s=s.replace('''def build_bus_stop(b: Builder, poi):''','''def build_charger(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    b.box_i(x, 0.0, z, 8.0, 0.2, 5.0, (0.35, 0.36, 0.40))
    b.box_i(x, 3.2, z, 9.0, 0.25, 6.0, (0.20, 0.55, 0.40))
    for sx in (-2.6, 2.6):
        b.box_i(x + sx, 0.0, z - 1.2, 0.8, 2.4, 0.8, (0.85, 0.88, 0.90))
        b.box_i(x + sx, 1.6, z - 1.2, 0.9, 0.5, 0.9, (0.25, 0.95, 0.55), emissive=0.8)
    b.box_i(x, 2.9, z - 2.6, 4.0, 0.6, 0.12, (0.20, 0.75, 0.45), emissive=0.7)


def build_bus_stop(b: Builder, poi):''')
    s=s.replace('''    "bus_stop": build_bus_stop,''','''    "bus_stop": build_bus_stop,
    "vehicle_charge": build_charger,''')
p.write_text(s,encoding="utf-8")

p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''            "vehicle": "[E] %s · 购车" % best.name,''','''            "vehicle": "[E] %s · 购车" % best.name,
            "vehicle_charge": "[E] %s · 充电 $5" % best.name,''')
s=s.replace('''        elif kind == "vehicle":
            self.screens.open(ui.vehicle_screen(self))
            self.state = "vehicle"''','''        elif kind == "vehicle":
            self.screens.open(ui.vehicle_screen(self))
            self.state = "vehicle"
        elif kind == "vehicle_charge":
            if self.player.money >= 5.0:
                self.player.money -= 5.0
                self.money = self.player.money
                self.toast = "充电完成 · 续航已满（-$5.00）"
            else:
                self.toast = "钱不够（充电 $5）"
            self.toast_timer = 2.4''')
s=s.replace('''"vehicle": (0.95, 0.40, 0.30),''','''"vehicle": (0.95, 0.40, 0.30), "vehicle_charge": (0.25, 0.95, 0.55),''')
p.write_text(s,encoding="utf-8")
print("4.1.0 shops/chargers")
