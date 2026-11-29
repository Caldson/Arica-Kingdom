import pathlib
p=pathlib.Path("src/arica/world.py"); s=p.read_text(encoding="utf-8")
start=s.index("    # 38 vehicle shops + charging stations across the city")
end=s.index("    # bus stops", start)
new='''    # 38 vehicle shops + charging stations across the city
    _veh_occ = []
    _shop_count = 2
    for _sp in (70.0, 50.0, 35.0, 25.0):
        for _road in ROADS:
            _ln = abs(_road.b - _road.a)
            _n = max(3, int(_ln // 45))
            for _i in range(_n):
                if _shop_count >= 38:
                    break
                _t = _road.a + (_i + 0.5) * _ln / _n
                for _side in (-1, 1):
                    _off = _road.width * 0.5 + 7.0
                    if _road.axis == "x":
                        _x, _z = _t, _road.coord + _side * _off
                    else:
                        _x, _z = _road.coord + _side * _off, _t
                    if any((_x - qx) ** 2 + (_z - qz) ** 2 < _sp * _sp for qx, qz in _veh_occ):
                        continue
                    _shop_count += 1
                    _veh_occ.append((_x, _z))
                    out.append(POI("vehicle", f"机动车店·{_shop_count}号", _x, _z, 12, 9, 0, {}))
            if _shop_count >= 38:
                break
        if _shop_count >= 38:
            break
    _charge_count = 0
    for _sp in (30.0, 22.0, 15.0):
        for _road in ROADS:
            _ln = abs(_road.b - _road.a)
            _n = max(3, int(_ln // 35))
            for _i in range(_n):
                if _charge_count >= 40:
                    break
                _t = _road.a + (_i + 0.5) * _ln / _n
                for _side in (-1, 1):
                    _off = _road.width * 0.5 + 3.0
                    if _road.axis == "x":
                        _x, _z = _t, _road.coord + _side * _off
                    else:
                        _x, _z = _road.coord + _side * _off, _t
                    if any((_x - qx) ** 2 + (_z - qz) ** 2 < _sp * _sp for qx, qz in _veh_occ):
                        continue
                    _charge_count += 1
                    _veh_occ.append((_x, _z))
                    out.append(POI("vehicle_charge", f"机动车充电站·{_charge_count}号", _x, _z, 6, 4, 0, {}))
            if _charge_count >= 40:
                break
        if _charge_count >= 40:
            break
'''
s=s[:start]+new+s[end:]
p.write_text(s,encoding="utf-8")
print("regenerated")
