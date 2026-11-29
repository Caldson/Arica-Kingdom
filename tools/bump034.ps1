import pathlib, json
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('ui.text("购房 $100 · 东河小区门口", hx + 10, 312, 10, (0.95, 0.80, 0.95, 0.95), shadow=False)',
              'ui.text("购房 $100 · 东河小区南门", hx + 10, 312, 10, (0.95, 0.80, 0.95, 0.95), shadow=False)')
s = s.replace('ui.text("或 东河物业 · 地图粉色点", hx + 10, 328, 10, (0.80, 0.72, 0.88, 0.9), shadow=False)',
              'ui.text("或 东河物业（伊甸路北侧）", hx + 10, 328, 10, (0.80, 0.72, 0.88, 0.9), shadow=False)')
p.write_text(s, encoding="utf-8")
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "0.3.3v"', 'GAME_VERSION = "0.3.4v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("0.3.3.0","0.3.4.0").replace("0.3.3v","0.3.4v").replace("0, 3, 3, 0","0, 3, 4, 0"); vi.write_text(s, encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub")
xr = root / "Vitual XRing"
sh = xr / "shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"] == "arica-kingdom":
        it["gameVersion"] = "0.3.4v"; it["description"] = it["description"].replace("0.3.3v","0.3.4v")
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for path in [root / "VShop APP" / "games.json", xr / "downloads" / "VShop-games.json"]:
    g = json.loads(path.read_text(encoding="utf-8"))
    for it in g["items"]:
        if it["id"] == "arica-kingdom": it["description"] = it["description"].replace("0.3.3v","0.3.4v")
    path.write_text(json.dumps(g, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for f in ("arica-kingdom.html",):
    q = xr / f; t = q.read_text(encoding="utf-8").replace("0.3.3v","0.3.4v").replace("0.3.3","0.3.4"); q.write_text(t, encoding="utf-8")
rd = pathlib.Path("README.md"); t = rd.read_text(encoding="utf-8").replace("0.3.3v","0.3.4v").replace("0.3.3","0.3.4"); rd.write_text(t, encoding="utf-8")
print("0.3.4 ready")
