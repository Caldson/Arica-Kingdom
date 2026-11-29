import pathlib, json
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
# methods before _enter_district
s=s.replace('''    def _enter_district(self, poi):''','''    def _travel_district(self, city_key, name, area, dlc):
        from . import cities as C
        city = C.CITIES[city_key]
        if dlc == "coming":
            self.toast = f"{city['name']}·{name} 即将推出"
            self.toast_timer = 2.6
            return
        if dlc and dlc not in self.owned_dlc and not self.grant_all:
            self.toast = f"{name} 是 DLC 区域 · 请先购买"
            self.toast_timer = 3.0
            self.screens.open(ui.dlc_screen(self))
            self.state = "dlc"
            return
        rural = area < 120 and ("拉尔斯特" in name or area < 80)
        self._save_return()
        self.screens.close()
        self._enter_room(interiors.build_district(self.gfx, f"{city_key}:{name}",
                         f"{city['name']}·{name}", area, rural),
                         f"{city['name']} · {name} · {area} km²")
        self.state = "play"
        self.toast = f"已到达 {city['name']}·{name}（{area} km²）"
        self.toast_timer = 3.4

    def _city_screen(self):
        self.screens.open(ui.cities_screen(self))
        self.state = "cities"

    def _enter_district(self, poi):''')
# action handlers near phone_taxi
s=s.replace('''        elif action == "phone_taxi":''','''        elif action == "phone_cities" or action == "travel_cities":
            self._city_screen()
        elif action == "travel_city":
            self.screens.open(ui.districts_screen(self, item["city"]))
            self.state = "districts"
        elif action == "travel_back":
            self._city_screen()
        elif action == "travel_district":
            self._travel_district(item["city"], item["district"], item["area"], item["dlc"])
        elif action == "phone_taxi":''')
# F7 cities, F12 texas code
s=s.replace('''        elif key == K.F5:''','''        elif key == K.F7 and self.state in ("play", "pause"):
            self._city_screen()
        elif key == K.F12 and self.state in ("play", "pause"):
            self._texas_code()
        elif key == K.F5:''')
# texas code method
s=s.replace('''    def _travel_district(self, city_key, name, area, dlc):''','''    def _texas_code(self):
        try:
            import tkinter as tk
            from tkinter import simpledialog
            root = tk.Tk(); root.withdraw()
            code = simpledialog.askstring("兑换码", "输入德克萨斯市兑换码：", parent=root)
            root.destroy()
        except Exception:
            code = None
        if code and code.strip().upper() == "CHARGOCCTVOBE":
            self.owned_dlc.add("arica-kingdom-dlc-texas")
            self._write_save(silent=True)
            self.toast = "兑换成功：德克萨斯市已解锁"
        else:
            self.toast = "兑换码无效"
        self.toast_timer = 3.0

    def _travel_district(self, city_key, name, area, dlc):''')
p.write_text(s,encoding="utf-8")
print("7.1.0 part2")
