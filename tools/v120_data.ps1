import pathlib
# fix weird expression in traffic
p = pathlib.Path("src/arica/traffic.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            self._add(m @ sc(4.2, 0.9, 1.8) @ tx(0, 0.55, 0)[:0] if False else
                      m @ tx(0, 0.55, 0) @ sc(4.2, 0.9, 1.8), car.color)''','''            self._add(m @ tx(0, 0.55, 0) @ sc(4.2, 0.9, 1.8), car.color)''')
p.write_text(s, encoding="utf-8")

# world: unified goods + bus stops
p = pathlib.Path("src/arica/world.py")
s = p.read_text(encoding="utf-8")
if "STANDARD_GOODS" not in s:
    s = s.replace('''# ------------------------------------------------------------------ bikes ----''','''# every shop stocks the same catalogue (1.2.0)
STANDARD_GOODS = [
    ("矿泉水", 2.0, 2, "drink"),
    ("面包", 3.0, 10, "food"),
    ("能量饮料", 5.0, 4, "drink"),
    ("苹果", 2.0, 8, "food"),
    ("牛肉面", 6.0, 18, "food"),
    ("手电筒", 8.0, 0, "tool"),
    ("鲜花", 10.0, 0, "gift"),
    ("手机", 100.0, 0, "phone"),
]
for _shop in SHOPS:
    _shop.goods = list(STANDARD_GOODS)

BUS_STOPS = [
    ("伊甸路·市中心站", 8, 2), ("中央公园站", -40, 18), ("东河小区站", 52, 12),
    ("三奇站北站", 96, -26), ("伊甸路站东站", 104, 44), ("五区站公交站", 96, 112),
    ("北海道景区站", 150, 128), ("大学城站", 132, 210), ("湖畔家园站", -140, 96),
    ("东环站公交站", 220, -20),
]


# ------------------------------------------------------------------ bikes ----''')
s = s.replace('''    # vehicle shops''','''    # bus stops
    for _nm, _bx, _bz in BUS_STOPS:
        out.append(POI("bus_stop", _nm, _bx, _bz, 6, 3, 0, {}))
    # vehicle shops''')
p.write_text(s, encoding="utf-8")

# city: bus stop shelter + vehicle builder already
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
if "def build_bus_stop" not in s:
    s = s.replace('''def build_recycle(b: Builder, poi):''','''def build_bus_stop(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    b.box_i(x, 0.0, z, 7.0, 0.25, 3.0, (0.55, 0.56, 0.58))
    b.box_i(x, 2.6, z, 7.4, 0.2, 3.4, (0.20, 0.45, 0.75))
    for sx in (-3.4, 3.4):
        b.box_i(x + sx, 0.0, z + 1.3, 0.16, 2.6, 0.16, (0.7, 0.72, 0.75))
    b.box_i(x, 0.55, z + 0.8, 5.0, 0.16, 0.9, (0.45, 0.33, 0.22))
    b.box_i(x, 2.2, z - 1.4, 4.6, 0.9, 0.12, (0.10, 0.55, 0.90), emissive=0.7)
    b.box_i(x, 0.9, z - 1.4, 0.14, 1.6, 0.14, (0.75, 0.78, 0.8))


def build_recycle(b: Builder, poi):''')
s = s.replace('''    "vehicle": build_vehicle_shop,''','''    "vehicle": build_vehicle_shop,
    "bus_stop": build_bus_stop,''')
p.write_text(s, encoding="utf-8")
print("world/city traffic data done")
