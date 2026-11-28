import pathlib
p = pathlib.Path("src/arica/interiors.py")
s = p.read_text(encoding="utf-8")
s = s.replace("def build_platform(gfx, station):\n    return StationPlatform(gfx, station)", "def build_platform(gfx, station, train_state=None):\n    return StationPlatform(gfx, station, train_state=train_state)")
p.write_text(s, encoding="utf-8")
print("ok")
