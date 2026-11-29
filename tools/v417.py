import pathlib, json
p=pathlib.Path("src/arica/interiors.py"); s=p.read_text(encoding="utf-8")
s=s.replace("b.road_i(0, 0.05, -10.0, w, 0.35, 0, 1, 2, 2.0)", "b.road_i(0, 0.05, 2.8, w, 0.35, 0, 1, 2, 2.0)")
p.write_text(s,encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "4.1.6v"','GAME_VERSION = "4.1.7v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("4.1.6.0","4.1.7.0").replace("4.1.6v","4.1.7v").replace("4, 1, 6, 0","4, 1, 7, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("4.1.6v","4.1.7v").replace("4.1.6","4.1.7"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="4.1.7v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("4.1.7")
