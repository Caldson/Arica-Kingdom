import json, pathlib
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub")
cfg = pathlib.Path("src/arica/config.py")
s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "0.3.4v"', 'GAME_VERSION = "1.0.0v"')
cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt")
s = vi.read_text(encoding="utf-8", errors="replace").replace("0.3.4.0","1.0.0.0").replace("0.3.4v","1.0.0v").replace("0, 3, 4, 0","1, 0, 0, 0")
vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md")
s = rd.read_text(encoding="utf-8").replace("0.3.4v","1.0.0v").replace("0.3.4","1.0.0")
s = s.replace("## 地铁线路", """## 1.0.0 新内容

- **80 个城区废品回收点**（橙色标记）沿路网分布，另有 4 个大地图边缘回收站；
- **P 全图支持滚轮缩放、左键拖动平移**，右下角小地图常驻；
- **机动车店**（2 家）：1 m/s 自行车 $10、2 m/s 自行车 $20、5 m/s 电动车 $50、10 m/s 电动车 $100，买后按 V 上/下车；
- **充值**：暂停菜单 → 充值，$1/5/10/20/25/50/100/125/150/175/200 档，1$ = 0.05 VTX，打开 Vitual XRing 充值页；
- **手机**（便利店 $100）：使用后打开手机 App —— 电话、找职业、外卖（需有房）、接外卖单（2 分钟得 $6）。

## 地铁线路""")
rd.write_text(s, encoding="utf-8")
xr = root / "Vitual XRing"
p = xr / "shop.json"
d = json.loads(p.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"] == "arica-kingdom":
        it["gameVersion"] = "1.0.0v"
        it["description"] = it["description"].replace("0.3.4v", "1.0.0v") + " 1.0.0：80个城区回收点、地图缩放拖动、机动车店、充值、手机App。"
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for path in [root / "VShop APP" / "games.json", xr / "downloads" / "VShop-games.json"]:
    g = json.loads(path.read_text(encoding="utf-8"))
    for it in g["items"]:
        if it["id"] == "arica-kingdom":
            it["description"] = it["description"].replace("0.3.4v", "1.0.0v") + " 1.0.0：回收点/地图缩放/机动车/充值/手机。"
    path.write_text(json.dumps(g, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
q = xr / "arica-kingdom.html"; t = q.read_text(encoding="utf-8").replace("0.3.4v","1.0.0v").replace("0.3.4","1.0.0"); q.write_text(t, encoding="utf-8")
print("1.0.0v")
