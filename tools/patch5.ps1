import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''def run():
    mglw.run_window_config(GameApp, args=[])''','''def run():
    argv = sys.argv
    sys.argv = [argv[0], "--backend", "pyglet"]
    try:
        mglw.run_window_config(GameApp, args=None)
    finally:
        sys.argv = argv''')
p.write_text(s, encoding="utf-8")
