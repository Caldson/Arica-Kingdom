import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''                col = (0.35, 1.0, 0.55, 1.0) if st.open else (0.95, 0.62, 0.25, 1.0)
                ui.rect(sx - 4, sy - 4, 8, 8, col, 4)
                if not detail:
                    ui.text(st.name, sx + 8, sy - 6, 9, (0.85, 0.92, 1.0, 0.95), shadow=False)''','''                col = (0.35, 1.0, 0.55, 1.0) if st.open else (0.95, 0.62, 0.25, 1.0)
                ui.rect(sx - 4, sy - 4, 8, 8, col, 4)
                if not detail and st.open:
                    ui.text(st.name, sx + 8, sy - 6, 9, (0.85, 0.92, 1.0, 0.95), shadow=False)''')
s = s.replace('''                    sx, sy = to_screen(W.W(poi.x), W.W(poi.z), ox, oy, s, half)
                    if rect[0] <= sx <= rect[2] and rect[1] <= sy <= rect[3]:
                        ui.text(poi.name, sx + 7, sy - 5, 9, (0.9, 0.92, 0.98, 0.95), shadow=False)''','''                    sx, sy = to_screen(W.W(poi.x), W.W(poi.z), ox, oy, s, half)
                    if rect[0] <= sx <= rect[2] and rect[1] <= sy <= rect[3]:
                        ly2 = sy - 5 if sy > rect[1] + 16 else sy + 9
                        ui.text(poi.name, sx + 7, ly2, 9, (0.9, 0.92, 0.98, 0.95), shadow=False)''')
s = s.replace('''            ui.rect(sx - 4, sy - 4, 8, 8, (1.0, 0.25, 0.25, 1.0), 4)''','''            ui.rect(sx - 6, sy - 6, 12, 12, (1.0, 1.0, 1.0, 0.9), 6)
            ui.rect(sx - 4, sy - 4, 8, 8, (1.0, 0.22, 0.22, 1.0), 4)''')
p.write_text(s, encoding="utf-8")

p = pathlib.Path("README.md")
s = p.read_text(encoding="utf-8")
s = s.replace('''- **P 键小地图**：220 m 范围实时小地图，显示道路、商店/地铁/单车/回收站、空瓶子与朝向；超出范围的回收站会贴边指示。''','''- **小地图 / 全图**：右下角常驻 220 m 实时小地图（道路、商店/地铁/单车/回收站、空瓶子、朝向，远处回收站贴边指示）；
  按 **P** 打开 154 km² 全域地图（道路、地铁 1 号线、全部 POI、回收站、城区放大图与图例），P/Esc 关闭。''')
s = s.replace('''| P | 小地图 |''','''| P | 打开/关闭 154 km² 全图（右下角小地图常驻） |''')
p.write_text(s, encoding="utf-8")
print("ok")
