import pathlib, json
p=pathlib.Path("src/arica/traffic.py"); s=p.read_text(encoding="utf-8")
old='''                for _wx in (1.4, -1.4):
                    for _wz in (0.84, -0.84):
                        self._add(_m @ tx(_wx, 0.3, _wz) @ sc(0.7, 0.6, 0.2), (0.05, 0.05, 0.06))
                return
            _ebike = bool(_kind)
            self._add(_m @ tx(0, 0.45, 0) @ sc(1.15, 0.10, 0.10), _col)
            self._add(_m @ tx(0, 0.75, 0) @ sc(0.75, 0.08, 0.08), _col)
            self._add(_m @ tx(0.45, 0.55, 0) @ sc(0.08, 0.6, 0.08), _col)
            self._add(_m @ tx(-0.05, 0.92, 0) @ sc(0.32, 0.08, 0.08), (0.15, 0.15, 0.17))
            self._add(_m @ tx(0.55, 0.95, 0) @ sc(0.06, 0.06, 0.55), (0.18, 0.18, 0.2))
            for _wx in (0.55, -0.55):
                self._add(_m @ tx(_wx, 0.34, 0) @ sc(0.10, 0.62, 0.62), (0.08, 0.08, 0.09))
            if _ebike:
                self._add(_m @ tx(-0.20, 0.55, 0) @ sc(0.45, 0.30, 0.22), (0.25, 0.30, 0.36))'''
new='''                for _wx in (1.4, -1.4):
                    for _wz in (0.84, -0.84):
                        self._add(_m @ tx(_wx, 0.3, _wz) @ sc(0.7, 0.6, 0.2), (0.05, 0.05, 0.06))
            else:
                _ebike = bool(_kind)
                _col = (0.20, 0.55, 0.85) if _ebike else (0.85, 0.25, 0.25)
                self._add(_m @ tx(0, 0.45, 0) @ sc(1.15, 0.10, 0.10), _col)
                self._add(_m @ tx(0, 0.75, 0) @ sc(0.75, 0.08, 0.08), _col)
                self._add(_m @ tx(0.45, 0.55, 0) @ sc(0.08, 0.6, 0.08), _col)
                self._add(_m @ tx(-0.05, 0.92, 0) @ sc(0.32, 0.08, 0.08), (0.15, 0.15, 0.17))
                self._add(_m @ tx(0.55, 0.95, 0) @ sc(0.06, 0.06, 0.55), (0.18, 0.18, 0.2))
                for _wx in (0.55, -0.55):
                    self._add(_m @ tx(_wx, 0.34, 0) @ sc(0.10, 0.62, 0.62), (0.08, 0.08, 0.09))
                if _ebike:
                    self._add(_m @ tx(-0.20, 0.55, 0) @ sc(0.45, 0.30, 0.22), (0.25, 0.30, 0.36))'''
if old not in s: raise SystemExit("pattern missing")
s=s.replace(old,new)
p.write_text(s,encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "5.0.1v"','GAME_VERSION = "5.0.2v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("5.0.1.0","5.0.2.0").replace("5.0.1v","5.0.2v").replace("5, 0, 1, 0","5, 0, 2, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("5.0.1v","5.0.2v").replace("5.0.1","5.0.2"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="5.0.2v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("5.0.2 patched")
