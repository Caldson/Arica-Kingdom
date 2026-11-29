import pathlib, json
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")

# guest flag init
s=s.replace('''        self.taxi_dest = None''','''        self.taxi_dest = None
        self.guest = False''')

# G key on login screen
s=s.replace('''        if self.search_active:''','''        if self.state == "login" and key == K.G and not self.login.get("busy"):
            self.guest = True
            self.account = None
            self.account_name = "游客"
            self.state = "play"
            self.playing = True
            self.screens.close()
            self.player.money = self.money
            self.player.hp = self.hp
            self.player.hunger = self.hunger
            self._set_mouse(True)
            self.toast = "游客模式：不能充值、不能买 DLC、不能保存"
            self.toast_timer = 4.0
            return
        if self.search_active:''',1)

# guards: topup / dlc / save
s=s.replace('''    def _open_topup(self, usd):''','''    def _open_topup(self, usd):
        if getattr(self, "guest", False):
            self.toast = "游客模式不能充值"
            self.toast_timer = 2.4
            return''')
s=s.replace('''    def _buy_dlc(self, key):''','''    def _buy_dlc(self, key):
        if getattr(self, "guest", False):
            self.toast = "游客模式不能购买 DLC"
            self.toast_timer = 2.4
            return''')
s=s.replace('''    def _write_save(self, silent=False):''','''    def _write_save(self, silent=False):
        if getattr(self, "guest", False):
            return''')

# HUD location: show interior title instead of city coords
s=s.replace('''ui.text(f"伊甸路·市中心 ({self.player.pos[0]/W.S:.0f}, {self.player.pos[2]/W.S:.0f})"''','''ui.text((self.interior_title if self.mode == "interior" else f"伊甸路·市中心 ({self.player.pos[0]/W.S:.0f}, {self.player.pos[2]/W.S:.0f})")''')

# taxi car model: pass vehicle tuple to traffic
s=s.replace('''                if self.vehicle and self.riding and self.mode == "city":
                    _veh = (self.player.pos, self.player.yaw, "电动车" in self.vehicle.get("name", ""))''','''                if self.taxi_ride is not None:
                    _veh = (self.player.pos, self.player.cam_yaw, "taxi")
                elif self.vehicle and self.riding and self.mode == "city":
                    _veh = (self.player.pos, self.player.yaw, "电动车" in self.vehicle.get("name", ""))''')
p.write_text(s,encoding="utf-8")

# traffic: taxi body when kind == taxi
p=pathlib.Path("src/arica/traffic.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        if vehicle is not None:
            _p, _yaw, _ebike = vehicle
            _m = tx(float(_p[0]), 0.0, float(_p[2])) @ ry(float(_yaw))
            _col = (0.20, 0.55, 0.85) if _ebike else (0.85, 0.25, 0.25)''','''        if vehicle is not None:
            _p, _yaw, _kind = vehicle
            _m = tx(float(_p[0]), 0.0, float(_p[2])) @ ry(float(_yaw))
            if _kind == "taxi":
                self._add(_m @ tx(0, 0.75, 0) @ sc(4.2, 1.05, 1.9), (0.95, 0.78, 0.10))
                self._add(_m @ tx(0, 1.45, 0) @ sc(2.1, 0.75, 1.75), (0.92, 0.80, 0.18))
                self._add(_m @ tx(0, 1.9, 0) @ sc(0.7, 0.25, 0.5), (0.10, 0.10, 0.12))
                for _wx in (1.4, -1.4):
                    for _wz in (0.84, -0.84):
                        self._add(_m @ tx(_wx, 0.3, _wz) @ sc(0.7, 0.6, 0.2), (0.05, 0.05, 0.06))
                return
            _ebike = bool(_kind)''')
p.write_text(s,encoding="utf-8")

# pause screen guest
p=pathlib.Path("src/arica/ui.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        {"label": "充值", "sub": "$1 = 0.05 VTX · 到 Vitual XRing 充值", "action": "topup"},''','''        ({"label": "退出游戏", "sub": "游客模式不保存", "action": "quit"} if getattr(app, "guest", False)
         else {"label": "充值", "sub": "$1 = 0.05 VTX · 到 Vitual XRing 充值", "action": "topup"}),''')
p.write_text(s,encoding="utf-8")
print("5.0.0 guest/taxi/location")
