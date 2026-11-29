import pathlib, json
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "1.2.0v"','GAME_VERSION = "1.3.0v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("1.2.0.0","1.3.0.0").replace("1.2.0v","1.3.0v").replace("1, 2, 0, 0","1, 3, 0, 0"); vi.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom":
        it["gameVersion"]="1.3.0v"; it["description"]=it["description"].replace("1.2.0v","1.3.0v")
    if it.get("manufacturer","").startswith("Arica Studio"):
        it["manufacturer"]="XRing Studios"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
for path in [root/"VShop APP"/"games.json", xr/"downloads"/"VShop-games.json"]:
    g = json.loads(path.read_text(encoding="utf-8"))
    for it in g["items"]:
        if it["id"]=="arica-kingdom": it["description"]=it["description"].replace("1.2.0v","1.3.0v")
    path.write_text(json.dumps(g, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
q = xr/"arica-kingdom.html"; q.write_text(q.read_text(encoding="utf-8").replace("1.2.0v","1.3.0v").replace("1.2.0","1.3.0").replace("Arica Studio","XRing Studios"), encoding="utf-8")
print("1.3.0v")
