import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    def _cap_fps(self, frametime):
        cap = self.fps_cap
        if cap and cap > 0 and frametime < 1.0 / cap:
            time.sleep(1.0 / cap - frametime)''','''    def _cap_fps(self, frametime):
        cap = self.fps_cap
        if not cap or cap <= 0:
            self._pace_start = time.perf_counter()
            return
        now = time.perf_counter()
        target = 1.0 / cap
        wait = target - (now - getattr(self, "_pace_start", now))
        if 0.0 < wait <= target:
            time.sleep(wait)
        self._pace_start = time.perf_counter()''')
s = s.replace('''    def on_render(self, time_s, frametime):
        dt = min(frametime, 0.1)''','''    def on_render(self, time_s, frametime):
        dt = min(frametime, 0.1)
        if getattr(self, "_pace_start", None) is None:
            self._pace_start = time.perf_counter()''')
p.write_text(s, encoding="utf-8")
print("ok")
