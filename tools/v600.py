import pathlib, json
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
# init battery
s=s.replace('''        self.house_name = ""''','''        self.house_name = ""
        self.vehicle_battery = 100.0''')
# load
s=s.replace('''                self.house_name = str(data.get("house_name", "") or "")''','''                self.house_name = str(data.get("house_name", "") or "")
                _veh = data.get("vehicle")
                if isinstance(_veh, dict) and _veh.get("name"):
                    self.vehicle = {"name": str(_veh.get("name", "")),
                                    "speed": float(_veh.get("speed", 1.0)),
                                    "price": float(_veh.get("price", 0.0))}
                self.vehicle_battery = max(0.0, min(100.0, float(data.get("battery", 100.0))))''')
# save
s=s.replace('''            "house_name": self.house_name,''','''            "house_name": self.house_name,
            "vehicle": self.vehicle,
            "battery": round(float(getattr(self, "vehicle_battery", 100.0)), 1),''')
# charger restores battery
s=s.replace('''                self.toast = "充电完成 · 续航已满（-$5.00）"''','''                self.vehicle_battery = 100.0
                self._write_save(silent=True)
                self.toast = "充电完成 · 电量 100%（-$5.00）"''')
# drain battery while riding (0.5 km = 1%)
s=s.replace('''            if self.mode != "train" and self.taxi_ride is None:
                move_player(p, dt, fwd, strafe, sprint, jump, colliders)''','''            if self.mode != "train" and self.taxi_ride is None:
                _before = (p.pos[0], p.pos[2])
                move_player(p, dt, fwd, strafe, sprint, jump, colliders)
                if self.vehicle and getattr(self, "riding", False):
                    _d = math.hypot(p.pos[0] - _before[0], p.pos[2] - _before[1])
                    self.vehicle_battery = max(0.0, self.vehicle_battery - _d * 0.002)
                    if self.vehicle_battery <= 0.0:
                        self.riding = False
                        p.vehicle_speed = 0.0
                        self.toast = "电动车没电了 · 请到充电站充电"
                        self.toast_timer = 3.0''')
# HUD battery when riding
s=s.replace('''            if getattr(self, "sprinting", False):''','''            if self.vehicle and getattr(self, "riding", False):
                ui.text(f"电量 {self.vehicle_battery:.0f}%", bx + 210, by - 22, 11,
                        (0.55, 0.95, 0.75, 0.95), shadow=False)
            if getattr(self, "sprinting", False):''')
# worldmap dynamic title
s=s.replace('''        ui.text("伊吾市术枯区 · 全图", 56, 30, 24''','''        _map_title = getattr(self, "interior_title", "") if self.mode == "interior" else "伊吾市术枯区"
        ui.text((_map_title or "伊吾市术枯区") + " · 全图", 56, 30, 24''')
p.write_text(s,encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "5.0.8v"','GAME_VERSION = "6.0.0v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("5.0.8.0","6.0.0.0").replace("5.0.8v","6.0.0v").replace("5, 0, 8, 0","6, 0, 0, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("5.0.8v","6.0.0v").replace("5.0.8","6.0.0"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="6.0.0v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("6.0.0 patched")
