import pathlib, json
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''                ui.rect(sx - 4, sy - 4, 8, 8, (0.35, 1.0, 0.55, 1.0), 4)''','''                col = (0.35, 1.0, 0.55, 1.0)
                if st.name in W.TRANSFER_LINES:
                    ui.rect(sx - 7, sy - 7, 14, 14, (1.0, 0.85, 0.30, 0.9), 7)
                ui.rect(sx - 4, sy - 4, 8, 8, col, 4)''')
p.write_text(s, encoding="utf-8")
# version bump
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "1.0.0v"','GAME_VERSION = "1.1.0v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("1.0.0.0","1.1.0.0").replace("1.0.0v","1.1.0v").replace("1, 0, 0, 0","1, 1, 0, 0"); vi.write_text(s, encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom":
        it["gameVersion"]="1.1.0v"; it["description"]=it["description"].replace("1.0.0v","1.1.0v")+" 1.1.0：地铁双向运行、可坐过站手动下车、新增换乘站。"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
for path in [root/"VShop APP"/"games.json", xr/"downloads"/"VShop-games.json"]:
    g = json.loads(path.read_text(encoding="utf-8"))
    for it in g["items"]:
        if it["id"]=="arica-kingdom": it["description"]=it["description"].replace("1.0.0v","1.1.0v")
    path.write_text(json.dumps(g, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
for f in ("arica-kingdom.html",):
    q = xr/f; q.write_text(q.read_text(encoding="utf-8").replace("1.0.0v","1.1.0v").replace("1.0.0","1.1.0"), encoding="utf-8")
rd = pathlib.Path("README.md"); t = rd.read_text(encoding="utf-8").replace("1.0.0v","1.1.0v").replace("1.0.0","1.1.0")
t = t.replace("## 地铁线路", """## 地铁线路

- **双向运行**：进站后可坐任意方向，列车会依次停靠，**不会自动下车**；到目的站按 E 手动下车。
- **换乘站**：米亚中央站（2/3 号线）、东环站（2/6 号线）、景区站（5/6 号线），站厅内有「换乘 X号线」入口。

## 地铁线路""", 1)
rd.write_text(t, encoding="utf-8")
print("1.1.0v ready")
