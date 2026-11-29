import pathlib, json
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
bad='''                self.vehicle_battery = 100.0
        self._probe_d = 0.0
        self._probe_t = 0.0
        self._probe_ms = 0.0
                self._write_save(silent=True)'''
good='''                self.vehicle_battery = 100.0
                self._write_save(silent=True)'''
if bad not in s: raise SystemExit("pattern missing")
s=s.replace(bad,good)
p.write_text(s,encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "6.0.2v"','GAME_VERSION = "6.0.3v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("6.0.2.0","6.0.3.0").replace("6.0.2v","6.0.3v").replace("6, 0, 2, 0","6, 0, 3, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("6.0.2v","6.0.3v").replace("6.0.2","6.0.3"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="6.0.3v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("6.0.3 patched")
