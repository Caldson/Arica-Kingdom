import pathlib
p = pathlib.Path("src/arica/world.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    # property office
    out.append(POI("office", "东河物业", 40, 56, 8, 7, 0, {}))''','''    # property office
    out.append(POI("office", "东河物业", 40, 56, 8, 7, 0, {}))
    # 0.2.0: recycling stations, one every ~10 km (4 around the map at +/-5.2 km)
    _rec = [("东", 1733, 0), ("西", -1733, 0), ("北", 0, 1733), ("南", 0, -1733)]
    for tag, rx, rz in _rec:
        out.append(POI("recycle", f"废品回收站·{tag}", rx, rz, 44, 36, 0, {"dir": tag}))''')
# access roads data
s = s.replace('''# ------------------------------------------------------------------ metro -----''','''# Long approach roads from the city edge to the recycling stations (map units).
ACCESS_ROADS = [
    {"axis": "x", "coord": 0, "a": 320, "b": 1733, "width": 8},
    {"axis": "x", "coord": 0, "a": -1733, "b": -240, "width": 8},
    {"axis": "z", "coord": 0, "a": 340, "b": 1733, "width": 8},
    {"axis": "z", "coord": 0, "a": -1733, "b": -140, "width": 8},
]


# ------------------------------------------------------------------ metro -----''')
p.write_text(s, encoding="utf-8")

p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
# access roads in chunk arrays
s = s.replace('''        # a little scattered nature in empty areas
        self._scatter(b, cx, cz, x0, x1, z0, z1)''','''        # long approach roads to the recycling stations
        self._access_roads(b, x0, x1, z0, z1)
        # a little scattered nature in empty areas
        self._scatter(b, cx, cz, x0, x1, z0, z1)''')
s = s.replace('''    def _scatter(self, b, cx, cz, x0, x1, z0, z1):''','''    def _access_roads(self, b, x0, x1, z0, z1):
        for road in getattr(W, "ACCESS_ROADS", ()):
            width = W.W(road["width"])
            if road["axis"] == "x":
                wz = W.W(road["coord"])
                if wz + width * 0.5 < z0 or wz - width * 0.5 > z1:
                    continue
                a = max(W.W(road["a"]), x0)
                e = min(W.W(road["b"]), x1)
                if e - a < 1.0:
                    continue
                b.road_i((a + e) * 0.5, 0.025, wz, e - a, width, 0, 2, 0, road["coord"])
                b.road_i((a + e) * 0.5, 0.15, wz + width * 0.5 + 2.0, e - a, 3.0, 0, 1, 1, 1.0)
                b.road_i((a + e) * 0.5, 0.15, wz - width * 0.5 - 2.0, e - a, 3.0, 0, 1, 1, 1.0)
                # sparse lamps along the approach
                step = 140.0
                k0 = int(a // step)
                k1 = int(e // step) + 1
                for k in range(k0, k1):
                    t = k * step + 20.0
                    if a <= t <= e:
                        b.cyl_i(t, 0.0, wz + width * 0.5 + 3.0, 0.16, 7.0, 0.16, (0.32, 0.34, 0.36))
                        b.box_i(t, 6.4, wz + width * 0.5 + 3.0, 0.42, 0.16, 0.42, (1.0, 0.86, 0.55), emissive=1.1)
            else:
                wx = W.W(road["coord"])
                if wx + width * 0.5 < x0 or wx - width * 0.5 > x1:
                    continue
                a = max(W.W(road["a"]), z0)
                e = min(W.W(road["b"]), z1)
                if e - a < 1.0:
                    continue
                b.road_i(wx, 0.025, (a + e) * 0.5, width, e - a, 0, 2, 0, road["coord"])
                b.road_i(wx + width * 0.5 + 2.0, 0.15, (a + e) * 0.5, 3.0, e - a, 0, 1, 1, 1.0)
                b.road_i(wx - width * 0.5 - 2.0, 0.15, (a + e) * 0.5, 3.0, e - a, 0, 1, 1, 1.0)
                step = 140.0
                k0 = int(a // step)
                k1 = int(e // step) + 1
                for k in range(k0, k1):
                    t = k * step + 20.0
                    if a <= t <= e:
                        b.cyl_i(wx + width * 0.5 + 3.0, 0.0, t, 0.16, 7.0, 0.16, (0.32, 0.34, 0.36))
                        b.box_i(wx + width * 0.5 + 3.0, 6.4, t, 0.42, 0.16, 0.42, (1.0, 0.86, 0.55), emissive=1.1)

    def _scatter(self, b, cx, cz, x0, x1, z0, z1):''')
# recycle landmark builder
s = s.replace('''LANDMARK_BUILDERS = {''','''def build_recycle(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    w, d = W.W(poi.w), W.W(poi.d)
    # gravel yard
    b.road_i(x, 0.12, z, w, d, 0, 1, 2, 3.0)
    # fence
    for sx in (-0.5, 0.5):
        b.box_i(x + sx * w, 0.0, z, 0.25, 3.0, d, (0.45, 0.48, 0.52))
    for sz in (-0.5, 0.5):
        b.box_i(x, 0.0, z + sz * d, w, 3.0, 0.25, (0.45, 0.48, 0.52))
    # gate on the city side
    gate_z = z - d * 0.5
    b.box_i(x, 0.0, gate_z, 12.0, 0.5, 0.5, (0.85, 0.75, 0.30))
    b.box_i(x - 6.0, 0.0, gate_z, 0.5, 4.0, 0.5, (0.85, 0.75, 0.30))
    b.box_i(x + 6.0, 0.0, gate_z, 0.5, 4.0, 0.5, (0.85, 0.75, 0.30))
    b.box_i(x, 4.0, gate_z, 12.5, 0.6, 0.6, (0.85, 0.75, 0.30))
    # sign
    b.box_i(x, 4.8, gate_z - 0.3, 20.0, 1.6, 0.25, (0.95, 0.86, 0.55), emissive=0.55)
    b.box_i(x, 6.4, gate_z - 0.3, 15.0, 0.5, 0.3, (0.30, 0.62, 0.35), emissive=0.4)
    # sheds
    b.building(x - w * 0.28, z + d * 0.18, 22.0, 7.5, 16.0, 0.0, (0.62, 0.66, 0.60), 0.18, seed=51.0)
    b.box_i(x - w * 0.28, 7.5, z + d * 0.18, 24.0, 0.5, 18.0, (0.42, 0.46, 0.44))
    # scrap piles
    rng = _rand(_hash(poi.x, poi.z, 71))
    colors = [(0.62, 0.44, 0.28), (0.55, 0.35, 0.30), (0.40, 0.45, 0.52), (0.70, 0.62, 0.30)]
    for i in range(16):
        px = x + rng.uniform(-w * 0.32, w * 0.32)
        pz = z + rng.uniform(-d * 0.28, d * 0.34)
        h = rng.uniform(0.5, 2.2)
        b.box_i(px, 0.0, pz, rng.uniform(1.0, 4.0), h, rng.uniform(1.0, 3.5),
                rng.choice(colors), rng.uniform(0, 3.14))
    # weighbridge
    b.box_i(x + w * 0.26, 0.0, gate_z + 8.0, 14.0, 0.35, 6.0, (0.30, 0.32, 0.34))
    b.box_i(x + w * 0.26, 1.6, gate_z + 8.0, 1.6, 1.2, 1.0, (0.20, 0.40, 0.60), emissive=0.35)
    # bins
    for i in range(4):
        b.cyl_i(x - w * 0.34 + i * 3.2, 0.0, gate_z + 10.0, 2.0, 2.0, 2.0, (0.25, 0.55, 0.35))
    # worker stall
    b.box_i(x + w * 0.05, 0.0, gate_z + 6.0, 3.4, 2.2, 2.2, (0.80, 0.80, 0.76))
    b.box_i(x + w * 0.05, 2.2, gate_z + 6.0, 3.8, 0.25, 2.6, (0.95, 0.55, 0.30))
    b.glow_i(x, 0.2, gate_z + 6.0, 26, 18, (1.0, 0.85, 0.55), 0.6)


LANDMARK_BUILDERS = {''')
s = s.replace('''    "office": build_office,
}''','''    "office": build_office,
    "recycle": build_recycle,
}''')
# import _rand exists already in city.py? it is defined; build_recycle uses _rand and _hash
p.write_text(s, encoding="utf-8")
print("ok")
