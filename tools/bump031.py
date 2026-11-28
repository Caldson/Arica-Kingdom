# -*- coding: utf-8 -*-
"""Version 0.3.1v bump + store metadata."""
import json
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
STORE = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub")

cfg = ROOT / "src" / "arica" / "config.py"
s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "0.3.0v"', 'GAME_VERSION = "0.3.1v"')
cfg.write_text(s, encoding="utf-8")

vi = ROOT / "build" / "version_info.txt"
s = vi.read_text(encoding="utf-8", errors="replace")
s = s.replace("0.3.0.0", "0.3.1.0").replace("0.3.0v", "0.3.1v").replace("0, 3, 0, 0", "0, 3, 1, 0")
vi.write_text(s, encoding="utf-8")

rd = ROOT / "README.md"
s = rd.read_text(encoding="utf-8").replace("0.3.0v", "0.3.1v").replace("0.3.0", "0.3.1")
rd.write_text(s, encoding="utf-8")

xr = STORE / "Vitual XRing"
p = xr / "shop.json"
d = json.loads(p.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"] == "arica-kingdom":
        it["gameVersion"] = "0.3.1v"
        it["description"] = it["description"].replace("0.3.0v", "0.3.1v")
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

for path in [STORE / "VShop APP" / "games.json", xr / "downloads" / "VShop-games.json"]:
    g = json.loads(path.read_text(encoding="utf-8"))
    for it in g["items"]:
        if it["id"] == "arica-kingdom":
            if "version" in it:
                it["version"] = "0.3.1v"
            it["description"] = it["description"].replace("0.3.0v", "0.3.1v")
    path.write_text(json.dumps(g, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

html = xr / "arica-kingdom.html"
s = html.read_text(encoding="utf-8").replace("0.3.0v", "0.3.1v").replace("0.3.0", "0.3.1")
html.write_text(s, encoding="utf-8")

# keep a copy of the provided line-1 icon for future use
src = pathlib.Path(r"C:\Users\minec\.dsh\attachments\v1\objects\bc\bc024a420bd43a84754bfe8dc070c8a7f312759aa627ce6048a25d04d92b896b")
if src.exists():
    from PIL import Image
    im = Image.open(src).convert("RGB")
    im.save(ROOT / "assets" / "line1.png")
    print("line1 icon saved", im.size)
print("bumped to 0.3.1v")
