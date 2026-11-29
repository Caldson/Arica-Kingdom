# -*- coding: utf-8 -*-
"""2.0.0: APRICTRA resort island, 50 hotels, phone app, district DLC stubs, capital."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CFG = ROOT / "src" / "arica" / "config.py"
W = ROOT / "src" / "arica" / "world.py"
CITY = ROOT / "src" / "arica" / "city.py"
INT = ROOT / "src" / "arica" / "interiors.py"
UI = ROOT / "src" / "arica" / "ui.py"

# ---------------- config: resort 750 + coming-soon districts
src = CFG.read_text(encoding="utf-8")
src = src.replace('''        "name": "度假岛",
        "price": "1000.00",
        "original_price": "",
        "where": "无",
        "desc": "度假岛地图（沙滩、酒店、码头，暂未上架）",''','''        "name": "APRICTRA 度假岛",
        "price": "750.00",
        "original_price": "1000.00",
        "where": "Vitual XRing 商店、游戏内",
        "desc": "5 km² 度假岛：沙滩、50 家酒店、泳池、码头；手机 APP 购票 $30，酒店 $75/天。",''')
if "arica-kingdom-dlc-district-sanzhe" not in src:
    src = src.replace('''}

# Items whose "where" is "无"''','''    "arica-kingdom-dlc-district-sanzhe": {"name": "伊吾市叁哲区 [即将推出]", "price": "0.00", "original_price": "", "where": "即将推出", "desc": "伊吾市叁哲区 · 即将推出"},
    "arica-kingdom-dlc-district-yute": {"name": "伊吾市雨特区 [即将推出]", "price": "0.00", "original_price": "", "where": "即将推出", "desc": "伊吾市雨特区 · 即将推出"},
    "arica-kingdom-dlc-district-larst-upper": {"name": "伊吾市拉尔斯特上旗 [即将推出]", "price": "0.00", "original_price": "", "where": "即将推出", "desc": "伊吾市拉尔斯特上旗 · 即将推出"},
    "arica-kingdom-dlc-district-larst-lower": {"name": "伊吾市拉尔斯特下旗 [即将推出]", "price": "0.00", "original_price": "", "where": "即将推出", "desc": "伊吾市拉尔斯特下旗 · 即将推出"},
}

# Items whose "where" is "无"''')
CFG.write_text(src, encoding="utf-8")

# ---------------- world: resort dock
src = W.read_text(encoding="utf-8")
src = src.replace('''    # bus stops''','''    # resort island dock (visible before buying the DLC)
    out.append(POI("resort_dock", "APRICTRA 度假岛码头", 300, 60, 14, 10, 0, {}))
    # bus stops''')
W.write_text(src, encoding="utf-8")

# ---------------- city: dock + island silhouette
src = CITY.read_text(encoding="utf-8")
if "def build_resort_dock" not in src:
    src = src.replace('''def build_bus_stop(b: Builder, poi):''','''def build_resort_dock(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    # pier
    b.box_i(x, 0.0, z, 26.0, 0.4, 12.0, (0.45, 0.33, 0.22))
    for i in range(45):
        b.box_i(x + 26 + i * 6.0, 0.0, z, 6.0, 0.35, 10.0, (0.42, 0.31, 0.21))
    # water
    b.box_i(x + 260, -0.6, z, 520.0, 0.5, 520.0, (0.10, 0.32, 0.55), emissive=0.15)
    # gateway sign
    for sx in (-5.0, 5.0):
        b.box_i(x + sx, 0.0, z - 6.0, 0.6, 7.0, 0.6, (0.85, 0.72, 0.35))
    b.box_i(x, 7.0, z - 6.0, 12.0, 1.6, 0.8, (0.10, 0.55, 0.85), emissive=0.7)
    # distant island silhouette
    for i in range(22):
        hx = x + 220 + i * 9.0
        hz = z + (i % 5 - 2) * 16.0
        b.box_i(hx, 0.0, hz, 10.0, 10.0 + (i % 4) * 4.0, 12.0, (0.86, 0.86, 0.88))
        b.box_i(hx, 9.0, hz, 12.0, 1.0, 14.0, (0.25, 0.55, 0.85), emissive=0.35)
    for i in range(14):
        b.cone_i(x + 200 + i * 13.0, 0.0, z + (i % 3 - 1) * 20.0, 4.0, 3.0, 4.0, (0.25, 0.6, 0.3))


def build_bus_stop(b: Builder, poi):''')
    src = src.replace('''    "bus_stop": build_bus_stop,''','''    "bus_stop": build_bus_stop,
    "resort_dock": build_resort_dock,''')
CITY.write_text(src, encoding="utf-8")

# ---------------- interiors: resort with 50 hotels
src = INT.read_text(encoding="utf-8")
if "class ResortInterior" not in src:
    src = src.replace('''class HomeInterior(Interior):''','''class ResortInterior(Interior):
    kind = "resort"
    title = "APRICTRA 度假岛"

    def build(self):
        b = self.builder
        # beach / island ground
        b.box_i(0, -0.15, 0, 1500.0, 0.3, 1000.0, (0.86, 0.80, 0.60))
        b.box_i(0, -0.08, 0, 1400.0, 0.12, 900.0, (0.55, 0.78, 0.42))
        # sea on the east side
        b.box_i(900, -0.35, 0, 800.0, 0.3, 1400.0, (0.10, 0.34, 0.58), emissive=0.15)
        b.box_i(520, -0.12, 0, 40.0, 0.16, 900.0, (0.93, 0.88, 0.72))
        # 50 hotels in a 10 x 5 grid
        colors = [(0.92, 0.92, 0.90), (0.95, 0.88, 0.72), (0.85, 0.90, 0.95), (0.94, 0.84, 0.86)]
        for gx in range(10):
            for gz in range(5):
                hx = -420 + gx * 84.0
                hz = -300 + gz * 120.0
                col = colors[(gx + gz) % len(colors)]
                b.box_i(hx, 0.0, hz, 18.0, 14.0 + (gz % 3) * 3.0, 12.0, col)
                b.box_i(hx, 13.5, hz, 19.0, 0.8, 13.0, (0.30, 0.55, 0.80), emissive=0.4)
                for wx in (-5.0, 0.0, 5.0):
                    b.box_i(hx + wx, 6.0, hz + 6.05, 3.0, 1.3, 0.1, (0.35, 0.55, 0.70), emissive=0.2)
                b.box_i(hx, 2.2, hz + 6.1, 4.0, 2.4, 0.2, (0.20, 0.45, 0.75))
        # pool
        b.box_i(-100, 0.02, 240, 160.0, 0.2, 70.0, (0.25, 0.62, 0.85), emissive=0.2)
        b.box_i(-100, 0.10, 240, 170.0, 0.1, 80.0, (0.92, 0.90, 0.86))
        # palms
        for i in range(40):
            px = -600 + (i * 97) % 1200
            pz = -420 + (i * 61) % 820
            b.box_i(px, 0.0, pz, 0.5, 7.0, 0.5, (0.42, 0.30, 0.18))
            for a in range(5):
                ang = a * 1.2566
                b.cone_i(px + math.cos(ang) * 2.2, 7.0, pz + math.sin(ang) * 2.2,
                         2.8, 1.2, 2.8, (0.22, 0.62, 0.28))
        # beach umbrellas
        for i in range(24):
            bx = 480 + (i % 6) * 30.0
            bz = -300 + (i // 6) * 90.0
            b.box_i(bx, 0.0, bz, 0.2, 2.6, 0.2, (0.9, 0.9, 0.9))
            b.cone_i(bx, 2.6, bz, 3.4, 0.8, 3.4, (0.92, 0.45, 0.35))
            b.box_i(bx + 1.6, 0.3, bz, 2.4, 0.12, 1.0, (0.95, 0.92, 0.85))
        # pier / spawn
        b.box_i(0, 0.0, 430, 26.0, 0.4, 40.0, (0.45, 0.33, 0.22))
        b.box_i(0, 0.0, 470, 12.0, 0.4, 24.0, (0.45, 0.33, 0.22))
        self.spawn = (0.0, 0.0, 440.0)
        self.spawn_yaw = math.pi
        self.add_exit(0.0, 500.0, "返回码头")
        self.add_point(-100.0, 205.0, 22.0, "酒店前台 · 入住/睡觉", "resort_hotel")
        self.add_point(-100.0, 300.0, 14.0, "泳池吧 · 喝一杯", "resort_bar")


class HomeInterior(Interior):''')
    src = src.replace('''def build_home(gfx):''','''def build_resort(gfx):
    return ResortInterior(gfx)


def build_home(gfx):''')
INT.write_text(src, encoding="utf-8")

# ---------------- UI: resort screen + phone app item
src = UI.read_text(encoding="utf-8")
if "def resort_screen" not in src:
    src = src.replace('''def phone_screen(app):''','''def resort_screen(app):
    owned = "arica-kingdom-dlc-resort-island" in app.owned_dlc
    items = [
        {"label": "购买门票 $30", "sub": "凭票进入 APRICTRA 度假岛", "price": "$30.00",
         "action": "buy_resort_ticket", "disabled": not owned},
        {"label": "预订酒店 $75 / 天", "sub": f"已预订 {app.resort_hotel_days} 天", "price": "$75.00",
         "action": "book_resort_hotel", "disabled": not owned},
        {"label": "查看度假岛 DLC", "action": "resort_dlc"},
        {"label": "关闭", "action": "close"},
    ]
    detail = "5 km² 度假岛：沙滩、50 家酒店、泳池、码头。" + ("" if owned else "\\n需要先购买度假岛 DLC（750 VTX）。")
    return Screen("resort", "APRICTRA 度假岛", items, footer="↑↓ 选择   Enter 确认   Esc 关闭", detail=detail)


def phone_screen(app):''')
    src = src.replace('''        {"label": "外卖", "sub": "点外卖（需要有房）", "action": "phone_food"},''','''        {"label": "APRICTRA度假岛", "sub": "门票 / 酒店 / 岛屿信息", "action": "phone_resort"},
        {"label": "外卖", "sub": "点外卖（需要有房）", "action": "phone_food"},''')
UI.write_text(src, encoding="utf-8")
print("2.0.0 data/ui done")
