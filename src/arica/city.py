"""Procedural city: buildings, roads, street furniture, landmarks, GPU chunk streaming."""
from __future__ import annotations

import math
import random

import numpy as np
import moderngl

from . import world as W
from .badges import add_line_badge
from .config import QUALITY
from .mathx import normalize

F32 = np.float32

CITY_DT = np.dtype([("off", "f4", 3), ("dim", "f4", 3), ("yaw", "f4", 1),
                    ("col", "f4", 3), ("meta", "f4", 4)])
PROP_DT = CITY_DT
ROAD_DT = np.dtype([("off", "f4", 3), ("dim", "f4", 3), ("yaw", "f4", 1), ("info", "f4", 4)])
GLOW_DT = np.dtype([("off", "f4", 3), ("size", "f4", 2), ("col", "f4", 4)])

CITY_FMT = "3f 3f 1f 3f 4f"
CITY_ATTRS = ("i_off", "i_dim", "i_yaw", "i_color", "i_meta")

MAT = {
    "asphalt": (0.16, 0.16, 0.18),
    "concrete": (0.58, 0.58, 0.56),
    "curb": (0.66, 0.66, 0.64),
    "grass": (0.24, 0.42, 0.19),
    "trunk": (0.27, 0.19, 0.12),
    "leaf1": (0.20, 0.44, 0.20),
    "leaf2": (0.26, 0.50, 0.22),
    "metal": (0.42, 0.44, 0.47),
    "glass": (0.24, 0.34, 0.42),
    "white": (0.88, 0.88, 0.86),
    "red": (0.72, 0.18, 0.18),
}


class Builder:
    """Collects instances for one chunk / landmark (world metres)."""

    def __init__(self):
        self.colliders = []
        self.city = []
        self.box = []
        self.cyl = []
        self.cone = []
        self.road = []
        self.glow = []

    # ---- city buildings (procedural windows)
    def building(self, x, z, w, h, d, yaw=0.0, color=(0.8, 0.8, 0.8), lit=0.5, seed=0.0, style=0.0):
        self.city.append((x, 0.0, z, w, h, d, yaw, *color, seed, lit, style, 0.0))
        if h > 2.2 and w > 0.8 and d > 0.8:
            self.colliders.append((x, z, w, d, h))

    # ---- props
    def box_i(self, x, y, z, w, h, d, color, yaw=0.0, emissive=0.0, rough=0.0):
        self.box.append((x, y, z, w, h, d, yaw, *color, emissive, rough, 0.0, 0.0))
        if h >= 1.0 and (w >= 0.8 or d >= 0.8) and emissive < 0.01:
            self.colliders.append((x, z, w, d, y + h))

    def cyl_i(self, x, y, z, w, h, d, color, emissive=0.0):
        self.cyl.append((x, y, z, w, h, d, 0.0, *color, emissive, 0.0, 0.0, 0.0))

    def cone_i(self, x, y, z, w, h, d, color):
        self.cone.append((x, y, z, w, h, d, 0.0, *color, 0.0, 0.0, 0.0, 0.0))

    # ---- road surface
    def road_i(self, x, y, z, w, d, yaw=0.0, lanes=1, kind=0, seed=0.0, wet=1.0):
        self.road.append((x, y, z, w, 1.0, d, yaw, lanes, kind, seed, wet))

    def glow_i(self, x, y, z, w, d, color, alpha=1.0):
        self.glow.append((x, y, z, w, d, *color, alpha))

    # ---- convenience
    def box_center(self, x, y, z, w, h, d, color, yaw=0.0, emissive=0.0):
        self.box_i(x, y - h * 0.5, z, w, h, d, color, yaw, emissive)

    def arrays(self):
        def arr(rows, dt):
            if not rows:
                return np.zeros(0, dtype=dt)
            n = len(rows)
            out = np.zeros(n, dtype=dt)
            flat = np.array(rows, dtype="f4")
            out.view("f4").reshape(n, dt.itemsize // 4)[:] = flat
            return out
        return {
            "city": arr(self.city, CITY_DT),
            "prop_cube": arr(self.box, PROP_DT),
            "prop_cyl": arr(self.cyl, PROP_DT),
            "prop_cone": arr(self.cone, PROP_DT),
            "road": arr(self.road, ROAD_DT),
            "glow": arr(self.glow, GLOW_DT),
        }


def _hash(*vals):
    h = 2166136261
    for v in vals:
        h = (h ^ int(v * 1000 + 7919)) * 16777619 & 0xFFFFFFFF
    return h


def _rand(seed):
    return random.Random(seed)


# --------------------------------------------------------------- buildings ----

def precompute_buildings():
    """Generate generic city blocks once; bucket by 64 m chunk."""
    buckets = {}
    for block in W.BLOCKS:
        # skip blocks fully inside a large POI
        center_poi = None
        for p in W.POIS:
            if p.w * p.d < 260:
                continue
            if abs(block.cx - p.x) < p.w * 0.5 + 2 and abs(block.cz - p.z) < p.d * 0.5 + 2:
                center_poi = p
                break
        if center_poi is not None:
            continue
        district = W.district_at(block.cx, block.cz)
        if district == "outskirts" and W.zone_density(block.cx, block.cz) < 0.3:
            continue
        rng = _rand(_hash(block.cx, block.cz, 77))
        inset = 2.0
        x0, x1 = block.x0 + inset, block.x1 - inset
        z0, z1 = block.z0 + inset, block.z1 - inset
        if x1 - x0 < 6 or z1 - z0 < 6:
            continue
        # split the block into lots
        nx = max(1, min(6, int(round(block.w / 12.0))))
        nz = max(1, min(6, int(round(block.d / 12.0))))
        for ix in range(nx):
            for iz in range(nz):
                lx0 = x0 + (x1 - x0) * ix / nx
                lx1 = x0 + (x1 - x0) * (ix + 1) / nx
                lz0 = z0 + (z1 - z0) * iz / nz
                lz1 = z0 + (z1 - z0) * iz / nz + (z1 - z0) / nz
                lw, ld = lx1 - lx0, lz1 - lz0
                if lw < 5 or ld < 5:
                    continue
                if rng.random() < 0.05:
                    continue
                gap = 0.4
                bw = lw - gap * 2 - rng.uniform(0, 1.6)
                bd = ld - gap * 2 - rng.uniform(0, 1.6)
                if bw < 4.5 or bd < 4.5:
                    continue
                bx = (lx0 + lx1) * 0.5
                bz = (lz0 + lz1) * 0.5
                if W.poi_at(bx, bz, pad=2.0) is not None:
                    continue
                dens = W.zone_density(bx, bz)
                if district == "downtown":
                    h = rng.uniform(22, 62) * (0.55 + dens * 0.55)
                elif district == "midtown":
                    h = rng.uniform(11, 30) * (0.7 + dens * 0.45)
                elif district == "university":
                    h = rng.uniform(10, 22)
                elif district == "suburb":
                    h = rng.uniform(7, 14)
                else:
                    h = rng.uniform(5, 10)
                style = 0 if district in ("downtown", "midtown") else 1
                col = W.PALETTE[rng.randrange(len(W.PALETTE))]
                col = tuple(min(1.0, c * rng.uniform(0.92, 1.06)) for c in col)
                wx = W.W(bx)
                wz = W.W(bz)
                wm, dm = W.W(bw), W.W(bd)
                seed = rng.random() * 100.0
                lit = 0.35 if district == "downtown" else 0.45
                key = (math.floor(wx / 64.0), math.floor(wz / 64.0))
                row = (wx, 0.0, wz, wm, h, dm, 0.0, float(col[0]), float(col[1]), float(col[2]),
                       float(lit), float(seed), float(style), 0.0)
                buckets.setdefault(key, []).append(row)
    return buckets


BUILDING_BUCKETS = precompute_buildings()


# --------------------------------------------------------------- landmarks ----

def build_shop(b: Builder, poi):
    shop = poi.data["shop"]
    x, z = W.W(poi.x), W.W(poi.z)
    w, d = W.W(shop.w), W.W(shop.d)
    col = shop.colors
    h = 4.6
    b.building(x, z, w, h, d, 0.0, col, 0.72, seed=(poi.x * 0.37) % 7 * 13.1)
    # roof / sign
    b.box_i(x, h, z, w * 0.94, 0.5, d * 0.94, (0.5, 0.46, 0.42))
    b.box_i(x, h + 0.65, z - d * 0.5 + 0.6, w * 0.78, 1.0, 0.35, (0.95, 0.55, 0.35), emissive=0.85)
    # awning along the front (south)
    b.box_i(x, 3.4, z - d * 0.5 - 0.8, w * 0.9, 0.28, 1.6, (0.9, 0.35, 0.4))
    # door frame
    b.box_i(x, 0.0, z - d * 0.5 + 0.12, 1.9, 2.7, 0.3, (0.12, 0.13, 0.15))
    # shop windows
    for i in range(3):
        ox = (i - 1) * w * 0.28
        b.box_i(x + ox, 0.9, z - d * 0.5 + 0.08, w * 0.2, 1.7, 0.16, (0.55, 0.75, 0.8), emissive=0.35)
    # sidewalk in front
    b.road_i(x, 0.2, z - d * 0.5 - 3.0, w + 8, 7.0, 0, lanes=1, kind=1, seed=1.0)
    # glow / light
    b.glow_i(x, 0.24, z - d * 0.5 - 2.6, 10, 7, (1.0, 0.72, 0.42), 0.55)


def build_metro_entrance(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    line = int(poi.data.get("line", 1))
    col = W.LINE_COLORS.get(line, (0.86, 0.17, 0.13))
    # stair housing
    b.box_i(x, 0.0, z, 7.2, 0.35, 5.2, (0.55, 0.55, 0.58))
    b.box_i(x, 0.2, z, 6.4, 3.4, 4.4, (0.16, 0.22, 0.28))
    # canopy
    b.box_i(x, 3.6, z, 7.6, 0.35, 5.6, (0.16, 0.34, 0.55))
    b.box_i(x, 3.95, z, 7.2, 0.22, 5.2, (0.20, 0.40, 0.62))
    for sx in (-3.2, 3.2):
        for sz in (-2.0, 2.0):
            b.box_i(x + sx, 0.0, z + sz, 0.24, 3.6, 0.24, (0.72, 0.74, 0.76))
    # sign pylons: red line-1 mark
    b.box_i(x - 4.4, 0.0, z - 2.2, 0.9, 3.2, 0.3, (0.20, 0.20, 0.22))
    add_line_badge(b, x - 4.4, 3.35, z - 2.40, line, 0.85, 0.05, color=col)
    b.box_i(x + 4.4, 0.0, z + 2.0, 0.9, 3.2, 0.3, (0.20, 0.20, 0.22))
    add_line_badge(b, x + 4.4, 3.35, z + 1.80, line, 0.85, 0.05, color=col)
    # line-coloured banner with the line badge on the canopy edge
    b.box_i(x, 3.30, z - 2.80, 7.4, 0.95, 0.14, col, emissive=0.7)
    add_line_badge(b, x, 3.30, z - 2.90, line, 0.72, 0.05, color=col)
    # dark stair opening
    b.road_i(x, 0.30, z, 5.4, 3.6, 0, lanes=1, kind=2, seed=3.0)
    for i in range(4):
        b.box_i(x, 0.3 + i * 0.28, z + 1.2 - i * 0.55, 5.0, 0.16, 0.55, (0.30, 0.31, 0.33))
    b.glow_i(x, 0.36, z, 9, 6, (0.45, 0.62, 1.0), 0.5)


def build_construction(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    w, d = W.W(poi.w), W.W(poi.d)
    # hoarding fence
    col = (0.55, 0.56, 0.58)
    b.box_i(x, 0.0, z - d * 0.5, w, 2.6, 0.22, col)
    b.box_i(x, 0.0, z + d * 0.5, w, 2.6, 0.22, col)
    b.box_i(x - w * 0.5, 0.0, z, 0.22, 2.6, d, col)
    b.box_i(x + w * 0.5, 0.0, z, 0.22, 2.6, d, col)
    # construction sign (orange)
    b.box_i(x, 2.6, z - d * 0.5, w * 0.5, 0.9, 0.1, (0.95, 0.62, 0.18), emissive=0.35)
    # exposed structure
    b.building(x, z, w * 0.45, 9.0, d * 0.4, 0.0, (0.62, 0.62, 0.6), 0.1, seed=41.0)
    # crane
    b.box_i(x + w * 0.3, 0.0, z + d * 0.2, 0.6, 22.0, 0.6, (0.85, 0.75, 0.25))
    b.box_i(x + w * 0.3 + 8, 20.5, z + d * 0.2, 22.0, 0.4, 0.5, (0.85, 0.75, 0.25))
    # construction lights
    for i in range(2):
        b.box_i(x - w * 0.3 + i * w * 0.4, 2.2, z - d * 0.5 + 0.1, 0.3, 0.3, 0.3, (1.0, 0.4, 0.2), emissive=1.2)


def build_bike(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    b.box_i(x, 0.0, z, 9.0, 1.4, 0.24, (0.20, 0.52, 0.85))
    b.box_i(x, 1.4, z, 9.0, 0.12, 1.4, (0.20, 0.52, 0.85), emissive=0.25)
    for i in range(4):
        bx = x - 3.2 + i * 2.1
        b.box_i(bx, 0.0, z - 0.1, 0.12, 0.9, 0.12, (0.4, 0.42, 0.45))
        b.cone_i(bx, 0.9, z - 0.1, 0.7, 0.12, 0.7, (0.30, 0.65, 0.35))
    b.box_i(x, 1.8, z, 4.0, 0.7, 0.1, (0.95, 0.95, 0.95), emissive=0.4)


def build_park(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    w, d = W.W(poi.w), W.W(poi.d)
    b.road_i(x, 0.14, z, w, d, 0, lanes=1, kind=2, seed=5.0)
    # paths
    b.road_i(x, 0.16, z, w * 0.16, d * 0.9, 0, lanes=1, kind=1, seed=2.0)
    b.road_i(x, 0.16, z, w * 0.9, d * 0.16, 0, lanes=1, kind=1, seed=2.0)
    rng = _rand(_hash(poi.x, poi.z, 3))
    # fountain
    b.cyl_i(x, 0.14, z, 8.0, 0.9, 8.0, (0.62, 0.64, 0.66))
    b.cyl_i(x, 0.14, z, 6.6, 0.95, 6.6, (0.20, 0.48, 0.62))
    b.cyl_i(x, 0.9, z, 1.2, 2.6, 1.2, (0.78, 0.80, 0.82))
    # trees
    for _ in range(16):
        tx = x + rng.uniform(-w * 0.42, w * 0.42)
        tz = z + rng.uniform(-d * 0.42, d * 0.42)
        if abs(tx - x) < 6 and abs(tz - z) < 6:
            continue
        add_tree(b, tx, tz, rng.uniform(0.85, 1.3))
    # benches
    for i in range(4):
        b.box_i(x + (i - 1.5) * 6, 0.55, z + 5.5, 2.4, 0.16, 0.7, (0.5, 0.35, 0.22))
    b.glow_i(x, 0.2, z, 14, 14, (0.55, 0.75, 0.55), 0.25)


def build_compound(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    w, d = W.W(poi.w), W.W(poi.d)
    b.road_i(x, 0.14, z, w, d, 0, lanes=1, kind=2, seed=6.0)
    # fence
    for sx in (-0.5, 0.5):
        b.box_i(x + sx * w, 0.0, z, 0.2, 2.0, d, (0.55, 0.55, 0.58))
    # north fence (south side has a gate opening)
    b.box_i(x, 0.0, z + d * 0.5, w, 2.0, 0.2, (0.55, 0.55, 0.58))
    seg = w * 0.5 - 4.0
    b.box_i(x - (w * 0.5 + 4.0) * 0.5, 0.0, z - d * 0.5, seg, 2.0, 0.2, (0.55, 0.55, 0.58))
    b.box_i(x + (w * 0.5 + 4.0) * 0.5, 0.0, z - d * 0.5, seg, 2.0, 0.2, (0.55, 0.55, 0.58))
    # gate
    b.box_i(x, 0.0, z - d * 0.5, 8.0, 0.4, 0.4, (0.85, 0.75, 0.35))
    b.box_i(x - 4.2, 0.0, z - d * 0.5, 0.4, 3.0, 0.4, (0.85, 0.75, 0.35))
    b.box_i(x + 4.2, 0.0, z - d * 0.5, 0.4, 3.0, 0.4, (0.85, 0.75, 0.35))
    b.box_i(x, 3.0, z - d * 0.5, 8.6, 0.5, 0.4, (0.85, 0.75, 0.35), emissive=0.4)
    # apartment blocks
    rng = _rand(_hash(poi.x, poi.z, 9))
    rows = 3
    for i in range(rows):
        for j in range(2):
            bx = x - w * 0.26 + i * w * 0.26 + rng.uniform(-1.5, 1.5)
            bz = z - d * 0.22 + j * d * 0.34 + rng.uniform(-1.5, 1.5)
            b.building(bx, bz, W.W(15.0), rng.uniform(8, 13), W.W(11.0), 0.0,
                       rng.choice(W.PALETTE), 0.55, seed=rng.random() * 40)
            b.box_i(bx, 0.0, bz - W.W(6.0), W.W(4), 2.4, 0.3, (0.2, 0.2, 0.24))
    # (property office is a separate street-side POI, not inside the fence)


def build_plaza(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    w, d = W.W(poi.w), W.W(poi.d)
    b.road_i(x, 0.14, z, w, d, 0, lanes=1, kind=2, seed=7.0)
    # mall
    b.building(x, z + d * 0.18, w * 0.72, 26.0, d * 0.55, 0.0, (0.86, 0.80, 0.72), 0.62, seed=12.0)
    b.box_i(x, 26.0, z + d * 0.18, w * 0.6, 1.6, d * 0.42, (0.55, 0.5, 0.45))
    b.box_i(x, 9.0, z - d * 0.14, w * 0.5, 4.0, 0.5, (0.95, 0.4, 0.55), emissive=1.0)
    # fountain plaza
    b.cyl_i(x - w * 0.22, 0.14, z - d * 0.18, 12.0, 0.8, 12.0, (0.62, 0.64, 0.66))
    b.cyl_i(x - w * 0.22, 0.14, z - d * 0.18, 10.0, 0.85, 10.0, (0.18, 0.46, 0.6))
    # covered walkway
    for i in range(5):
        b.box_i(x - w * 0.4 + i * w * 0.2, 0.0, z - d * 0.4, 0.35, 4.0, 0.35, (0.9, 0.9, 0.88))
    b.box_i(x, 4.0, z - d * 0.4, w * 0.85, 0.3, 3.0, (0.85, 0.85, 0.82))
    # 100m+ tower with billboards
    tx0, tz0 = x + w * 0.30, z + d * 0.34
    b.building(tx0, tz0, 60.0, 128.0, 50.0, 0.0, (0.80, 0.84, 0.90), 0.55, seed=21.0)
    ad_cols = [(0.95, 0.30, 0.25), (0.20, 0.55, 0.95), (0.98, 0.75, 0.20), (0.30, 0.85, 0.55)]
    for i in range(4):
        ay = 30.0 + i * 22.0
        b.box_i(tx0, ay, tz0 - 25.4, 46.0, 12.0, 0.8, ad_cols[i], emissive=0.75)
        b.box_i(tx0, ay + 2.0, tz0 - 25.8, 34.0, 1.2, 0.5, (1.0, 1.0, 1.0), emissive=0.9)
        b.box_i(tx0, ay - 3.0, tz0 - 25.8, 24.0, 0.8, 0.5, (1.0, 1.0, 1.0), emissive=0.9)
    for i in range(3):
        ax = x - w * 0.35 + i * w * 0.33
        b.box_i(ax, 27.0, z + d * 0.18 - d * 0.28, 22.0, 6.0, 0.6, ad_cols[i], emissive=0.7)
    # neon sign
    b.box_i(x, 12.0, z - d * 0.14 - 0.4, w * 0.3, 3.0, 0.4, (0.3, 0.9, 0.9), emissive=1.4)
    b.glow_i(x - w * 0.22, 0.2, z - d * 0.18, 26, 26, (0.95, 0.75, 0.55), 0.5)


def build_scenic(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    w, d = W.W(poi.w), W.W(poi.d)
    # hills
    rng = _rand(_hash(poi.x, poi.z, 13))
    for _ in range(9):
        hx = x + rng.uniform(-w * 0.4, w * 0.4)
        hz = z + rng.uniform(-d * 0.4, d * 0.4)
        b.cone_i(hx, 0.0, hz, rng.uniform(40, 90), rng.uniform(16, 34), rng.uniform(40, 90),
                 (0.30, 0.42, 0.24))
    # lake (disc of water handled by game, here just shore ring)
    b.cyl_i(x, 0.0, z, 90.0, 0.25, 70.0, (0.35, 0.5, 0.4))
    # boardwalk
    b.box_i(x, 0.3, z - 36.0, 60.0, 0.3, 4.0, (0.48, 0.36, 0.24))
    # trees
    for _ in range(40):
        tx = x + rng.uniform(-w * 0.46, w * 0.46)
        tz = z + rng.uniform(-d * 0.46, d * 0.46)
        if abs(tx - x) < 50 and abs(tz - z) < 40:
            continue
        add_tree(b, tx, tz, rng.uniform(1.0, 1.7))
    # gate
    b.box_i(x, 0.0, z - d * 0.46, 26.0, 5.0, 0.6, (0.55, 0.42, 0.30))
    b.box_i(x, 5.0, z - d * 0.46, 30.0, 0.8, 1.0, (0.42, 0.30, 0.20))
    b.box_i(x, 6.2, z - d * 0.46, 16.0, 1.8, 0.3, (0.90, 0.85, 0.65), emissive=0.5)


def build_university(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    w, d = W.W(poi.w), W.W(poi.d)
    b.road_i(x, 0.14, z, w, d, 0, lanes=1, kind=2, seed=9.0)
    # gate
    for sx in (-1, 1):
        b.box_i(x + sx * 10, 0.0, z - d * 0.45, 1.2, 9.0, 1.2, (0.80, 0.76, 0.62))
    b.box_i(x, 9.0, z - d * 0.45, 23.0, 2.0, 1.4, (0.80, 0.76, 0.62))
    b.box_i(x, 10.2, z - d * 0.45, 15.0, 1.6, 0.3, (0.30, 0.55, 0.85), emissive=0.55)
    # main building
    b.building(x, z + d * 0.25, w * 0.7, 18.0, d * 0.3, 0.0, (0.88, 0.84, 0.74), 0.62, seed=21.0)
    b.box_i(x, 18.0, z + d * 0.25, w * 0.5, 2.0, d * 0.22, (0.55, 0.52, 0.46))
    b.box_i(x, 0.0, z + d * 0.02, w * 0.62, 0.3, d * 0.22, (0.7, 0.7, 0.68))
    # side buildings
    for sx in (-1, 1):
        b.building(x + sx * w * 0.36, z + d * 0.06, W.W(22), 13.0, d * 0.22, 0.0,
                   (0.82, 0.80, 0.70), 0.6, seed=22.0 + sx)
    # plaza
    b.road_i(x, 0.16, z + d * 0.06, w * 0.3, d * 0.3, 0, lanes=1, kind=1, seed=3.0)
    # trees
    rng = _rand(33)
    for _ in range(24):
        add_tree(b, x + rng.uniform(-w * 0.44, w * 0.44), z + rng.uniform(-d * 0.4, d * 0.4),
                 rng.uniform(0.9, 1.4))
    b.glow_i(x, 0.2, z, 30, 20, (0.65, 0.72, 0.9), 0.3)


def build_school(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    w, d = W.W(poi.w), W.W(poi.d)
    b.road_i(x, 0.14, z, w, d, 0, lanes=1, kind=2, seed=11.0)
    b.building(x, z + d * 0.12, w * 0.62, 12.0, d * 0.36, 0.0, (0.90, 0.84, 0.7), 0.55, seed=31.0)
    b.building(x - w * 0.36, z + d * 0.2, W.W(16), 8.0, d * 0.28, 0.0, (0.84, 0.80, 0.66), 0.5, seed=32.0)
    # yard
    b.road_i(x + w * 0.12, 0.15, z - d * 0.16, w * 0.5, d * 0.4, 0, lanes=1, kind=2, seed=4.0)
    # fence
    for sx in (-0.5, 0.5):
        b.box_i(x + sx * w, 0.0, z, 0.2, 2.2, d, (0.45, 0.55, 0.65))
    for sz in (-0.5, 0.5):
        b.box_i(x, 0.0, z + sz * d, w, 2.2, 0.2, (0.45, 0.55, 0.65))
    b.box_i(x, 3.0, z - d * 0.5, 9.0, 1.4, 0.3, (0.30, 0.55, 0.9), emissive=0.5)
    rng = _rand(_hash(poi.x, poi.z, 5))
    for _ in range(8):
        add_tree(b, x + rng.uniform(-w * 0.42, w * 0.42), z + rng.uniform(-d * 0.4, d * 0.4), 1.0)


def build_recruitment(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    b.box_i(x, 0.0, z, 5.4, 3.0, 4.2, (0.92, 0.92, 0.90))
    b.box_i(x, 3.0, z, 6.0, 0.4, 4.8, (0.92, 0.5, 0.2))
    b.box_i(x, 3.5, z - 2.4, 3.6, 0.9, 0.18, (1.0, 0.6, 0.2), emissive=0.7)
    b.box_i(x, 0.0, z - 2.1, 1.6, 2.4, 0.2, (0.2, 0.22, 0.26))


def build_office(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    b.building(x, z, W.W(8), 5.2, W.W(7), 0.0, (0.86, 0.82, 0.70), 0.68, seed=44.0)
    b.box_i(x, 5.2, z - W.W(3.4), W.W(7), 0.9, 0.2, (0.95, 0.75, 0.3), emissive=0.6)


def add_tree(b: Builder, x, z, scale=1.0):
    h = 3.2 * scale
    b.cyl_i(x, 0.0, z, 0.55 * scale, h, 0.55 * scale, (0.28, 0.20, 0.13))
    b.cone_i(x, h * 0.72, z, 4.0 * scale, 3.4 * scale, 4.0 * scale, (0.22, 0.46, 0.22))
    b.cone_i(x, h * 1.22, z, 3.1 * scale, 2.6 * scale, 3.1 * scale, (0.26, 0.52, 0.24))


def build_vehicle_shop(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    b.box_i(x, 0.0, z, 26.0, 5.6, 20.0, (0.86, 0.86, 0.88))
    b.box_i(x, 5.6, z, 27.0, 0.6, 21.0, (0.30, 0.32, 0.36))
    b.box_i(x, 3.1, z - 10.2, 22.0, 1.2, 0.3, (0.95, 0.72, 0.25), emissive=0.7)
    b.box_i(x, 0.0, z - 10.0, 20.0, 3.0, 0.2, (0.30, 0.45, 0.60), emissive=0.25)
    for dx in (-9.0, -3.0, 3.0, 9.0):
        b.box_i(x + dx, 0.0, z - 12.0, 3.4, 0.9, 1.6, (0.25, 0.55, 0.90), emissive=0.35)
        b.box_i(x + dx, 0.9, z - 12.0, 3.0, 0.10, 0.5, (0.20, 0.20, 0.22))
    b.box_i(x, 4.2, z + 4.0, 6.0, 1.0, 0.2, (0.95, 0.95, 0.95), emissive=0.6)


def build_resort_dock(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    # pier
    b.box_i(x, 0.0, z, 26.0, 0.4, 12.0, (0.45, 0.33, 0.22))
    for i in range(45):
        b.box_i(x + 26 + i * 6.0, 0.0, z, 6.0, 0.35, 10.0, (0.42, 0.31, 0.21))
    # water
    b.box_i(x + 260, -0.6, z, 520.0, 0.5, 520.0, (0.10, 0.32, 0.55), emissive=0.15)
    # gateway sign
    for sx in (-5.0, 5.0):
        b.box_i(x + sx, 0.0, z - 6.0, 0.6, 7.0, 0.6, (0.85, 0.72, 0.35))
    b.box_i(x, 7.0, z - 6.0, 12.0, 1.6, 0.8, (0.10, 0.55, 0.85), emissive=0.7)
    # distant island silhouette
    for i in range(22):
        hx = x + 220 + i * 9.0
        hz = z + (i % 5 - 2) * 16.0
        b.box_i(hx, 0.0, hz, 10.0, 10.0 + (i % 4) * 4.0, 12.0, (0.86, 0.86, 0.88))
        b.box_i(hx, 9.0, hz, 12.0, 1.0, 14.0, (0.25, 0.55, 0.85), emissive=0.35)
    for i in range(14):
        b.cone_i(x + 200 + i * 13.0, 0.0, z + (i % 3 - 1) * 20.0, 4.0, 3.0, 4.0, (0.25, 0.6, 0.3))


def build_4s(b: Builder, poi):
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


def build_charger(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    b.box_i(x, 0.0, z, 8.0, 0.2, 5.0, (0.35, 0.36, 0.40))
    b.box_i(x, 3.2, z, 9.0, 0.25, 6.0, (0.20, 0.55, 0.40))
    for sx in (-2.6, 2.6):
        b.box_i(x + sx, 0.0, z - 1.2, 0.8, 2.4, 0.8, (0.85, 0.88, 0.90))
        b.box_i(x + sx, 1.6, z - 1.2, 0.9, 0.5, 0.9, (0.25, 0.95, 0.55), emissive=0.8)
    b.box_i(x, 2.9, z - 2.6, 4.0, 0.6, 0.12, (0.20, 0.75, 0.45), emissive=0.7)


def build_bus_stop(b: Builder, poi):
    x, z = W.W(poi.x), W.W(poi.z)
    b.box_i(x, 0.0, z, 7.0, 0.25, 3.0, (0.55, 0.56, 0.58))
    b.box_i(x, 2.6, z, 7.4, 0.2, 3.4, (0.20, 0.45, 0.75))
    for sx in (-3.4, 3.4):
        b.box_i(x + sx, 0.0, z + 1.3, 0.16, 2.6, 0.16, (0.7, 0.72, 0.75))
    b.box_i(x, 0.55, z + 0.8, 5.0, 0.16, 0.9, (0.45, 0.33, 0.22))
    b.box_i(x, 2.2, z - 1.4, 4.6, 0.9, 0.12, (0.10, 0.55, 0.90), emissive=0.7)
    b.box_i(x, 0.9, z - 1.4, 0.14, 1.6, 0.14, (0.75, 0.78, 0.8))


def build_recycle(b: Builder, poi):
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
    # gravel yard (solid slab, reliable at any distance)
    b.box_i(cx, -0.04, cz, yw, 0.12, yd, (0.40, 0.39, 0.36))
    b.box_i(gx + (cx - gx) * 0.12, 0.02, gz, 22.0, 0.10, 18.0, (0.50, 0.49, 0.46))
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


LANDMARK_BUILDERS = {
    "shop": build_shop,
    "metro_entrance": build_metro_entrance,
    "construction": build_construction,
    "bike": build_bike,
    "vehicle": build_vehicle_shop,
    "bus_stop": build_bus_stop,
    "vehicle_charge": build_charger,
    "4s": build_4s,
    "checkpoint": build_checkpoint,
    "resort_dock": build_resort_dock,
    "park": build_park,
    "compound": build_compound,
    "plaza": build_plaza,
    "scenic": build_scenic,
    "university": build_university,
    "school": build_school,
    "recruitment": build_recruitment,
    "office": build_office,
    "recycle": build_recycle,
}


# ------------------------------------------------------------- chunk build ----

ROAD_PRIORITY = {"highway": 0.035, "main": 0.03, "street": 0.02, "alley": 0.01}
ROAD_LANES = {"highway": 6, "main": 4, "street": 2, "alley": 1}


class City:
    def __init__(self, gfx):
        self.gfx = gfx
        self.chunks = {}
        self.road_entry = self._build_global_roads()
        self.landmarks = []
        self.buildings = BUILDING_BUCKETS
        self._build_landmarks()
        self.far_vao = None
        self.far_arrays = self._build_far_skyline()

    # ---- landmarks
    def _build_landmarks(self):
        for poi in W.POIS:
            fn = LANDMARK_BUILDERS.get(poi.kind)
            if fn is None:
                continue
            b = Builder()
            fn(b, poi)
            arrays = b.arrays()
            colliders = b.colliders
            cx, cz = W.W(poi.x), W.W(poi.z)
            radius = max(W.W(poi.w), W.W(poi.d)) * 0.5 + 22.0
            self.landmarks.append({
                "poi": poi, "x": cx, "z": cz, "radius": radius,
                "arrays": arrays, "colliders": colliders, "vaos": None, "built": False,
            })

    def _build_far_skyline(self):
        """Cheap silhouette blocks for the 0.4–2 km ring (顶配 draw distance)."""
        b = Builder()
        rng = random.Random(4242)
        for blk in W.BLOCKS:
            cx, cz = W.W(blk.cx), W.W(blk.cz)
            dist = math.hypot(cx, cz)
            if dist < 420.0 or dist > 2300.0:
                continue
            district = W.district_at(blk.cx, blk.cz)
            h = rng.uniform(18, 46) if district in ("downtown", "midtown") else rng.uniform(8, 20)
            b.building(cx, cz, W.W(blk.w) * 0.72, h, W.W(blk.d) * 0.72,
                       0.0, rng.choice(W.PALETTE), 0.5, seed=rng.random() * 50)
            # a second smaller mass for variety
            b.building(cx + rng.uniform(-8, 8), cz + rng.uniform(-8, 8),
                       W.W(blk.w) * 0.3, h * rng.uniform(0.5, 0.8), W.W(blk.d) * 0.3,
                       0.0, rng.choice(W.PALETTE), 0.45, seed=rng.random() * 50)
        # procedural fringe outside the road grid, out to 2.4 km
        for gx in range(-9, 10):
            for gz in range(-9, 10):
                x, z = gx * 260.0, gz * 260.0
                if abs(x) < 700 and abs(z) < 700:
                    continue
                if math.hypot(x, z) > 2350:
                    continue
                if abs(x) < 1000 and abs(z) < 1050:
                    continue  # real grid already covers this area
                for _ in range(3):
                    h = rng.uniform(6, 30)
                    b.building(x + rng.uniform(-90, 90), z + rng.uniform(-90, 90),
                               rng.uniform(24, 70), h, rng.uniform(24, 70),
                               0.0, rng.choice(W.PALETTE), 0.4, seed=rng.random() * 50)
        return b.arrays()

    def ensure_far(self):
        if self.far_vao is None:
            arrays = self.far_arrays
            self.far_vao = {}
            for key, data in arrays.items():
                if len(data) == 0:
                    continue
                prog, geom, fmt, attrs, gf, ga = self._type_spec(key)
                vao, ibo, n = self.gfx.make_vao(prog, geom, data.tobytes(), len(data), fmt, attrs, gf, ga)
                self.far_vao[key] = (vao, ibo, n, geom)
        return self.far_vao

    def _ensure_landmark(self, lm):
        if lm["built"]:
            return
        lm["vaos"] = {}
        for key, data in lm["arrays"].items():
            if len(data) == 0:
                continue
            prog, geom, fmt, attrs, gf, ga = self._type_spec(key)
            vao, ibo, n = self.gfx.make_vao(prog, geom, data.tobytes(), len(data), fmt, attrs, gf, ga)
            lm["vaos"][key] = (vao, ibo, n, geom)
        lm["built"] = True

    @staticmethod
    def _type_spec(key):
        gf, ga = "3f 3f", ("in_pos", "in_norm")
        if key == "city":
            return "city", "cube", CITY_FMT, CITY_ATTRS, gf, ga
        if key == "prop_cube":
            return "prop", "cube", CITY_FMT, CITY_ATTRS, gf, ga
        if key == "prop_cyl":
            return "prop", "cyl", CITY_FMT, CITY_ATTRS, gf, ga
        if key == "prop_cone":
            return "prop", "cone", CITY_FMT, CITY_ATTRS, gf, ga
        if key == "road":
            return "road", "quad", "3f 3f 1f 4f", ("i_off", "i_dim", "i_yaw", "i_info"), "3f", ("in_pos",)
        if key == "glow":
            return "glow", "quad", "3f 2f 4f", ("i_off", "i_size", "i_color"), "3f", ("in_pos",)
        raise KeyError(key)

    # ---- chunk content
    def chunk_arrays(self, cx, cz):
        b = Builder()
        x0, z0 = cx * 64.0, cz * 64.0
        x1, z1 = x0 + 64.0, z0 + 64.0
        # buildings
        for item in self.buildings.get((cx, cz), ()):
            b.city.append(item)
            wx, wz, wm, h, dm = item[0], item[2], item[3], item[4], item[5]
            b.colliders.append((wx, wz, wm, dm, h))
            # 3.5.0 building remodel: podium, body, crown, corner columns, balconies
            _r, _g, _b = item[7], item[8], item[9]
            _seed, _style, _lit = item[11], item[12], item[10]

            def _row(px, py, pz, pw, ph, pd, cr, cg, cb, sd=None):
                b.city.append((px, py, pz, pw, ph, pd, 0.0, cr, cg, cb,
                               _lit, _seed if sd is None else sd, _style, 0.0))

            _row(wx, 0.0, wz, wm, 3.0, dm, _r * 0.72, _g * 0.72, _b * 0.72)
            _row(wx, 0.0, wz - dm * 0.5 + 0.16, wm * 0.86, 2.6, 0.3,
                 min(1.0, _r + 0.12), min(1.0, _g + 0.12), min(1.0, _b + 0.12))
            for _sx in (-0.5, 0.5):
                for _sz in (-0.5, 0.5):
                    _row(wx + _sx * (wm - 0.9), h * 0.45, wz + _sz * (dm - 0.9),
                         0.9, h * 0.9, 0.9, min(1.0, _r + 0.06), min(1.0, _g + 0.06), min(1.0, _b + 0.06))
            for _by in (6.0, 10.5, 15.0):
                if h > _by + 3.0:
                    _row(wx, _by, wz - dm * 0.5 + 0.2, wm * 0.8, 0.45, 0.4,
                         _r * 0.85, _g * 0.85, _b * 0.85)
            if h > 18.0:
                _row(wx, h, wz, wm * 0.74, 2.6, dm * 0.74,
                     min(1.0, _r + 0.08), min(1.0, _g + 0.08), min(1.0, _b + 0.08))
            if h > 40.0:
                _row(wx, h + 2.6, wz, 1.2, 7.0, 1.2, 0.72, 0.72, 0.74)
                _row(wx, h + 9.6, wz, 0.5, 2.0, 0.5, 1.0, 0.35, 0.25)
            # 3.3.0 building detail: parapet, water tank, AC units, roof edge
            if h > 8:
                pr = 0.55
                pc = (0.62, 0.60, 0.56)
                b.box_i(wx, h, wz + dm * 0.5 - 0.3, wm, 0.9, 0.6, pc)
                b.box_i(wx, h, wz - dm * 0.5 + 0.3, wm, 0.9, 0.6, pc)
                b.box_i(wx + wm * 0.5 - 0.3, h, wz, 0.6, 0.9, dm, pc)
                b.box_i(wx - wm * 0.5 + 0.3, h, wz, 0.6, 0.9, dm, pc)
                rng = random.Random(int(item[11] * 1000) & 0xFFFF)
                if rng.random() < 0.55:
                    b.cyl_i(wx + rng.uniform(-wm * 0.2, wm * 0.2), h + 1.6,
                            wz + rng.uniform(-dm * 0.2, dm * 0.2),
                            2.2, 3.2, 2.2, (0.72, 0.72, 0.74))
                for _k in range(2):
                    b.box_i(wx + rng.uniform(-wm * 0.3, wm * 0.3), h + 0.55,
                            wz + rng.uniform(-dm * 0.3, dm * 0.3),
                            1.6, 1.1, 1.4, (0.55, 0.57, 0.60))
        # roads intersected by this chunk
        for road in W.ROADS:
            y = ROAD_PRIORITY[road.kind]
            lanes = road.lanes
            if road.axis == "x":
                wz = W.W(road.coord)
                width = W.W(road.width)
                if wz + width * 0.5 < z0 - 4 or wz - width * 0.5 > z1 + 4:
                    continue
                seg_start = max(W.W(road.a), x0 - 0.5)
                seg_end = min(W.W(road.b), x1 + 0.5)
                if seg_end <= seg_start:
                    continue
                length = seg_end - seg_start
                mid = (seg_start + seg_end) * 0.5

            else:
                wx = W.W(road.coord)
                width = W.W(road.width)
                if wx + width * 0.5 < x0 - 4 or wx - width * 0.5 > x1 + 4:
                    continue
                seg_start = max(W.W(road.a), z0 - 0.5)
                seg_end = min(W.W(road.b), z1 + 0.5)
                if seg_end <= seg_start:
                    continue
                length = seg_end - seg_start
                mid = (seg_start + seg_end) * 0.5
                b.road_i(wx, y, mid, width, length, 0, lanes, 0, road.coord * 0.1)

            # street furniture
            self._street_furniture(b, road, x0, x1, z0, z1)
        # long approach roads to the recycling stations
        self._access_roads(b, x0, x1, z0, z1)
        # a little scattered nature in empty areas
        self._scatter(b, cx, cz, x0, x1, z0, z1)
        return b.arrays(), b.colliders

    def _road_sidewalk(self, b, a, e, coord, width, horizontal):
        half = width * 0.5
        y = 0.16
        if horizontal:
            b.road_i((a + e) * 0.5, y, coord + half + 2.0, e - a, 4.0, 0, 1, 1, 1.0)
            b.road_i((a + e) * 0.5, y, coord - half - 2.0, e - a, 4.0, 0, 1, 1, 1.0)
        else:
            b.road_i(coord + half + 2.0, y, (a + e) * 0.5, 4.0, e - a, 0, 1, 1, 1.0)
            b.road_i(coord - half - 2.0, y, (a + e) * 0.5, 4.0, e - a, 0, 1, 1, 1.0)

    def _street_furniture(self, b, road, x0, x1, z0, z1):
        width = W.W(road.width)
        dens = max(0.2, getattr(self.gfx, "density", 1.0))
        step = 26.0 / dens
        rng_seed = _hash(road.coord, road.a, road.b)
        rng = random.Random(rng_seed)
        if road.axis == "x":
            wz = W.W(road.coord)
            lo = max(W.W(road.a), x0)
            hi = min(W.W(road.b), x1)
            if hi <= lo:
                return
            k0 = int(lo // step)
            k1 = int(hi // step) + 1
            for k in range(k0, k1):
                t = k * step + 8.0
                if not (lo <= t <= hi):
                    continue
                side = 1 if (k % 2 == 0) else -1
                if rng.random() < (1.0 - min(1.0, dens) * 0.55):
                    continue
                px = t
                pz = wz + side * (width * 0.5 + 2.4)
                self._streetlight(b, px, pz, side, "x")
                if rng.random() < 0.5 * dens:
                    add_tree(b, px + 6.0, pz, rng.uniform(0.8, 1.15))
                if rng.random() < 0.45 * dens:
                    self._parked_car(b, px + 12.0, pz, 0.0 if side > 0 else math.pi)
        else:
            wx = W.W(road.coord)
            lo = max(W.W(road.a), z0)
            hi = min(W.W(road.b), z1)
            if hi <= lo:
                return
            k0 = int(lo // step)
            k1 = int(hi // step) + 1
            for k in range(k0, k1):
                t = k * step + 8.0
                if not (lo <= t <= hi):
                    continue
                side = 1 if (k % 2 == 1) else -1
                if rng.random() < (1.0 - min(1.0, dens) * 0.55):
                    continue
                px = wx + side * (width * 0.5 + 2.4)
                pz = t
                self._streetlight(b, px, pz, side, "z")
                if rng.random() < 0.5 * dens:
                    add_tree(b, px, pz + 6.0, rng.uniform(0.8, 1.15))
                if rng.random() < 0.45 * dens:
                    self._parked_car(b, px, pz + 12.0, math.pi * 0.5 if side > 0 else -math.pi * 0.5)

    def _streetlight(self, b, x, z, side, axis):
        b.cyl_i(x, 0.0, z, 0.16, 7.0, 0.16, (0.32, 0.34, 0.36))
        ax = 1.6 * side if axis == "x" else 0.0
        az = 1.6 * side if axis == "z" else 0.0
        b.box_i(x + ax, 6.6, z + az, 1.8 if axis == "x" else 0.2, 0.16, 0.2 if axis == "x" else 1.8,
                (0.32, 0.34, 0.36))
        b.box_i(x + ax * 1.8, 6.4, z + az * 1.8, 0.42, 0.16, 0.42, (1.0, 0.86, 0.55), emissive=1.1)
        b.glow_i(x + ax * 1.8, 0.19, z + az * 1.8, 20.0, 20.0, (1.0, 0.78, 0.46), 3.0)

    def _parked_car(self, b, x, z, yaw):
        rng = random.Random(_hash(x, z, 21))
        col = rng.choice([(0.62, 0.14, 0.16), (0.12, 0.22, 0.42), (0.88, 0.88, 0.86),
                          (0.20, 0.20, 0.22), (0.90, 0.62, 0.18), (0.30, 0.48, 0.35)])
        b.box_i(x, 0.42, z, 4.4, 0.72, 1.9, col, yaw)
        b.box_i(x, 1.14, z, 2.4, 0.62, 1.72, col, yaw)
        for sx, sz in ((-1.4, 0.8), (1.4, 0.8), (-1.4, -0.8), (1.4, -0.8)):
            b.cyl_i(x + sx, 0.18, z + sz, 0.62, 0.42, 0.62, (0.08, 0.08, 0.09))

    def _access_roads(self, b, x0, x1, z0, z1):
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

                step = 140.0
                k0 = int(a // step)
                k1 = int(e // step) + 1
                for k in range(k0, k1):
                    t = k * step + 20.0
                    if a <= t <= e:
                        b.cyl_i(wx + width * 0.5 + 3.0, 0.0, t, 0.16, 7.0, 0.16, (0.32, 0.34, 0.36))
                        b.box_i(wx + width * 0.5 + 3.0, 6.4, t, 0.42, 0.16, 0.42, (1.0, 0.86, 0.55), emissive=1.1)

    def _scatter(self, b, cx, cz, x0, x1, z0, z1):
        rng = random.Random(_hash(cx, cz, 5))
        # in empty outer blocks add a few trees and hedges
        dens = max(0.2, getattr(self.gfx, "density", 1.0))
        if (abs(x0) > 2400 or abs(z0) > 2400) and dens > 0.5:
            for _ in range(int(6 * dens)):
                add_tree(b, rng.uniform(x0, x1), rng.uniform(z0, z1), rng.uniform(0.8, 1.6))
        # occasional hedge strips
        if rng.random() < 0.22:
            b.box_i(rng.uniform(x0 + 5, x1 - 5), 0.0, rng.uniform(z0 + 5, z1 - 5), 6.0, 1.1, 1.4,
                    (0.20, 0.40, 0.20))

    # ---- GPU chunks
    def _build_global_roads(self):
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

    def build_chunk(self, cx, cz):
        chunk = Chunk(cx * 64.0 + 32.0, cz * 64.0 + 32.0)
        arrays, colliders = self.chunk_arrays(cx, cz)
        chunk.arrays = arrays
        chunk.colliders = colliders
        for key, data in arrays.items():
            if len(data) == 0:
                continue
            prog, geom, fmt, attrs, gf, ga = self._type_spec(key)
            vao, ibo, n = self.gfx.make_vao(prog, geom, data.tobytes(), len(data), fmt, attrs, gf, ga)
            chunk.vaos[key] = (vao, ibo, n, geom)
            chunk.ibos[key] = ibo
        chunk.built = True
        return chunk

    def release_chunk(self, chunk):
        for vao, ibo, n in chunk.vaos.values():
            self.gfx.release(vao)
        chunk.vaos.clear()
        chunk.built = False

    # ---- draw
    def draw_far(self, gfx, cam):
        vaos = self.ensure_far()
        if gfx.has_shadow:
            gfx.shadow_tex.use(0)
        if gfx.rt and getattr(gfx, "refl_tex", None) is not None:
            gfx.refl_tex.use(1)
        for key in ("city",):
            entry = vaos.get(key)
            if entry is None:
                continue
            prog = gfx.programs["city"]
            gfx._common(prog, cam)
            gfx.draw_inst(entry[0], entry[3], entry[2])

    def draw(self, gfx, cam, chunks, landmarks):
        ctx = gfx.ctx
        if gfx.has_shadow:
            gfx.shadow_tex.use(0)
        if gfx.rt and getattr(gfx, "refl_tex", None) is not None:
            gfx.refl_tex.use(1)
        keys = ("city", "prop_cube", "prop_cyl", "prop_cone") if getattr(gfx, "skip_road", False) else ("road", "city", "prop_cube", "prop_cyl", "prop_cone")
        for key in keys:
            prog = gfx.programs[self._type_spec(key)[0]]
            gfx._common(prog, cam)
            for chunk in chunks:
                entry = chunk.vaos.get(key)
                if entry is not None:
                    gfx.draw_inst(entry[0], entry[3], entry[2])
            if key == "road" and getattr(self, "road_entry", None) is not None:
                gfx.draw_inst(self.road_entry[0], self.road_entry[3], self.road_entry[2])
            for lm in landmarks:
                entry = lm["vaos"].get(key) if lm.get("vaos") else None
                if entry is not None:
                    gfx.draw_inst(entry[0], entry[3], entry[2])
        # additive light pools
        if gfx.night > 0.05:
            prog = gfx.programs["glow"]
            gfx._common(prog, cam)
            ctx.enable(moderngl.BLEND)
            ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE
            ctx.depth_mask = False
            for chunk in chunks:
                entry = chunk.vaos.get("glow")
                if entry is not None:
                    gfx.draw_inst(entry[0], entry[3], entry[2])
            for lm in landmarks:
                entry = lm["vaos"].get("glow") if lm.get("vaos") else None
                if entry is not None:
                    gfx.draw_inst(entry[0], entry[3], entry[2])
            ctx.depth_mask = True
            ctx.disable(moderngl.BLEND)

    def draw_shadow(self, gfx, chunks, landmarks):
        prog = gfx.programs["depth"]
        prog["u_light_vp"].write(gfx.shadow_mat.astype("f4").tobytes(order="F"))
        for chunk in chunks:
            for key in ("city", "prop_cube", "prop_cyl", "prop_cone"):
                entry = chunk.shadow_vaos.get(key)
                if entry is not None:
                    gfx.draw_inst(entry[0], entry[3], entry[2])
        for lm in landmarks:
            for key in ("city", "prop_cube", "prop_cyl", "prop_cone"):
                entry = lm.get("shadow_vaos", {}).get(key) if lm.get("shadow_vaos") else None
                if entry is not None:
                    entry[0].render(moderngl.TRIANGLES, instances=entry[2])

    def ensure_shadow_vaos(self, gfx, chunk, arrays_cache=None):
        if chunk.shadow_vaos:
            return
        arrays_cache = arrays_cache or chunk.arrays
        prog = gfx.programs["depth"]
        for key in ("city", "prop_cube", "prop_cyl", "prop_cone"):
            data = arrays_cache.get(key)
            if data is None or len(data) == 0:
                continue
            geom = {"city": "cube", "prop_cube": "cube", "prop_cyl": "cyl", "prop_cone": "cone"}[key]
            n = len(data)
            packed = np.empty((n, 7), dtype="f4")
            flat = data.view("f4").reshape(n, -1)
            packed[:, 0:3] = flat[:, 0:3]
            packed[:, 3:6] = flat[:, 3:6]
            packed[:, 6] = flat[:, 6]
            ibo = gfx.ctx.buffer(packed.tobytes())
            vao = gfx.ctx.vertex_array(prog, [
                (gfx.geo[geom], "3f", "in_pos"),
                (ibo, "3f 3f 1f/i", "i_off", "i_dim", "i_yaw"),
            ])
            chunk.shadow_vaos[key] = (vao, ibo, len(data), geom)


class Chunk:
    __slots__ = ("cx", "cz", "vaos", "ibos", "shadow_vaos", "arrays", "colliders", "center", "radius", "built", "visible")

    def __init__(self, wx, wz):
        self.cx = wx
        self.cz = wz
        self.vaos = {}
        self.ibos = {}
        self.shadow_vaos = {}
        self.arrays = {}
        self.colliders = []
        self.center = np.array([wx, 6.0, wz], F32)
        self.radius = 48.0
        self.built = False
        self.visible = False
