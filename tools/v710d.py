import pathlib, json
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
# init fields
s=s.replace('''        self.vehicle_battery = 100.0''','''        self.vehicle_battery = 100.0
        self.preset_radius = 200.0
        self.fullscreen = False
        self.font_size_label = "默认"
        self.gui_scale_label = "100%"
        self.checkpoint_pass = False''')
# checkpoint + 4s interactions
s=s.replace('''            "vehicle_charge": "[E] %s · 充电 $5" % best.name,''','''            "vehicle_charge": "[E] %s · 充电 $5" % best.name,
            "checkpoint": "[E] %s · 缴纳 $1 通行费" % best.name,
            "4s": "[E] %s · 购车" % best.name,''')
s=s.replace('''        elif kind == "vehicle_charge":''','''        elif kind == "checkpoint":
            if self.checkpoint_pass:
                self.toast = "通行费已缴 · 可以前往其他城市（F7）"
            elif self.player.money >= 1.0:
                self.player.money -= 1.0
                self.money = self.player.money
                self.checkpoint_pass = True
                self._write_save(silent=True)
                self.toast = "已缴纳 $1 通行费 · 按 F7 前往其他城市"
            else:
                self.toast = "钱不够（通行费 $1）"
            self.toast_timer = 3.0
        elif kind == "4s":
            self.screens.open(ui.vehicle_screen(self))
            self.state = "vehicle"
        elif kind == "vehicle_charge":''')
# settings actions
s=s.replace('''        elif action == "phone_cities" or action == "travel_cities":''','''        elif action == "settings":
            self.screens.open(ui.settings_screen(self))
            self.state = "settings"
        elif action == "set_distance":
            _d = [50, 75, 100, 125, 150, 175, 200]
            _i = (_d.index(int(self.preset_radius)) + 1) % len(_d) if int(self.preset_radius) in _d else 0
            self.preset_radius = float(_d[_i])
            self.screens.open(ui.settings_screen(self))
        elif action == "set_fpscap":
            _c = [30, 45, 60, 75, 100, 125, 150, 175, 200]
            _i = (_c.index(self.fps_cap) + 1) % len(_c) if self.fps_cap in _c else 0
            self.fps_cap = _c[_i]
            self.screens.open(ui.settings_screen(self))
        elif action == "toggle_fullscreen":
            self.fullscreen = not self.fullscreen
            try:
                self.wnd.fullscreen = self.fullscreen
            except Exception:
                pass
            self.screens.open(ui.settings_screen(self))
        elif action == "cycle_quality":
            _order = ["low", "medium", "high"]
            _nxt = _order[(_order.index(self.preset) + 1) % 3]
            self.apply_preset(_nxt)
            self.preset_radius = config.QUALITY[_nxt]["radius"]
            self.screens.open(ui.settings_screen(self))
        elif action == "cycle_font":
            _f = ["微", "小", "默认", "大", "巨"]
            self.font_size_label = _f[(_f.index(self.font_size_label) + 1) % len(_f)]
            self.screens.open(ui.settings_screen(self))
        elif action == "cycle_gui":
            _g = ["100%", "125%", "150%", "175%", "225%", "250%"]
            self.gui_scale_label = _g[(_g.index(self.gui_scale_label) + 1) % len(_g)]
            self.screens.open(ui.settings_screen(self))
        elif action == "phone_cities" or action == "travel_cities":''')
# checkpoint gating for city travel
s=s.replace('''    def _city_screen(self):
        self.screens.open(ui.cities_screen(self))
        self.state = "cities"''','''    def _city_screen(self):
        if not self.checkpoint_pass and not self.grant_all:
            self.toast = "请先到公安检查站缴纳 $1 通行费"
            self.toast_timer = 3.0
            return
        self.screens.open(ui.cities_screen(self))
        self.state = "cities"''')
# consume pass on arrival
s=s.replace('''        self._save_return()
        self.screens.close()
        self._enter_room(interiors.build_district(self.gfx, f"{city_key}:{name}",''','''        self.checkpoint_pass = False
        self._save_return()
        self.screens.close()
        self._enter_room(interiors.build_district(self.gfx, f"{city_key}:{name}",''')
p.write_text(s,encoding="utf-8")

# pause screen settings entry
p=pathlib.Path("src/arica/ui.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        {"label": "DLC 商店", "action": "dlc"},''','''        {"label": "DLC 商店", "action": "dlc"},
        {"label": "设置", "action": "settings"},''',1)
p.write_text(s,encoding="utf-8")
print("7.1.0 app settings/checkpoint")
