import pathlib, json
p = pathlib.Path("README.md")
s = p.read_text(encoding="utf-8")
s = s.replace('''## 运行

直接双击 `Arica Kingdom.exe`。首次启动会解压运行库，可能需要几秒钟。''','''## 运行与登录

直接双击 `Arica Kingdom.exe`。首次启动会解压运行库，可能需要几秒钟。

**进入游戏前必须先登录 Vitual XRing 账号**：启动后输入 VTX 登录名与密码（Tab 切换输入框，Enter 登录）。
登录成功后，存档按账号分别保存为 `%APPDATA%\\AricaKingdom\\save_<账号>.json`；
换账号登录会读取各自独立的存档，互不覆盖。''')
s = s.replace('''- **存档**：`%APPDATA%\\AricaKingdom\\save.json`；DLC 权益存于 `entitlements.json`。''','''- **登录与存档**：启动先登录 Vitual XRing 账号；存档按账号分文件保存
  （`%APPDATA%\\AricaKingdom\\save_<账号>.json`），DLC 权益存于 `entitlements.json`。''')
p.write_text(s, encoding="utf-8")

xr = r"C:\Users\minec\Desktop\项目\GitHub\Vitual XRing"
p = pathlib.Path(xr + r"\shop.json")
d = json.loads(p.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"] == "arica-kingdom":
        it["description"] = ("自由3D第三人称城市生存游戏。154平方公里开放城市「伊吾市术枯区」：可进入的商店与地铁、"
                             "真实时间与真实天气、血量与饱食度、打工与买房。0.2.0v：1-9 物品栏、大街 60% 刷新空瓶子、"
                             "每 10 km 一座废品回收站、P 键小地图。需登录 Vitual XRing 账号，存档绑定账号。支持低/中/顶配三档画质。")
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

for path in [r"C:\Users\minec\Desktop\项目\GitHub\VShop APP\games.json",
             xr + r"\downloads\VShop-games.json"]:
    q = pathlib.Path(path)
    g = json.loads(q.read_text(encoding="utf-8"))
    for it in g["items"]:
        if it["id"] == "arica-kingdom":
            it["description"] = ("自由3D第三人称城市生存游戏。154平方公里开放城市、可进入的地铁与商店、真实时间与真实天气。"
                                 "0.2.0v：物品栏、空瓶子、废品回收站、P 键小地图。启动需登录 Vitual XRing 账号，存档绑定账号。")
    q.write_text(json.dumps(g, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("ok")
