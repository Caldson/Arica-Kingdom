import pathlib, json
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
# legend relative position
s=s.replace('''        lx, ly = 648, 500''','''        lx, ly = w - 300, max(360, h - 220)''')
# POI names on main map
s=s.replace('''            px_, pz_ = self.player.pos[0], self.player.pos[2]
            sx, sy = ts(px_, pz_)
            ui.rect(sx - 6, sy - 6, 12, 12, (1.0, 1.0, 1.0, 0.9), 6)
            ui.rect(sx - 4, sy - 4, 8, 8, (1.0, 0.22, 0.22, 1.0), 4)''','''            if detail and half < 500.0:
                _named = ("shop", "recycle", "vehicle", "vehicle_charge", "metro_entrance",
                          "plaza", "school", "university", "bus_stop")
                _labels = []
                for poi in W.POIS:
                    if poi.kind not in _named:
                        continue
                    sx0, sy0 = ts(W.W(poi.x), W.W(poi.z))
                    if not (rect[0] + 6 <= sx0 <= rect[2] - 6 and rect[1] + 6 <= sy0 <= rect[3] - 6):
                        continue
                    _labels.append((sx0, sy0, poi.name))
                _labels.sort(key=lambda q: (q[0] - ox - s * 0.5) ** 2 + (q[1] - oy - s * 0.5) ** 2)
                _grid = set()
                for sx0, sy0, nm in _labels[:120]:
                    gx, gy = int(sx0 // 34), int(sy0 // 14)
                    if (gx, gy) in _grid:
                        continue
                    _grid.add((gx, gy))
                    ui.text(nm, sx0 + 5, sy0 - 4, 8, (0.85, 0.90, 1.0, 0.85), shadow=False)
            px_, pz_ = self.player.pos[0], self.player.pos[2]
            sx, sy = ts(px_, pz_)
            ui.rect(sx - 6, sy - 6, 12, 12, (1.0, 1.0, 1.0, 0.9), 6)
            ui.rect(sx - 4, sy - 4, 8, 8, (1.0, 0.22, 0.22, 1.0), 4)''')
# legend font/position fine; ensure it draws above map (already after)
p.write_text(s,encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "5.0.2v"','GAME_VERSION = "5.0.3v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("5.0.2.0","5.0.3.0").replace("5.0.2v","5.0.3v").replace("5, 0, 2, 0","5, 0, 3, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("5.0.2v","5.0.3v").replace("5.0.2","5.0.3"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="5.0.3v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("5.0.3 patched")
