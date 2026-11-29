"""Enterable interiors: shops, metro station halls/platforms, apartments."""
from __future__ import annotations

import math
import random

import moderngl
import numpy as np

from . import world as W
from .city import Builder, City
from .badges import add_line_badge
from .mathx import clamp

F32 = np.float32


def build_vaos(gfx, arrays):
    vaos = {}
    for key, data in arrays.items():
        if len(data) == 0:
            continue
        prog, geom, fmt, attrs, gf, ga = City._type_spec(key)
        vao, ibo, n = gfx.make_vao(prog, geom, data.tobytes(), len(data), fmt, attrs, gf, ga)
        vaos[key] = (vao, ibo, n, geom)
    return vaos


def draw_scene(gfx, cam, vaos):
    ctx = gfx.ctx
    for key in ("road", "city", "prop_cube", "prop_cyl", "prop_cone"):
        prog = gfx.programs[City._type_spec(key)[0]]
        gfx._common(prog, cam)
        entry = vaos.get(key)
        if entry is not None:
            gfx.draw_inst(entry[0], entry[3], entry[2])


class Interior:
    kind = "room"
    title = ""
    room_bounds = (-12, -9, 12, 9)

    def __init__(self, gfx):
        self.gfx = gfx
        self.builder = Builder()
        self.interactions = []
        self.spawn = (0.0, 0.0, 0.0)
        self.colliders = []
        self.vaos = None
        self.npcs = []
        self.floor_y = 0.0
        self.exit_spawn = None
        self.build()
        self.arrays = self.builder.arrays()
        self.colliders = self.builder.colliders

    def build(self):
        pass

    def ensure(self):
        if self.vaos is None:
            self.vaos = build_vaos(self.gfx, self.arrays)
        return self.vaos

    def draw(self, cam):
        draw_scene(self.gfx, cam, self.ensure())

    def add_exit(self, x, z, label="离开"):
        self.interactions.append({"x": x, "z": z, "r": 2.6, "label": label,
                                  "action": "exit", "kind": "door"})

    def add_point(self, x, z, r, label, action, **kw):
        self.interactions.append({"x": x, "z": z, "r": r, "label": label, "action": action, **kw})

    def nearest(self, pos):
        best = None
        best_d = 99.0
        for it in self.interactions:
            d = math.hypot(it["x"] - pos[0], it["z"] - pos[2])
            if d < it["r"] and d < best_d:
                best = it
                best_d = d
        return best

    # ------------------------------------------------------------------ room
    def room(self, w, d, h, floor_col=(0.34, 0.33, 0.31), wall_col=(0.80, 0.78, 0.72),
             accent=None, tile=True, door_x=None, door_w=2.6):
        b = self.builder
        # floor: solid thin box (reliable indoors)
        b.box_i(0, -0.06, 0, w, 0.06, d, (0.62, 0.60, 0.56) if tile else (0.46, 0.45, 0.43))
        b.road_i(0, 0.02, 0, w, d, 0, 1, 1 if tile else 2, 1.0)
        th = 0.24
        b.box_i(0, 0.0, -d * 0.5, w + th, h, th, wall_col)
        b.box_i(-w * 0.5, 0.0, 0, th, h, d, wall_col)
        b.box_i(w * 0.5, 0.0, 0, th, h, d, wall_col)
        if door_x is None:
            b.box_i(0, 0.0, d * 0.5, w + th, h, th, wall_col)
        else:
            left_end = door_x - door_w * 0.5
            right_start = door_x + door_w * 0.5
            lw = left_end - (-w * 0.5)
            if lw > 0.05:
                b.box_i(-w * 0.5 + lw * 0.5, 0.0, d * 0.5, lw, h, th, wall_col)
            rw = w * 0.5 - right_start
            if rw > 0.05:
                b.box_i(right_start + rw * 0.5, 0.0, d * 0.5, rw, h, th, wall_col)
            # header over the door
            b.box_i(door_x, 2.9, d * 0.5, door_w, h - 2.9, th, wall_col)
            # lit threshold sign, no opaque panel in the doorway
            b.box_i(door_x, 2.92, d * 0.5 - 0.32, door_w + 0.5, 0.18, 0.5, (0.95, 0.85, 0.5), emissive=1.0)
            b.glow_i(door_x, 0.04, d * 0.5 - 1.2, 6.0, 3.0, (1.0, 0.92, 0.75), 0.45)
        b.box_i(0, h, 0, w, 0.18, d, (0.86, 0.86, 0.84))
        for i in range(3):
            lx = -w * 0.28 + i * w * 0.28
            b.box_i(lx, h - 0.16, 0, w * 0.16, 0.08, 0.5, (1.0, 0.96, 0.86), emissive=1.6)
            b.glow_i(lx, 0.03, 0, w * 0.55, d * 0.8, (1.0, 0.9, 0.7), 0.3)
        if accent:
            b.box_i(0, 0.0, -d * 0.5 + 0.14, w, 0.22, 0.05, accent)
            b.box_i(0, 0.0, d * 0.5 - 0.14, w, 0.22, 0.05, accent)
        return b


class ShopInterior(Interior):
    kind = "shop"

    def __init__(self, gfx, shop, tier=0):
        self.shop = shop
        self.title = shop.name
        super().__init__(gfx)

    def build(self):
        shop = self.shop
        rng = random.Random(abs(hash(shop.name)) % 99991)
        w, d, h = 20.0, 14.0, 4.0
        self.room(w, d, h, wall_col=(0.82, 0.80, 0.74), accent=tuple(shop.colors), door_x=-w * 0.28)
        b = self.builder
        # storefront glass panels flanking the door
        b.box_i(w * 0.22, 0.0, d * 0.5 - 0.06, w * 0.42, 2.6, 0.06, (0.30, 0.52, 0.62), emissive=0.35)
        # counter
        cx, cz = 3.0, -1.4
        b.box_i(cx, 0.0, cz, 4.2, 1.05, 1.1, (0.55, 0.42, 0.30))
        b.box_i(cx, 1.05, cz, 4.4, 0.12, 1.3, (0.90, 0.88, 0.84))
        b.box_i(cx + 1.2, 1.17, cz, 0.55, 0.28, 0.4, (0.18, 0.20, 0.24))
        b.box_i(cx - 1.2, 1.05, cz, 0.9, 0.35, 0.8, (0.85, 0.85, 0.88))
        # shelves
        shelf_cols = [(0.62, 0.44, 0.32), (0.55, 0.58, 0.62)]
        for row, sx in enumerate((-6.2, -2.4, 1.4)):
            for lvl in range(3):
                y = 0.55 + lvl * 0.85
                b.box_i(sx, y, -4.4, 1.1, 0.12, 7.6, shelf_cols[row % 2])
                # products
                for k in range(7):
                    pz = -8.0 + k * 1.05
                    col = (rng.uniform(0.35, 1.0), rng.uniform(0.3, 0.9), rng.uniform(0.25, 0.8))
                    b.box_i(sx, y + 0.12, pz, 0.8, rng.uniform(0.28, 0.5), 0.72, col)
        # fridge along back wall
        b.box_i(-1.0, 0.0, -6.6, 8.0, 2.6, 0.7, (0.55, 0.62, 0.66))
        for i in range(4):
            b.box_i(-4.2 + i * 2.2, 0.2, -6.25, 1.9, 2.2, 0.06, (0.75, 0.85, 0.9), emissive=0.4)
        # wall posters / sign
        b.box_i(-w * 0.36, 2.4, -d * 0.5 + 0.2, 2.6, 1.1, 0.08, (0.95, 0.55, 0.25), emissive=0.55)
        b.box_i(w * 0.34, 2.6, -d * 0.5 + 0.2, 2.2, 0.9, 0.08, (0.35, 0.65, 0.9), emissive=0.5)
        # trash bin
        b.cyl_i(-w * 0.4, 0.0, d * 0.28, 0.8, 1.0, 0.8, (0.30, 0.32, 0.34))

        self.spawn = (-w * 0.28, 0.0, d * 0.34)
        self.spawn_yaw = math.pi
        self.add_exit(-w * 0.28, d * 0.5 - 1.2, "回到街道")
        self.add_point(cx - 1.0, cz + 1.8, 2.4, f"收银台 · {shop.name}", "shop_counter")
        self.add_point(w * 0.34, 2.2, 2.0, "招聘海报 · 当收银员 10$/5分钟", "job_cashier")
        self.npcs.append({
            "x": cx, "z": cz - 1.4, "yaw": math.pi,
            "skin": (0.87, 0.70, 0.57), "shirt": tuple(shop.colors),
            "pants": (0.20, 0.22, 0.28), "hair": (0.12, 0.10, 0.10),
        })


class StationHall(Interior):
    kind = "station"

    def __init__(self, gfx, station, line=1):
        self.station = station
        self.line = int(line)
        name = station if isinstance(station, str) else station.name
        self.title = f"{name} · {self.line}号线站厅"
        super().__init__(gfx)

    def build(self):
        st = self.station
        b = self.builder
        w, d, h = 34.0, 18.0, 4.6
        self.room(w, d, h, wall_col=(0.80, 0.82, 0.84), accent=(0.15, 0.35, 0.65))
        # ticket machine row
        for i in range(4):
            x = -8.5 + i * 2.6
            b.box_i(x, 0.0, -6.6, 1.5, 2.0, 0.9, (0.20, 0.44, 0.72))
            b.box_i(x, 1.35, -6.14, 0.95, 0.55, 0.06, (0.55, 0.85, 0.95), emissive=0.9)
            b.box_i(x, 0.6, -6.14, 0.95, 0.25, 0.06, (0.15, 0.17, 0.2))
        # gates
        for i in range(3):
            x = 5.0 + i * 3.2
            b.box_i(x, 0.0, -6.4, 0.5, 1.15, 1.9, (0.35, 0.38, 0.42))
            b.box_i(x + 1.4, 0.0, -6.4, 0.25, 1.15, 1.9, (0.35, 0.38, 0.42))
            b.box_i(x + 0.7, 1.0, -6.4, 1.2, 0.12, 0.14, (0.15, 0.85, 0.55), emissive=0.8)
        # pillars
        for x in (-11.0, -3.0, 6.0, 14.0):
            b.box_i(x, 0.0, 3.0, 1.0, h, 1.0, (0.72, 0.73, 0.74))
        # wayfinding arrows to the platform
        for ax in (-13.0, 12.0):
            b.box_i(ax, 0.03, 3.4, 0.45, 0.03, 2.0, (0.95, 0.82, 0.20), emissive=0.7)
            b.box_i(ax, 0.03, 2.1, 1.5, 0.03, 0.7, (0.95, 0.82, 0.20), emissive=0.7)
        # glowing "down to platform" boards
        for bx in (-13.0, 12.0):
            b.box_i(bx, 3.55, 4.6, 3.2, 0.55, 0.10, (0.10, 0.45, 0.85), emissive=0.8)
        # stairs down (west side)
        for i in range(7):
            b.box_i(-13.0, -0.0 - i * 0.32, 1.0 + i * 0.62, 6.0, 0.32, 0.7, (0.55, 0.57, 0.60))
        b.box_i(-13.0, -2.4, 6.4, 6.4, 0.4, 3.4, (0.30, 0.31, 0.34))
        b.box_i(-13.0, 2.2, 5.6, 6.0, 0.18, 0.5, (0.95, 0.85, 0.45), emissive=0.7)
        # elevator
        b.box_i(12.0, 0.0, 4.0, 2.6, 3.4, 2.6, (0.62, 0.64, 0.68))
        b.box_i(12.0, 1.4, 5.35, 1.6, 1.2, 0.08, (0.55, 0.65, 0.7), emissive=0.5)
        # exit to street
        b.box_i(0.0, 0.0, d * 0.5 - 0.06, 5.0, 3.6, 0.1, (0.10, 0.13, 0.17))
        b.box_i(0.0, 3.6, d * 0.5 - 0.3, 6.4, 0.6, 0.4, (0.15, 0.35, 0.65), emissive=0.6)
        # line map board
        b.box_i(7.0, 1.4, d * 0.5 - 0.3, 7.0, 2.2, 0.1, (0.94, 0.94, 0.92), emissive=0.35)
        # station name strips
        b.box_i(-6.0, 3.5, -d * 0.5 + 0.2, 10.0, 0.8, 0.08, (0.12, 0.18, 0.24), emissive=0.4)
        add_line_badge(b, -10.2, 3.5, -d * 0.5 + 0.13, self.line, 0.78, 0.05)
        b.box_i(-4.0, 3.5, -d * 0.5 + 0.14, 5.6, 0.10, 0.03,
                W.LINE_COLORS.get(self.line, LINE1_RED), emissive=0.6)
        self.spawn = (0.0, 0.0, 3.2)
        self.spawn_yaw = math.pi
        self.add_exit(0.0, d * 0.5 - 1.2, "回到街道")
        for i in range(4):
            self.add_point(-8.5 + i * 2.6, -5.2, 1.9, "自动售票机 · 买票 ($1)", "metro_ticket")
        for i in range(3):
            self.add_point(5.7 + i * 3.2, -5.0, 3.6, "闸机 · 刷票进站", "metro_gate")
        self.add_point(0.0, 0.6, 8.0, "下到站台 · 需先买票", "metro_stairs", to="platform")
        for _other in W.TRANSFER_LINES.get(self.title.split(" · ")[0], []):
            if _other != self.line:
                self.add_point(6.0, 4.0, 5.0, f"换乘 {_other}号线", "metro_transfer", line=_other)
        self.add_point(-13.0, 3.8, 3.6, "扶梯 · 走上扶梯下站台", "metro_escalator")
        self.escalator_zone = (-16.0, 3.0, -10.0, 4.6, 1.0)
        self.add_point(12.0, 4.6, 3.2, "电梯 · 下到站台", "metro_escalator")
        self.add_point(7.0, 7.4, 2.2, "线路图 · 查看1号线", "metro_map")
        self.npcs.append({"x": 2.5, "z": -3.0, "yaw": -1.2, "skin": (0.80, 0.62, 0.5),
                          "shirt": (0.25, 0.42, 0.62), "pants": (0.2, 0.2, 0.24), "hair": (0.1, 0.09, 0.08)})


class StationPlatform(Interior):
    kind = "platform"

    def __init__(self, gfx, station, line=1, train_state=None):
        self.station = station
        self.line = int(line)
        # None = no train, True = docked with doors open, False = doors closing
        self.train_state = train_state
        sname = station if isinstance(station, str) else station.name
        self.title = f"{sname} · {line}号线站台"
        super().__init__(gfx)

    def build(self):
        st = self.station
        b = self.builder
        w, d, h = 120.0, 20.0, 5.0
        # platform floor
        b.road_i(0, 0.02, 0, w, d, 0, 1, 1, 1.0)
        # walls / tunnel
        b.box_i(0, 0.0, -d * 0.5, w, h, 0.3, (0.55, 0.56, 0.58))
        b.box_i(0, 0.0, d * 0.5, w, h, 0.3, (0.28, 0.30, 0.34))
        b.box_i(0, h, 0, w, 0.2, d, (0.30, 0.31, 0.33))
        # pillars
        for i in range(6):
            x = -45 + i * 18
            b.box_i(x, 0.0, 4.5, 1.0, h, 1.0, (0.66, 0.67, 0.68))
        # trackspit (lower)
        b.box_i(0, -0.7, -6.4, w, 0.3, 6.4, (0.16, 0.17, 0.19))
        for side in (-1, 1):
            b.box_i(0, -0.55, -4.6 + side * 0.8, w, 0.16, 0.18, (0.55, 0.55, 0.58))
        # platform edge safety lines (both sides of the track pit)
        b.road_i(0, 0.05, -2.6, w, 0.35, 0, 1, 2, 2.0)
        b.road_i(0, 0.05, 2.8, w, 0.35, 0, 1, 2, 2.0)
        # station name boards hanging
        lcol = W.LINE_COLORS.get(self.line, LINE1_RED)
        for x in (-30, 0, 30):
            b.box_i(x, 3.6, 1.0, 9.0, 1.0, 0.12, (0.12, 0.18, 0.24), emissive=0.4)
            add_line_badge(b, x - 4.0, 3.6, 0.93, self.line, 0.78, 0.05)
            b.box_i(x + 0.4, 3.6, 0.94, 6.2, 0.12, 0.03, lcol, emissive=0.6)
        # benches
        for x in (-16, 0, 16):
            b.box_i(x, 0.5, 6.0, 4.0, 0.15, 0.8, (0.45, 0.33, 0.22))
            b.box_i(x, 0.0, 6.0, 4.0, 0.5, 0.6, (0.25, 0.26, 0.28))
        # next-train display
        b.box_i(0, 2.2, 8.0, 6.0, 1.2, 0.12, (0.08, 0.10, 0.14), emissive=0.2)
        # stairs back up
        for i in range(7):
            b.box_i(-52.0, i * 0.32, -1.0, 6.0, 0.32, 0.7, (0.55, 0.57, 0.60))
        b.box_i(-52.0, 2.3, -3.4, 6.0, 0.18, 0.5, (0.95, 0.85, 0.45), emissive=0.7)
        # tracks glow
        b.glow_i(0, 0.1, -4.0, w, 4.0, (0.6, 0.7, 1.0), 0.18)
        # platform lighting + brighter deck
        b.box_i(0, 0.03, 0, w, 0.02, d - 2.0, (0.58, 0.58, 0.55))
        for i in range(8):
            b.box_i(-45 + i * 13.0, 4.82, 0, 7.0, 0.08, 3.2, (1.0, 0.95, 0.80), emissive=0.95)
        for i in range(6):
            b.box_i(-45 + i * 18.0, 0.10, 2.2, 1.2, 0.10, 0.5, (0.95, 0.82, 0.20), emissive=0.7)
        # docked train
        if self.train_state is not None:
            doors_open = bool(self.train_state)
            b.box_i(0, 0.15, -4.7, 96.0, 2.55, 2.7, (0.80, 0.83, 0.87))
            b.box_i(0, 2.70, -4.7, 96.0, 0.18, 2.5, (0.50, 0.53, 0.58))
            b.box_i(0, 0.05, -4.7, 96.0, 0.15, 2.5, (0.25, 0.27, 0.30))
            b.box_i(0, 0.95, -3.32, 96.0, 0.28, 0.06, lcol, emissive=0.35)
            for i in range(9):
                x = -40.0 + i * 10.0
                add_line_badge(b, x - 2.2, 1.85, -3.30, self.line, 0.55, 0.05)
            for i in range(24):
                x = -43.5 + i * 5.8
                b.box_i(x, 1.45, -3.33, 3.6, 0.85, 0.05, (0.24, 0.38, 0.48), emissive=0.18)
            for i in range(9):
                x = -40.0 + i * 10.0
                if doors_open:
                    b.box_i(x, 0.12, -3.30, 2.2, 2.2, 0.10, (0.04, 0.05, 0.07))
                    b.box_i(x, 0.05, -3.05, 2.4, 0.05, 0.9, (0.85, 0.75, 0.30), emissive=0.4)
                else:
                    b.box_i(x, 0.12, -3.31, 2.2, 2.2, 0.06, (0.62, 0.66, 0.70))
                    b.box_i(x, 0.12, -3.27, 0.14, 2.2, 0.03, (0.30, 0.32, 0.35))
            b.box_i(0, 2.0, -3.34, 20.0, 0.35, 0.05, lcol, emissive=0.5)
        self.spawn = (0.0, 0.0, 4.0)
        self.spawn_yaw = math.pi * 0.5
        self.add_point(-52.0, 1.6, 2.4, "扶梯 · 走上扶梯回站厅", "metro_escalator")
        self.escalator_zone = (-56.0, 1.6, -48.0, -2.0, -1.0)
        self.add_point(0.0, 7.4, 2.4, "出站 · 回到站厅", "metro_exit", to="hall")
        self.add_point(0.0, -1.4, 3.0, "等待列车 · 车门开启时可上车", "metro_wait")
        self.add_point(10.0, 7.4, 2.4, "查看列车时刻", "metro_map")


class TrainCar(Interior):
    kind = "train"
    title = "列车车厢"

    def __init__(self, gfx, line=1, open_air=False):
        self.line = int(line)
        self.open_air = bool(open_air)
        self.title = "列车车厢 · 露天观景段" if self.open_air else "列车车厢"
        super().__init__(gfx)

    def build(self):
        b = self.builder
        w, d, h = 22.0, 2.9, 2.6
        # floor and ceiling
        b.box_i(0, 0.0, 0, w, 0.12, d, (0.30, 0.32, 0.34))
        if not self.open_air:
            b.box_i(0, h, 0, w, 0.12, d, (0.82, 0.83, 0.84))
        else:
            b.box_i(0, h + 2.2, 0, w + 20.0, 0.3, d + 16.0, (0.55, 0.75, 0.95), emissive=0.9)
        # side walls with windows
        for side in (-1, 1):
            if self.open_air:
                b.box_i(0, 0.0, side * d * 0.5, w, 1.0, 0.12, (0.72, 0.76, 0.8))
            else:
                b.box_i(0, 0.0, side * d * 0.5, w, 1.0, 0.12, (0.72, 0.76, 0.8))
                b.box_i(0, 1.0, side * d * 0.5, w, 1.3, 0.08, (0.14, 0.20, 0.26))
            for i in range(7):
                x = -8.5 + i * 2.8
                b.box_i(x, 1.05, side * (d * 0.5 - 0.03), 2.1, 1.05, 0.05, (0.55, 0.78, 0.95), emissive=0.55)
        # seats
        lcol = W.LINE_COLORS.get(self.line, (0.24, 0.42, 0.62))
        if self.open_air:
            for i in range(12):
                sx = -10.0 + i * 1.8
                for side in (-1, 1):
                    hgt = 6.0 + (i % 4) * 4.0
                    b.box_i(sx * 2.4, 0.0, side * 9.0, 2.0, hgt, 2.0,
                            (0.55, 0.58, 0.62) if i % 2 else (0.72, 0.66, 0.55))
        for side in (-1, 1):
            b.box_i(0, 0.45, side * 0.85, w * 0.86, 0.16, 0.9, lcol)
            b.box_i(0, 0.6, side * (d * 0.5 - 0.18), w * 0.86, 0.7, 0.16, (0.20, 0.38, 0.58))
        # handrails and lights
        for i in range(6):
            b.box_i(-8 + i * 3.2, 2.0, 0, 0.08, 0.5, d * 0.6, (0.8, 0.8, 0.82))
        for i in range(5):
            b.box_i(-8 + i * 4.0, h - 0.12, 0, 2.4, 0.06, 0.5, (1.0, 0.95, 0.82), emissive=0.9)
        self.spawn = (4.0, 0.0, 0.5)
        self.spawn_yaw = math.pi * 0.5
        self.add_point(-9.0, 0.0, 2.2, "车门", "train_door")


class SimpleShop:
    def __init__(self, name, kind, goods):
        self.name = name
        self.kind = kind
        self.goods = goods


class DistrictInterior(Interior):
    kind = "district"

    def __init__(self, gfx, key, name, area_km2, rural=False, counts=None):
        self.key = key
        self.dname = name
        self.area = area_km2
        self.rural = rural
        self.counts = counts or {}
        self.title = f"{name} · {area_km2} km²"
        super().__init__(gfx)

    def build(self):
        b = self.builder
        side = math.sqrt(self.area) * 220.0
        h = side * 0.5
        self.side = side
        self.room(side, side, 60.0, floor_col=(0.50, 0.56, 0.40) if self.rural else (0.44, 0.44, 0.46),
                  wall_col=(0.55, 0.62, 0.45) if self.rural else (0.75, 0.75, 0.78),
                  accent=(0.30, 0.55, 0.30))
        _n = max(24, min(120, int(self.area * 0.45)))
        _cols = max(6, min(14, int(math.sqrt(self.area) / 2.2)))
        self.farm_count = _n
        self.block_count = 0
        if self.rural:
            for i in range(_n):
                fx = -h + 60 + (i % _cols) * (side / (_cols + 0.8))
                fz = -h + 60 + (i // _cols) * (side / (max(4, _n // _cols) + 0.8))
                b.box_i(fx, 0.05, fz, side / 11, 0.12, side / 9,
                        (0.62, 0.52, 0.30) if i % 2 else (0.42, 0.58, 0.30))
            for i in range(max(8, _n // 4)):
                fx = -h + 80 + (i % 4) * (side / 4.5)
                fz = -h + 120 + (i // 4) * (side / 4.5)
                b.box_i(fx, 0.0, fz, 20.0, 8.0, 14.0, (0.86, 0.80, 0.68))
                b.box_i(fx, 8.0, fz, 22.0, 2.0, 16.0, (0.62, 0.32, 0.24))
            for i in range(6):
                b.box_i(-h + 80 + i * (side / 6.5), 0.0, -h + 40, 12.0, 6.0, 10.0, (0.70, 0.66, 0.58))
        else:
            _g = max(7, min(18, int(math.sqrt(self.area) * 1.25)))
            for gx in range(_g):
                for gz in range(_g):
                    bx = -h + 90 + gx * (side / 10.0)
                    bz = -h + 90 + gz * (side / 10.0)
                    if abs(bx) < 90 and abs(bz) < 90:
                        continue
                    self.block_count += 1
                    hh = 12.0 + ((gx * 7 + gz * 5) % 9) * 4.0
                    b.building(bx, bz, 26.0, hh, 20.0, 0.0,
                               (0.80, 0.78, 0.72) if gx % 2 else (0.70, 0.76, 0.84), 0.5,
                               seed=(gx * 13 + gz) * 1.7)
        # roads
        for i in range(5):
            off = -h + 70 + i * (side / 5.5)
            b.road_i(0, 0.03, off, side, 14.0, 0, lanes=2, kind=0, seed=i)
            b.road_i(off, 0.03, 0, 14.0, side, 1, lanes=2, kind=0, seed=i + 5)
        # ---- district POIs (scaled by area) ----
        _n_nb = self.counts.get("neighborhood", max(6, int(self.area * 0.6)))
        _n_school = self.counts.get("school", max(1, int(self.area / 45)))
        _n_shop = self.counts.get("shop", max(4, int(self.area / 12)))
        _n_rec = self.counts.get("recycle", max(3, int(self.area / 14)))
        self.poi_counts = {"neighborhood": _n_nb, "school": _n_school,
                           "shop": _n_shop, "recycle": _n_rec}
        _span = side * 0.42
        for i in range(min(_n_shop, 18)):
            a = i * 2.399
            rr = _span * (0.3 + 0.65 * ((i * 37) % 100) / 100.0)
            sx = math.cos(a) * rr
            sz = math.sin(a) * rr
            b.box_i(sx, 0.0, sz, 10.0, 4.5, 8.0, (0.88, 0.84, 0.72))
            b.box_i(sx, 4.5, sz, 11.0, 0.7, 9.0, (0.35, 0.55, 0.85), emissive=0.4)
            self.add_point(sx, sz, 7.0, f"{self.dname}商店·{i + 1}号", "district_shop")
        for i in range(min(_n_school, 6)):
            a = i * 3.14 + 0.7
            rr = _span * (0.75 + 0.15 * i)
            sx, sz = math.cos(a) * rr, math.sin(a) * rr
            b.box_i(sx, 0.0, sz, 26.0, 10.0, 18.0, (0.86, 0.86, 0.80))
            b.box_i(sx, 10.0, sz, 28.0, 1.2, 20.0, (0.55, 0.30, 0.25))
            self.add_point(sx, sz, 12.0, f"{self.dname}学校·{i + 1}号", "district_info")
        for i in range(min(_n_rec, 10)):
            a = i * 1.71 + 1.2
            rr = _span * (0.55 + 0.3 * ((i * 53) % 100) / 100.0)
            sx, sz = math.cos(a) * rr, math.sin(a) * rr
            b.box_i(sx, 0.0, sz, 5.0, 2.4, 4.0, (0.35, 0.55, 0.40))
            b.box_i(sx, 2.4, sz, 5.4, 0.4, 4.4, (0.95, 0.70, 0.20), emissive=0.5)
            self.add_point(sx, sz, 6.0, f"{self.dname}废品回收点·{i + 1}号", "district_recycle")
        self.spawn = (0.0, 0.0, h - 70.0)
        self.spawn_yaw = math.pi
        self.add_exit(0.0, h - 30.0, "返回伊吾市")
        self.add_point(0.0, h - 120.0, 30.0, f"{self.dname} · 游客中心", "district_info")


class PlazaInterior(Interior):
    kind = "plaza_mall"
    title = "查尔特广场 · 商场"

    def build(self):
        b = self.builder
        w, d, h = 150.0, 100.0, 14.0
        self.room(w, d, h, floor_col=(0.62, 0.60, 0.56),
                  wall_col=(0.82, 0.82, 0.80), accent=(0.20, 0.50, 0.85))
        names = [("玩具反斗城", "玩具"), ("查尔特食品店", "食品"), ("潮流服饰", "服饰"),
                 ("数码世界", "数码"), ("咖啡工坊", "咖啡"), ("书店", "书店"),
                 ("美妆集合", "美妆"), ("运动装备", "运动")]
        goods = [("矿泉水", 2.0, 2, "drink"), ("面包", 3.0, 10, "food"),
                 ("能量饮料", 5.0, 4, "drink"), ("牛肉面", 6.0, 18, "food"),
                 ("手电筒", 8.0, 0, "tool"), ("鲜花", 10.0, 0, "gift"),
                 ("手机", 100.0, 0, "phone")]
        self.shops = []
        self.shop_points = []
        for i, (name, kind) in enumerate(names):
            side = -1 if i < 4 else 1
            sx = -w * 0.5 + 22.0 + (i % 4) * 34.0
            sz = side * (d * 0.5 - 8.0)
            col = [(0.92, 0.65, 0.30), (0.35, 0.70, 0.55), (0.45, 0.55, 0.85),
                   (0.80, 0.45, 0.65)][i % 4]
            b.box_i(sx, 0.0, sz + (6.0 if side < 0 else -6.0), 26.0, 6.0, 10.0, col)
            b.box_i(sx, 6.0, sz, 22.0, 0.9, 0.4, (1.0, 0.98, 0.92), emissive=0.6)
            b.box_i(sx, 0.0, sz + (2.4 if side < 0 else -2.4), 8.0, 4.0, 0.4,
                    (0.18, 0.40, 0.70), emissive=0.4)
            shop = SimpleShop(name, kind, [tuple(g) for g in goods])
            self.shops.append(shop)
            self.shop_points.append((sx, sz, 9.0))
        # escalators
        for ex in (-40.0, 0.0, 40.0):
            for k in range(9):
                b.box_i(ex, k * 0.42, -34.0 + k * 1.1, 8.0, 0.42, 1.2,
                        (0.55, 0.58, 0.62) if k % 2 else (0.75, 0.78, 0.82))
        # elevator
        b.box_i(-66.0, 0.0, 30.0, 12.0, 14.0, 10.0, (0.55, 0.60, 0.68))
        b.box_i(-66.0, 0.0, 24.6, 5.0, 3.4, 0.2, (0.85, 0.88, 0.92), emissive=0.3)
        # parking
        b.road_i(52.0, 0.06, 0.0, 40.0, 70.0, 0, lanes=3, kind=2, seed=11.0)
        for i in range(12):
            b.box_i(36.0 + (i % 2) * 26.0, 0.5, -28.0 + (i // 2) * 12.0,
                    8.0, 1.4, 4.0, (0.75, 0.78, 0.82))
            b.box_i(36.0 + (i % 2) * 26.0, 1.6, -28.0 + (i // 2) * 12.0,
                    4.0, 0.9, 3.4, (0.30, 0.34, 0.40))
        # stairwell (north-west)
        for i in range(10):
            b.box_i(-58.0, i * 0.38, 40.0 - i * 1.6, 9.0, 0.38, 1.8, (0.60, 0.62, 0.66))
        b.box_i(-58.0, 3.8, 24.0, 10.0, 0.3, 6.0, (0.55, 0.58, 0.62))
        # mezzanine ring
        b.box_i(0.0, 7.0, -40.0, 120.0, 0.5, 12.0, (0.70, 0.68, 0.64))
        b.box_i(0.0, 7.0, 40.0, 120.0, 0.5, 12.0, (0.70, 0.68, 0.64))
        self.spawn = (0.0, 0.0, 38.0)
        self.spawn_yaw = math.pi
        self.add_exit(0.0, 46.0, "离开商场")
        for i, (sx, sz, r) in enumerate(self.shop_points):
            self.add_point(sx, sz, r, f"{names[i][0]} · 进入", "mall_shop", index=i)
        self.add_point(52.0, 20.0, 8.0, "停车场", "mall_info")
        self.add_point(-66.0, 26.0, 5.0, "电梯", "mall_info")
        self.add_point(-58.0, 30.0, 5.0, "楼梯间", "mall_info")


class ResortInterior(Interior):
    kind = "resort"
    title = "APRICTRA 度假岛"

    def build(self):
        b = self.builder
        # beach / island ground
        b.box_i(0, -0.15, 0, 1500.0, 0.3, 1000.0, (0.86, 0.80, 0.60))
        b.box_i(0, -0.08, 0, 1400.0, 0.12, 900.0, (0.55, 0.78, 0.42))
        # sea on the east side
        b.box_i(900, -0.35, 0, 800.0, 0.3, 1400.0, (0.10, 0.34, 0.58), emissive=0.15)
        b.box_i(520, -0.12, 0, 40.0, 0.16, 900.0, (0.93, 0.88, 0.72))
        # 50 hotels in a 10 x 5 grid
        colors = [(0.92, 0.92, 0.90), (0.95, 0.88, 0.72), (0.85, 0.90, 0.95), (0.94, 0.84, 0.86)]
        self.hotels = []
        for gx in range(10):
            for gz in range(5):
                hx = -420 + gx * 84.0
                hz = -300 + gz * 120.0
                self.hotels.append((hx, hz))
                col = colors[(gx + gz) % len(colors)]
                b.box_i(hx, 0.0, hz, 18.0, 14.0 + (gz % 3) * 3.0, 12.0, col)
                b.box_i(hx, 13.5, hz, 19.0, 0.8, 13.0, (0.30, 0.55, 0.80), emissive=0.4)
                for wx in (-5.0, 0.0, 5.0):
                    b.box_i(hx + wx, 6.0, hz + 6.05, 3.0, 1.3, 0.1, (0.35, 0.55, 0.70), emissive=0.2)
                b.box_i(hx, 2.2, hz + 6.1, 4.0, 2.4, 0.2, (0.20, 0.45, 0.75))
        # pool
        b.box_i(-100, 0.02, 240, 160.0, 0.2, 70.0, (0.25, 0.62, 0.85), emissive=0.2)
        b.box_i(-100, 0.10, 240, 170.0, 0.1, 80.0, (0.92, 0.90, 0.86))
        # palms
        for i in range(40):
            px = -600 + (i * 97) % 1200
            pz = -420 + (i * 61) % 820
            b.box_i(px, 0.0, pz, 0.5, 7.0, 0.5, (0.42, 0.30, 0.18))
            for a in range(5):
                ang = a * 1.2566
                b.cone_i(px + math.cos(ang) * 2.2, 7.0, pz + math.sin(ang) * 2.2,
                         2.8, 1.2, 2.8, (0.22, 0.62, 0.28))
        # beach umbrellas
        for i in range(24):
            bx = 480 + (i % 6) * 30.0
            bz = -300 + (i // 6) * 90.0
            b.box_i(bx, 0.0, bz, 0.2, 2.6, 0.2, (0.9, 0.9, 0.9))
            b.cone_i(bx, 2.6, bz, 3.4, 0.8, 3.4, (0.92, 0.45, 0.35))
            b.box_i(bx + 1.6, 0.3, bz, 2.4, 0.12, 1.0, (0.95, 0.92, 0.85))
        # pier / spawn
        b.box_i(0, 0.0, 430, 26.0, 0.4, 40.0, (0.45, 0.33, 0.22))
        b.box_i(0, 0.0, 470, 12.0, 0.4, 24.0, (0.45, 0.33, 0.22))
        # sky backdrop panels (interiors have no sky dome)
        b.box_i(0, 60.0, -320.0, 1900.0, 220.0, 6.0, (0.42, 0.68, 0.92), emissive=1.0)
        b.box_i(-900, 60.0, 0, 6.0, 220.0, 1500.0, (0.42, 0.68, 0.92), emissive=1.0)
        b.box_i(900, 60.0, 0, 6.0, 220.0, 1500.0, (0.42, 0.68, 0.92), emissive=1.0)
        # beach bar near the spawn
        b.box_i(-40, 0.0, 330, 18.0, 4.5, 10.0, (0.92, 0.88, 0.80))
        b.box_i(-40, 4.5, 330, 20.0, 0.6, 12.0, (0.95, 0.70, 0.25), emissive=0.5)
        for i in range(14):
            px = -90 + i * 14.0
            pz = 250 + (i % 3) * 26.0
            b.box_i(px, 0.0, pz, 0.5, 7.0, 0.5, (0.42, 0.30, 0.18))
            for a in range(5):
                ang = a * 1.2566
                b.cone_i(px + math.cos(ang) * 2.2, 7.0, pz + math.sin(ang) * 2.2,
                         2.8, 1.2, 2.8, (0.22, 0.62, 0.28))
        self.spawn = (0.0, 0.0, 320.0)
        self.spawn_yaw = math.pi
        self.add_exit(0.0, 500.0, "返回码头")
        self.add_point(-100.0, 205.0, 22.0, "酒店前台 · 入住/睡觉", "resort_hotel")
        self.add_point(-100.0, 300.0, 14.0, "泳池吧 · 喝一杯", "resort_bar")


class HomeInterior(Interior):
    kind = "home"
    title = "东河小区 · 我的家"

    def build(self):
        b = self.builder
        w, d, h = 16.0, 12.0, 3.4
        self.room(w, d, h, wall_col=(0.85, 0.82, 0.76), accent=(0.55, 0.42, 0.30))
        # bed
        b.box_i(-4.5, 0.0, -2.5, 3.0, 0.55, 6.0, (0.35, 0.30, 0.26))
        b.box_i(-4.5, 0.55, -2.5, 2.8, 0.25, 5.7, (0.88, 0.86, 0.82))
        b.box_i(-4.5, 0.75, -5.0, 2.2, 0.25, 1.2, (0.92, 0.92, 0.95))
        # sofa
        b.box_i(3.0, 0.0, -3.0, 5.0, 0.6, 2.0, (0.30, 0.38, 0.48))
        b.box_i(3.0, 0.6, -3.8, 5.0, 0.8, 0.5, (0.34, 0.42, 0.52))
        # table
        b.box_i(3.0, 0.0, 0.0, 3.0, 0.7, 1.6, (0.42, 0.30, 0.20))
        # kitchen counter
        b.box_i(-6.0, 0.0, 3.6, 5.0, 0.95, 1.2, (0.80, 0.80, 0.78))
        b.box_i(-6.0, 0.95, 3.6, 5.2, 0.1, 1.4, (0.35, 0.35, 0.37))
        # tv
        b.box_i(4.5, 1.1, 4.0, 3.0, 1.7, 0.12, (0.08, 0.09, 0.12), emissive=0.3)
        # door
        b.box_i(0.0, 0.0, d * 0.5 - 0.06, 2.2, 2.8, 0.1, (0.25, 0.18, 0.12))
        self.spawn = (0.0, 0.0, 4.4)
        self.add_exit(0.0, d * 0.5 - 1.1, "出门")
        self.add_point(-4.5, -0.6, 2.6, "睡觉（保存游戏）", "home_sleep")
        self.add_point(-6.0, 2.4, 2.2, "冰箱 · 吃点东西", "home_food")




LINE1_RED = (0.86, 0.17, 0.13)

def line1_badge(b, x, y, z, size=0.9, depth=0.06):
    """Small red square with a white '1' (metro line 1 mark)."""
    b.box_i(x, y, z, size, size, depth, LINE1_RED, emissive=0.75)
    bar_w = size * 0.17
    b.box_i(x + size * 0.06, y - size * 0.05, z - depth * 0.55, bar_w, size * 0.60, depth * 0.5,
            (1.0, 1.0, 1.0), emissive=0.85)
    b.box_i(x - size * 0.13, y + size * 0.22, z - depth * 0.55, size * 0.26, size * 0.14, depth * 0.5,
            (1.0, 1.0, 1.0), emissive=0.85)


def build_shop_scene(gfx, shop):
    return ShopInterior(gfx, shop)


def build_station_hall(gfx, station, line=1):
    return StationHall(gfx, station, line)


def build_platform(gfx, station, train_state=None, line=1):
    return StationPlatform(gfx, station, line=line, train_state=train_state)


def build_train(gfx, line=1):
    return TrainCar(gfx, line)


def build_district(gfx, key, name, area, rural=False, counts=None):
    return DistrictInterior(gfx, key, name, area, rural, counts)


def build_plaza_mall(gfx):
    return PlazaInterior(gfx)


def build_resort(gfx):
    return ResortInterior(gfx)


def build_home(gfx):
    return HomeInterior(gfx)
