import pathlib
p = pathlib.Path("README.md")
s = p.read_text(encoding="utf-8")
s = s.replace('''| F10 | 显示 / 隐藏鼠标（默认隐藏；显示时可点 UI，视角不跟随鼠标） |''','''| F10 | 显示 / 隐藏鼠标（默认隐藏；显示时可点 UI，视角不跟随鼠标） |
| P | 打开 / 关闭 154 km² 全域地图（右下角小地图常驻显示） |''')
s = s.replace('''- **P 键小地图**：220 m 范围实时小地图，显示道路、商店/地铁/单车/回收站、空瓶子与朝向；超出范围的回收站会贴边指示。''','''- **P 键全图**：打开 154 km² 全域地图（道路、地铁 1 号线、全部 POI、4 座回收站、城区放大图、图例），P/Esc 关闭。''')
p.write_text(s, encoding="utf-8")
print("ok")
