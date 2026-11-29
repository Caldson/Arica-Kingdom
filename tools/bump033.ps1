import json, pathlib
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub")
cfg = pathlib.Path("src/arica/config.py")
s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "0.3.2v"', 'GAME_VERSION = "0.3.3v"')
cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt")
s = vi.read_text(encoding="utf-8", errors="replace")
s = s.replace("0.3.2.0", "0.3.3.0").replace("0.3.2v", "0.3.3v").replace("0, 3, 2, 0", "0, 3, 3, 0")
vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md")
s = rd.read_text(encoding="utf-8").replace("0.3.2v", "0.3.3v").replace("0.3.2", "0.3.3")
s = s.replace("东河物业（40, 56）", "东河物业（57, 9，东河小区南门正对面）")
rd.write_text(s, encoding="utf-8")
xr = root / "Vitual XRing"
p = xr / "shop.json"
d = json.loads(p.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"] == "arica-kingdom":
        it["gameVersion"] = "0.3.3v"
        it["description"] = it["description"].replace("0.3.2v", "0.3.3v")
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for path in [root / "VShop APP" / "games.json", xr / "downloads" / "VShop-games.json"]:
    g = json.loads(path.read_text(encoding="utf-8"))
    for it in g["items"]:
        if it["id"] == "arica-kingdom":
            it["description"] = it["description"].replace("0.3.2v", "0.3.3v")
    path.write_text(json.dumps(g, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
html = xr / "arica-kingdom.html"
s = html.read_text(encoding="utf-8").replace("0.3.2v", "0.3.3v").replace("0.3.2", "0.3.3")
html.write_text(s, encoding="utf-8")
print("bumped 0.3.3v")
