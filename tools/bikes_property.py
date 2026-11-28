# -*- coding: utf-8 -*-
"""0.3.0: 90 24h bike stations + discoverable property office / house hint."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
W = ROOT / "src" / "arica" / "world.py"
APP = ROOT / "src" / "arica" / "app.py"

src = W.read_text(encoding="utf-8")

old_assert = "assert len(BIKE_STATIONS) == 38"
new_block = '''# --- expand to 90 stations, all open 24 h ----------------------------------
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
assert len(BIKE_STATIONS) == 90, len(BIKE_STATIONS)'''
src = src.replace(old_assert, new_block)
W.write_text(src, encoding="utf-8")

src = APP.read_text(encoding="utf-8")

# 24h bike prompt
src = src.replace('"bike": "[E] 租用共享单车 · 1.5$/分钟",',
                  '"bike": "[E] 租用共享单车 · 24 小时 · 1.5$/分钟",')

# bigger property office interaction area
src = src.replace('''            elif kind == "office":
                z = z - W.W(poi.d) * 0.5 - 1.6
                radius = 4.0''', '''            elif kind == "office":
                z = z - W.W(poi.d) * 0.5 - 2.4
                radius = 6.0''')

# compound prompt: buying / going home
src = src.replace('''        self.prompt = labels.get(k, "[E] %s" % best.name)''', '''        if k == "compound":
            if best.name == "东河小区":
                self.prompt = "[E] 东河小区 · 回家" if self.house_owned else "[E] 东河小区 · 购房 $100"
            else:
                self.prompt = "[E] %s · 大门" % best.name
            return
        self.prompt = labels.get(k, "[E] %s" % best.name)''')

# HUD house hint under the minimap
src = src.replace('''            self.draw_hotbar(ui, w, h)
            self.draw_minimap(ui, w, h)''', '''            self.draw_hotbar(ui, w, h)
            self.draw_minimap(ui, w, h)
            if not self.house_owned:
                hx = w - 208 - 16
                ui.panel(hx, 306, 208, 40, (0.02, 0.03, 0.05, 0.72), 8)
                ui.text("购房 $100 · 东河小区门口", hx + 10, 312, 10, (0.95, 0.80, 0.95, 0.95), shadow=False)
                ui.text("或 东河物业 · 地图粉色点", hx + 10, 328, 10, (0.80, 0.72, 0.88, 0.9), shadow=False)''')

# world map: label compounds and office
src = src.replace('''                if detail:
                    ui.text(poi.name, sx + 8, sy - 6, 10, (*col, 1.0), shadow=False)''', '''                if detail and poi.kind in ("recycle", "compound", "office"):
                    ui.text(poi.name, sx + 8, sy - 6, 10, (*col, 1.0), shadow=False)''')

APP.write_text(src, encoding="utf-8")
print("bikes + property pass done")
