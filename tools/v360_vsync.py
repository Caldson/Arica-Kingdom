import pathlib
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        try:
            self.wnd.close_func = self._on_close
        except Exception:
            pass''','''        try:
            self.wnd.close_func = self._on_close
        except Exception:
            pass
        try:
            self.wnd.vsync = False
        except Exception:
            pass''')
p.write_text(s,encoding="utf-8")
print("vsync off")
