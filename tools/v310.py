# -*- coding: utf-8 -*-
"""3.1.0: district terrains, building colliders, narrower roads, full lines 2-6."""
import math
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
W = ROOT / "src" / "arica" / "world.py"
CITY = ROOT / "src" / "arica" / "city.py"
INT = ROOT / "src" / "arica" / "interiors.py"
APP = ROOT / "src" / "arica" / "app.py"

# ---------- world: district gates + line extension stations + narrower roads
src = W.read_text(encoding="utf-8")
src = src.replace('''    # resort island dock''','''    # district gates (DLC)
    for _key, _nm, _gx, _gz in (("sanzhe", "叁哲区入口", 316, 0),
                                ("yute", "雨特区入口", -316, 0),
                                ("larst-upper", "拉尔斯特上旗入口", 0, 316),
                                ("larst-lower", "拉尔斯特下旗入口", 0, -316)):
        out.append(POI("district_gate", _nm, _gx, _gz, 10, 8, 0, {"district": _key}))
    # resort island dock''')
# narrow roads 22%
src = src.replace('''ROADS = [''','''ROADS = [''')
if "NARROWED_ROADS" not in src:
    src = src.replace('''# ------------------------------------------------------------------ bikes ----''','''for _r in ROADS:
    _r.width = round(_r.width * 0.78, 2)
NARROWED_ROADS = True

# ------------------------------------------------------------------ bikes ----''')
# extend lines to district stations
src = src.replace('("东环站", 240, -58), ("西环北站", -280, -60)]}',
                  '("东环站", 240, -58), ("西环北站", -280, -60), ("叁哲区站", 316, 0)]}')
src = src.replace('("雨特萨西站", -33, 250), ("米亚东站", 180, 340)]}',
                  '("雨特萨西站", -33, 250), ("米亚东站", 180, 340), ("雨特区站", -316, 0)]}')
src = src.replace('("港湾站", 240, 100), ("东环东站", 340, 40)]}',
                  '("港湾站", 240, 100), ("东环东站", 340, 40), ("拉尔斯特上旗站", 0, 316)]}')
src = src.replace('("学府北站", 180, 312), ("学府东站", 300, 300)]}',
                  '("学府北站", 180, 312), ("学府东站", 300, 300), ("拉尔斯特下旗站", 0, -316)]}')
src = src.replace('("景区站", 170, 300), ("景区北站", 170, 360)]}',
                  '("景区站", 170, 300), ("景区北站", 170, 360), ("拉尔斯特东站", 300, 40)]}')
W.write_text(src, encoding="utf-8")

# ---------- city: solid building colliders for generated blocks
src = CITY.read_text(encoding="utf-8")
src = src.replace('''        for item in self.buildings.get((cx, cz), ()):
            b.city.append(item)''','''        for item in self.buildings.get((cx, cz), ()):
            b.city.append(item)
            wx, wz, wm, h, dm = item[0], item[2], item[3], item[4], item[5]
            b.colliders.append((wx, wz, wm, dm, h))''')
CITY.write_text(src, encoding="utf-8")

# ---------- interiors: district terrain
src = INT.read_text(encoding="utf-8")
if "class DistrictInterior" not in src:
    src = src.replace('''class PlazaInterior(Interior):''','''class DistrictInterior(Interior):
    kind = "district"

    def __init__(self, gfx, key, name, area_km2, rural=False):
        self.key = key
        self.dname = name
        self.area = area_km2
        self.rural = rural
        self.title = f"{name} · {area_km2} km²"
        super().__init__(gfx)

    def build(self):
        b = self.builder
        side = math.sqrt(self.area) * 100.0
        h = side * 0.5
        self.room(side, side, 60.0, floor_col=(0.50, 0.56, 0.40) if self.rural else (0.44, 0.44, 0.46),
                  wall_col=(0.55, 0.62, 0.45) if self.rural else (0.75, 0.75, 0.78),
                  accent=(0.30, 0.55, 0.30))
        if self.rural:
            for i in range(40):
                fx = -h + 60 + (i % 8) * (side / 8.5)
                fz = -h + 60 + (i // 8) * (side / 5.5)
                b.box_i(fx, 0.05, fz, side / 11, 0.12, side / 9,
                        (0.62, 0.52, 0.30) if i % 2 else (0.42, 0.58, 0.30))
            for i in range(16):
                fx = -h + 80 + (i % 4) * (side / 4.5)
                fz = -h + 120 + (i // 4) * (side / 4.5)
                b.box_i(fx, 0.0, fz, 20.0, 8.0, 14.0, (0.86, 0.80, 0.68))
                b.box_i(fx, 8.0, fz, 22.0, 2.0, 16.0, (0.62, 0.32, 0.24))
            for i in range(6):
                b.box_i(-h + 80 + i * (side / 6.5), 0.0, -h + 40, 12.0, 6.0, 10.0, (0.70, 0.66, 0.58))
        else:
            for gx in range(9):
                for gz in range(9):
                    bx = -h + 90 + gx * (side / 10.0)
                    bz = -h + 90 + gz * (side / 10.0)
                    if abs(bx) < 90 and abs(bz) < 90:
                        continue
                    hh = 12.0 + ((gx * 7 + gz * 5) % 9) * 4.0
                    b.building(bx, bz, 26.0, hh, 20.0, 0.0,
                               (0.80, 0.78, 0.72) if gx % 2 else (0.70, 0.76, 0.84), 0.5,
                               seed=(gx * 13 + gz) * 1.7)
        # roads
        for i in range(5):
            off = -h + 70 + i * (side / 5.5)
            b.road_i(0, 0.03, off, side, 14.0, 0, lanes=2, kind=0, seed=i)
            b.road_i(off, 0.03, 0, 14.0, side, 1, lanes=2, kind=0, seed=i + 5)
        self.spawn = (0.0, 0.0, h - 70.0)
        self.spawn_yaw = math.pi
        self.add_exit(0.0, h - 30.0, "返回伊吾市")
        self.add_point(0.0, h - 120.0, 30.0, f"{self.dname} · 游客中心", "district_info")


class PlazaInterior(Interior):''')
    src = src.replace('''def build_plaza_mall(gfx):''','''def build_district(gfx, key, name, area, rural=False):
    return DistrictInterior(gfx, key, name, area, rural)


def build_plaza_mall(gfx):''')
INT.write_text(src, encoding="utf-8")

# ---------- app: district gate enter
src = APP.read_text(encoding="utf-8")
src = src.replace('''            "bus_stop": "[E] %s · 公交乘车" % best.name,''','''            "bus_stop": "[E] %s · 公交乘车" % best.name,
            "district_gate": "[E] %s" % best.name,''')
src = src.replace('''        elif kind == "bus_stop":''','''        elif kind == "district_gate":
            self._enter_district(poi)
        elif kind == "bus_stop":''', 1)
src = src.replace('''    def _enter_plaza(self):''','''    def _enter_district(self, poi):
        key = poi.data.get("district", "")
        dlc = "arica-kingdom-dlc-district-" + key
        if dlc not in self.owned_dlc and not self.grant_all:
            self.toast = "该地区是 DLC 内容 · 购买后才能进入"
            self.toast_timer = 3.0
            self.screens.open(ui.dlc_screen(self))
            self.state = "dlc"
            return
        meta = {
            "sanzhe": ("伊吾市叁哲区", 127, False),
            "yute": ("伊吾市雨特区", 138, False),
            "larst-upper": ("伊吾市拉尔斯特上旗", 33, True),
            "larst-lower": ("伊吾市拉尔斯特下旗", 25, True),
        }.get(key, ("伊吾市扩展区", 100, False))
        self._save_return()
        self._enter_room(interiors.build_district(self.gfx, key, meta[0], meta[1], meta[2]),
                         f"{meta[0]} · {meta[1]} km²")
        self.toast = f"已进入 {meta[0]}（{meta[1]} km²）"
        self.toast_timer = 3.0

    def _enter_plaza(self):''')
APP.write_text(src, encoding="utf-8")
print("3.1.0 data done")
