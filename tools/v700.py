import pathlib, json
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
# safe arrival helper
s=s.replace('''    def _start_taxi(self, poi):''','''    @staticmethod
    def _safe_arrival(x, z, colliders, radius=0.4):
        def free(px, pz):
            for (cx, cz, cw, cd, ch) in colliders:
                if abs(px - cx) < cw * 0.5 + radius and abs(pz - cz) < cd * 0.5 + radius:
                    return False
            return True
        if free(x, z):
            return x, z
        for ring in range(3, 46, 2):
            for k in range(16):
                ang = k * math.pi / 8.0
                px, pz = x + math.cos(ang) * ring, z + math.sin(ang) * ring
                if free(px, pz):
                    return px, pz
        return x, z

    def _start_taxi(self, poi):''')
# taxi arrival apply safe spot
s=s.replace('''            if ride["left"] <= 0:
                self.toast = f"已到达 {ride['name']}"
                self.toast_timer = 2.4
                self.taxi_ride = None''','''            if ride["left"] <= 0:
                _sx, _sz = self._safe_arrival(p.pos[0], p.pos[2], colliders)
                p.pos[0], p.pos[2] = _sx, _sz
                self.toast = f"已到达 {ride['name']}"
                self.toast_timer = 2.4
                self.taxi_ride = None''')
# bus arrival safe spot
s=s.replace('''                if _br["left"] <= 0:
                    p.pos = np.array([_br["pos"][0], 0.0, _br["pos"][1]], F32)''','''                if _br["left"] <= 0:
                    _sx, _sz = self._safe_arrival(_br["pos"][0], _br["pos"][1], colliders)
                    p.pos = np.array([_sx, 0.0, _sz], F32)''')
p.write_text(s,encoding="utf-8")
print("7.0.0 taxi fix")
