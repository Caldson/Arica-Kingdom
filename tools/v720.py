import pathlib, json, math
p=pathlib.Path("src/arica/interiors.py"); s=p.read_text(encoding="utf-8")
# after roads in DistrictInterior.build, before spawn
s=s.replace('''        self.spawn = (0.0, 0.0, h - 70.0)''','''        # ---- district POIs (scaled by area) ----
        _n_nb = max(6, int(self.area * 0.6))
        _n_school = max(1, int(self.area / 45))
        _n_shop = max(4, int(self.area / 12))
        _n_rec = max(3, int(self.area / 14))
        self.poi_counts = {"neighborhood": _n_nb, "school": _n_school,
                           "shop": _n_shop, "recycle": _n_rec}
        _span = side * 0.42
        for i in range(min(_n_shop, 18)):
            a = i * 2.399
            rr = _span * (0.3 + 0.65 * ((i * 37) % 100) / 100.0)
            sx = math.cos(a) * rr
            sz = math.sin(a) * rr
            b.box_i(sx, 0.0, sz, 10.0, 4.5, 8.0, (0.88, 0.84, 0.72))
            b.box_i(sx, 4.5, sz, 11.0, 0.7, 9.0, (0.35, 0.55, 0.85), emissive=0.4)
            self.add_point(sx, sz, 7.0, f"{self.dname}商店·{i + 1}号", "district_shop")
        for i in range(min(_n_school, 6)):
            a = i * 3.14 + 0.7
            rr = _span * (0.75 + 0.15 * i)
            sx, sz = math.cos(a) * rr, math.sin(a) * rr
            b.box_i(sx, 0.0, sz, 26.0, 10.0, 18.0, (0.86, 0.86, 0.80))
            b.box_i(sx, 10.0, sz, 28.0, 1.2, 20.0, (0.55, 0.30, 0.25))
            self.add_point(sx, sz, 12.0, f"{self.dname}学校·{i + 1}号", "district_info")
        for i in range(min(_n_rec, 10)):
            a = i * 1.71 + 1.2
            rr = _span * (0.55 + 0.3 * ((i * 53) % 100) / 100.0)
            sx, sz = math.cos(a) * rr, math.sin(a) * rr
            b.box_i(sx, 0.0, sz, 5.0, 2.4, 4.0, (0.35, 0.55, 0.40))
            b.box_i(sx, 2.4, sz, 5.4, 0.4, 4.4, (0.95, 0.70, 0.20), emissive=0.5)
            self.add_point(sx, sz, 6.0, f"{self.dname}废品回收点·{i + 1}号", "district_recycle")
        self.spawn = (0.0, 0.0, h - 70.0)''')
p.write_text(s,encoding="utf-8")

# app handlers for district shop/info/recycle
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        elif action == "mall_info":''','''        elif action == "district_shop":
            shop = interiors.SimpleShop("社区商店", "商店", [("矿泉水", 2.0, 2, "drink"),
                    ("面包", 3.0, 10, "food"), ("能量饮料", 5.0, 4, "drink"),
                    ("手电筒", 8.0, 0, "tool")])
            self.screens.open(ui.shop_screen(self, shop))
            self.state = "shop"
        elif action == "district_recycle":
            self.start_recycle()
        elif action == "mall_info":''')
# counts in enter toast
s=s.replace('''        self.toast = f"已到达 {city['name']}·{name}（{area} km²）"''','''        _pc = getattr(self.interior, "poi_counts", {})
        self.toast = (f"已到达 {city['name']}·{name}（{area} km²）· 小区 {_pc.get('neighborhood', 0)} / "
                      f"学校 {_pc.get('school', 0)} / 商店 {_pc.get('shop', 0)} / 回收点 {_pc.get('recycle', 0)}")''')
p.write_text(s,encoding="utf-8")
print("7.2.0 district POIs")
