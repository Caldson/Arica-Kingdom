import pathlib
p=pathlib.Path("src/arica/city.py"); s=p.read_text(encoding="utf-8")
# global road builder
if "_build_global_roads" not in s:
    s=s.replace('''    def build_chunk(self, cx, cz):''','''    def _build_global_roads(self):
        b = Builder()
        for road in W.ROADS:
            y = ROAD_PRIORITY.get(road.kind, 0.03)
            width = W.W(road.width)
            if road.axis == "x":
                wz = W.W(road.coord)
                a, e = W.W(road.a), W.W(road.b)
                mid, ln = (a + e) * 0.5, abs(e - a)
                b.road_i(mid, y, wz, ln, width, 0, road.lanes, 0, road.coord * 0.1)
                b.road_i(mid, 0.15, wz + width * 0.5 + 2.0, ln, 3.0, 0, 1, 1, 1.0)
                b.road_i(mid, 0.15, wz - width * 0.5 - 2.0, ln, 3.0, 0, 1, 1, 1.0)
            else:
                wx = W.W(road.coord)
                a, e = W.W(road.a), W.W(road.b)
                mid, ln = (a + e) * 0.5, abs(e - a)
                b.road_i(wx, y, mid, width, ln, 0, road.lanes, 1, road.coord * 0.1)
                b.road_i(wx + width * 0.5 + 2.0, 0.15, mid, 3.0, ln, 0, 1, 1, 1.0)
                b.road_i(wx - width * 0.5 - 2.0, 0.15, mid, 3.0, ln, 0, 1, 1, 1.0)
        for road in getattr(W, "ACCESS_ROADS", ()):
            width = W.W(road["width"])
            if road["axis"] == "x":
                wz = W.W(road["coord"]); a, e = W.W(road["a"]), W.W(road["b"])
                b.road_i((a + e) * 0.5, 0.02, wz, abs(e - a), width, 0, 2, 0, 0.0)
            else:
                wx = W.W(road["coord"]); a, e = W.W(road["a"]), W.W(road["b"])
                b.road_i(wx, 0.02, (a + e) * 0.5, width, abs(e - a), 0, 2, 1, 0.0)
        arrays = b.arrays()
        data = arrays.get("road")
        if data is None or len(data) == 0:
            return None
        prog, geom, fmt, attrs, gf, ga = self._type_spec("road")
        vao, ibo, n = self.gfx.make_vao(prog, geom, data.tobytes(), len(data), fmt, attrs, gf, ga)
        return (vao, ibo, n, geom)

    def build_chunk(self, cx, cz):''')
# create in __init__
    s=s.replace('''        self.landmarks = []''','''        self.road_entry = self._build_global_roads()
        self.landmarks = []''')
# draw global roads
    s=s.replace('''            for lm in landmarks:
                entry = lm["vaos"].get(key) if lm.get("vaos") else None
                if entry is not None:
                    gfx.draw_inst(entry[0], entry[3], entry[2])''','''            if key == "road" and getattr(self, "road_entry", None) is not None:
                gfx.draw_inst(self.road_entry[0], self.road_entry[3], self.road_entry[2])
            for lm in landmarks:
                entry = lm["vaos"].get(key) if lm.get("vaos") else None
                if entry is not None:
                    gfx.draw_inst(entry[0], entry[3], entry[2])''')
# remove per-chunk main road + sidewalks to avoid duplicates (keep streetlights)
    s=s.replace('''                b.road_i(mid, y, wz, length, width, 0, lanes, 0, road.coord * 0.1)
                self._road_sidewalk(b, seg_start, seg_end, wz, width, horizontal=True)''','''                self._road_sidewalk(b, seg_start, seg_end, wz, width, horizontal=True)''')
    s=s.replace('''                b.road_i(mid, y, wx, width, length, 0, lanes, 1, road.coord * 0.1)
                self._road_sidewalk(b, seg_start, seg_end, wx, width, horizontal=False)''','''                self._road_sidewalk(b, seg_start, seg_end, wx, width, horizontal=False)''')
p.write_text(s,encoding="utf-8")
print("global roads patch")
