import pathlib
p = pathlib.Path("src/arica/world.py")
s = p.read_text(encoding="utf-8")
# move MetroStation class before _pois as well
start = s.index("class MetroStation:")
end = s.index("LINE1_STATIONS = [")
cls = s[start:end]
s = s[:start] + s[end:]
s = s.replace("def _pois() -> list:", cls + "def _pois() -> list:", 1)
# open all line 1 stations
s = s.replace('MetroStation("五区站", 1, 100, 120, False, "暂缓开通")', 'MetroStation("五区站", 1, 100, 120, True)')
s = s.replace('MetroStation("北海道站", 1, 120, 180, False, "暂缓开通")', 'MetroStation("北海道站", 1, 120, 180, True)')
s = s.replace('MetroStation("雨特萨大学站", 1, 140, 226, False, "暂缓开通")', 'MetroStation("雨特萨大学站", 1, 140, 226, True)')
# extra entrances for the three newly opened stations
s = s.replace('''    for _ln, _info in DLC_METRO_LINES.items():''', '''    for _st in LINE1_STATIONS[2:]:
        for _tag, _dx in (("A", -7), ("B", 7)):
            out.append(POI("metro_entrance", f"{_st.name} 1号线 {_tag}口",
                           _st.x + _dx, _st.z, 9, 6, 0,
                           {"station": _st.name, "line": 1, "exit": _tag}))
    for _ln, _info in DLC_METRO_LINES.items():''')
p.write_text(s, encoding="utf-8")
print("opened line1 stations")
