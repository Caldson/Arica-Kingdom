import pathlib, json
# app: vehicle kinds & distance apply
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''                if self.taxi_ride is not None:
                    _veh = (self.player.pos, self.player.cam_yaw, "taxi")
                elif self.vehicle and self.riding and self.mode == "city":
                    _veh = (self.player.pos, self.player.yaw, "电动车" in self.vehicle.get("name", ""))''','''                if self.bus_ride is not None:
                    _veh = (self.player.pos, self.player.cam_yaw, "bus")
                elif self.taxi_ride is not None:
                    _veh = (self.player.pos, self.player.cam_yaw, "taxi")
                elif self.vehicle and self.riding and self.mode == "city":
                    _nm = self.vehicle.get("name", "")
                    _veh = (self.player.pos, self.player.yaw,
                            "car" if "雨琦" in _nm else ("电动车" in _nm))''')
s=s.replace('''            self.preset_radius = float(_d[_i])
            self.screens.open(ui.settings_screen(self))''','''            self.preset_radius = float(_d[_i])
            config.QUALITY[self.preset]["radius"] = float(_d[_i])
            self.apply_preset(self.preset)
            self.screens.open(ui.settings_screen(self))''')
p.write_text(s,encoding="utf-8")

# traffic: car + bus models
p=pathlib.Path("src/arica/traffic.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''            if _kind == "taxi":''','''            if _kind == "bus":
                self._add(_m @ tx(0, 1.30, 0) @ sc(9.6, 2.4, 2.5), (0.30, 0.55, 0.80))
                self._add(_m @ tx(0, 2.55, 0) @ sc(9.8, 0.18, 2.55), (0.85, 0.87, 0.90))
                for _bx in (-3.6, -1.2, 1.2, 3.6):
                    for _bz in (1.26, -1.26):
                        self._add(_m @ tx(_bx, 1.65, _bz) @ sc(1.6, 0.85, 0.05), (0.85, 0.95, 1.0))
                for _wx in (3.4, -3.4):
                    for _wz in (1.1, -1.1):
                        self._add(_m @ tx(_wx, 0.45, _wz) @ sc(0.9, 0.8, 0.25), (0.06, 0.06, 0.07))
                self._add(_m @ tx(0, 1.2, 2.55) @ sc(2.0, 0.6, 0.08), (0.95, 0.80, 0.15))
            elif _kind == "car":
                self._add(_m @ tx(0, 0.70, 0) @ sc(4.5, 0.95, 1.9), (0.90, 0.92, 0.96))
                self._add(_m @ tx(0, 1.35, 0) @ sc(2.2, 0.70, 1.75), (0.20, 0.30, 0.45))
                self._add(_m @ tx(0, 1.78, 0) @ sc(1.6, 0.22, 1.55), (0.92, 0.93, 0.97))
                for _wx in (1.5, -1.5):
                    for _wz in (0.86, -0.86):
                        self._add(_m @ tx(_wx, 0.3, _wz) @ sc(0.65, 0.6, 0.2), (0.05, 0.05, 0.06))
            elif _kind == "taxi":''')
p.write_text(s,encoding="utf-8")
print("7.1.0 models")
