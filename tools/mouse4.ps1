import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if key == K.F10:
            self._toggle_mouse()
            return''','''        if key == K.F10:
            now = time.perf_counter()
            if now - getattr(self, "_last_f10", 0.0) > 0.35:
                self._last_f10 = now
                self._toggle_mouse()
            return''')
s = s.replace('''        if key == K.F11:
            self._toggle_fullscreen()
            return''','''        if key == K.F11:
            now = time.perf_counter()
            if now - getattr(self, "_last_f11", 0.0) > 0.35:
                self._last_f11 = now
                self._toggle_fullscreen()
            return''')
p.write_text(s, encoding="utf-8")
print("ok")
