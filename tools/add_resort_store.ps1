import json, pathlib
p = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub\Vitual XRing\shop.json")
d = json.loads(p.read_text(encoding="utf-8"))
items = d["游戏"]
if not any(i["id"] == "arica-kingdom-dlc-resort-island" for i in items):
    items.append({
        "id": "arica-kingdom-dlc-resort-island",
        "name": "APRICTRA 度假岛",
        "price": "750.00",
        "originalPrice": "1000.00",
        "description": "5 km² 度假岛：沙滩、50 家酒店、泳池与海景。手机 APP 购票 $30，酒店 $75/天，码头登岛。",
        "type": "dlc",
        "gameId": "arica-kingdom",
        "manufacturer": "XRing Studios",
        "stock": 9999,
        "virtual": True,
        "image": "images/arica-kingdom-dlc-resort-island.png",
    })
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("resort DLC added")
