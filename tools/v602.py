import pathlib, json
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
# init probe
s=s.replace('''        self.vehicle_battery = 100.0''','''        self.vehicle_battery = 100.0
        self._probe_d = 0.0
        self._probe_t = 0.0
        self._probe_ms = 0.0''')
# accumulate in movement
s=s.replace('''                if self.vehicle and getattr(self, "riding", False):
                    _d = math.hypot(p.pos[0] - _before[0], p.pos[2] - _before[1])
                    self.vehicle_battery = max(0.0, self.vehicle_battery - _d * 0.002)''','''                if self.vehicle and getattr(self, "riding", False):
                    _d = math.hypot(p.pos[0] - _before[0], p.pos[2] - _before[1])
                    self._probe_d += _d
                    self._probe_t += dt
                    if self._probe_t >= 1.0:
                        self._probe_ms = self._probe_d / self._probe_t
                        self._probe_d = 0.0
                        self._probe_t = 0.0
                    self.vehicle_battery = max(0.0, self.vehicle_battery - _d * 0.002)''')
# display actual
s=s.replace('''            ui.text(f"speed={getattr(self.player,'vehicle_speed',0):.1f} m/s  vehicle=''','''            ui.text(f"实测={self._probe_ms:.1f} m/s  speed={getattr(self.player,'vehicle_speed',0):.1f} m/s  vehicle=''')
p.write_text(s,encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "6.0.1v"','GAME_VERSION = "6.0.2v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("6.0.1.0","6.0.2.0").replace("6.0.1v","6.0.2v").replace("6, 0, 1, 0","6, 0, 2, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("6.0.1v","6.0.2v").replace("6.0.1","6.0.2"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="6.0.2v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("6.0.2")
