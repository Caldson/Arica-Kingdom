import pathlib, json
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
# enforce speed every frame when riding a purchased vehicle
s=s.replace('''        if self.state == "play" and not self.screens.is_open():
            if self.mode != "train" and self.taxi_ride is None:''','''        if self.state == "play" and not self.screens.is_open():
            if self.vehicle and getattr(self, "riding", False):
                try:
                    self.player.vehicle_speed = float(self.vehicle.get("speed", 1.0))
                except Exception:
                    self.player.vehicle_speed = 1.0
            elif self.taxi_ride is None and not self.bus_ride:
                self.player.vehicle_speed = 0.0
            if self.mode != "train" and self.taxi_ride is None:''')
# F3 debug speed line
s=s.replace('''        if self.debug_ui:''','''        if self.debug_ui:
            ui.text(f"speed={getattr(self.player,'vehicle_speed',0):.1f} m/s  vehicle={self.vehicle.get('name') if self.vehicle else '-'}  riding={getattr(self,'riding',False)}",
                    20, h - 226, 11, (0.6, 1.0, 0.7, 0.95), shadow=False)''')
p.write_text(s,encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "6.0.0v"','GAME_VERSION = "6.0.1v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("6.0.0.0","6.0.1.0").replace("6.0.0v","6.0.1v").replace("6, 0, 0, 0","6, 0, 1, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("6.0.0v","6.0.1v").replace("6.0.0","6.0.1"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="6.0.1v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("6.0.1")
