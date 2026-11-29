"""Player, third-person camera, procedural characters, pedestrians and traffic."""
from __future__ import annotations

import math
import random

import moderngl
import numpy as np

from . import world as W
from .config import QUALITY
from .mathx import clamp, normalize, rotate_y, scale, translate

F32 = np.float32

SKIN = [(0.87, 0.70, 0.57), (0.78, 0.60, 0.47), (0.63, 0.45, 0.34), (0.93, 0.78, 0.66)]
SHIRTS = [(0.85, 0.30, 0.32), (0.24, 0.45, 0.72), (0.92, 0.85, 0.55), (0.32, 0.60, 0.46),
          (0.55, 0.35, 0.65), (0.90, 0.55, 0.25), (0.90, 0.90, 0.90), (0.18, 0.22, 0.30)]
PANTS = [(0.18, 0.22, 0.34), (0.30, 0.28, 0.26), (0.12, 0.12, 0.14), (0.45, 0.40, 0.34),
         (0.22, 0.30, 0.40)]
HAIR = [(0.10, 0.08, 0.07), (0.30, 0.20, 0.13), (0.55, 0.42, 0.24), (0.75, 0.70, 0.62),
        (0.16, 0.12, 0.20)]


def _part_matrix(px, py, pz, yaw, lx, ly, lz, swing, dims):
    """Compose body part: origin at feet, yaw around y, local offset, pitch swing around x."""
    c, s = math.cos(yaw), math.sin(yaw)
    # local offset rotated by yaw
    ox = lx * c + lz * s
    oz = -lx * s + lz * c
    base = translate(px + ox, py + ly, pz + oz) @ rotate_y(yaw)
    if abs(swing) > 1e-4:
        cs, ss = math.cos(swing), math.sin(swing)
        rx = np.eye(4, dtype=F32)
        rx[1, 1] = cs
        rx[1, 2] = -ss
        rx[2, 1] = ss
        rx[2, 2] = cs
        # shift so rotation happens around the top of the limb
        hinge = translate(0, 0, 0)
        base = base @ hinge @ rx
    return base @ scale(*dims)


class CharacterRenderer:
    MAX_PARTS = 2400

    def __init__(self, gfx):
        self.gfx = gfx
        self.ctx = gfx.ctx
        self.arr = np.zeros(self.MAX_PARTS, dtype=[("model", "f4", 16), ("color", "f4", 4)])
        self.n = 0
        self.vao = None
        self.vbo = None
        self.count = 0

    def begin(self):
        self.n = 0

    def add_character(self, x, y, z, yaw, phase, moving, skin, shirt, pants, hair, shirt_extra=0.0):
        if self.n + 12 >= self.MAX_PARTS:
            return
        swing = math.sin(phase) * (0.62 if moving else 0.03)
        swing2 = math.sin(phase + math.pi) * (0.62 if moving else 0.03)
        bob = abs(math.sin(phase)) * 0.045 if moving else 0.0
        p = (x, y + bob, z)
        self._part(p, yaw, 0.0, 0.92, 0.0, 0.0, (0.30, 0.18, 0.22), pants)
        self._part(p, yaw, 0.0, 1.20, 0.0, 0.0, (0.42, 0.54, 0.25), shirt, extra=shirt_extra)
        self._part(p, yaw, 0.0, 1.52, 0.0, 0.0, (0.13, 0.12, 0.13), skin)
        self._part(p, yaw, 0.0, 1.64, 0.0, 0.0, (0.235, 0.27, 0.235), skin)
        self._part(p, yaw, 0.0, 1.77, 0.0, 0.0, (0.245, 0.10, 0.235), hair)
        self._part_arm(p, yaw, 0.265, 1.42, swing2, skin, shirt)
        self._part_arm(p, yaw, -0.265, 1.42, swing, skin, shirt)
        self._part_leg(p, yaw, 0.105, 0.92, swing, pants)
        self._part_leg(p, yaw, -0.105, 0.92, swing2, pants)

    def _part(self, p, yaw, lx, ly, lz, swing, dims, color, extra=0.0):
        m = _part_matrix(p[0], p[1], p[2], yaw, lx, ly, lz, swing, dims)
        self._push(m, color, extra)

    def _part_arm(self, p, yaw, lx, ly, swing, skin, shirt):
        c, s = math.cos(yaw), math.sin(yaw)
        ox = lx * c
        oz = -lx * s
        base = translate(p[0] + ox, p[1] + ly, p[2] + oz) @ rotate_y(yaw)
        cs, ss = math.cos(swing), math.sin(swing)
        rx = np.eye(4, dtype=F32)
        rx[1, 1] = cs
        rx[1, 2] = -ss
        rx[2, 1] = ss
        rx[2, 2] = cs
        m = base @ rx @ translate(0, -0.22, 0) @ scale(0.105, 0.44, 0.105)
        self._push(m, skin)
        m2 = base @ rx @ translate(0, -0.08, 0) @ scale(0.15, 0.22, 0.15)
        self._push(m2, shirt)

    def _part_leg(self, p, yaw, lx, ly, swing, pants):
        c, s = math.cos(yaw), math.sin(yaw)
        ox = lx * c
        oz = -lx * s
        base = translate(p[0] + ox, p[1] + ly, p[2] + oz) @ rotate_y(yaw)
        cs, ss = math.cos(swing), math.sin(swing)
        rx = np.eye(4, dtype=F32)
        rx[1, 1] = cs
        rx[1, 2] = -ss
        rx[2, 1] = ss
        rx[2, 2] = cs
        m = base @ rx @ translate(0, -0.40, 0) @ scale(0.155, 0.80, 0.17)
        self._push(m, pants)
        m2 = base @ rx @ translate(0, -0.80, 0.04) @ scale(0.17, 0.10, 0.26)
        self._push(m2, (0.12, 0.11, 0.11))

    def _push(self, m, color, extra=0.0):
        i = self.n
        if i >= self.MAX_PARTS:
            return
        self.arr["model"][i] = m.astype("f4").flatten(order="F")
        self.arr["color"][i] = (float(color[0]), float(color[1]), float(color[2]), float(extra))
        self.n += 1

    def draw(self, cam):
        if self.n == 0:
            return
        g = self.gfx
        prog = g.programs["char"]
        if self.vao is None:
            self.vbo = self.ctx.buffer(reserve=self.arr.nbytes)
            self.vao = self.ctx.vertex_array(prog, [
                (g.geo["cube_center"], "3f 3f", "in_pos", "in_norm"),
                (self.vbo, "16f 4f/i", "i_model", "i_color"),
            ])
        self.vbo.orphan(self.arr.nbytes)
        self.vbo.write(self.arr[: self.n].tobytes())
        g._common(prog, cam)
        self.vao.render(moderngl.TRIANGLES, vertices=36, instances=self.n)


class Player:
    def __init__(self):
        self.pos = np.array([W.W(0.0), 0.0, W.W(0.0)], F32)
        self.vel = np.zeros(3, F32)
        self.yaw = 0.0
        self.phase = 0.0
        self.moving = False
        self.on_ground = True
        self.cam_yaw = 0.0
        self.cam_pitch = -0.16
        self.cam_dist = 4.6
        self.hp = 100.0
        self.hunger = 100.0
        self.money = 120.0
        self.radius = 0.34
        self.height = 1.75
        self.skin = random.choice(SKIN)
        self.shirt = random.choice(SHIRTS)
        self.pants = random.choice(PANTS)
        self.hair = random.choice(HAIR)
        self.speed_walk = 2.6
        self.speed_run = 6.2
        self.bike = None
        self.mode = "walk"

    @property
    def map_pos(self):
        return (self.pos[0] / W.S, self.pos[2] / W.S)

    def look_dir(self):
        return np.array([math.sin(self.yaw), 0.0, math.cos(self.yaw)], F32)


class ThirdPersonCamera:
    def __init__(self, cam):
        self.cam = cam
        self.pos = np.zeros(3, F32)
        self.target = np.zeros(3, F32)
        self.dist = 4.8
        self.current_dist = 4.8
        self.height = 1.5

    def update(self, player: Player, colliders, dt):
        target = player.pos + np.array([0, self.height, 0], F32)
        yaw = player.cam_yaw
        pitch = player.cam_pitch
        dirv = np.array([math.sin(yaw) * math.cos(pitch), math.sin(pitch), math.cos(yaw) * math.cos(pitch)], F32)
        want = target - dirv * self.dist
        # simple collision: shorten if inside a building
        allowed = self.dist
        for (cx, cz, cw, cd, ch) in colliders:
            if target[1] > ch + 0.2:
                continue
            # ray from target to want in XZ, test AABB expanded
            hit = _ray_aabb_xz(target[0], target[2], want[0] - target[0], want[2] - target[2],
                               cx - cw * 0.5 - 0.3, cz - cd * 0.5 - 0.3, cw + 0.6, cd + 0.6)
            if hit is not None:
                allowed = min(allowed, max(0.45, hit * self.dist - 0.4))
        if allowed < self.current_dist:
            self.current_dist = allowed
        else:
            self.current_dist += (allowed - self.current_dist) * min(1.0, dt * 6.0)
        self.pos = target - dirv * self.current_dist
        if self.pos[1] < 0.6:
            self.pos[1] = 0.6
        self.target = target
        cam = self.cam
        cam.pos = self.pos
        cam.target = target
        cam.update()


def _ray_aabb_xz(ox, oz, dx, dz, minx, minz, w, d):
    maxx, maxz = minx + w, minz + d
    tmin, tmax = 0.0, 1.0
    for p, dd, lo, hi in ((ox, dx, minx, maxx), (oz, dz, minz, maxz)):
        if abs(dd) < 1e-8:
            if p < lo or p > hi:
                return None
        else:
            t1 = (lo - p) / dd
            t2 = (hi - p) / dd
            if t1 > t2:
                t1, t2 = t2, t1
            tmin = max(tmin, t1)
            tmax = min(tmax, t2)
            if tmin > tmax:
                return None
    return tmin


def move_player(player: Player, dt, forward, strafe, sprint, jump, colliders):
    speed = player.speed_run if sprint else player.speed_walk
    v = getattr(player, "vehicle_speed", 0.0) or 0.0
    if v > 0:
        speed = v
    if player.bike:
        speed *= 1.9
    move = np.zeros(3, F32)
    fwd = np.array([math.sin(player.cam_yaw), 0, math.cos(player.cam_yaw)], F32)
    right = np.array([-math.cos(player.cam_yaw), 0, math.sin(player.cam_yaw)], F32)
    move += fwd * forward + right * strafe
    moving = np.linalg.norm(move) > 0.01
    if moving:
        move = normalize(move)
        player.yaw = math.atan2(move[0], move[2])
        player.phase += dt * (9.0 if sprint else 6.5) * (1.6 if player.bike else 1.0)
    else:
        player.phase += dt * 1.2
    player.moving = moving
    step = move * speed * dt
    _try_move(player, step[0], step[2], colliders)
    # gravity
    player.vel[1] -= 22.0 * dt
    player.pos[1] += player.vel[1] * dt
    if player.pos[1] <= 0.0:
        player.pos[1] = 0.0
        player.vel[1] = 0.0
        player.on_ground = True
    else:
        player.on_ground = False
    if jump and player.on_ground:
        player.vel[1] = 7.0
        player.on_ground = False


def _try_move(player, dx, dz, colliders):
    x, z = player.pos[0], player.pos[2]
    r = player.radius
    _veh = getattr(player, "vehicle_speed", 0.0) > 0.0
    if _veh:
        r = 0.26
    feet = player.pos[1]
    head = feet + player.height
    # x axis
    nx = x + dx
    blocked = False
    for (cx, cz, cw, cd, ch) in colliders:
        if _veh and cw < 1.8 and cd < 1.8:
            continue
        if feet + 0.45 >= ch:
            continue
        if head <= 0.0:
            continue
        if abs(nx - cx) < cw * 0.5 + r and abs(z - cz) < cd * 0.5 + r:
            blocked = True
            break
    if not blocked:
        x = nx
    nz = z + dz
    blocked = False
    for (cx, cz, cw, cd, ch) in colliders:
        if _veh and cw < 1.8 and cd < 1.8:
            continue
        if feet + 0.45 >= ch:
            continue
        if abs(x - cx) < cw * 0.5 + r and abs(nz - cz) < cd * 0.5 + r:
            blocked = True
            break
    if not blocked:
        z = nz
    player.pos[0] = x
    player.pos[2] = z


class Pedestrian:
    __slots__ = ("pos", "yaw", "phase", "speed", "skin", "shirt", "pants", "hair", "timer", "kind")

    def __init__(self, x, z, kind="ped"):
        self.pos = np.array([x, 0.0, z], F32)
        self.yaw = random.uniform(0, math.tau)
        self.phase = random.uniform(0, 10)
        self.speed = random.uniform(1.1, 1.7)
        self.skin = random.choice(SKIN)
        self.shirt = random.choice(SHIRTS)
        self.pants = random.choice(PANTS)
        self.hair = random.choice(HAIR)
        self.timer = random.uniform(2.0, 8.0)
        self.kind = kind

    def update(self, dt, colliders):
        self.phase += dt * 6.0
        self.timer -= dt
        if self.timer <= 0:
            self.timer = random.uniform(3.0, 9.0)
            self.yaw += random.uniform(-1.4, 1.4)
        dx = math.sin(self.yaw) * self.speed * dt
        dz = math.cos(self.yaw) * self.speed * dt
        x, z = self.pos[0], self.pos[2]
        r = 0.4
        for (cx, cz, cw, cd, ch) in colliders:
            if abs(x + dx - cx) < cw * 0.5 + r and abs(z + dz - cz) < cd * 0.5 + r:
                self.yaw += math.pi * random.uniform(0.7, 1.3)
                return
        self.pos[0] = x + dx
        self.pos[2] = z + dz


UNIFORMS = [
    (0.96, 0.96, 0.98), (0.20, 0.30, 0.52), (0.85, 0.25, 0.32), (0.30, 0.55, 0.45),
]


class StudentState:
    __slots__ = ("pos", "target", "phase", "shirt", "skin", "pants", "hair", "yaw", "speed", "done")

    def __init__(self, x, z, tx, tz, shirt):
        self.pos = np.array([x, 0.0, z], F32)
        self.target = np.array([tx, 0.0, tz], F32)
        self.phase = random.uniform(0, 6)
        self.shirt = shirt
        self.skin = random.choice(SKIN)
        self.pants = (0.16, 0.18, 0.26) if random.random() < 0.6 else (0.30, 0.30, 0.32)
        self.hair = random.choice(HAIR)
        self.yaw = math.atan2(tx - x, tz - z)
        self.speed = random.uniform(1.2, 1.7)
        self.done = False

    def update(self, dt):
        dx = self.target[0] - self.pos[0]
        dz = self.target[2] - self.pos[2]
        d = math.hypot(dx, dz)
        if d < 2.0:
            self.done = True
            return
        self.yaw = math.atan2(dx, dz)
        self.phase += dt * 6.5
        self.pos[0] += dx / d * self.speed * dt
        self.pos[2] += dz / d * self.speed * dt


class NPCManager:
    def __init__(self, gfx):
        self.gfx = gfx
        self.chars = CharacterRenderer(gfx)
        self.peds = []
        self.traffic = []
        self.students = []
        self._student_spawn_cd = 0.0

    def _school_window(self, clock, name, kind):
        m = clock.minutes_now()
        if kind == "university":
            return (360 <= m <= 380) or (1080 <= m <= 1100)
        # primary school
        if 445 <= m <= 499 or 975 <= m <= 1005 or 1035 <= m <= 1050 or 1095 <= m <= 1110:
            return True
        return False

    def update(self, dt, player, colliders, radius, city, clock=None, target=None):
        # spawn
        if target is None:
            target = 8 if radius < 60 else (22 if radius < 150 else 46)
        tries = 0
        while len(self.peds) < target and tries < target * 6:
            tries += 1
            ang = random.uniform(0, math.tau)
            dist = random.uniform(8, min(radius, 90))
            x = player.pos[0] + math.cos(ang) * dist
            z = player.pos[2] + math.sin(ang) * dist
            if W.road_at(x / W.S, z / W.S, margin=45.0) is None:
                continue
            self.peds.append(Pedestrian(x, z))
        # despawn
        keep = []
        for p in self.peds:
            d = math.hypot(p.pos[0] - player.pos[0], p.pos[2] - player.pos[2])
            if d < radius + 30:
                p.update(dt, colliders)
                keep.append(p)
        self.peds = keep
        self._update_students(dt, player, clock)

    def _update_students(self, dt, player, clock):
        if clock is None:
            return
        self._student_spawn_cd -= dt
        # find nearby schools / university with active schedule
        active = []
        for poi in W.POIS:
            if poi.kind not in ("university", "school"):
                continue
            d = math.hypot(W.W(poi.x) - player.pos[0], W.W(poi.z) - player.pos[2])
            if d > 160:
                continue
            if self._school_window(clock, poi.name, poi.kind):
                active.append((poi, d))
        if active and self._student_spawn_cd <= 0 and len(self.students) < 24:
            self._student_spawn_cd = 1.2
            poi, d = active[0]
            gx = W.W(poi.x) + random.uniform(-W.W(poi.w) * 0.45, W.W(poi.w) * 0.45)
            gz = W.W(poi.z) + W.W(poi.d) * 0.52
            tx = W.W(poi.x) + random.uniform(-6, 6)
            tz = W.W(poi.z) + random.uniform(-6, 6)
            import datetime as _dt
            _monday = _dt.date.today().weekday() == 0
            self.students.append(StudentState(gx, gz, tx, tz,
                                              random.choice(UNIFORMS) if _monday else random.choice(SHIRTS)))
        keep = []
        for st in self.students:
            d = math.hypot(st.pos[0] - player.pos[0], st.pos[2] - player.pos[2])
            if d > 190 or st.done:
                continue
            st.update(dt)
            keep.append(st)
        self.students = keep

    def draw(self, cam):
        c = self.chars
        c.begin()
        for p in self.peds:
            c.add_character(p.pos[0], 0.0, p.pos[2], p.yaw, p.phase, True,
                            p.skin, p.shirt, p.pants, p.hair)
        for st in self.students:
            c.add_character(st.pos[0], 0.0, st.pos[2], st.yaw, st.phase, True,
                            st.skin, st.shirt, st.pants, st.hair)
        c.draw(cam)
