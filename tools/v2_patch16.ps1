import pathlib
# ---- world: station POIs at gates, access roads end at gates
p = pathlib.Path("src/arica/world.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    _rec = [("东", 1733, 0), ("西", -1733, 0), ("北", 0, 1733), ("南", 0, -1733)]
    for tag, rx, rz in _rec:
        out.append(POI("recycle", f"废品回收站·{tag}", rx, rz, 44, 36, 0, {"dir": tag}))''','''    _rec = [("东", 1709, 0, "E"), ("西", -1709, 0, "W"), ("北", 0, 1709, "N"), ("南", 0, -1709, "S")]
    for tag, rx, rz, rd in _rec:
        out.append(POI("recycle", f"废品回收站·{tag}", rx, rz, 44, 36, 0, {"dir": rd}))''')
s = s.replace('''ACCESS_ROADS = [
    {"axis": "x", "coord": 0, "a": 320, "b": 1733, "width": 8},
    {"axis": "x", "coord": 0, "a": -1733, "b": -240, "width": 8},
    {"axis": "z", "coord": 0, "a": 340, "b": 1733, "width": 8},
    {"axis": "z", "coord": 0, "a": -1733, "b": -140, "width": 8},
]''','''ACCESS_ROADS = [
    {"axis": "x", "coord": 0, "a": 320, "b": 1709, "width": 8},
    {"axis": "x", "coord": 0, "a": -1709, "b": -240, "width": 8},
    {"axis": "z", "coord": 0, "a": 340, "b": 1709, "width": 8},
    {"axis": "z", "coord": 0, "a": -1709, "b": -140, "width": 8},
]''')
p.write_text(s, encoding="utf-8")

# ---- city: rewrite recycle landmark
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
start = s.index("def build_recycle(b: Builder, poi):")
end = s.index("LANDMARK_BUILDERS = {")
new = '''def build_recycle(b: Builder, poi):
    """Yard whose gate sits on the road; the yard itself extends away from it."""
    gx, gz = W.W(poi.x), W.W(poi.z)
    yw, yd = W.W(poi.w), W.W(poi.d)          # yard footprint (metres)
    direction = poi.data.get("dir", "E")
    if direction in ("E", "W"):
        sign = 1.0 if direction == "E" else -1.0
        cx = gx + sign * yw * 0.5
        cz = gz
        halfx, halfz = yw * 0.5, yd * 0.5
        gate_axis = "x"
    else:
        sign = 1.0 if direction == "N" else -1.0
        cx = gx
        cz = gz + sign * yd * 0.5
        halfx, halfz = yw * 0.5, yd * 0.5
        gate_axis = "z"
    rng = _rand(_hash(poi.x, poi.z, 71))
    # gravel yard
    b.road_i(cx, 0.12, cz, yw, yd, 0, 1, 2, 3.0)
    fence = (0.45, 0.48, 0.52)
    # fences: three solid sides, gate side split with a 16 m opening
    if gate_axis == "x":
        b.box_i(cx + sign * halfx, 0.0, cz, 0.3, 3.0, yd, fence)
        for sz in (-1, 1):
            b.box_i(cx, 0.0, cz + sz * halfz, yw, 3.0, 0.3, fence)
        for sz in (-1, 1):
            seg = halfz - 8.0
            b.box_i(gx, 0.0, cz + sz * (8.0 + seg * 0.5), 0.3, 3.0, seg, fence)
    else:
        b.box_i(cx, 0.0, cz + sign * halfz, yw, 3.0, 0.3, fence)
        for sx in (-1, 1):
            b.box_i(cx + sx * halfx, 0.0, cz, 0.3, 3.0, yd, fence)
        for sx in (-1, 1):
            seg = halfx - 8.0
            b.box_i(cx + sx * (8.0 + seg * 0.5), 0.0, gz, seg, 3.0, 0.3, fence)
    # gate frame + sign pylon
    b.box_i(gx, 0.0, gz, 16.0, 0.4, 0.4, (0.85, 0.75, 0.30))
    if gate_axis == "x":
        b.box_i(gx, 0.0, gz - 8.0, 0.6, 5.0, 0.6, (0.85, 0.75, 0.30))
        b.box_i(gx, 0.0, gz + 8.0, 0.6, 5.0, 0.6, (0.85, 0.75, 0.30))
        b.box_i(gx, 5.0, gz, 0.8, 0.6, 17.0, (0.85, 0.75, 0.30))
        b.box_i(gx, 5.8, gz, 0.3, 2.0, 22.0, (0.95, 0.86, 0.55), emissive=0.6)
        b.box_i(gx, 7.6, gz, 0.35, 0.6, 14.0, (0.30, 0.62, 0.35), emissive=0.45)
    else:
        b.box_i(gx - 8.0, 0.0, gz, 0.6, 5.0, 0.6, (0.85, 0.75, 0.30))
        b.box_i(gx + 8.0, 0.0, gz, 0.6, 5.0, 0.6, (0.85, 0.75, 0.30))
        b.box_i(gx, 5.0, gz, 17.0, 0.6, 0.8, (0.85, 0.75, 0.30))
        b.box_i(gx, 5.8, gz, 22.0, 2.0, 0.3, (0.95, 0.86, 0.55), emissive=0.6)
        b.box_i(gx, 7.6, gz, 14.0, 0.6, 0.35, (0.30, 0.62, 0.35), emissive=0.45)
    # sheds (inside the yard)
    ox = (yw * 0.22) * (1.0 if direction == "E" else -1.0 if direction == "W" else 0.0)
    oz = (yd * 0.22) * (1.0 if direction == "N" else -1.0 if direction == "S" else 0.0)
    b.building(cx + ox - halfx * 0.18, cz + oz + halfz * 0.18, 22.0, 7.5, 16.0, 0.0,
               (0.62, 0.66, 0.60), 0.18, seed=51.0)
    b.box_i(cx + ox - halfx * 0.18, 7.5, cz + oz + halfz * 0.18, 24.0, 0.5, 18.0, (0.42, 0.46, 0.44))
    # scrap piles
    colors = [(0.62, 0.44, 0.28), (0.55, 0.35, 0.30), (0.40, 0.45, 0.52), (0.70, 0.62, 0.30)]
    for i in range(18):
        px = cx + rng.uniform(-halfx * 0.7, halfx * 0.7)
        pz = cz + rng.uniform(-halfz * 0.7, halfz * 0.7)
        if gate_axis == "x" and abs(px - gx) < 12:
            continue
        if gate_axis == "z" and abs(pz - gz) < 12:
            continue
        b.box_i(px, 0.0, pz, rng.uniform(1.2, 4.5), rng.uniform(0.5, 2.2), rng.uniform(1.2, 3.8),
                rng.choice(colors), rng.uniform(0, 3.14))
    # weighbridge + bins
    b.box_i(cx + halfx * 0.35, 0.0, cz, 12.0, 0.35, 6.0, (0.30, 0.32, 0.34))
    b.box_i(cx + halfx * 0.35, 1.6, cz, 1.6, 1.2, 1.0, (0.20, 0.40, 0.60), emissive=0.35)
    for i in range(4):
        b.cyl_i(cx - halfx * 0.4 + i * 3.4, 0.0, cz - halfz * 0.55, 2.0, 2.0, 2.0, (0.25, 0.55, 0.35))
    # worker stall near the gate
    b.box_i(px := gx + sign * 14.0, 0.0, gz + 10.0, 3.4, 2.2, 2.2, (0.80, 0.80, 0.76))
    b.box_i(px, 2.2, gz + 10.0, 3.8, 0.25, 2.6, (0.95, 0.55, 0.30))
    b.glow_i(gx, 0.2, gz, 30, 22, (1.0, 0.85, 0.55), 0.55)


'''
s = s[:start] + new + s[end:]
p.write_text(s, encoding="utf-8")
print("ok")
