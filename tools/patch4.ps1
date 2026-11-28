import pathlib
p = pathlib.Path("src/arica/world.py")
s = p.read_text(encoding="utf-8")
s = s.replace('X_ROADS = sorted(r for r in ROADS if r.axis == "z")', 'X_ROADS = sorted((r for r in ROADS if r.axis == "z"), key=lambda r: r.coord)')
s = s.replace('Z_ROADS = sorted(r for r in ROADS if r.axis == "x")', 'Z_ROADS = sorted((r for r in ROADS if r.axis == "x"), key=lambda r: r.coord)')
p.write_text(s, encoding="utf-8")
