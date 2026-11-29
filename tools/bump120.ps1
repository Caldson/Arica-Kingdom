import pathlib, json
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "1.1.1v"','GAME_VERSION = "1.2.0v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("1.1.1.0","1.2.0.0").replace("1.1.1v","1.2.0v").replace("1, 1, 1, 0","1, 2, 0, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("1.1.1v","1.2.0v").replace("1.1.1","1.2.0")
s = s.replace("## 1.0.0 新内容", """## 1.2.0 新内容

- **所有商店统一货架**：33 家店卖同一套 8 种商品（水/面包/能量饮料/苹果/牛肉面/手电筒/鲜花/手机），不再有的店有、有的店没有；
- **公交车**：全市 10 个公交站，站台按 E 选目的地，票价 $1，自动乘车前往；路上有 3 辆公交车和 28 辆汽车按车道行驶；
- **红绿灯**：主要路口有真实信号灯（南北/东西相位轮换，红绿灯会变色），汽车会在红灯前停车等待。

## 1.0.0 新内容""", 1)
rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom":
        it["gameVersion"]="1.2.0v"; it["description"]=it["description"].replace("1.1.1v","1.2.0v")+" 1.2.0：统一商店货架、公交车与公交站、红绿灯与行驶车辆。"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
for path in [root/"VShop APP"/"games.json", xr/"downloads"/"VShop-games.json"]:
    g = json.loads(path.read_text(encoding="utf-8"))
    for it in g["items"]:
        if it["id"]=="arica-kingdom": it["description"]=it["description"].replace("1.1.1v","1.2.0v")
    path.write_text(json.dumps(g, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
q = xr/"arica-kingdom.html"; q.write_text(q.read_text(encoding="utf-8").replace("1.1.1v","1.2.0v").replace("1.1.1","1.2.0"), encoding="utf-8")
print("1.2.0v")
