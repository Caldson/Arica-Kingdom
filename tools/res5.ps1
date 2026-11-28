import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        try:
            # ESC is the pause key in this game, not a window exit shortcut.
            self.wnd.exit_key = None
        except Exception:
            pass''','''        try:
            # ESC is the pause key in this game, not a window exit shortcut.
            self.wnd.exit_key = None
            # We handle F11 ourselves (the backend would otherwise toggle twice).
            self.wnd.fullscreen_key = None
        except Exception:
            pass''')
p.write_text(s, encoding="utf-8")
print("ok")
