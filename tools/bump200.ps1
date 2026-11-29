import pathlib, json
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "1.3.3v"','GAME_VERSION = "2.0.0v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("1.3.3.0","2.0.0.0").replace("1.3.3v","2.0.0v").replace("1, 3, 3, 0","2, 0, 0, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("1.3.3v","2.0.0v").replace("1.3.3","2.0.0")
s = s.replace("## 1.2.0 新内容", """## 2.0.0 新内容

- **首都：伊吾市**；
- **APRICTRA 度假岛正式开放**：5 km²，DLC 售价 **750 VTX**（原计划 1000，省 250）；购买前可在东侧码头远眺，但不能登岛；
- 岛上有 **50 家酒店**、沙滩、泳池、泳池吧、棕榈树与海景；手机 APP「APRICTRA度假岛」购票（$30）和订酒店（$75/天）后到码头按 E 登岛；
- 新增即将推出的地区 DLC：伊吾市叁哲区 / 雨特区 / 拉尔斯特上旗 / 拉尔斯特下旗（商店显示 [即将推出]）。

## 1.2.0 新内容""",1)
rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="2.0.0v"; it["description"]=it["description"].replace("1.3.3v","2.0.0v")+" 首都：伊吾市；APRICTRA度假岛已开放（750 VTX）。"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
for path in [root/"VShop APP"/"games.json", xr/"downloads"/"VShop-games.json"]:
    g = json.loads(path.read_text(encoding="utf-8"))
    for it in g["items"]:
        if it["id"]=="arica-kingdom": it["description"]=it["description"].replace("1.3.3v","2.0.0v")+" 首都：伊吾市。"
    path.write_text(json.dumps(g, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
q = xr/"arica-kingdom.html"; q.write_text(q.read_text(encoding="utf-8").replace("1.3.3v","2.0.0v").replace("1.3.3","2.0.0").replace("首都","首都：伊吾市"), encoding="utf-8")
print("2.0.0v")
