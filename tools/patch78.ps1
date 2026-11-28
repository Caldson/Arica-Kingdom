import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.fps_accum += 1.0 / dt
            self.fps_count += 1''','''        now = time.perf_counter()
            real_dt = max(1e-4, now - getattr(self, "_last_frame_time", now))
            self._last_frame_time = now
            self.fps_accum += 1.0 / real_dt
            self.fps_count += 1''')
s = s.replace('''        if dt > 0:
            now = time.perf_counter()''','''        if dt > 0:
            now = time.perf_counter()''')
p.write_text(s, encoding="utf-8")
print("ok")
