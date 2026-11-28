import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        K = self.wnd.keys
        GameApp._NUMBER_KEYS = {getattr(K, f"NUMBER_{i}"): i - 1 for i in range(1, 10)}''','''        K = self.wnd.keys
        GameApp._NUMBER_KEYS = {getattr(K, f"NUMBER_{i}"): i - 1 for i in range(1, 10)}
        try:
            # ESC is the pause key in this game, not a window exit shortcut.
            self.wnd.exit_key = None
        except Exception:
            pass''')
p.write_text(s, encoding="utf-8")
print("ok")
