"""1.2.0: dynamic traffic — cars, buses and working traffic lights."""
from __future__ import annotations

import math
import random

import moderngl
import numpy as np

from . import world as W
from .mathx import rotate_y as ry, scale as sc, translate as tx

F32 = np.float32
CAR_COLORS = [(0.85, 0.2, 0.2), (0.2, 0.35, 0.8), (0.9, 0.9, 0.92), (0.15, 0.15, 0.18),
              (0.9, 0.65, 0.15), (0.2, 0.6, 0.4), (0.55, 0.55, 0.6)]


class Car:
    __slots__ = ("axis", "coord", "pos", "dir", "speed", "color", "length", "stop")

    def __init__(self, axis, coord, pos, direction, speed):
        self.axis = axis
        self.coord = coord
        self.pos = pos
        self.dir = direction
        self.speed = speed
        self.color = random.choice(CAR_COLORS)
        self.length = 4.2
        self.stop = False


class Traffic:
    def __init__(self, gfx):
        self.gfx = gfx
        self.time = 0.0
        self.n = 0
        self.vao = None
        self.vbo = None
        self.arr = np.zeros(1200, dtype=[("model", "f4", 16), ("color", "f4", 4)])
        self.intersections = []
        self.cars = []
        self.buses = []
        self._build_intersections()
        self._spawn()

    def _build_intersections(self):
        xs = [r for r in W.ROADS if r.axis == "z"]
        zs = [r for r in W.ROADS if r.axis == "x"]
        for rz in zs:
            for rx in xs:
                x, z = W.W(rx.coord), W.W(rz.coord)
                if not (min(rz.a, rz.b) <= rx.coord <= max(rz.a, rz.b)):
                    continue
                if not (min(rx.a, rx.b) <= rz.coord <= max(rx.a, rx.b)):
                    continue
                self.intersections.append({"x": x, "z": z, "phase": random.uniform(0, 12)})
        if len(self.intersections) > 60:
            random.shuffle(self.intersections)
            self.intersections = self.intersections[:60]

    def _spawn(self):
        roads = [r for r in W.ROADS if r.kind in ("highway", "main", "street")]
        for i in range(28):
            r = random.choice(roads)
            side = random.choice((-1, 1))
            lane = side * W.W(r.width) * 0.22
            direction = side
            start = random.uniform(min(r.a, r.b), max(r.a, r.b))
            if r.axis == "x":
                self.cars.append(Car("x", W.W(r.coord) + lane, W.W(start), direction,
                                     random.uniform(7.0, 11.0)))
            else:
                self.cars.append(Car("z", W.W(r.coord) + lane, W.W(start), direction,
                                     random.uniform(7.0, 11.0)))
        for i in range(3):
            self.buses.append({"pos": random.uniform(-300.0, 300.0), "dir": 1 if i % 2 == 0 else -1,
                               "speed": 7.0, "axis": "x" if i != 1 else "z", "coord": 0.0,
                               "color": (0.15, 0.55, 0.35)})

    def _light_green(self, ix, axis):
        phase = (self.time + ix["phase"]) % 16.0
        ns = phase < 7.0
        ew = 8.0 <= phase < 15.0
        return ns if axis == "z" else ew

    def update(self, dt, clock=None):
        self.time += dt
        self.hour = clock.hour if clock is not None else 12.0
        for car in self.cars:
            car.stop = False
            for i, ix in enumerate(self.intersections):
                along = ix["x"] if car.axis == "x" else ix["z"]
                across = ix["z"] if car.axis == "x" else ix["x"]
                if abs(car.coord - across) > 14.0:
                    continue
                d = (along - car.pos) * car.dir
                if 2.0 < d < 14.0 and not self._light_green(ix, car.axis):
                    car.stop = True
                    break
            if not car.stop:
                car.pos += car.speed * car.dir * dt
            lim = W.W(340)
            if car.pos > lim:
                car.pos = -lim
            elif car.pos < -lim:
                car.pos = lim
        for bus in self.buses:
            bus["pos"] += bus["speed"] * bus["dir"] * dt
            if bus["pos"] > 320.0:
                bus["pos"] = -320.0
            elif bus["pos"] < -320.0:
                bus["pos"] = 320.0

    def _add(self, model, color):
        if self.n >= len(self.arr):
            return
        self.arr["model"][self.n] = model.flatten(order="F")
        self.arr["color"][self.n] = (*color, 1.0)
        self.n += 1

    @staticmethod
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
                yaw = math.atan2(-(b[1] - a[1]), b[0] - a[0])
                return x, z, yaw
        return pts[-1][0], pts[-1][1], 0.0

    def draw_trains(self, cam=None):
        for li, info in W.ALL_LINES.items():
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
                yaw = math.atan2(-(bz - az), bx - ax)
                m = tx(mxp, 0.0, mzp) @ ry(yaw)
                self._add(m @ tx(0, 3.9, 0) @ sc(seg, 0.4, 4.4), (0.60, 0.62, 0.66))
                for side in (-1, 1):
                    self._add(m @ tx(0, 4.6, side * 2.1) @ sc(seg, 0.7, 0.16), (0.55, 0.58, 0.62))
                n_p = max(1, int(seg // 36))
                for k in range(n_p):
                    px = -seg * 0.5 + (k + 0.5) * seg / n_p
                    self._add(m @ tx(px, 2.0, 0) @ sc(1.0, 4.0, 1.0), (0.52, 0.53, 0.56))
            total = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
                        for i in range(len(pts) - 1))
            for t_idx in range(2):
                base = self.time * 9.0 + t_idx * total * 0.5 + li * 40.0
                for car in range(3):
                    x, z, yaw = self._track_at(pts, base - car * 24.0)
                    wx, wz = W.W(x), W.W(z)
                    m = tx(wx, 4.5, wz) @ ry(yaw)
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
                            for side in (-1, 1):
                                self._add(m @ tx(px, 1.72, side * 1.31) @ sc(0.34, 0.5, 0.18),
                                          (0.92, 0.78, 0.62))

    def draw(self, cam, night=0.0, vehicle=None):
        g = self.gfx
        self.n = 0
        for car in self.cars:
            if car.axis == "x":
                x, z = car.pos, car.coord
                yaw = 0.0 if car.dir > 0 else math.pi
            else:
                x, z = car.coord, car.pos
                yaw = math.pi * 0.5 if car.dir > 0 else -math.pi * 0.5
            m = tx(x, 0.0, z) @ ry(yaw)
            self._add(m @ tx(0, 0.55, 0) @ sc(4.2, 0.9, 1.8), car.color)
            self._add(m @ tx(-0.2, 1.25, 0) @ sc(2.2, 0.65, 1.5), (0.12, 0.13, 0.15))
            self._add(m @ tx(2.05, 0.6, 0.55) @ sc(0.12, 0.18, 0.28), (0.95, 0.9, 0.6))
            self._add(m @ tx(2.05, 0.6, -0.55) @ sc(0.12, 0.18, 0.28), (0.95, 0.9, 0.6))
        for bus in self.buses:
            if bus["axis"] == "x":
                x, z = bus["pos"], bus["coord"]
                yaw = 0.0 if bus["dir"] > 0 else math.pi
            else:
                x, z = bus["coord"], bus["pos"]
                yaw = math.pi * 0.5 if bus["dir"] > 0 else -math.pi * 0.5
            m = tx(x, 0.0, z) @ ry(yaw)
            self._add(m @ tx(0, 1.25, 0) @ sc(10.0, 2.3, 2.6), bus["color"])
            self._add(m @ tx(0, 2.0, 0) @ sc(9.2, 0.55, 2.65), (0.75, 0.85, 0.9))
            self._add(m @ tx(0, 0.6, 0) @ sc(10.2, 0.35, 2.7), (0.9, 0.75, 0.2))
        for i, ix in enumerate(self.intersections):
            ns = self._light_green(ix, "z")
            ew = self._light_green(ix, "x")
            for sx, sz, axis in ((W.W(4.8), W.W(4.8), "z"), (-W.W(4.8), -W.W(4.8), "x")):
                base = tx(ix["x"] + sx, 0.0, ix["z"] + sz)
                self._add(base @ tx(0, 2.4, 0) @ sc(0.18, 4.8, 0.18), (0.22, 0.23, 0.25))
                self._add(base @ tx(0, 4.9, 0) @ sc(0.45, 1.15, 0.45), (0.08, 0.09, 0.10))
                green = ns if axis == "z" else ew
                red = not green
                self._add(base @ tx(0, 5.25, 0) @ sc(0.3, 0.3, 0.3), (1.0, 0.2, 0.15) if red else (0.15, 0.15, 0.15))
                self._add(base @ tx(0, 4.85, 0) @ sc(0.3, 0.3, 0.3), (0.2, 1.0, 0.4) if green else (0.15, 0.15, 0.15))
        self.draw_trains(cam)
        if vehicle is not None:
            _p, _yaw, _kind = vehicle
            _m = tx(float(_p[0]), 0.0, float(_p[2])) @ ry(float(_yaw))
            if _kind == "bus":
                self._add(_m @ tx(0, 1.30, 0) @ sc(9.6, 2.4, 2.5), (0.30, 0.55, 0.80))
                self._add(_m @ tx(0, 2.55, 0) @ sc(9.8, 0.18, 2.55), (0.85, 0.87, 0.90))
                for _bx in (-3.6, -1.2, 1.2, 3.6):
                    for _bz in (1.26, -1.26):
                        self._add(_m @ tx(_bx, 1.65, _bz) @ sc(1.6, 0.85, 0.05), (0.85, 0.95, 1.0))
                for _wx in (3.4, -3.4):
                    for _wz in (1.1, -1.1):
                        self._add(_m @ tx(_wx, 0.45, _wz) @ sc(0.9, 0.8, 0.25), (0.06, 0.06, 0.07))
                self._add(_m @ tx(0, 1.2, 2.55) @ sc(2.0, 0.6, 0.08), (0.95, 0.80, 0.15))
            elif _kind == "car":
                self._add(_m @ tx(0, 0.70, 0) @ sc(4.5, 0.95, 1.9), (0.90, 0.92, 0.96))
                self._add(_m @ tx(0, 1.35, 0) @ sc(2.2, 0.70, 1.75), (0.20, 0.30, 0.45))
                self._add(_m @ tx(0, 1.78, 0) @ sc(1.6, 0.22, 1.55), (0.92, 0.93, 0.97))
                for _wx in (1.5, -1.5):
                    for _wz in (0.86, -0.86):
                        self._add(_m @ tx(_wx, 0.3, _wz) @ sc(0.65, 0.6, 0.2), (0.05, 0.05, 0.06))
            elif _kind == "taxi":
                self._add(_m @ tx(0, 0.75, 0) @ sc(4.2, 1.05, 1.9), (0.95, 0.78, 0.10))
                self._add(_m @ tx(0, 1.45, 0) @ sc(2.1, 0.75, 1.75), (0.92, 0.80, 0.18))
                self._add(_m @ tx(0, 1.9, 0) @ sc(0.7, 0.25, 0.5), (0.10, 0.10, 0.12))
                for _wx in (1.4, -1.4):
                    for _wz in (0.84, -0.84):
                        self._add(_m @ tx(_wx, 0.3, _wz) @ sc(0.7, 0.6, 0.2), (0.05, 0.05, 0.06))
            else:
                _ebike = bool(_kind)
                _col = (0.20, 0.55, 0.85) if _ebike else (0.85, 0.25, 0.25)
                self._add(_m @ tx(0, 0.45, 0) @ sc(1.15, 0.10, 0.10), _col)
                self._add(_m @ tx(0, 0.75, 0) @ sc(0.75, 0.08, 0.08), _col)
                self._add(_m @ tx(0.45, 0.55, 0) @ sc(0.08, 0.6, 0.08), _col)
                self._add(_m @ tx(-0.05, 0.92, 0) @ sc(0.32, 0.08, 0.08), (0.15, 0.15, 0.17))
                self._add(_m @ tx(0.55, 0.95, 0) @ sc(0.06, 0.06, 0.55), (0.18, 0.18, 0.2))
                for _wx in (0.55, -0.55):
                    self._add(_m @ tx(_wx, 0.34, 0) @ sc(0.10, 0.62, 0.62), (0.08, 0.08, 0.09))
                if _ebike:
                    self._add(_m @ tx(-0.20, 0.55, 0) @ sc(0.45, 0.30, 0.22), (0.25, 0.30, 0.36))
        # Charters flag: raised at sunrise (6:00), lowered at sunset (18:00)
        fx, fz = W.W(260) + 12.0, W.W(120) - 8.0
        self._add(tx(fx, 0.0, fz) @ tx(0, 3.2, 0) @ sc(0.22, 6.4, 0.22), (0.72, 0.72, 0.74))
        raised = 6.0 <= getattr(self, "hour", 12.0) < 18.0
        fy = 5.6 if raised else 1.0
        self._add(tx(fx + 1.35, fy, fz) @ sc(2.5, 1.5, 0.08), (0.86, 0.17, 0.13))
        self._add(tx(fx + 2.2, fy + 0.45, fz) @ sc(0.5, 0.5, 0.1), (1.0, 0.95, 0.3))
        if self.n == 0:
            return
        if self.vao is None:
            prog = g.programs["char"]
            self.vbo = g.ctx.buffer(reserve=self.arr.nbytes)
            self.vao = g.ctx.vertex_array(prog, [
                (g.geo["cube_center"], "3f 3f", "in_pos", "in_norm"),
                (self.vbo, "16f 4f/i", "i_model", "i_color"),
            ])
        self.vbo.orphan(self.arr.nbytes)
        self.vbo.write(self.arr[: self.n].tobytes())
        prog = g.programs["char"]
        g._common(prog, cam)
        self.vao.render(moderngl.TRIANGLES, vertices=36, instances=self.n)
