import json, pathlib, re, time, shutil, sys
sys.path.insert(0, "src")
from arica.app import GameApp
p = pathlib.Path(r"C:\Users\minec\AppData\Roaming\AricaKingdom\save_Kitawaga.json")
text = p.read_text(encoding="utf-8")
try:
    json.loads(text)
    print("save is valid, no repair needed")
except Exception:
    data = GameApp._salvage_save(text)
    print("salvaged:", data)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    shutil.copy2(p, p.with_suffix(".json.corrupt-" + stamp))
    out = {
        "version": "0.2.0v",
        "account": "Kitawaga",
        "saved_at": time.strftime("%Y-%m-%d %H:%M:%S") + " (repaired)",
        "money": data.get("money", 120.0),
        "hp": data.get("hp", 100.0),
        "hunger": data.get("hunger", 100.0),
        "house": bool(data.get("house", False)),
        "dlc": [],
        "pos": data.get("pos"),
        "inv": data.get("inv", []),
        "bottles": [],
        "minimap": True,
    }
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("repaired ->", p, "money", out["money"], "house", out["house"], "pos", out["pos"])
