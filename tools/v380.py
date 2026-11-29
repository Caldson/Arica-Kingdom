import pathlib, math
p=pathlib.Path("src/arica/traffic.py"); s=p.read_text(encoding="utf-8")
if "_track_pts" not in s:
    s=s.replace('''    def draw(self, cam, night=0.0):''','''    @staticmethod
    def _track_pts(info):
        raw = info.get("track") or []
        if raw and not isinstance(raw[0], (list, tuple)):
            return [(raw[i], raw[i + 1]) for i in range(0, len(raw) - 1, 2)]
        return list(raw)

    def _track_at(self, pts, dist):
        segs = []
        total = 0.0
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            ln = math.hypot(b[0] - a[0], b[1] - a[1])
            segs.append((total, total + ln, a, b, ln))
            total += ln
        if total <= 0:
            return pts[0][0], pts[0][1], 0.0
        d = dist % total
        for s0, s1, a, b, ln in segs:
            if d <= s1 and ln > 0:
                t = (d - s0) / ln
                x = a[0] + (b[0] - a[0]) * t
                z = a[1] + (b[1] - a[1]) * t
                yaw = math.atan2(b[0] - a[0], b[1] - a[1])
                return x, z, yaw
        return pts[-1][0], pts[-1][1], 0.0

    def draw_trains(self):
        for li, info in W.ALL_LINES.items():
            pts = self._track_pts(info)
            if len(pts) < 2:
                continue
            total = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
                        for i in range(len(pts) - 1))
            for t_idx in range(2):
                base = self.time * 9.0 + t_idx * total * 0.5 + li * 40.0
                for car in range(3):
                    x, z, yaw = self._track_at(pts, base - car * 24.0)
                    wx, wz = W.W(x), W.W(z)
                    m = tx(wx, 0.0, wz) @ ry(yaw)
                    self._add(m @ tx(0, 1.35, 0) @ sc(20.0, 2.5, 2.4), W.LINE_COLORS.get(li, (0.8, 0.8, 0.85)))
                    self._add(m @ tx(0, 2.6, 0) @ sc(20.4, 0.3, 2.5), (0.72, 0.75, 0.8))
                    for side in (-1, 1):
                        self._add(m @ tx(0, 1.55, side * 1.22) @ sc(17.0, 0.9, 0.06), (0.85, 0.95, 1.0))
                    for k in range(7):
                        px = -7.5 + k * 2.5
                        for side in (-1, 1):
                            self._add(m @ tx(px, 1.55, side * 1.18) @ sc(0.8, 0.9, 0.05),
                                      (0.25, 0.35, 0.45))
                        if (k + t_idx) % 2 == 0:
                            self._add(m @ tx(px, 1.7, 0.0) @ sc(0.5, 0.7, 1.8), (0.9, 0.75, 0.6))

    def draw(self, cam, night=0.0):''')
    s=s.replace('''        # Charters flag:''','''        self.draw_trains()
        # Charters flag:''')
p.write_text(s,encoding="utf-8")

# open-air train: lower side walls + outside scenery
p=pathlib.Path("src/arica/interiors.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        for side in (-1, 1):
            b.box_i(0, 0.0, side * d * 0.5, w, 1.0, 0.12, (0.72, 0.76, 0.8))
            b.box_i(0, 1.0, side * d * 0.5, w, 1.3, 0.08, (0.14, 0.20, 0.26))''','''        for side in (-1, 1):
            if self.open_air:
                b.box_i(0, 0.0, side * d * 0.5, w, 1.0, 0.12, (0.72, 0.76, 0.8))
            else:
                b.box_i(0, 0.0, side * d * 0.5, w, 1.0, 0.12, (0.72, 0.76, 0.8))
                b.box_i(0, 1.0, side * d * 0.5, w, 1.3, 0.08, (0.14, 0.20, 0.26))''')
s=s.replace('''        for side in (-1, 1):
            b.box_i(0, 0.45, side * 0.85, w * 0.86, 0.16, 0.9, lcol)''','''        if self.open_air:
            for i in range(12):
                sx = -10.0 + i * 1.8
                for side in (-1, 1):
                    hgt = 6.0 + (i % 4) * 4.0
                    b.box_i(sx * 2.4, 0.0, side * 9.0, 2.0, hgt, 2.0,
                            (0.55, 0.58, 0.62) if i % 2 else (0.72, 0.66, 0.55))
        for side in (-1, 1):
            b.box_i(0, 0.45, side * 0.85, w * 0.86, 0.16, 0.9, lcol)''')
p.write_text(s,encoding="utf-8")
print("exterior trains + open-air scenery")
