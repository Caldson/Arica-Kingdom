# -*- coding: utf-8 -*-
"""3.0.2: 查尔特广场室内商场（多店铺/扶梯/电梯/停车/楼梯间）、周一校服、地铁车窗。"""
import pathlib
import random

ROOT = pathlib.Path(__file__).resolve().parent.parent
INT = ROOT / "src" / "arica" / "interiors.py"
APP = ROOT / "src" / "arica" / "app.py"
ACT = ROOT / "src" / "arica" / "actors.py"

# ---------------- interiors: plaza mall
src = INT.read_text(encoding="utf-8")
if "class PlazaInterior" not in src:
    src = src.replace('''class ResortInterior(Interior):''','''class SimpleShop:
    def __init__(self, name, kind, goods):
        self.name = name
        self.kind = kind
        self.goods = goods


class PlazaInterior(Interior):
    kind = "plaza_mall"
    title = "查尔特广场 · 商场"

    def build(self):
        b = self.builder
        w, d, h = 150.0, 100.0, 14.0
        self.room(w, d, h, floor_col=(0.62, 0.60, 0.56),
                  wall_col=(0.82, 0.82, 0.80), accent=(0.20, 0.50, 0.85))
        names = [("玩具反斗城", "玩具"), ("查尔特食品店", "食品"), ("潮流服饰", "服饰"),
                 ("数码世界", "数码"), ("咖啡工坊", "咖啡"), ("书店", "书店"),
                 ("美妆集合", "美妆"), ("运动装备", "运动")]
        goods = [("矿泉水", 2.0, 2, "drink"), ("面包", 3.0, 10, "food"),
                 ("能量饮料", 5.0, 4, "drink"), ("牛肉面", 6.0, 18, "food"),
                 ("手电筒", 8.0, 0, "tool"), ("鲜花", 10.0, 0, "gift"),
                 ("手机", 100.0, 0, "phone")]
        self.shops = []
        self.shop_points = []
        for i, (name, kind) in enumerate(names):
            side = -1 if i < 4 else 1
            sx = -w * 0.5 + 22.0 + (i % 4) * 34.0
            sz = side * (d * 0.5 - 8.0)
            col = [(0.92, 0.65, 0.30), (0.35, 0.70, 0.55), (0.45, 0.55, 0.85),
                   (0.80, 0.45, 0.65)][i % 4]
            b.box_i(sx, 0.0, sz + (6.0 if side < 0 else -6.0), 26.0, 6.0, 10.0, col)
            b.box_i(sx, 6.0, sz, 22.0, 0.9, 0.4, (1.0, 0.98, 0.92), emissive=0.6)
            b.box_i(sx, 0.0, sz + (2.4 if side < 0 else -2.4), 8.0, 4.0, 0.4,
                    (0.18, 0.40, 0.70), emissive=0.4)
            shop = SimpleShop(name, kind, [tuple(g) for g in goods])
            self.shops.append(shop)
            self.shop_points.append((sx, sz, 9.0))
        # escalators
        for ex in (-40.0, 0.0, 40.0):
            for k in range(9):
                b.box_i(ex, k * 0.42, -34.0 + k * 1.1, 8.0, 0.42, 1.2,
                        (0.55, 0.58, 0.62) if k % 2 else (0.75, 0.78, 0.82))
        # elevator
        b.box_i(-66.0, 0.0, 30.0, 12.0, 14.0, 10.0, (0.55, 0.60, 0.68))
        b.box_i(-66.0, 0.0, 24.6, 5.0, 3.4, 0.2, (0.85, 0.88, 0.92), emissive=0.3)
        # parking
        b.road_i(52.0, 0.06, 0.0, 40.0, 70.0, 0, lanes=3, kind=2, seed=11.0)
        for i in range(12):
            b.box_i(36.0 + (i % 2) * 26.0, 0.5, -28.0 + (i // 2) * 12.0,
                    8.0, 1.4, 4.0, (0.75, 0.78, 0.82))
            b.box_i(36.0 + (i % 2) * 26.0, 1.6, -28.0 + (i // 2) * 12.0,
                    4.0, 0.9, 3.4, (0.30, 0.34, 0.40))
        # stairwell (north-west)
        for i in range(10):
            b.box_i(-58.0, i * 0.38, 40.0 - i * 1.6, 9.0, 0.38, 1.8, (0.60, 0.62, 0.66))
        b.box_i(-58.0, 3.8, 24.0, 10.0, 0.3, 6.0, (0.55, 0.58, 0.62))
        # mezzanine ring
        b.box_i(0.0, 7.0, -40.0, 120.0, 0.5, 12.0, (0.70, 0.68, 0.64))
        b.box_i(0.0, 7.0, 40.0, 120.0, 0.5, 12.0, (0.70, 0.68, 0.64))
        self.spawn = (0.0, 0.0, 38.0)
        self.spawn_yaw = math.pi
        self.add_exit(0.0, 46.0, "离开商场")
        for i, (sx, sz, r) in enumerate(self.shop_points):
            self.add_point(sx, sz, r, f"{names[i][0]} · 进入", "mall_shop", index=i)
        self.add_point(52.0, 20.0, 8.0, "停车场", "mall_info")
        self.add_point(-66.0, 26.0, 5.0, "电梯", "mall_info")
        self.add_point(-58.0, 30.0, 5.0, "楼梯间", "mall_info")


class ResortInterior(Interior):''')
    src = src.replace('''def build_resort(gfx):''','''def build_plaza_mall(gfx):
    return PlazaInterior(gfx)


def build_resort(gfx):''')
INT.write_text(src, encoding="utf-8")

# ---------------- app: enter plaza / shop action
src = APP.read_text(encoding="utf-8")
src = src.replace('''        elif kind == "plaza":
            self.toast = "查尔特广场 · 商业中心"
            self.toast_timer = 2.0''','''        elif kind == "plaza":
            self._enter_plaza()''')
src = src.replace('''    def _enter_resort(self):''','''    def _enter_plaza(self):
        self._save_return()
        self._enter_room(interiors.build_plaza_mall(self.gfx), "查尔特广场 · 商场")
        self.toast = "查尔特广场 · 8 家店 / 扶梯 / 电梯 / 停车场 / 楼梯间"
        self.toast_timer = 3.2

    def _enter_resort(self):''')
src = src.replace('''        elif action == "shop_counter":''','''        elif action == "mall_shop":
            idx = int(it.get("index", 0))
            shop = self.interior.shops[idx]
            self.screens.open(ui.shop_screen(self, shop))
            self.state = "shop"
        elif action == "mall_info":
            self.toast = it.get("label", "")
            self.toast_timer = 2.0
        elif action == "shop_counter":''')
APP.write_text(src, encoding="utf-8")

# ---------------- actors: uniform only on Monday
src = ACT.read_text(encoding="utf-8")
src = src.replace('''self.students.append(StudentState(gx, gz, tx, tz, random.choice(UNIFORMS)))''','''import datetime as _dt
                        _monday = _dt.date.today().weekday() == 0
                        self.students.append(StudentState(gx, gz, tx, tz,
                                                          random.choice(UNIFORMS) if _monday else random.choice(SHIRTS)))''')
ACT.write_text(src, encoding="utf-8")

# ---------------- interiors: brighter train windows
src = INT.read_text(encoding="utf-8")
src = src.replace('''                b.box_i(x, 1.05, side * (d * 0.5 - 0.03), 1.9, 0.9, 0.05, (0.30, 0.45, 0.55), emissive=0.25)''','''                b.box_i(x, 1.05, side * (d * 0.5 - 0.03), 2.1, 1.05, 0.05, (0.55, 0.78, 0.95), emissive=0.55)''')
INT.write_text(src, encoding="utf-8")
print("3.0.2 plaza/uniform/windows done")
