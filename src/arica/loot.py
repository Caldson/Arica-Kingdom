"""0.2.0 street bottles: deterministic spawns, pickup and instanced rendering."""
from __future__ import annotations

import math
import random

import moderngl
import numpy as np

from . import world as W
from .config import BOTTLE_CHANCE
from .mathx import rotate_y as ry, scale as sc, translate as tx

F32 = np.float32

BOTTLE_DT = np.dtype([("model", "f4", 16), ("color", "f4", 4)])


class BottleField:
    def __init__(self, gfx):
        self.gfx = gfx
        self.cache = {}
        self.taken = set()
        self.visible = []
        self.vao = None
        self.vbo = None
        self.max_bottles = 140
        self.arr = np.zeros(self.max_bottles * 2, dtype=BOTTLE_DT)
        self.n = 0
        self.total_spawned = 0

    # ---------------------------------------------------------------- spawns
    def _gen(self, key):
        cx, cz = key
        x0, z0 = cx * 64.0, cz * 64.0
        x1, z1 = x0 + 64.0, z0 + 64.0
        rng = random.Random((cx * 73856093) ^ (cz * 19349663) ^ 0x5EED)
        pts = []
        idx = 0
        for road in W.ROADS:
            width = W.W(road.width)
            if road.axis == "x":
                wz = W.W(road.coord)
                if wz + width * 0.5 < z0 - 2 or wz - width * 0.5 > z1 + 2:
                    continue
                a = max(W.W(road.a), x0)
                e = min(W.W(road.b), x1)
                if e - a < 2:
                    continue
                step = 9.0
                t = a + rng.uniform(0, step)
                while t < e:
                    if rng.random() < BOTTLE_CHANCE:
                        side = 1 if rng.random() < 0.5 else -1
                        oz = wz + side * (width * 0.5 + rng.uniform(0.6, 2.6))
                        pts.append((f"{cx},{cz},{idx}", t + rng.uniform(-1.5, 1.5), oz))
                        idx += 1
                    t += step
            else:
                wx = W.W(road.coord)
                if wx + width * 0.5 < x0 - 2 or wx - width * 0.5 > x1 + 2:
                    continue
                a = max(W.W(road.a), z0)
                e = min(W.W(road.b), z1)
                if e - a < 2:
                    continue
                step = 9.0
                t = a + rng.uniform(0, step)
                while t < e:
                    if rng.random() < BOTTLE_CHANCE:
                        side = 1 if rng.random() < 0.5 else -1
                        ox = wx + side * (width * 0.5 + rng.uniform(0.6, 2.6))
                        pts.append((f"{cx},{cz},{idx}", ox, t + rng.uniform(-1.5, 1.5)))
                        idx += 1
                    t += step
        self.total_spawned += len(pts)
        return pts

    def points(self, key):
        pts = self.cache.get(key)
        if pts is None:
            pts = self._gen(key)
            self.cache[key] = pts
        return pts

    # ---------------------------------------------------------------- update
    def update(self, player_pos, chunk_keys, radius=70.0):
        px, pz = player_pos[0], player_pos[2]
        vis = []
        r2 = radius * radius
        for key in chunk_keys:
            for (uid, x, z) in self.points(key):
                if uid in self.taken:
                    continue
                dx = x - px
                dz = z - pz
                if dx * dx + dz * dz <= r2:
                    vis.append((uid, x, z))
        self.visible = vis

    def nearest(self, pos, max_d=2.4):
        best = None
        best_d = max_d
        for (uid, x, z) in self.visible:
            d = math.hypot(x - pos[0], z - pos[2])
            if d < best_d:
                best = (uid, x, z)
                best_d = d
        return best

    def take(self, uid):
        self.taken.add(uid)

    # ---------------------------------------------------------------- render
    def draw(self, cam, player_pos, night=0.0):
        """Bottles are drawn through the character instancing path (robust and cheap)."""
        gfx = self.gfx
        self.n = 0
        if not self.visible:
            return
        arr = self.arr
        for (uid, x, z) in self.visible:
            if self.n + 2 > arr.size:
                break
            wobble = math.sin(x * 2.1 + z * 1.7) * 0.18
            body = tx(x, 0.20, z) @ ry(wobble) @ sc(0.17, 0.40, 0.17)
            cap = tx(x, 0.60, z) @ ry(wobble) @ sc(0.10, 0.06, 0.10)
            arr["model"][self.n] = body.flatten(order="F")
            arr["color"][self.n] = (0.42, 0.85, 0.38, 0.55 + 0.9 * night)
            self.n += 1
            arr["model"][self.n] = cap.flatten(order="F")
            arr["color"][self.n] = (0.95, 0.88, 0.62, 0.25)
            self.n += 1
        if self.vao is None:
            prog = gfx.programs["char"]
            self.vbo = gfx.ctx.buffer(reserve=arr.nbytes)
            self.vao = gfx.ctx.vertex_array(prog, [
                (gfx.geo["cube_center"], "3f 3f", "in_pos", "in_norm"),
                (self.vbo, "16f 4f/i", "i_model", "i_color"),
            ])
        self.vbo.orphan(arr.nbytes)
        self.vbo.write(arr[: self.n].tobytes())
        prog = gfx.programs["char"]
        gfx._common(prog, cam)
        self.vao.render(moderngl.TRIANGLES, vertices=36, instances=self.n)
