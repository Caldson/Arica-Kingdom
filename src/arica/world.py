"""Arica Kingdom world data: the 154 km^2 territory of 伊吾市术枯区.

All coordinates in this module are the *map coordinates* from the design
document, in metres.  The 3D world multiplies them by config.WORLD_SCALE.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from .config import WORLD_SCALE, MAP_EXTENT

S = WORLD_SCALE


def W(v: float) -> float:
    return v * S


# ------------------------------------------------------------------ roads ----

@dataclass
class Road:
    name: str
    axis: str      # "x": east-west (constant z); "z": north-south (constant x)
    coord: float   # the fixed coordinate
    a: float       # start along the road
    b: float       # end
    width: float   # map units
    kind: str      # highway / main / street / alley
    lanes: int


ROADS = [
    Road("北环快速路", "x", -110, -240, 320, 10, "highway", 6),
    Road("三奇大道", "x", -60, -240, 320, 8, "main", 4),
    Road("米亚巷", "x", -12, -120, 160, 5, "street", 2),
    Road("伊甸路", "x", 0, -240, 320, 9, "main", 4),
    Road("东河街", "x", 37, -120, 160, 5, "street", 2),
    Road("五区大道", "x", 75, -240, 320, 8, "main", 4),
    Road("查尔特大道", "x", 120, -240, 320, 8, "main", 4),
    Road("北海道路", "x", 190, -120, 260, 6, "street", 2),
    Road("雨特萨路", "x", 260, 40, 320, 8, "main", 4),
    Road("湖畔街", "x", 330, -240, 320, 6, "street", 2),
    Road("西环路", "z", -240, -140, 340, 8, "main", 4),
    Road("湖畔路", "z", -120, -140, 340, 6, "street", 2),
    Road("银杏路", "z", -75, -140, 340, 6, "street", 2),
    Road("米亚街", "z", -33, -140, 340, 6, "street", 2),
    Road("中央大街", "z", 0, -140, 340, 10, "main", 6),
    Road("东河路", "z", 33, -140, 340, 6, "street", 2),
    Road("站前街", "z", 70, -140, 340, 6, "street", 2),
    Road("三奇街", "z", 105, -140, 340, 6, "street", 2),
    Road("学府大道", "z", 140, -140, 340, 8, "main", 4),
    Road("查尔特街", "z", 170, -140, 340, 6, "street", 2),
    Road("东环路", "z", 300, -140, 340, 8, "main", 4),
    Road("港湾路", "z", 240, -140, 340, 6, "street", 2),
]

assert len(ROADS) == 22


# ------------------------------------------------------------------ shops ----

@dataclass
class ShopDef:
    name: str
    kind: str
    x: float
    z: float
    w: float = 9.0
    d: float = 8.0
    yaw: float = 0.0
    supermarket: bool = False
    colors: tuple = (0.86, 0.78, 0.66)
    goods: list = field(default_factory=list)


GOODS = {
    "便利店": [("矿泉水", 2.0, 4, "drink"), ("面包", 3.0, 10, "food"), ("能量饮料", 5.0, 8, "drink")],
    "超市": [("苹果", 4.0, 6, "food"), ("便当", 8.0, 26, "food"), ("牛奶", 3.0, 8, "drink"), ("薯片", 4.0, 6, "food")],
    "咖啡店": [("美式咖啡", 5.0, 4, "drink"), ("拿铁", 7.0, 6, "drink"), ("可颂", 6.0, 14, "food")],
    "快餐店": [("汉堡", 7.0, 28, "food"), ("薯条", 4.0, 12, "food"), ("可乐", 3.0, 4, "drink")],
    "药店": [("急救包", 25.0, 0, "heal40"), ("维生素", 12.0, 4, "heal15")],
    "服装店": [("T恤", 20.0, 0, "cosmetic"), ("外套", 60.0, 0, "cosmetic")],
    "电子产品店": [("手机", 199.0, 0, "cosmetic"), ("耳机", 49.0, 0, "cosmetic")],
    "书店": [("杂志", 8.0, 0, "read"), ("小说", 15.0, 2, "read")],
    "面包店": [("面包", 5.0, 12, "food"), ("蛋糕", 9.0, 18, "food")],
    "花店": [("鲜花", 15.0, 0, "gift")],
    "理发店": [("理发", 20.0, 0, "service")],
    "五金店": [("手电筒", 15.0, 0, "tool")],
    "珠宝店": [("项链", 300.0, 0, "luxury")],
    "玩具店": [("玩具", 12.0, 0, "gift")],
    "运动用品": [("跑鞋", 45.0, 0, "speed")],
    "唱片店": [("唱片", 18.0, 0, "gift")],
    "生鲜店": [("水果", 5.0, 8, "food"), ("蔬菜", 3.0, 10, "food")],
    "百货": [("雨伞", 18.0, 0, "tool"), ("保温杯", 25.0, 0, "tool")],
}

SHOP_SPECS = [
    ("米亚商店", "便利店", 33, -12, 9, 8, 0, (0.90, 0.62, 0.35)),
    ("晨光便利店", "便利店", 18, 6, 8, 7, 0, (0.55, 0.78, 0.72)),
    ("老陈超市", "超市", -48, 6, 13, 11, 0, (0.86, 0.72, 0.52)),
    ("蓝湾咖啡", "咖啡店", 58, -6, 8, 7, 0, (0.36, 0.55, 0.75)),
    ("好邻居生鲜", "生鲜店", 88, 6, 12, 10, 0, (0.62, 0.80, 0.50)),
    ("南城面馆", "快餐店", 118, -8, 8, 7, 0, (0.85, 0.44, 0.36)),
    ("梧桐书店", "书店", 148, 50, 9, 9, 0, (0.70, 0.60, 0.45)),
    ("小满面包房", "面包店", 12, 42, 8, 7, 0, (0.92, 0.80, 0.58)),
    ("三奇药房", "药店", 96, -30, 8, 7, 0, (0.55, 0.85, 0.78)),
    ("伊甸花店", "花店", 62, 20, 7, 6, 0, (0.90, 0.55, 0.65)),
    ("转角理发", "理发店", -18, 24, 7, 7, 0, (0.45, 0.50, 0.62)),
    ("五金老李", "五金店", 26, -24, 7, 6, 0, (0.55, 0.55, 0.50)),
    ("星光电子", "电子产品店", 52, -30, 9, 8, 0, (0.30, 0.42, 0.62)),
    ("潮流衣橱", "服装店", 80, 30, 9, 8, 0, (0.78, 0.50, 0.78)),
    ("甜甜玩具", "玩具店", 110, 30, 7, 7, 0, (0.95, 0.72, 0.40)),
    ("运动前线", "运动用品", 6, -35, 9, 8, 0, (0.35, 0.62, 0.85)),
    ("黑胶唱片", "唱片店", 135, 12, 7, 7, 0, (0.45, 0.35, 0.55)),
    ("中央商场", "百货", 4, 60, 16, 14, 0, (0.82, 0.78, 0.70)),
    ("东河超市", "超市", 48, 44, 13, 11, 0, (0.72, 0.84, 0.66)),
    ("北海便利店", "便利店", 76, 100, 8, 7, 0, (0.90, 0.70, 0.45)),
    ("学府咖啡", "咖啡店", 132, 86, 8, 7, 0, (0.45, 0.62, 0.55)),
    ("湖畔超市", "超市", -96, 92, 13, 11, 0, (0.70, 0.76, 0.86)),
    ("查尔特百货", "百货", 160, 76, 15, 13, 0, (0.85, 0.58, 0.52)),
    ("七号仓库", "便利店", 178, 28, 8, 7, 0, (0.55, 0.55, 0.60)),
    ("四季生鲜", "生鲜店", 120, 54, 12, 10, 0, (0.58, 0.80, 0.56)),
    ("夜猫便利店", "便利店", 92, -44, 7, 6, 0, (0.35, 0.38, 0.50)),
    ("港湾海鲜", "快餐店", 232, 52, 9, 8, 0, (0.40, 0.66, 0.80)),
    ("雨特萨书店", "书店", 146, 242, 9, 9, 0, (0.72, 0.64, 0.50)),
    ("银河电玩", "电子产品店", 108, 132, 9, 8, 0, (0.35, 0.40, 0.70)),
    ("暖阳烘焙", "面包店", 66, 128, 8, 7, 0, (0.92, 0.74, 0.50)),
    ("清风茶室", "咖啡店", -60, 66, 8, 7, 0, (0.60, 0.74, 0.64)),
    ("山城火锅", "快餐店", 24, 92, 10, 9, 0, (0.80, 0.38, 0.32)),
    ("拾光摄影", "电子产品店", 152, 150, 8, 7, 0, (0.48, 0.48, 0.56)),
]

SUPERMARKETS = {"老陈超市", "好邻居生鲜", "东河超市", "湖畔超市", "查尔特百货", "四季生鲜", "中央商场"}

SHOPS_HEAD = True
SHOPS = [ShopDef(n, k, x, z, w, d, yaw, n in SUPERMARKETS, c, GOODS[k]) for (n, k, x, z, w, d, yaw, c) in SHOP_SPECS]
assert len(SHOPS) == 33
assert len([s for s in SHOPS if s.supermarket]) == 7


SHOPS[0].goods.append(("手机", 100.0, 0, "phone"))
SHOPS[2].goods.append(("手机", 100.0, 0, "phone"))

# every shop stocks the same catalogue (1.2.0)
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


for _r in ROADS:
    _r.width = round(_r.width * 0.78, 2)
NARROWED_ROADS = True

# ------------------------------------------------------------------ bikes ----

BIKE_STATIONS = [
    ("伊吾市术枯区共享单车1站", -33, 30, "7:25", "19:00"),
    ("伊吾市术枯区共享单车2站", 140, 57, "7:25", "19:15"),
    ("伊吾市术枯区共享单车3站", -177, -26, "6:50", "18:20"),
    ("伊吾市术枯区共享单车4站", 200, -57, "7:50", "19:25"),
    ("伊吾市术枯区共享单车5站", 0, 30, "8:35", "20:00"),
]
_BIKE_SPOTS = [
    (-60, -26), (-40, -6), (-20, 12), (10, 14), (24, -6), (44, 18), (64, -18),
    (84, 18), (94, 48), (114, 66), (130, -18), (150, 22), (164, -6), (186, 12),
    (58, 60), (24, 48), (-24, 48), (-72, 20), (-96, 48), (-132, 12), (-156, 20),
    (60, 98), (100, 108), (132, 116), (166, 108), (-60, 104), (-100, 72),
    (30, 160), (80, 168), (126, 190), (176, 176), (214, 86), (250, 20),
]
_BIKE_HOURS = [
    ("7:00", "19:00"), ("7:20", "19:10"), ("7:40", "19:20"), ("8:00", "19:30"),
    ("7:10", "18:50"), ("8:10", "19:40"), ("7:30", "18:40"), ("6:55", "18:15"),
    ("8:20", "19:50"), ("7:45", "19:05"), ("6:45", "18:05"), ("8:05", "19:35"),
]
for i, (x, z) in enumerate(_BIKE_SPOTS):
    h = _BIKE_HOURS[i % len(_BIKE_HOURS)]
    BIKE_STATIONS.append((f"伊吾市术枯区共享单车{i + 6}站", x, z, h[0], h[1]))
# --- expand to 90 stations, all open 24 h ----------------------------------
def _expand_bike_network():
    spots = [(s[1], s[2]) for s in BIKE_STATIONS]
    occupied = list(spots) + [(s.x, s.z) for s in SHOPS]
    occupied += [(77, -40), (74, -50), (137, -40), (135, -50),
                 (100, 50), (68, 31), (77, 44), (89, 57), (122, 75),
                 (40, 56), (57, 37), (-84, 52), (116, 158), (-146, 118)]

    def free(x, z, dist):
        return all((x - px) ** 2 + (z - pz) ** 2 >= dist * dist for px, pz in occupied)

    extra = []
    for spacing in (26.0, 20.0, 15.0, 11.0):
        for road in ROADS:
            length = abs(road.b - road.a)
            n = max(2, int(length // 55))
            for i in range(n):
                if len(spots) + len(extra) >= 90:
                    break
                t = road.a + (i + 0.5) * length / n
                for side in (-1, 1):
                    off = road.width * 0.5 + 0.7
                    if road.axis == "x":
                        x, z = t, road.coord + side * off
                    else:
                        x, z = road.coord + side * off, t
                    if free(x, z, spacing):
                        extra.append((round(x, 1), round(z, 1)))
                        occupied.append((x, z))
                        break
            if len(spots) + len(extra) >= 90:
                break
        if len(spots) + len(extra) >= 90:
            break
    return extra


for _i, (_x, _z) in enumerate(_expand_bike_network()):
    BIKE_STATIONS.append((f"伊吾市术枯区共享单车{39 + _i}站", _x, _z, "0:00", "24:00"))

BIKE_STATIONS = [(n, x, z, "0:00", "24:00") for (n, x, z, _a, _b) in BIKE_STATIONS]
assert len(BIKE_STATIONS) == 90, len(BIKE_STATIONS)


# ------------------------------------------------------------------ anchors ---

@dataclass
class POI:
    kind: str
    name: str
    x: float
    z: float
    w: float = 20.0
    d: float = 14.0
    yaw: float = 0.0
    data: dict = field(default_factory=dict)


@dataclass
class MetroStation:
    name: str
    line: int
    x: float
    z: float
    open: bool = True
    note: str = ""


LINE1_STATIONS = [
    MetroStation("三奇站", 1, 106, -45, True),
    MetroStation("伊甸路站", 1, 91, 51, True),
    MetroStation("五区站", 1, 100, 120, True),
    MetroStation("北海道站", 1, 120, 180, True),
    MetroStation("雨特萨大学站", 1, 140, 226, True),
    MetroStation("查尔特斯站", 1, 260, 120, True),
]

# Tracks in map coordinates.  Line 1 runs (-100,-37) -> 三奇 -> 伊甸路 -> (154,257).
LINE1_TRACK = [(-100, -37), (-40, -42), (20, -44), (74, -46), (106, -45),
               (104, -10), (96, 20), (91, 51), (96, 92), (100, 120),
               (112, 154), (120, 180), (131, 208), (140, 226), (148, 242), (154, 257),
               (200, 200), (240, 160), (260, 120)]

DLC_METRO_LINES = {
    2: {"name": "2号线地铁", "color": (0.20, 0.78, 0.82),
        "track": [(-200, -80), (-100, -70), (0, -62), (100, -60), (200, -62), (280, -50)],
        "stations": [("西环站", -200, -80), ("三奇西站", -60, -68), ("中央站", 0, -62),
                     ("三奇东站", 100, -60), ("东环站", 240, -58), ("西环北站", -280, -60), ("叁哲区站", 316, 0)]},
    3: {"name": "3号线地铁", "color": (0.35, 0.85, 0.35),
        "track": [-33, -140, -33, 0, -33, 140, -33, 260, -33, 340,
                  80, 340, 80, 260, 80, 120, 80, 0],
        "stations": [("米亚南站", -33, -120), ("米亚站", -33, -10),
                     ("米亚北站", -33, 130), ("雨特萨西站", -33, 250), ("米亚东站", 180, 340), ("雨特区站", -316, 0)]},
    4: {"name": "4号线地铁", "color": (0.92, 0.50, 0.25),
        "track": [300, -60, 300, 60, 300, 180, 300, 280, 240, 280, 240, 180, 240, 40],
        "stations": [("东环南站", 300, -60), ("东环中站", 300, 140),
                     ("东环北站", 300, 280), ("港湾站", 240, 100), ("东环东站", 340, 40), ("拉尔斯特上旗站", 0, 316)]},
    5: {"name": "5号线地铁", "color": (0.93, 0.45, 0.70),
        "track": [-180, 340, -60, 330, 60, 320, 180, 312, 280, 300],
        "stations": [("西湖北站", -180, 340), ("湖畔北站", -60, 330),
                     ("中央北站", 60, 320), ("学府北站", 180, 312), ("学府东站", 300, 300), ("拉尔斯特下旗站", 0, -316)]},
    7: {"name": "7号线地铁", "color": (0.55, 0.35, 0.85),
        "track": [(300, 60), (240, 40), (160, 30), (80, 40), (0, 20)],
        "stations": [("度假岛站", 300, 60), ("东岸站", 240, 40), ("查尔特斯东站", 80, 40)]},
    6: {"name": "6号线地铁", "color": (0.12, 0.14, 0.62),
        "track": [170, -110, 170, -40, 170, 40, 170, 120,
                  190, 160, 190, 220, 170, 280, 170, 330],
        "stations": [("查尔特南站", 170, -110), ("查尔特站", 170, 40),
                     ("查尔特北站", 170, 130), ("景区站", 170, 300), ("景区北站", 170, 360), ("拉尔斯特东站", 300, 40)]},
}

LINE_COLORS = {1: (0.86, 0.17, 0.13)}
for _ln, _info in DLC_METRO_LINES.items():
    LINE_COLORS[_ln] = _info["color"]

ALL_LINES = {
    1: {"color": LINE_COLORS[1], "stations": LINE1_STATIONS, "track": LINE1_TRACK},
}
for _ln, _info in DLC_METRO_LINES.items():
    ALL_LINES[_ln] = {
        "color": _info["color"],
        "track": _info["track"],
        "stations": [MetroStation(n, _ln, x, z, True) for (n, x, z) in _info["stations"]],
    }


# transfer hubs: same station served by multiple lines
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


# 3.4.0: re-pave lines 2-6 with evenly spaced stations along the full track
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


def _pois() -> list:
    out = []
    for shop in SHOPS:
        out.append(POI("shop", shop.name, shop.x, shop.z, max(shop.w, 8), max(shop.d, 8), shop.yaw,
                       {"shop": shop}))
    for name, x, z, a, b in BIKE_STATIONS:
        out.append(POI("bike", name, x, z, 5, 2, 0, {"open": a, "close": b}))
    # line 1 entrances
    sq = [("A", 77, -40), ("B", 74, -50), ("C", 137, -40), ("D", 135, -50)]
    ed = [("A", 100, 50), ("B", 68, 31), ("C", 77, 44), ("D", 89, 57), ("E", 122, 75)]
    for tag, x, z in sq:
        out.append(POI("metro_entrance", f"三奇站 1号线 {tag}口", x, z, 9, 6, 0,
                       {"station": "三奇站", "line": 1, "exit": tag}))
    for tag, x, z in ed:
        out.append(POI("metro_entrance", f"伊甸路站 1号线 {tag}口", x, z, 9, 6, 0,
                       {"station": "伊甸路站", "line": 1, "exit": tag}))
    for _st in LINE1_STATIONS[2:]:
        for _tag, _dx in (("A", -7), ("B", 7)):
            out.append(POI("metro_entrance", f"{_st.name} 1号线 {_tag}口",
                           _st.x + _dx, _st.z, 9, 6, 0,
                           {"station": _st.name, "line": 1, "exit": _tag}))
    for _ln, _info in DLC_METRO_LINES.items():
        for _st in ALL_LINES[_ln]["stations"]:
            for _tag, _dx in (("A", -7), ("B", 7)):
                out.append(POI("metro_entrance", f"{_st.name} {_ln}号线 {_tag}口",
                               _st.x + _dx, _st.z, 9, 6, 0,
                               {"station": _st.name, "line": _ln, "exit": _tag}))
    # residential compounds
    out.append(POI("compound", "东河小区", 57, 37, 46, 40, 0, {"home": True, "office": True}))
    out.append(POI("compound", "梧桐苑", -84, 52, 42, 36, 0, {"home": False}))
    out.append(POI("compound", "樱花里", 116, 158, 40, 36, 0, {"home": False}))
    out.append(POI("compound", "湖畔家园", -146, 118, 42, 38, 0, {"home": False}))
    # parks
    out.append(POI("park", "中央公园", -40, 86, 52, 44, 0, {}))
    out.append(POI("park", "东河公园", 92, 84, 40, 34, 0, {}))
    out.append(POI("park", "湿地公园", 250, 210, 70, 60, 0, {}))
    # plaza
    out.append(POI("plaza", "查尔特广场", 196, 120, 64, 52, 0, {"mall": True}))
    # scenic area
    out.append(POI("scenic", "北海道3级保护景区", 196, 268, 150, 120, 0, {"lake": True}))
    # university
    out.append(POI("university", "雨特萨大学", 138, 240, 110, 90, 0, {}))
    # primary schools
    out.append(POI("school", "伊甸路第一小学", -96, 128, 60, 46, 0, {}))
    out.append(POI("school", "三奇第二小学", 178, 62, 56, 44, 0, {}))
    # recruitment offices
    out.append(POI("recruitment", "超市宣传员招募处·中央", 8, 66, 6, 5, 0, {}))
    out.append(POI("recruitment", "超市宣传员招募处·东河", 52, 50, 6, 5, 0, {}))
    out.append(POI("recruitment", "超市宣传员招募处·三奇", 152, 68, 6, 5, 0, {}))
    out.append(POI("recruitment", "超市宣传员招募处·湖畔", -100, 86, 6, 5, 0, {}))
    out.append(POI("recruitment", "超市宣传员招募处·学府", 136, 92, 6, 5, 0, {}))
    out.append(POI("recruitment", "超市宣传员招募处·港湾", 236, 58, 6, 5, 0, {}))
    out.append(POI("recruitment", "超市宣传员招募处·雨特萨", 150, 236, 6, 5, 0, {}))
    # property office
    out.append(POI("office", "东河物业·伊甸路", 57, 9, 8, 7, 0, {}))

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
    # district gates (DLC)
    for _key, _nm, _gx, _gz in (("sanzhe", "叁哲区入口", 316, 0),
                                ("yute", "雨特区入口", -316, 0),
                                ("larst-upper", "拉尔斯特上旗入口", 0, 316),
                                ("larst-lower", "拉尔斯特下旗入口", 0, -316)):
        out.append(POI("district_gate", _nm, _gx, _gz, 10, 8, 0, {"district": _key}))
    out.append(POI("checkpoint", "公安检查站·东", 296, 0, 12, 8, 0, {}))
    out.append(POI("checkpoint", "公安检查站·北", 0, 296, 12, 8, 0, {}))
    for _i, (_x4, _z4) in enumerate(((120, -80), (-120, 60), (60, 160), (-60, -160))):
        out.append(POI("4s", f"4S店·{'ABCD'[_i]}", _x4, _z4, 14, 10, 0, {}))
    # resort island dock (visible before buying the DLC)
    out.append(POI("resort_dock", "APRICTRA 度假岛码头", 300, 60, 14, 10, 0, {}))
    # 38 vehicle shops + charging stations across the city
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
    # bus stops
    for _nm, _bx, _bz in BUS_STOPS:
        out.append(POI("bus_stop", _nm, _bx, _bz, 6, 3, 0, {}))
    # vehicle shops
    out.append(POI("vehicle", "东河自行车·电动车店", 96, -4, 12, 9, 0, {}))
    out.append(POI("vehicle", "三奇自行车·电动车店", -72, 22, 12, 9, 0, {}))
    # ---- deconflict: keep small street furniture out of big landmarks --------
    _compounds = [p for p in out if p.kind == "compound"]
    _big = [p for p in out if p.kind in ("shop", "office", "vehicle", "university",
                                          "school", "plaza", "scenic")]
    _small = [p for p in out if p.kind in ("metro_entrance", "bus_stop", "bike")
              or (p.kind == "recycle" and p.data.get("small"))]
    for _pass in range(3):
        for p in _small:
            for c in _compounds:
                if abs(p.x - c.x) <= c.w * 0.5 + 3 and abs(p.z - c.z) <= c.d * 0.5 + 3:
                    p.z = c.z - c.d * 0.5 - 8.0
                    p.x = max(c.x - c.w * 0.5 + 4.0, min(c.x + c.w * 0.5 - 4.0, p.x))
            for b in _big:
                if abs(p.x - b.x) < b.w * 0.5 + 4 and abs(p.z - b.z) < b.d * 0.5 + 4:
                    dx, dz = p.x - b.x, p.z - b.z
                    if abs(dx) >= abs(dz):
                        p.x = b.x + (1 if dx >= 0 else -1) * (b.w * 0.5 + 5)
                    else:
                        p.z = b.z + (1 if dz >= 0 else -1) * (b.d * 0.5 + 5)
    return out


POIS = _pois()
POI_BY_NAME = {p.name: p for p in POIS}

ACCESS_ROADS = []


# ------------------------------------------------------------------ blocks ----

X_ROADS = sorted((r for r in ROADS if r.axis == "z"), key=lambda r: r.coord)
Z_ROADS = sorted((r for r in ROADS if r.axis == "x"), key=lambda r: r.coord)


@dataclass
class Block:
    x0: float
    x1: float
    z0: float
    z1: float
    block_id: int

    @property
    def cx(self):
        return (self.x0 + self.x1) * 0.5

    @property
    def cz(self):
        return (self.z0 + self.z1) * 0.5

    @property
    def w(self):
        return self.x1 - self.x0

    @property
    def d(self):
        return self.z1 - self.z0


def build_blocks() -> list:
    xs = []
    for r in X_ROADS:
        xs.append((r.coord - r.width * 0.5, r.coord + r.width * 0.5))
    zs = []
    for r in Z_ROADS:
        zs.append((r.coord - r.width * 0.5, r.coord + r.width * 0.5))
    # also outer boundaries
    xs.sort()
    zs.sort()
    blocks = []
    bid = 0
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            x0, x1 = xs[i][1], xs[i + 1][0]
            z0, z1 = zs[j][1], zs[j + 1][0]
            if x1 - x0 < 8 or z1 - z0 < 8:
                continue
            blocks.append(Block(x0, x1, z0, z1, bid))
            bid += 1
    return blocks


BLOCKS = build_blocks()


def road_at(x, z, margin=0.0):
    for r in ROADS:
        if r.axis == "x":
            if r.a - margin <= x <= r.b + margin and abs(z - r.coord) <= r.width * 0.5 + margin:
                return r
        else:
            if r.a - margin <= z <= r.b + margin and abs(x - r.coord) <= r.width * 0.5 + margin:
                return r
    return None


def district_at(x, z) -> str:
    if -130 <= x <= 180 and -70 <= z <= 130:
        return "downtown"
    if 80 <= x <= 210 and 180 <= z <= 330:
        return "university"
    if 120 <= x <= 285 and 190 <= z <= 330:
        return "scenic"
    if -220 <= x <= -40 and 60 <= z <= 170:
        return "suburb"
    if abs(x) > 260 or z < -120 or z > 340:
        return "outskirts"
    return "midtown"


def zone_density(x, z) -> float:
    d = math.dist((x, z), (30, 20))
    if d < 110:
        return 1.0
    if d < 220:
        return 0.72
    if d < 400:
        return 0.45
    return 0.22


PALETTE = [
    (0.93, 0.86, 0.74), (0.97, 0.78, 0.66), (0.74, 0.88, 0.84),
    (0.86, 0.80, 0.92), (0.98, 0.90, 0.62), (0.72, 0.82, 0.94),
    (0.90, 0.74, 0.78), (0.80, 0.86, 0.70), (0.95, 0.82, 0.55),
    (0.62, 0.74, 0.86), (0.88, 0.70, 0.55), (0.70, 0.70, 0.74),
]


def poi_at(x, z, pad=0.0) -> POI | None:
    for p in POIS:
        hw, hd = p.w * 0.5 + pad, p.d * 0.5 + pad
        if abs(x - p.x) <= hw and abs(z - p.z) <= hd:
            return p
    return None
