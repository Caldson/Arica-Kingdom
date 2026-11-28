import pathlib, re
p = pathlib.Path("src/arica/world.py")
s = p.read_text(encoding="utf-8")
# replace DLC colors per the official line icons
s = s.replace('"color": (0.30, 0.72, 0.55)', '"color": (0.20, 0.78, 0.82)')
s = s.replace('"color": (0.88, 0.58, 0.30)', '"color": (0.35, 0.85, 0.35)')
s = s.replace('"color": (0.80, 0.42, 0.62)', '"color": (0.92, 0.50, 0.25)')
s = s.replace('"color": (0.45, 0.55, 0.85)', '"color": (0.93, 0.45, 0.70)')
s = s.replace('"color": (0.55, 0.85, 0.55)', '"color": (0.12, 0.14, 0.62)')
# line colours + unified line table
anchor = "# ------------------------------------------------------------------ blocks"
addition = '''LINE_COLORS = {1: (0.86, 0.17, 0.13)}
for _ln, _info in DLC_METRO_LINES.items():
    LINE_COLORS[_ln] = _info["color"]

ALL_LINES = {
    1: {"color": LINE_COLORS[1], "stations": LINE1_STATIONS, "track": LINE1_TRACK},
}
for _ln, _info in DLC_METRO_LINES.items():
    ALL_LINES[_ln] = {
        "color": _info["color"],
        "track": _info["track"],
        "stations": [MetroStation(n, _ln, x, z, True) for (n, x, z) in _info["stations"]],
    }


''' + anchor
s = s.replace(anchor, addition)
# station entrances for lines 2-6
s = s.replace('''    # residential compounds''', '''    for _ln, _info in DLC_METRO_LINES.items():
        for _st in ALL_LINES[_ln]["stations"]:
            for _tag, _dx, _dz in (("A", -7, 0), ("B", 7, 0)):
                out.append(POI("metro_entrance", f"{_st.name} {_ln}号线 {_tag}口",
                               _st.x + _dx, _st.z + _dz, 9, 6, 0,
                               {"station": _st.name, "line": _ln, "exit": _tag}))
    # residential compounds''')
p.write_text(s, encoding="utf-8")
print("world metro lines ok")
