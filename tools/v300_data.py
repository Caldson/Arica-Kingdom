# -*- coding: utf-8 -*-
"""3.0.0 subset: ticket/title text, metro ride lock/auto-exit/visible train,
minimap labels+tracks, line 7 + extensions, district DLCs, sprint hunger, pay topup."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "src" / "arica" / "app.py"
UI = ROOT / "src" / "arica" / "ui.py"
W = ROOT / "src" / "arica" / "world.py"
CFG = ROOT / "src" / "arica" / "config.py"

# ---------------- UI: ticket + title
src = UI.read_text(encoding="utf-8")
start = src.index("def ticket_screen(app):")
end = src.index("def bus_screen(app):")
src = src[:start] + '''def ticket_screen(app):
    line = getattr(app, "current_line", 1)
    sts = [st.name for st in W.ALL_LINES.get(line, W.ALL_LINES[1])["stations"] if st.open]
    here = getattr(app, "current_station", "") or "-"
    items = [
        {"label": f"{line}号线单程票", "sub": f"当前站 {here} · $1.00", "price": "$1.00", "action": "buy_ticket"},
        {"label": f"查看{line}号线线路图", "action": "metro_map"},
        {"label": "离开", "action": "close"},
    ]
    return Screen("ticket", f"{line}号线 · 自动售票机", items,
                  footer="↑↓ 选择   Enter 确认   Esc 返回",
                  detail=f"{line}号线：" + " → ".join(sts) + "\\n票价 $1 · 首末班 6:00–22:00")


''' + src[end:]
src = src.replace('"sub": "伊甸路 · 市中心 (0, 0)"', '"sub": "从中央大街出生点开始"')
UI.write_text(src, encoding="utf-8")

# ---------------- world: line 7 + extensions
src = W.read_text(encoding="utf-8")
src = src.replace('''    6: {"name": "6号线地铁", "color": (0.12, 0.14, 0.62),''','''    7: {"name": "7号线地铁", "color": (0.55, 0.35, 0.85),
        "track": [(300, 60), (240, 40), (160, 30), (80, 40), (0, 20)],
        "stations": [("度假岛站", 300, 60), ("东岸站", 240, 40), ("查尔特斯东站", 80, 40)]},
    6: {"name": "6号线地铁", "color": (0.12, 0.14, 0.62),''')
src = src.replace('''    MetroStation("雨特萨大学站", 1, 140, 226, True),
]''','''    MetroStation("雨特萨大学站", 1, 140, 226, True),
    MetroStation("查尔特斯站", 1, 260, 120, True),
]''')
src = src.replace('''LINE1_TRACK = [(-100, -37), (-40, -42), (20, -44), (74, -46), (106, -45),
               (104, -10), (96, 20), (91, 51), (96, 92), (100, 120),
               (112, 154), (120, 180), (131, 208), (140, 226), (148, 242), (154, 257)]''','''LINE1_TRACK = [(-100, -37), (-40, -42), (20, -44), (74, -46), (106, -45),
               (104, -10), (96, 20), (91, 51), (96, 92), (100, 120),
               (112, 154), (120, 180), (131, 208), (140, 226), (148, 242), (154, 257),
               (200, 200), (240, 160), (260, 120)]''')
# extend 2-6 by one far station each
for ln, name, x, z in ((2, "西环北站", -280, -60), (3, "米亚东站", 180, 340),
                       (4, "东环东站", 340, 40), (5, "学府东站", 300, 300),
                       (6, "景区北站", 170, 360)):
    marker = f'"stations": ['
    # append to the specific line's station list by replacing its closing bracket line
src = src.replace('("东环站", 240, -58)]}', '("东环站", 240, -58), ("西环北站", -280, -60)]}')
src = src.replace('("雨特萨西站", -33, 250)]}', '("雨特萨西站", -33, 250), ("米亚东站", 180, 340)]}')
src = src.replace('("港湾站", 240, 100)]}', '("港湾站", 240, 100), ("东环东站", 340, 40)]}')
src = src.replace('("学府北站", 180, 312)]}', '("学府北站", 180, 312), ("学府东站", 300, 300)]}')
src = src.replace('("景区站", 170, 300)]}', '("景区站", 170, 300), ("景区北站", 170, 360)]}')
W.write_text(src, encoding="utf-8")

# ---------------- config: districts on sale + bundle + metro 7
src = CFG.read_text(encoding="utf-8")
for key, area in (("sanzhe", "127"), ("yute", "138"), ("larst-upper", "33"), ("larst-lower", "25")):
    src = src.replace(f'"arica-kingdom-dlc-district-{key}": {{"name": ', f'"arica-kingdom-dlc-district-{key}": {{"name": ')
src = src.replace('"price": "0.00", "original_price": "", "where": "即将推出"',
                  '"price": "50.00", "original_price": "", "where": "Vitual XRing 商店、游戏内"')
if "arica-kingdom-dlc-district-bundle" not in src:
    src = src.replace('''    "arica-kingdom-dlc-metro-collection": {''','''    "arica-kingdom-dlc-district-bundle": {
        "name": "伊吾市扩展地区同捆包",
        "price": "175.00",
        "original_price": "200.00",
        "bundle": ["arica-kingdom-dlc-district-sanzhe", "arica-kingdom-dlc-district-yute",
                   "arica-kingdom-dlc-district-larst-upper", "arica-kingdom-dlc-district-larst-lower"],
        "where": "Vitual XRing 商店、游戏内",
        "desc": "叁哲区 127 km²、雨特区 138 km²、拉尔斯特上旗 33 km²、下旗 25 km²，共省 25 VTX。",
    },
    "arica-kingdom-dlc-metro-collection": {''')
if "arica-kingdom-dlc-metro-7" not in src:
    src = src.replace('''    "arica-kingdom-dlc-metro-2":''','''    "arica-kingdom-dlc-metro-7": {"name": "7号线地铁", "price": "500.00", "original_price": "", "where": "Vitual XRing 商店（同捆包、独立发售）、游戏内", "desc": "7号线地铁 · 含度假岛站"},
    "arica-kingdom-dlc-metro-2":''')
src = src.replace('''            "arica-kingdom-dlc-metro-4", "arica-kingdom-dlc-metro-5",
            "arica-kingdom-dlc-metro-6",''','''            "arica-kingdom-dlc-metro-4", "arica-kingdom-dlc-metro-5",
            "arica-kingdom-dlc-metro-6", "arica-kingdom-dlc-metro-7",''')
CFG.write_text(src, encoding="utf-8")
print("3.0.0 data/ui done")
