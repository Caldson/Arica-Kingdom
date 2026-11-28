# -*- coding: utf-8 -*-
"""Rebuild the corrupted anchors/metro/POI section of world.py."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
W = ROOT / "src" / "arica" / "world.py"

REGION = '''# ------------------------------------------------------------------ anchors ---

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
]

# Tracks in map coordinates.  Line 1 runs (-100,-37) -> 三奇 -> 伊甸路 -> (154,257).
LINE1_TRACK = [(-100, -37), (-40, -42), (20, -44), (74, -46), (106, -45),
               (104, -10), (96, 20), (91, 51), (96, 92), (100, 120),
               (112, 154), (120, 180), (131, 208), (140, 226), (148, 242), (154, 257)]

DLC_METRO_LINES = {
    2: {"name": "2号线地铁", "color": (0.20, 0.78, 0.82),
        "track": [(-200, -80), (-100, -70), (0, -62), (100, -60), (200, -62), (280, -50)],
        "stations": [("西环站", -200, -80), ("三奇西站", -60, -68), ("中央站", 0, -62),
                     ("三奇东站", 100, -60), ("东环站", 240, -58)]},
    3: {"name": "3号线地铁", "color": (0.35, 0.85, 0.35),
        "track": [-33, -140, -33, 0, -33, 140, -33, 260, -33, 340,
                  80, 340, 80, 260, 80, 120, 80, 0],
        "stations": [("米亚南站", -33, -120), ("米亚站", -33, -10),
                     ("米亚北站", -33, 130), ("雨特萨西站", -33, 250)]},
    4: {"name": "4号线地铁", "color": (0.92, 0.50, 0.25),
        "track": [300, -60, 300, 60, 300, 180, 300, 280, 240, 280, 240, 180, 240, 40],
        "stations": [("东环南站", 300, -60), ("东环中站", 300, 140),
                     ("东环北站", 300, 280), ("港湾站", 240, 100)]},
    5: {"name": "5号线地铁", "color": (0.93, 0.45, 0.70),
        "track": [-180, 340, -60, 330, 60, 320, 180, 312, 280, 300],
        "stations": [("西湖北站", -180, 340), ("湖畔北站", -60, 330),
                     ("中央北站", 60, 320), ("学府北站", 180, 312)]},
    6: {"name": "6号线地铁", "color": (0.12, 0.14, 0.62),
        "track": [170, -110, 170, -40, 170, 40, 170, 120,
                  190, 160, 190, 220, 170, 280, 170, 330],
        "stations": [("查尔特南站", 170, -110), ("查尔特站", 170, 40),
                     ("查尔特北站", 170, 130), ("景区站", 170, 300)]},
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
    out.append(POI("office", "东河物业", 40, 56, 8, 7, 0, {}))
    # recycling stations
    _rec = [("东", 1709, 0, "E"), ("西", -1709, 0, "W"), ("北", 0, 1709, "N"), ("南", 0, -1709, "S")]
    for tag, rx, rz, rd in _rec:
        out.append(POI("recycle", f"废品回收站·{tag}", rx, rz, 44, 36, 0, {"dir": rd}))
    return out


POIS = _pois()
POI_BY_NAME = {p.name: p for p in POIS}

ACCESS_ROADS = [
    {"axis": "x", "coord": 0, "a": 320, "b": 1709, "width": 8},
    {"axis": "x", "coord": 0, "a": -1709, "b": -240, "width": 8},
    {"axis": "z", "coord": 0, "a": 340, "b": 1709, "width": 8},
    {"axis": "z", "coord": 0, "a": -1709, "b": -140, "width": 8},
]


'''

src = W.read_text(encoding="utf-8")
start = src.index("# ------------------------------------------------------------------ anchors ---")
end = src.index("# ------------------------------------------------------------------ blocks ----")
src = src[:start] + REGION + src[end:]
W.write_text(src, encoding="utf-8")
print("world region rebuilt")
