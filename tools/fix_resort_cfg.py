import pathlib, re
p = pathlib.Path("src/arica/config.py")
s = p.read_text(encoding="utf-8")
new = '''    "arica-kingdom-dlc-resort-island": {
        "name": "APRICTRA 度假岛",
        "price": "750.00",
        "original_price": "1000.00",
        "where": "Vitual XRing 商店、游戏内",
        "desc": "5 km² 度假岛：沙滩、50 家酒店、泳池与海景；手机 APP 购票 $30、酒店 $75/天。",
    },'''
s = re.sub(r'    "arica-kingdom-dlc-resort-island": \{.*?\n    \},', new, s, count=1, flags=re.S)
s = s.replace('FOR_SALE = [k for k, v in DLC.items() if v["where"] != "无"]',
              'FOR_SALE = [k for k, v in DLC.items() if v["where"] not in ("无", "即将推出")]')
p.write_text(s, encoding="utf-8")
print("resort entry fixed")
