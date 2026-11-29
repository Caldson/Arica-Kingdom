# -*- coding: utf-8 -*-
"""1.0.0: 80 inner-city recycling points, free map zoom/pan, vehicle shop,
top-up screen, phone item with apps, distinct recycle marker colour."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
W = ROOT / "src" / "arica" / "world.py"
CITY = ROOT / "src" / "arica" / "city.py"
APP = ROOT / "src" / "arica" / "app.py"
UI = ROOT / "src" / "arica" / "ui.py"
ACT = ROOT / "src" / "arica" / "actors.py"

# ---------------- world: small recycle points + vehicle shops + phone goods
src = W.read_text(encoding="utf-8")
src = src.replace('''    # recycling stations
    _rec = [("东", 1709, 0, "E"), ("西", -1709, 0, "W"), ("北", 0, 1709, "N"), ("南", 0, -1709, "S")]
    for tag, rx, rz, rd in _rec:
        out.append(POI("recycle", f"废品回收站·{tag}", rx, rz, 44, 36, 0, {"dir": rd}))''','''    # four large yards on the map edge
    _rec = [("东", 1709, 0, "E"), ("西", -1709, 0, "W"), ("北", 0, 1709, "N"), ("南", 0, -1709, "S")]
    for tag, rx, rz, rd in _rec:
        out.append(POI("recycle", f"废品回收站·{tag}", rx, rz, 44, 36, 0, {"dir": rd}))
    # 80 small inner-city recycling points along the road network
    occupied = [(p.x, p.z) for p in out]
    _count = 0
    for _sp in (34.0, 28.0, 22.0, 16.0):
        for _road in ROADS:
            if _count >= 80:
                break
            _len = abs(_road.b - _road.a)
            _n = max(2, int(_len // 42))
            for _i in range(_n):
                if _count >= 80:
                    break
                _t = _road.a + (_i + 0.5) * _len / _n
                for _side in (-1, 1):
                    _off = _road.width * 0.5 + 1.0
                    if _road.axis == "x":
                        _x, _z = _t, _road.coord + _side * _off
                    else:
                        _x, _z = _road.coord + _side * _off, _t
                    if all((_x - px) ** 2 + (_z - pz) ** 2 >= _sp * _sp for px, pz in occupied):
                        _count += 1
                        occupied.append((_x, _z))
                        out.append(POI("recycle", f"废品回收点·{_count}", _x, _z, 7, 5, 0,
                                       {"small": True}))
                        break
            if _count >= 80:
                break
        if _count >= 80:
            break
    # vehicle shops
    out.append(POI("vehicle", "东河机动车店", 96, -4, 12, 9, 0, {}))
    out.append(POI("vehicle", "三奇机动车店", -72, 22, 12, 9, 0, {}))''')
# phone goods in a couple of shops
src = src.replace('''SHOPS = [ShopDef''', '''SHOPS_HEAD = True
SHOPS = [ShopDef''')
if "SHOPS[0].goods.append" not in src:
    src = src.replace('''# ------------------------------------------------------------------ bikes ----''',
'''SHOPS[0].goods.append(("手机", 100.0, 0, "phone"))
SHOPS[2].goods.append(("手机", 100.0, 0, "phone"))

# ------------------------------------------------------------------ bikes ----''')
W.write_text(src, encoding="utf-8")

# ---------------- city: small kiosk + vehicle shop
src = CITY.read_text(encoding="utf-8")
src = src.replace('''def build_vehicle_shop''', '''def build_vehicle_shop''') if "def build_vehicle_shop" in src else src
if "def build_vehicle_shop" not in src:
    src = src.replace('''def build_recycle(b: Builder, poi):''', '''def build_vehicle_shop(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    b.box_i(x, 0.0, z, 26.0, 5.6, 20.0, (0.86, 0.86, 0.88))
    b.box_i(x, 5.6, z, 27.0, 0.6, 21.0, (0.30, 0.32, 0.36))
    b.box_i(x, 3.1, z - 10.2, 22.0, 1.2, 0.3, (0.95, 0.72, 0.25), emissive=0.7)
    b.box_i(x, 0.0, z - 10.0, 20.0, 3.0, 0.2, (0.30, 0.45, 0.60), emissive=0.25)
    for dx in (-9.0, -3.0, 3.0, 9.0):
        b.box_i(x + dx, 0.0, z - 12.0, 3.4, 0.9, 1.6, (0.25, 0.55, 0.90), emissive=0.35)
        b.box_i(x + dx, 0.9, z - 12.0, 3.0, 0.10, 0.5, (0.20, 0.20, 0.22))
    b.box_i(x, 4.2, z + 4.0, 6.0, 1.0, 0.2, (0.95, 0.95, 0.95), emissive=0.6)


def build_recycle(b: Builder, poi):''')
src = src.replace('''    "bike": build_bike,''', '''    "bike": build_bike,
    "vehicle": build_vehicle_shop,''')
# small recycling kiosk branch at the top of build_recycle
src = src.replace('''def build_recycle(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)''', '''def build_recycle(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    if poi.data.get("small"):
        b.box_i(x, 0.0, z, 6.0, 0.9, 2.5, (0.28, 0.55, 0.34))
        b.box_i(x, 0.9, z - 1.0, 5.6, 1.6, 0.2, (0.92, 0.92, 0.88), emissive=0.45)
        b.box_i(x - 2.4, 0.0, z + 1.1, 0.9, 0.85, 0.9, (0.20, 0.45, 0.28))
        b.box_i(x + 2.4, 0.0, z + 1.1, 0.9, 0.85, 0.9, (0.20, 0.45, 0.28))
        b.box_i(x, 1.9, z, 5.0, 0.5, 0.11, (0.20, 0.65, 0.35), emissive=0.7)
        return''')
CITY.write_text(src, encoding="utf-8")

# ---------------- actors: vehicle speed override
src = ACT.read_text(encoding="utf-8")
src = src.replace('''def move_player(player: Player, dt, forward, strafe, sprint, jump, colliders):
    speed = player.speed_run if sprint else player.speed_walk''','''def move_player(player: Player, dt, forward, strafe, sprint, jump, colliders):
    speed = player.speed_run if sprint else player.speed_walk
    v = getattr(player, "vehicle_speed", 0.0) or 0.0
    if v > 0:
        speed = v''')
ACT.write_text(src, encoding="utf-8")
print("world/city/actors patched for 1.0.0")
