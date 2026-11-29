import json, pathlib
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
p = xr/"shop.json"; d = json.loads(p.read_text(encoding="utf-8"))
items = d["游戏"]; ids = {i["id"] for i in items}
areas = {"sanzhe":"伊吾市叁哲区 127 km²", "yute":"伊吾市雨特区 138 km²",
         "larst-upper":"伊吾市拉尔斯特上旗 33 km²（农村）", "larst-lower":"伊吾市拉尔斯特下旗 25 km²（农村）"}
for key, desc in areas.items():
    iid = "arica-kingdom-dlc-district-" + key
    for it in items:
        if it["id"] == iid:
            it.update({"price":"50.00","stock":9999,"description":desc + "，正式上线。"})
if "arica-kingdom-dlc-district-bundle" not in ids:
    items.append({"id":"arica-kingdom-dlc-district-bundle","name":"伊吾市扩展地区同捆包",
                  "price":"175.00","originalPrice":"200.00",
                  "description":"叁哲区、雨特区、拉尔斯特上旗、下旗，四区合计 323 km²，省 25 VTX。",
                  "type":"dlc","gameId":"arica-kingdom","bundle":True,
                  "bundleItems":[f"arica-kingdom-dlc-district-{k}" for k in areas],
                  "manufacturer":"XRing Studios","stock":9999,"virtual":True,"image":"images/arica-kingdom.png"})
if "arica-kingdom-dlc-metro-7" not in ids:
    items.append({"id":"arica-kingdom-dlc-metro-7","name":"7号线地铁","price":"500.00",
                  "description":"7号线地铁，含度假岛站。","type":"dlc","gameId":"arica-kingdom",
                  "manufacturer":"XRing Studios","stock":9999,"virtual":True,"image":"images/arica-kingdom-dlc-metro-7.png"})
for it in items:
    if it["id"] == "arica-kingdom":
        it["gameVersion"] = "3.0.0v"
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("store 3.0.0")
