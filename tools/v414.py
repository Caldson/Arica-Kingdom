import pathlib, json
p=pathlib.Path("src/arica/traffic.py"); s=p.read_text(encoding="utf-8")
s=s.replace("yaw = math.atan2(b[0] - a[0], b[1] - a[1])", "yaw = math.atan2(-(b[1] - a[1]), b[0] - a[0])")
s=s.replace("yaw = math.atan2(bx - ax, bz - az)", "yaw = math.atan2(-(bz - az), bx - ax)")
s=s.replace("self._add(m @ tx(0, 6.4, 0) @ sc(seg, 0.5, 5.0), (0.60, 0.62, 0.66))", "self._add(m @ tx(0, 3.9, 0) @ sc(seg, 0.4, 4.4), (0.60, 0.62, 0.66))")
s=s.replace("self._add(m @ tx(0, 7.1, side * 2.4) @ sc(seg, 0.9, 0.18), (0.55, 0.58, 0.62))", "self._add(m @ tx(0, 4.6, side * 2.1) @ sc(seg, 0.7, 0.16), (0.55, 0.58, 0.62))")
s=s.replace("self._add(m @ tx(px, 3.2, 0) @ sc(1.2, 6.4, 1.2), (0.52, 0.53, 0.56))", "self._add(m @ tx(px, 2.0, 0) @ sc(1.0, 4.0, 1.0), (0.52, 0.53, 0.56))")
s=s.replace("m = tx(wx, 7.0, wz) @ ry(yaw)", "m = tx(wx, 4.5, wz) @ ry(yaw)")
p.write_text(s,encoding="utf-8")

root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "4.1.3v"','GAME_VERSION = "4.1.4v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("4.1.3.0","4.1.4.0").replace("4.1.3v","4.1.4v").replace("4, 1, 3, 0","4, 1, 4, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("4.1.3v","4.1.4v").replace("4.1.3","4.1.4"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="4.1.4v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("4.1.4 patched")
