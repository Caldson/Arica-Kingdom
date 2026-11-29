# -*- coding: utf-8 -*-
"""1.2.0 app wiring: traffic system + bus stops / bus rides."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "src" / "arica" / "app.py"
UI = ROOT / "src" / "arica" / "ui.py"

# ---------------- UI bus screen
src = UI.read_text(encoding="utf-8")
if "def bus_screen" not in src:
    src = src.replace('''def vehicle_screen(app):''','''def bus_screen(app):
    items = []
    for i, (name, x, z) in enumerate(W.BUS_STOPS):
        items.append({"label": name, "sub": f"公交 · 票价 $1.00", "price": "$1.00",
                      "action": "bus_ride", "stop": i})
    items.append({"label": "离开", "action": "close"})
    return Screen("bus", "公交车站", items, footer="↑↓ 选择   Enter 乘车   Esc 离开",
                  detail="全市公交线路互通，选择目的地后自动乘车前往。")


def vehicle_screen(app):''')
UI.write_text(src, encoding="utf-8")

# ---------------- APP
src = APP.read_text(encoding="utf-8")

# traffic import + creation
src = src.replace('''from . import metro as metro_mod''','''from . import metro as metro_mod
from .traffic import Traffic''')
src = src.replace('''        self._interact_points = self._build_interact_points()''','''        self._interact_points = self._build_interact_points()
        self.traffic = Traffic(self.gfx)
        self.bus_ride = None''')

# bus stop anchor
src = src.replace('''            elif kind == "vehicle":''','''            elif kind == "bus_stop":
                z = z - W.W(poi.d) * 0.5 - 1.6
                radius = 6.0
            elif kind == "vehicle":''')

# interaction label + handler
src = src.replace('''            "vehicle": "[E] %s · 购车" % best.name,''','''            "vehicle": "[E] %s · 购车" % best.name,
            "bus_stop": "[E] %s · 公交乘车" % best.name,''')
src = src.replace('''        elif kind == "vehicle":
            self.screens.open(ui.vehicle_screen(self))
            self.state = "vehicle"''','''        elif kind == "vehicle":
            self.screens.open(ui.vehicle_screen(self))
            self.state = "vehicle"
        elif kind == "bus_stop":
            self.screens.open(ui.bus_screen(self))
            self.state = "bus"''')

# bus ride action
src = src.replace('''        elif action == "buy_vehicle":''','''        elif action == "bus_ride":
            self._bus_ride(int(item.get("stop", 0)))
        elif action == "buy_vehicle":''')

# bus ride helper
src = src.replace('''    def _buy_vehicle(self, veh):''','''    def _bus_ride(self, idx):
        try:
            name, bx, bz = W.BUS_STOPS[idx]
        except Exception:
            return
        p = self.player
        if p.money < 1.0:
            self.toast = "公交票价 $1.00，钱不够"
            self.toast_timer = 1.8
            return
        p.money -= 1.0
        self.money = p.money
        dest = (W.W(bx), W.W(bz))
        dist = math.hypot(dest[0] - p.pos[0], dest[1] - p.pos[2])
        secs = max(3.0, min(30.0, dist / 45.0))
        self.bus_ride = {"name": name, "pos": dest, "left": secs, "total": secs}
        self.screens.close()
        self.state = "play"
        self.toast = f"已上车 · 前往 {name}（约 {int(secs)} 秒）"
        self.toast_timer = 3.0
        self._write_save(silent=True)

    def _buy_vehicle(self, veh):''')

# update/draw traffic + bus ride progress
src = src.replace('''        if self.mode == "city":
            self.npcs.update(dt, p, colliders, self.npc_radius, self.city, self.clock,
                             target=getattr(self, "npc_count", None))''','''        if self.mode == "city":
            self.traffic.update(dt, self.clock)
            if self.bus_ride is not None:
                self.bus_ride["left"] -= dt
                if self.bus_ride["left"] <= 0:
                    p.pos = np.array([self.bus_ride["pos"][0], 0.0, self.bus_ride["pos"][1]], F32)
                    p.vel[:] = 0
                    self.toast = f"已到达 {self.bus_ride['name']}"
                    self.toast_timer = 2.6
                    self.bus_ride = None
            self.npcs.update(dt, p, colliders, self.npc_radius, self.city, self.clock,
                             target=getattr(self, "npc_count", None))''')
src = src.replace('''                self.city.draw(g, self.camera, self.visible_chunks, self.visible_landmarks)
                self.bottles.draw(self.camera, self.player.pos, g.night)''','''                self.city.draw(g, self.camera, self.visible_chunks, self.visible_landmarks)
                self.traffic.draw(self.camera, g.night)
                self.bottles.draw(self.camera, self.player.pos, g.night)''')

# HUD bus ride
src = src.replace('''            if self.vehicle:''','''            if self.bus_ride:
                left = max(0, int(self.bus_ride["left"] + 1))
                ui.panel(w // 2 - 190, 96, 380, 34, (0.05, 0.07, 0.10, 0.82), 8)
                ui.text(f"公交前往 {self.bus_ride['name']} · {left} 秒", w // 2, 105, 13,
                        (0.85, 0.95, 1.0, 1.0), align="center", shadow=False)
            if self.vehicle:''')

APP.write_text(src, encoding="utf-8")
print("traffic + bus wiring done")
