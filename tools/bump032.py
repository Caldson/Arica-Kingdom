# -*- coding: utf-8 -*-
"""0.3.2v: metro DLC lines released, line 1 fully open."""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
STORE = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub")

cfg = ROOT / "src" / "arica" / "config.py"
s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "0.3.1v"', 'GAME_VERSION = "0.3.2v"')
cfg.write_text(s, encoding="utf-8")

vi = ROOT / "build" / "version_info.txt"
s = vi.read_text(encoding="utf-8", errors="replace")
s = s.replace("0.3.1.0", "0.3.2.0").replace("0.3.1v", "0.3.2v").replace("0, 3, 1, 0", "0, 3, 2, 0")
vi.write_text(s, encoding="utf-8")

rd = ROOT / "README.md"
s = rd.read_text(encoding="utf-8").replace("0.3.1v", "0.3.2v").replace("0.3.1", "0.3.2")
if "## 地铁线路" not in s:
    s = s.replace("## 操作", """## 地铁线路

- **1 号线**：三奇站 ⇄ 伊甸路站 ⇄ 五区站 ⇄ 北海道站 ⇄ 雨特萨大学站，**全部 5 站已开通**（原施工站已解封）；
- **2–6 号线**：DLC 内容，每线 4–5 站，站点入口分布全城；
  - **地铁号线集合** 2250.00 VTX（原价 2500.00，省 250）：一次解锁 2–6 号线；
  - 单线 **500.00 VTX**，可独立购买；
  - 购买位置：Vitual XRing 商店（同捆包/独立发售）或游戏内 F4 DLC 商店；
  - 未解锁时走到 2–6 号线入口会提示并打开 DLC 商店。
- 每条线独立售票（$1）、独立站台与列车，站台/站厅/列车标识使用对应线路颜色和编号。

## 操作""")
rd.write_text(s, encoding="utf-8")

xr = STORE / "Vitual XRing"
p = xr / "shop.json"
d = json.loads(p.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"] == "arica-kingdom":
        it["gameVersion"] = "0.3.2v"
        it["description"] = (it["description"].replace("0.3.1v", "0.3.2v")
                             + " 0.3.2v：1号线5站全部开通；2–6号线DLC上架（集合2250、单线500）。")
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

for path in [STORE / "VShop APP" / "games.json", xr / "downloads" / "VShop-games.json"]:
    g = json.loads(path.read_text(encoding="utf-8"))
    for it in g["items"]:
        if it["id"] == "arica-kingdom":
            it["description"] = it["description"].replace("0.3.1v", "0.3.2v")
    path.write_text(json.dumps(g, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

html = xr / "arica-kingdom.html"
s = html.read_text(encoding="utf-8").replace("0.3.1v", "0.3.2v").replace("0.3.1", "0.3.2")
html.write_text(s, encoding="utf-8")
print("bumped to 0.3.2v")
