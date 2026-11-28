import pathlib, json, re

# version info
p = pathlib.Path("build/version_info.txt")
s = p.read_text(encoding="utf-8")
s = s.replace("filevers=(0, 1, 0, 0)", "filevers=(0, 2, 0, 0)").replace("prodvers=(0, 1, 0, 0)", "prodvers=(0, 2, 0, 0)")
s = s.replace("'0.1.0.0'", "'0.2.0.0'").replace("'0.1.0v'", "'0.2.0v'")
p.write_text(s, encoding="utf-8")

# cover version text
p = pathlib.Path("tools/make_assets.py")
s = p.read_text(encoding="utf-8")
s = s.replace('d.text((172, 226), "OPEN WORLD  ·  SURVIVAL  ·  0.1.0v"', 'd.text((172, 226), "OPEN WORLD  ·  SURVIVAL  ·  0.2.0v"')
s = s.replace('d.text((172, 830), "版本 0.1.0v"', 'd.text((172, 830), "版本 0.2.0v"')
p.write_text(s, encoding="utf-8")

# README
p = pathlib.Path("README.md")
s = p.read_text(encoding="utf-8")
s = s.replace("# Arica Kingdom 0.1.0v", "# Arica Kingdom 0.2.0v")
s = s.replace('''## 已实现内容''','''## 0.2.0 新增

- **1–9 物品栏**：底部 9 格快捷栏，数字键直接使用（食物/饮料/药品），空瓶与购买品自动入栏并堆叠。
- **大街瓶子**：人行道与路边按 **60%** 概率刷新空瓶子（每 9 m 一个刷新点），按 E 拾取，每只 **$1.00**。
- **废品回收站**：地图四周按约 **10 km** 间距设 4 座（东/西/南/北，坐标 ±5.2 km），带围栏、地磅、废料堆和门卫棚；在门口按 E 全部出售空瓶。
- **P 键小地图**：220 m 范围实时小地图，显示道路、商店/地铁/单车/回收站、空瓶子与朝向；超出范围的回收站会贴边指示。
- **远期道路**：从城区沿伊甸路/中央大街修了 4 条约 5 km 的进场道路，直达回收站。

## 已实现内容''')
p.write_text(s, encoding="utf-8")

# XRing shop.json
p = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub\Vitual XRing\shop.json")
d = json.loads(p.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"] == "arica-kingdom":
        it["gameVersion"] = "0.2.0v"
        it["description"] = ("自由3D第三人称城市生存游戏。154平方公里开放城市「伊吾市术枯区」："
                             "可进入的商店与地铁、真实时间与真实天气、血量与饱食度、打工与买房。"
                             "0.2.0v 新增：1-9 物品栏、大街 60% 刷新空瓶子、每 10 km 一座废品回收站、P 键小地图。"
                             "支持低/中/顶配三档画质。")
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# VShop games.json + deployed copy
for path in [r"C:\Users\minec\Desktop\项目\GitHub\VShop APP\games.json",
             r"C:\Users\minec\Desktop\项目\GitHub\Vitual XRing\downloads\VShop-games.json"]:
    q = pathlib.Path(path)
    g = json.loads(q.read_text(encoding="utf-8"))
    for it in g["items"]:
        if it["id"] == "arica-kingdom":
            it["description"] = ("自由3D第三人称城市生存游戏。154平方公里开放城市、可进入的地铁与商店、真实时间与真实天气。"
                                 "0.2.0v：物品栏、空瓶子、废品回收站、P 键小地图。")
    q.write_text(json.dumps(g, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# landing page version mentions
p = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub\Vitual XRing\arica-kingdom.html")
s = p.read_text(encoding="utf-8")
s = s.replace("0.1.0v", "0.2.0v")
p.write_text(s, encoding="utf-8")
print("ok")
