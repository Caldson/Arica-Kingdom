import pathlib, re
p = pathlib.Path("src/arica/config.py")
s = p.read_text(encoding="utf-8")
new = '''    "arica-kingdom-dlc-metro-collection": {
        "name": "地铁号线集合",
        "price": "2250.00",
        "original_price": "2500.00",
        "bundle": [
            "arica-kingdom-dlc-metro-2", "arica-kingdom-dlc-metro-3",
            "arica-kingdom-dlc-metro-4", "arica-kingdom-dlc-metro-5",
            "arica-kingdom-dlc-metro-6",
        ],
        "where": "Vitual XRing 商店（同捆包、独立发售）、游戏内",
        "desc": "一次解锁 2–6 号线全部线路，比单买省 250.00 VTX。",
    },'''
s = re.sub(r'    "arica-kingdom-dlc-metro-collection": \{.*?\n    \},', new, s, count=1, flags=re.S)
p.write_text(s, encoding="utf-8")
print("collection patched")
