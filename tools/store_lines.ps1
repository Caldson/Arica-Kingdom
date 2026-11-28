import pathlib, json
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace("print(\"MFLOW platform train\", self.metro.train_at(st) is not None)",
              "print(\"MFLOW platform train\", self.metro.train_at(st, self.current_line) is not None)")
s = s.replace("self.toast = self.metro.status_text(station)", "self.toast = self.metro.status_text(station, line)")
p.write_text(s, encoding="utf-8")

# ---- store items
xr = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub\Vitual XRing")
shop = xr / "shop.json"
d = json.loads(shop.read_text(encoding="utf-8"))
items = d["游戏"]
ids = {it["id"] for it in items}
colors = {2: (0.20, 0.78, 0.82), 3: (0.35, 0.85, 0.35), 4: (0.92, 0.50, 0.25),
          5: (0.93, 0.45, 0.70), 6: (0.12, 0.14, 0.62)}
new = [{
    "id": "arica-kingdom-dlc-metro-collection",
    "name": "地铁号线集合",
    "price": "2250.00",
    "originalPrice": "2500.00",
    "description": "一次解锁 Arica Kingdom 的 2–6 号线全部地铁线路（原价 2500.00 VTX，省 250.00 VTX）。",
    "type": "dlc",
    "gameId": "arica-kingdom",
    "bundle": True,
    "bundleItems": [f"arica-kingdom-dlc-metro-{i}" for i in range(2, 7)],
    "manufacturer": "Arica Studio / XRing",
    "stock": 9999,
    "virtual": True,
    "image": "images/arica-kingdom-dlc-metro-collection.png",
}]
for i in range(2, 7):
    new.append({
        "id": f"arica-kingdom-dlc-metro-{i}",
        "name": f"{i}号线地铁",
        "price": "500.00",
        "description": f"解锁 Arica Kingdom 的 {i} 号线地铁及其全部车站；也可通过「地铁号线集合」一次解锁 2–6 号线。",
        "type": "dlc",
        "gameId": "arica-kingdom",
        "manufacturer": "Arica Studio / XRing",
        "stock": 9999,
        "virtual": True,
        "image": f"images/arica-kingdom-dlc-metro-{i}.png",
    })
for it in new:
    if it["id"] not in ids:
        items.append(it)
shop.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("store dlc added")
