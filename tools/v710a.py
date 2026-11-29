import pathlib, json
# interiors: density scaling by area
p=pathlib.Path("src/arica/interiors.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        if self.rural:
            for i in range(70):
                fx = -h + 60 + (i % 8) * (side / 8.5)
                fz = -h + 60 + (i // 8) * (side / 5.5)''','''        _n = max(24, min(120, int(self.area * 0.45)))
        _cols = max(6, min(14, int(math.sqrt(self.area) / 2.2)))
        self.farm_count = _n
        self.block_count = 0
        if self.rural:
            for i in range(_n):
                fx = -h + 60 + (i % _cols) * (side / (_cols + 0.8))
                fz = -h + 60 + (i // _cols) * (side / (max(4, _n // _cols) + 0.8))''')
s=s.replace('''            for i in range(24):
                fx = -h + 80 + (i % 4) * (side / 4.5)
                fz = -h + 120 + (i // 4) * (side / 4.5)''','''            for i in range(max(8, _n // 4)):
                fx = -h + 80 + (i % 4) * (side / 4.5)
                fz = -h + 120 + (i // 4) * (side / 4.5)''')
s=s.replace('''            for gx in range(13):
                for gz in range(13):''','''            _g = max(7, min(18, int(math.sqrt(self.area) * 1.25)))
            for gx in range(_g):
                for gz in range(_g):''')
s=s.replace('''                    hh = 12.0 + ((gx * 7 + gz * 5) % 9) * 4.0''','''                    self.block_count += 1
                    hh = 12.0 + ((gx * 7 + gz * 5) % 9) * 4.0''')
p.write_text(s,encoding="utf-8")

# ui: city + district screens and phone entry
p=pathlib.Path("src/arica/ui.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''def taxi_screen(app):''','''def cities_screen(app):
    from . import cities as C
    items = []
    for key, city in C.CITIES.items():
        items.append({"label": city["name"],
                      "sub": f"{len(city['districts'])} 个区 · 点击选择",
                      "action": "travel_city", "city": key})
    items.append({"label": "关闭", "action": "close"})
    return Screen("cities", "城际交通 · 选择城市", items,
                  footer="↑↓ 选择   Enter 进入   Esc 关闭",
                  detail="伊吾市 ↔ 于科尔斯市 / 亚马市 / 四奇市 / 德克萨斯市 / 库尔多阿瑞萨国际交流市")


def districts_screen(app, city_key):
    from . import cities as C
    city = C.CITIES[city_key]
    items = []
    for name, area, dlc in city["districts"]:
        if dlc == "coming":
            sub = f"{area} km² · 即将推出"
        elif dlc:
            sub = f"{area} km² · DLC"
        else:
            sub = f"{area} km²"
        items.append({"label": name, "sub": sub, "action": "travel_district",
                      "city": city_key, "district": name, "area": area, "dlc": dlc})
    items.append({"label": "返回", "action": "travel_back"})
    return Screen("districts", f"{city['name']} · 选择区域", items,
                  footer="↑↓ 选择   Enter 前往   Esc 返回")


def taxi_screen(app):''')
s=s.replace('''        {"label": "打车", "sub": "搜索/选择目的地，第一人称乘车", "action": "phone_taxi"},''','''        {"label": "打车", "sub": "搜索/选择目的地，第一人称乘车", "action": "phone_taxi"},
        {"label": "城际交通", "sub": "前往其他城市/区域", "action": "phone_cities"},''')
p.write_text(s,encoding="utf-8")
print("7.1.0 part1")
