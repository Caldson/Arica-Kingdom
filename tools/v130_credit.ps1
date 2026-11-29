import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            ui.text(f"ARICA KINGDOM  {config.GAME_VERSION}", 18, h - 30, 12, (0.85, 0.88, 0.95, 0.55))''','''            ui.text(f"ARICA KINGDOM  {config.GAME_VERSION}", 18, h - 30, 12, (0.85, 0.88, 0.95, 0.55))
            ui.text("© 2026 XRing Studios", w - 18, h - 30, 12, (0.85, 0.88, 0.95, 0.55), align="right")''')
p.write_text(s, encoding="utf-8")
print("credit")
