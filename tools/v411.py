import pathlib, math
p=pathlib.Path("src/arica/traffic.py"); s=p.read_text(encoding="utf-8")
s=s.replace("    def draw_trains(self):", "    def draw_trains(self, cam=None):")
s=s.replace('''        for li, info in W.ALL_LINES.items():
            pts = self._track_pts(info)
            if len(pts) < 2:
                continue''','''        for li, info in W.ALL_LINES.items():
            pts = self._track_pts(info)
            if len(pts) < 2:
                continue
            # elevated viaduct deck + fences + pillars
            for i in range(len(pts) - 1):
                ax, az = W.W(pts[i][0]), W.W(pts[i][1])
                bx, bz = W.W(pts[i + 1][0]), W.W(pts[i + 1][1])
                mxp, mzp = (ax + bx) * 0.5, (az + bz) * 0.5
                if cam is not None and math.hypot(mxp - cam.pos[0], mzp - cam.pos[2]) > 420:
                    continue
                seg = math.hypot(bx - ax, bz - az)
                if seg < 1.0:
                    continue
                yaw = math.atan2(bx - ax, bz - az)
                m = tx(mxp, 0.0, mzp) @ ry(yaw)
                self._add(m @ tx(0, 6.4, 0) @ sc(seg, 0.5, 5.0), (0.60, 0.62, 0.66))
                for side in (-1, 1):
                    self._add(m @ tx(0, 7.1, side * 2.4) @ sc(seg, 0.9, 0.18), (0.55, 0.58, 0.62))
                n_p = max(1, int(seg // 36))
                for k in range(n_p):
                    px = -seg * 0.5 + (k + 0.5) * seg / n_p
                    self._add(m @ tx(px, 3.2, 0) @ sc(1.2, 6.4, 1.2), (0.52, 0.53, 0.56))''')
s=s.replace('''                    wx, wz = W.W(x), W.W(z)
                    m = tx(wx, 0.0, wz) @ ry(yaw)''','''                    wx, wz = W.W(x), W.W(z)
                    m = tx(wx, 7.0, wz) @ ry(yaw)''')
s=s.replace("        self.draw_trains()", "        self.draw_trains(cam)")
p.write_text(s,encoding="utf-8")
print("elevated metro")
