import pathlib
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''    def update_play(self, dt):''','''    def update_play(self, dt):
        if CLI.get("speed_test"):
            if self._st_start is None:
                self._st_start = (self.player.pos[0], self.player.pos[2], time.time())
                self.vehicle = {"name": "speed-test", "speed": 10.0, "price": 0.0}
                self.riding = True
                self.player.vehicle_speed = 10.0
                self.keys.add(self.wnd.keys.W)
            elif time.time() - self._st_start[2] >= 2.0:
                import math as _m
                dx = self.player.pos[0] - self._st_start[0]
                dz = self.player.pos[2] - self._st_start[1]
                print("SPEEDTEST", round(_m.hypot(dx, dz) / 2.0, 2), "m/s dx", round(dx, 2), "dz", round(dz, 2))
                self._st_start = None
                self.wnd.close()''')
s=s.replace('''        self._probe_ms = 0.0''','''        self._probe_ms = 0.0
        self._st_start = None''')
p.write_text(s,encoding="utf-8")

p=pathlib.Path("src/main.py"); s=p.read_text(encoding="utf-8")
if '"--speed-test"' not in s:
    s=s.replace('    parser.add_argument("--taxi-test", action="store_true")','    parser.add_argument("--taxi-test", action="store_true")\n    parser.add_argument("--speed-test", action="store_true")')
    s=s.replace('    app.CLI["taxi_test"] = args.taxi_test','    app.CLI["taxi_test"] = args.taxi_test\n    app.CLI["speed_test"] = args.speed_test')
    p.write_text(s,encoding="utf-8")
print("speed test added")
