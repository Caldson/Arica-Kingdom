import pathlib, json
p = pathlib.Path("src/arica/app.py"); s = p.read_text(encoding="utf-8")
s = s.replace("g.fog_density = min(old_fog, 0.0022)", "g.fog_density = min(old_fog, 0.0006)")
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/arica/interiors.py"); s = p.read_text(encoding="utf-8")
s = s.replace('b.box_i(0, 60.0, -560.0, 1900.0, 220.0, 6.0, (0.42, 0.68, 0.92), emissive=1.0)',
              'b.box_i(0, 60.0, -320.0, 1900.0, 220.0, 6.0, (0.42, 0.68, 0.92), emissive=1.0)')
s = s.replace('''        self.spawn = (0.0, 0.0, 320.0)''','''        for i in range(14):
            px = -90 + i * 14.0
            pz = 250 + (i % 3) * 26.0
            b.box_i(px, 0.0, pz, 0.5, 7.0, 0.5, (0.42, 0.30, 0.18))
            for a in range(5):
                ang = a * 1.2566
                b.cone_i(px + math.cos(ang) * 2.2, 7.0, pz + math.sin(ang) * 2.2,
                         2.8, 1.2, 2.8, (0.22, 0.62, 0.28))
        self.spawn = (0.0, 0.0, 320.0)''')
p.write_text(s, encoding="utf-8")
# store: resort 750 + district coming soon
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
items = d.get("游戏", [])
ids = {i["id"] for i in items}
for it in items:
    if it["id"] == "arica-kingdom-dlc-resort-island":
        it.update({"name": "APRICTRA 度假岛", "price": "750.00", "originalPrice": "1000.00",
                   "description": "5 km² 度假岛：沙滩、50 家酒店、泳池、码头；手机 APP 购票 $30，酒店 $75/天。",
                   "type": "dlc", "gameId": "arica-kingdom", "manufacturer": "XRing Studios",
                   "stock": 9999, "virtual": True, "image": "images/arica-kingdom.png"})
for did, dname in [("sanzhe", "伊吾市叁哲区 [即将推出]"), ("yute", "伊吾市雨特区 [即将推出]"),
                   ("larst-upper", "伊吾市拉尔斯特上旗 [即将推出]"), ("larst-lower", "伊吾市拉尔斯特下旗 [即将推出]")]:
    key = "arica-kingdom-dlc-district-" + did
    if key not in ids:
        items.append({"id": key, "name": dname, "price": "0.00", "description": "即将推出，敬请期待。",
                      "type": "dlc", "gameId": "arica-kingdom", "manufacturer": "XRing Studios",
                      "stock": 0, "virtual": True, "image": "images/arica-kingdom.png"})
items.append({"id": "meta-capital"}) if False else None
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("resort tweaks + store")
