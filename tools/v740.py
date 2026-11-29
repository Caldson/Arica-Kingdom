import pathlib, json
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
# on mount: move out of any collider; speed HUD
s=s.replace('''            if self.vehicle:
                self.riding = not self.riding
                p = self.player
                p.vehicle_speed = self.vehicle["speed"] if self.riding else 0.0
                self.toast = ("上车：" + self.vehicle["name"]) if self.riding else "下车"
                self.toast_timer = 1.8''','''            if self.vehicle:
                self.riding = not self.riding
                p = self.player
                if self.riding:
                    _cols = self.colliders_at(p.pos)
                    _sx, _sz = self._safe_arrival(p.pos[0], p.pos[2], _cols, radius=0.6)
                    p.pos[0], p.pos[2] = _sx, _sz
                self.player.vehicle_speed = self.vehicle["speed"] if self.riding else 0.0
                self.toast = ("上车：" + self.vehicle["name"]) if self.riding else "下车"
                self.toast_timer = 1.8''')
# on buy: ensure not inside collider
s=s.replace('''        self.vehicle = dict(veh)
        self.riding = True
        p.vehicle_speed = veh["speed"]''','''        self.vehicle = dict(veh)
        self.riding = True
        _cols = self.colliders_at(p.pos)
        _sx, _sz = self._safe_arrival(p.pos[0], p.pos[2], _cols, radius=0.6)
        p.pos[0], p.pos[2] = _sx, _sz
        p.vehicle_speed = veh["speed"]''')
# HUD speed readout next to battery
s=s.replace('''            if self.vehicle and getattr(self, "riding", False):
                ui.text(f"电量 {self.vehicle_battery:.0f}%", bx + 210, by - 22, 11,
                        (0.55, 0.95, 0.75, 0.95), shadow=False)''','''            if self.vehicle and getattr(self, "riding", False):
                ui.text(f"电量 {self.vehicle_battery:.0f}%", bx + 210, by - 22, 11,
                        (0.55, 0.95, 0.75, 0.95), shadow=False)
                ui.text(f"{getattr(self.player, 'vehicle_speed', 0):.1f} m/s", bx + 300, by - 22, 11,
                        (1.0, 0.88, 0.55, 0.95), shadow=False)''')
p.write_text(s,encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "7.3.0v"','GAME_VERSION = "7.4.0v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("7.3.0.0","7.4.0.0").replace("7.3.0v","7.4.0v").replace("7, 3, 0, 0","7, 4, 0, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("7.3.0v","7.4.0v").replace("7.3.0","7.4.0"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="7.4.0v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("7.4.0v")
