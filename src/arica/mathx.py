"""Small float32 math helpers (column-major matrices, OpenGL-style)."""
from __future__ import annotations

import math
import numpy as np

F32 = np.float32


def perspective(fovy_deg: float, aspect: float, near: float, far: float) -> np.ndarray:
    f = 1.0 / math.tan(math.radians(fovy_deg) * 0.5)
    m = np.zeros((4, 4), dtype=F32)
    m[0, 0] = f / aspect
    m[1, 1] = f
    m[2, 2] = (far + near) / (near - far)
    m[2, 3] = (2.0 * far * near) / (near - far)
    m[3, 2] = -1.0
    return m


def ortho(left: float, right: float, bottom: float, top: float, near: float, far: float) -> np.ndarray:
    m = np.eye(4, dtype=F32)
    m[0, 0] = 2.0 / (right - left)
    m[1, 1] = 2.0 / (top - bottom)
    m[2, 2] = -2.0 / (far - near)
    m[0, 3] = -(right + left) / (right - left)
    m[1, 3] = -(top + bottom) / (top - bottom)
    m[2, 3] = -(far + near) / (far - near)
    return m


def look_at(eye, target, up=(0.0, 1.0, 0.0)) -> np.ndarray:
    eye = np.asarray(eye, dtype=F32)
    target = np.asarray(target, dtype=F32)
    up = np.asarray(up, dtype=F32)
    f = target - eye
    n = np.linalg.norm(f)
    f = f / n if n > 1e-8 else np.array([0, 0, -1], F32)
    s = np.cross(f, up)
    n = np.linalg.norm(s)
    s = s / n if n > 1e-8 else np.array([1, 0, 0], F32)
    u = np.cross(s, f)
    m = np.eye(4, dtype=F32)
    m[0, :3] = s
    m[1, :3] = u
    m[2, :3] = -f
    m[0, 3] = -float(np.dot(s, eye))
    m[1, 3] = -float(np.dot(u, eye))
    m[2, 3] = float(np.dot(f, eye))
    return m


def translate(x: float, y: float, z: float) -> np.ndarray:
    m = np.eye(4, dtype=F32)
    m[0, 3] = x
    m[1, 3] = y
    m[2, 3] = z
    return m


def scale(x: float, y: float, z: float) -> np.ndarray:
    m = np.eye(4, dtype=F32)
    m[0, 0] = x
    m[1, 1] = y
    m[2, 2] = z
    return m


def rotate_y(angle_rad: float) -> np.ndarray:
    c, s = math.cos(angle_rad), math.sin(angle_rad)
    m = np.eye(4, dtype=F32)
    m[0, 0] = c
    m[0, 2] = s
    m[2, 0] = -s
    m[2, 2] = c
    return m


def compose(offset, rot_y: float, dim) -> np.ndarray:
    """T * Ry * S in column-major."""
    return translate(*offset) @ rotate_y(rot_y) @ scale(*dim)


def normalize(v):
    v = np.asarray(v, F32)
    n = float(np.linalg.norm(v))
    return v / n if n > 1e-8 else v


def clamp(x, lo, hi):
    return lo if x < lo else hi if x > hi else x


def lerp(a, b, t):
    return a + (b - a) * t


def smoothstep(a, b, x):
    t = clamp((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def frustum_planes(vp: np.ndarray):
    """Return 6 planes (a,b,c,d) from a view-projection matrix (row extraction)."""
    m = vp
    planes = [
        m[3] + m[0],   # left
        m[3] - m[0],   # right
        m[3] + m[1],   # bottom
        m[3] - m[1],   # top
        m[3] + m[2],   # near
        m[3] - m[2],   # far
    ]
    out = []
    for p in planes:
        n = np.linalg.norm(p[:3])
        out.append(p / n if n > 1e-8 else p)
    return out


def sphere_in_frustum(planes, center, radius) -> bool:
    c = np.asarray(center, F32)
    for p in planes:
        if float(np.dot(p[:3], c) + p[3]) < -radius:
            return False
    return True


def project_point(vp: np.ndarray, point, w: int, h: int):
    v = vp @ np.array([point[0], point[1], point[2], 1.0], dtype=F32)
    if v[3] <= 0.001:
        return None
    nx, ny = v[0] / v[3], v[1] / v[3]
    return ((nx * 0.5 + 0.5) * w, (1.0 - (ny * 0.5 + 0.5)) * h, v[3])
