import pathlib
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''                self.vehicle = {"name": "speed-test", "speed": 10.0, "price": 0.0}
                self.riding = True
                self.player.vehicle_speed = 10.0
                self.keys.add(self.wnd.keys.W)''','''                self.vehicle = {"name": "speed-test", "speed": 10.0, "price": 0.0}
                self.riding = True
                self.player.vehicle_speed = 10.0
                _r = W.ROADS[0]
                self.player.pos[0] = W.W(_r.a) + 30.0
                self.player.pos[1] = 0.0
                self.player.pos[2] = W.W(_r.coord)
                self.player.cam_yaw = math.pi / 2.0
                self._st_start = (self.player.pos[0], self.player.pos[2], time.time())
                self.keys.add(self.wnd.keys.W)''')
s=s.replace('''                self._st_start = (self.player.pos[0], self.player.pos[2], time.time())
                self.vehicle = {"name": "speed-test"''','''                self.vehicle = {"name": "speed-test"''')
p.write_text(s,encoding="utf-8")
print("test on road")
