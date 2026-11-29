import pathlib, json
# ---------- world: checkpoints + 4S shops
p=pathlib.Path("src/arica/world.py"); s=p.read_text(encoding="utf-8")
if '"checkpoint"' not in s:
    s=s.replace('''    # resort island dock''','''    out.append(POI("checkpoint", "公安检查站·东", 296, 0, 12, 8, 0, {}))
    out.append(POI("checkpoint", "公安检查站·北", 0, 296, 12, 8, 0, {}))
    for _i, (_x4, _z4) in enumerate(((120, -80), (-120, 60), (60, 160), (-60, -160))):
        out.append(POI("4s", f"4S店·{'ABCD'[_i]}", _x4, _z4, 14, 10, 0, {}))
    # resort island dock''')
p.write_text(s,encoding="utf-8")

# ---------- city: 4S showroom + checkpoint booth
p=pathlib.Path("src/arica/city.py"); s=p.read_text(encoding="utf-8")
if "def build_4s" not in s:
    s=s.replace('''def build_charger(b: Builder, poi):''','''def build_4s(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    b.road_i(x, 0.12, z, 30.0, 20.0, 0, 2, 2, 3.0)
    b.building(x, z + 6, 22.0, 7.0, 12.0, 0.0, (0.82, 0.85, 0.90), 0.8, seed=41.0)
    b.box_i(x, 7.0, z + 6, 23.0, 1.0, 13.0, (0.30, 0.55, 0.90), emissive=0.5)
    for i in range(3):
        b.box_i(x - 8 + i * 8, 0.6, z - 4, 3.4, 1.4, 7.0, (0.90, 0.90, 0.94))
        b.box_i(x - 8 + i * 8, 1.4, z - 4, 2.6, 1.2, 4.0, (0.25, 0.35, 0.50))
    b.box_i(x, 5.2, z - 2, 6.0, 1.2, 0.2, (0.20, 0.85, 0.50), emissive=0.8)


def build_checkpoint(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    b.box_i(x - 12, 0.0, z, 2.0, 3.0, 7.0, (0.90, 0.90, 0.92))
    b.box_i(x + 12, 0.0, z, 2.0, 3.0, 7.0, (0.90, 0.90, 0.92))
    b.box_i(x, 3.0, z, 26.0, 0.6, 8.0, (0.20, 0.45, 0.85))
    b.box_i(x, 3.7, z, 12.0, 1.1, 0.15, (0.95, 0.25, 0.25), emissive=0.8)
    for sx in (-7, 0, 7):
        b.box_i(x + sx, 0.0, z + 4.0, 0.18, 1.0, 0.18, (0.85, 0.80, 0.30))


def build_charger(b: Builder, poi):''')
    s=s.replace('''    "vehicle_charge": build_charger,''','''    "vehicle_charge": build_charger,
    "4s": build_4s,
    "checkpoint": build_checkpoint,''')
p.write_text(s,encoding="utf-8")

# ---------- ui: 雨琦车 + settings
p=pathlib.Path("src/arica/ui.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        ("电动车 · 10 m/s", 10.0, 100.0),
    ):''','''        ("电动车 · 10 m/s", 10.0, 100.0),
        ("雨琦车 · 60 km/h", 16.67, 50.0),
    ):''')
if "def settings_screen" not in s:
    s=s.replace('''def taxi_screen(app):''','''def settings_screen(app):
    caps = [30, 45, 60, 75, 100, 125, 150, 175, 200]
    dists = [50, 75, 100, 125, 150, 175, 200]
    items = [
        {"label": f"渲染距离：{int(app.preset_radius)} m", "sub": "50–200 m", "action": "set_distance"},
        {"label": f"FPS 上限：{app.fps_cap}",
         "sub": "30 低配 / 60 中配 / 150 顶配 / 200", "action": "set_fpscap"},
        {"label": f"全屏：{'是' if app.fullscreen else '否'}", "action": "toggle_fullscreen"},
        {"label": f"画面：{app.preset}", "sub": "低配 / 中配 / 顶配", "action": "cycle_quality"},
        {"label": f"字体大小：{getattr(app,'font_size_label','默认')}", "action": "cycle_font"},
        {"label": f"GUI 大小：{getattr(app,'gui_scale_label','100%')}", "action": "cycle_gui"},
        {"label": "关闭", "action": "close"},
    ]
    return Screen("settings", "设置", items, footer="↑↓ 选择   Enter 切换   Esc 关闭",
                  detail="高级项：FPS 上限、渲染距离；改动立即生效")


def taxi_screen(app):''')
p.write_text(s,encoding="utf-8")
print("7.1.0 world/ui")
