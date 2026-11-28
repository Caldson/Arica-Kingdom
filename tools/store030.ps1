import json, pathlib
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub")
xr = root / "Vitual XRing"
p = xr / "shop.json"
d = json.loads(p.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"] == "arica-kingdom":
        it["gameVersion"] = "0.3.0v"
        it["description"] = it["description"].replace("0.2.0v", "0.3.0v")
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for path in [root / "VShop APP" / "games.json", xr / "downloads" / "VShop-games.json"]:
    g = json.loads(path.read_text(encoding="utf-8"))
    for it in g["items"]:
        if it["id"] == "arica-kingdom":
            if "version" in it:
                it["version"] = "0.3.0v"
            it["description"] = it["description"].replace("0.2.0v", "0.3.0v")
    path.write_text(json.dumps(g, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
html = xr / "arica-kingdom.html"
s = html.read_text(encoding="utf-8").replace("0.2.0v", "0.3.0v").replace("0.2.0", "0.3.0")
html.write_text(s, encoding="utf-8")
print("store data -> 0.3.0v")
