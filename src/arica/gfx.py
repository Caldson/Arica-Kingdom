"""OpenGL renderer: sky, instanced city, characters, shadows, planar reflections, HDR + bloom."""
from __future__ import annotations

import math

import moderngl
import numpy as np

from . import mathx as mx

F32 = np.float32

# ---------------------------------------------------------------- geometry ----


def _cube(centered=False):
    yy0, yy1 = (-0.5, 0.5) if centered else (0.0, 1.0)
    faces = [
        ((0, 0, 1), [(-.5, yy0, .5), (.5, yy0, .5), (.5, yy1, .5), (-.5, yy0, .5), (.5, yy1, .5), (-.5, yy1, .5)]),
        ((0, 0, -1), [(.5, yy0, -.5), (-.5, yy0, -.5), (-.5, yy1, -.5), (.5, yy0, -.5), (-.5, yy1, -.5), (.5, yy1, -.5)]),
        ((1, 0, 0), [(.5, yy0, .5), (.5, yy0, -.5), (.5, yy1, -.5), (.5, yy0, .5), (.5, yy1, -.5), (.5, yy1, .5)]),
        ((-1, 0, 0), [(-.5, yy0, -.5), (-.5, yy0, .5), (-.5, yy1, .5), (-.5, yy0, -.5), (-.5, yy1, .5), (-.5, yy1, -.5)]),
        ((0, 1, 0), [(-.5, yy1, .5), (.5, yy1, .5), (.5, yy1, -.5), (-.5, yy1, .5), (.5, yy1, -.5), (-.5, yy1, -.5)]),
        ((0, -1, 0), [(-.5, yy0, -.5), (.5, yy0, -.5), (.5, yy0, .5), (-.5, yy0, -.5), (.5, yy0, .5), (-.5, yy0, .5)]),
    ]
    out = []
    for n, verts in faces:
        for v in verts:
            out.append((v[0], v[1], v[2], n[0], n[1], n[2]))
    return np.array(out, dtype="f4")


def _quad():
    v = [(-.5, 0, .5), (.5, 0, .5), (.5, 0, -.5), (-.5, 0, .5), (.5, 0, -.5), (-.5, 0, -.5)]
    return np.array([(x, y, z, 0, 1, 0) for x, y, z in v], dtype="f4")


def _plane():
    v = [(-1, 0, 1), (1, 0, 1), (1, 0, -1), (-1, 0, 1), (1, 0, -1), (-1, 0, -1)]
    return np.array([(x, y, z, 0, 1, 0) for x, y, z in v], dtype="f4")


def _grid_plane(seg=32):
    verts = []
    for i in range(seg):
        for j in range(seg):
            x0 = -1.0 + 2.0 * i / seg
            x1 = -1.0 + 2.0 * (i + 1) / seg
            z0 = -1.0 + 2.0 * j / seg
            z1 = -1.0 + 2.0 * (j + 1) / seg
            verts += [(x0, 0, z0), (x1, 0, z0), (x1, 0, z1),
                      (x0, 0, z0), (x1, 0, z1), (x0, 0, z1)]
    return np.array(verts, dtype="f4")


def _cylinder(seg=10):
    out = []
    for i in range(seg):
        a0 = 2 * math.pi * i / seg
        a1 = 2 * math.pi * (i + 1) / seg
        x0, z0 = math.cos(a0) * .5, math.sin(a0) * .5
        x1, z1 = math.cos(a1) * .5, math.sin(a1) * .5
        n0 = (math.cos(a0), 0, math.sin(a0))
        n1 = (math.cos(a1), 0, math.sin(a1))
        out += [(x0, 0, z0, *n0), (x0, 1, z0, *n0), (x1, 1, z1, *n1),
                (x0, 0, z0, *n0), (x1, 1, z1, *n1), (x1, 0, z1, *n1)]
    return np.array(out, dtype="f4")


def _cone(seg=10):
    out = []
    for i in range(seg):
        a0 = 2 * math.pi * i / seg
        a1 = 2 * math.pi * (i + 1) / seg
        x0, z0 = math.cos(a0) * .5, math.sin(a0) * .5
        x1, z1 = math.cos(a1) * .5, math.sin(a1) * .5
        n0 = mx.normalize((math.cos(a0), 0.55, math.sin(a0)))
        n1 = mx.normalize((math.cos(a1), 0.55, math.sin(a1)))
        out += [(x0, 0, z0, *n0), (0, 1, 0, 0, 1, 0), (x1, 0, z1, *n1)]
    return np.array(out, dtype="f4")


# ---------------------------------------------------------------- shaders ----

COMMON = """
#version 330
uniform vec3 u_sun_dir;
uniform vec3 u_sun_color;
uniform vec3 u_sky_ambient;
uniform vec3 u_ground_ambient;
uniform vec3 u_cam_pos;
uniform vec3 u_fog_color;
uniform float u_fog_density;
uniform float u_night;
uniform float u_time;
uniform float u_rt;
uniform float u_has_shadow;
uniform mat4 u_shadow_mat;
uniform sampler2D u_shadow_map;
uniform sampler2D u_reflection;
uniform vec2 u_screen;
uniform float u_wet;
uniform float u_lod;

float shadow_factor(vec4 world) {
    if (u_has_shadow < 0.5) return 1.0;
    vec4 sp = u_shadow_mat * world;
    vec3 p = sp.xyz / sp.w * 0.5 + 0.5;
    if (p.x < 0.002 || p.y < 0.002 || p.x > 0.998 || p.y > 0.998 || p.z > 1.0) return 1.0;
    float bias = 0.0022;
    float lit = 0.0;
    vec2 texel = vec2(1.0 / 2048.0);
    for (int x = -1; x <= 1; x++) {
        for (int y = -1; y <= 1; y++) {
            float d = texture(u_shadow_map, p.xy + vec2(x, y) * texel).r;
            lit += (p.z - bias) > d ? 0.0 : 1.0;
        }
    }
    return mix(1.0, lit / 9.0, 0.88);
}

vec3 fog_color_mix(vec3 color, vec3 world) {
    float dist = length(world - u_cam_pos);
    float f = 1.0 - exp(-pow(dist * u_fog_density, 2.0));
    float height = clamp(1.0 - (world.y - 1.0) / 90.0, 0.30, 1.0);
    return mix(color, u_fog_color, clamp(f / height, 0.0, 0.97));
}

vec3 planar_reflect(vec3 world, vec3 normal, float strength) {
    if (u_rt < 0.5) return vec3(0.0);
    vec2 uv = gl_FragCoord.xy / u_screen;
    vec3 col = texture(u_reflection, uv).rgb;
    float fres = pow(1.0 - max(dot(normalize(u_cam_pos - world), normal), 0.0), 4.0);
    return col * (0.22 + 0.78 * fres) * strength;
}
"""

SKY_FS = """
#version 330
uniform vec3 u_sun_dir;
uniform vec3 u_sun_color;
uniform float u_night;
uniform float u_time;
uniform vec3 u_zenith;
uniform vec3 u_horizon;
uniform vec3 u_sunset;
uniform float u_sunset_amount;
uniform float u_cloud;
uniform mat4 u_inv_vp;
uniform vec3 u_cam_pos;
in vec2 v_uv;
out vec4 f_color;

float hash(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}
float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    float a = hash(i), b = hash(i + vec2(1, 0)), c = hash(i + vec2(0, 1)), d = hash(i + vec2(1, 1));
    return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}
float fbm(vec2 p) {
    float s = 0.0, a = 0.5;
    for (int i = 0; i < 5; i++) { s += a * noise(p); p *= 2.03; a *= 0.5; }
    return s;
}

void main() {
    vec4 ndc = vec4(v_uv * 2.0 - 1.0, 1.0, 1.0);
    vec4 wp = u_inv_vp * ndc;
    vec3 dir = normalize(wp.xyz / wp.w - u_cam_pos);
    float h = clamp(dir.y, -0.15, 1.0);
    vec3 col = mix(u_horizon, u_zenith, pow(max(h, 0.0), 0.55));
    float sunset = pow(1.0 - abs(h), 6.0) * u_sunset_amount;
    col = mix(col, u_sunset, sunset * 0.72);
    float sd = max(dot(dir, u_sun_dir), 0.0);
    col += u_sun_color * pow(sd, 900.0) * 14.0;
    col += u_sun_color * pow(sd, 12.0) * 0.22 * (1.0 - u_night);
    if (u_night > 0.25 && dir.y > 0.02) {
        vec2 sp = dir.xz / (dir.y + 0.15) * 120.0;
        float s = hash(floor(sp));
        float tw = 0.7 + 0.3 * sin(u_time * 2.0 + s * 40.0);
        col += vec3(step(0.997, s) * tw) * u_night * 1.1;
    }
    if (dir.y > 0.01) {
        vec2 cuv = dir.xz / (dir.y + 0.12) * 0.32 + vec2(u_time * 0.0035, u_time * 0.0012);
        float c = fbm(cuv * 2.1);
        c = smoothstep(0.50, 0.84, c) * u_cloud;
        vec3 cloud_col = mix(vec3(0.93, 0.95, 1.0), u_sun_color * 0.65 + vec3(0.30, 0.26, 0.32), u_sunset_amount * 0.85 + u_night * 0.7);
        col = mix(col, cloud_col, c * clamp(dir.y * 3.0, 0.0, 0.85) * 0.8);
    }
    f_color = vec4(col, 1.0);
}
"""

CITY_VS = """
#version 330
in vec3 in_pos;
in vec3 in_norm;
in vec3 i_off;
in vec3 i_dim;
in float i_yaw;
in vec3 i_color;
in vec4 i_meta;
out vec3 v_world;
out vec3 v_norm;
out vec3 v_local;
out vec3 v_dim;
out vec3 v_color;
out vec4 v_meta;
uniform mat4 u_vp;

mat3 rotY(float a) {
    float c = cos(a), s = sin(a);
    return mat3(c, 0.0, -s, 0.0, 1.0, 0.0, s, 0.0, c);
}

void main() {
    vec3 lp = vec3(in_pos.x * i_dim.x, in_pos.y * i_dim.y, in_pos.z * i_dim.z);
    vec3 wp = rotY(i_yaw) * lp + i_off;
    v_world = wp;
    v_norm = normalize(rotY(i_yaw) * in_norm);
    v_local = lp;
    v_dim = i_dim;
    v_color = i_color;
    v_meta = i_meta;
    gl_Position = u_vp * vec4(wp, 1.0);
}
"""

CITY_FS = COMMON + """
in vec3 v_world;
in vec3 v_norm;
in vec3 v_local;
in vec3 v_dim;
in vec3 v_color;
in vec4 v_meta;
out vec4 f_color;

float hash21(vec2 p) {
    p = fract(p * vec2(233.34, 851.73));
    p += dot(p, p + 23.45);
    return fract(p.x * p.y);
}

void main() {
    vec3 n = normalize(v_norm);
    vec3 base = v_color;
    bool wall = abs(n.y) < 0.6;
    float seed = v_meta.x;
    float litratio = v_meta.y;
    vec3 albedo = base;
    float emissive = 0.0;
    vec3 emissive_col = vec3(0.0);

    if (wall) {
        float u = abs(n.x) > 0.6 ? v_local.z : v_local.x;
        float v = v_local.y;
        float gw = 2.55, gh = 3.45;
        if (u_lod < 0.5) {
            // LOW: flat facades, cheap storefront strip, no per-window hashing.
            albedo = base * (0.88 + 0.05 * step(0.5, fract(v / gh)));
            if (v < 3.6) {
                albedo = mix(albedo, vec3(0.10, 0.12, 0.15), 0.55);
                float strip = step(0.70, fract(u * 0.45));
                emissive_col += vec3(0.95, 0.76, 0.46) * strip * (0.08 + 0.4 * u_night);
                emissive += 0.3;
            }
        } else {
        vec2 cell = floor(vec2(u / gw, v / gh));
        vec2 f = fract(vec2(u / gw, v / gh));
        float winx = step(0.20, f.x) * step(f.x, 0.80);
        float winy = step(0.30, f.y) * step(f.y, 0.86);
        float window = winx * winy;
        float shop = step(v, 3.6);
        float lit = hash21(cell + seed * 31.7);
        float is_lit = step(lit, litratio) * u_night;
        vec3 glass = mix(vec3(0.10, 0.14, 0.19), u_fog_color * 0.55 + u_sun_color * 0.10, 0.35);
        if (u_rt > 0.5) glass += planar_reflect(v_world, n, 0.55);
        vec3 warm = mix(vec3(1.0, 0.78, 0.45), vec3(1.0, 0.62, 0.30), hash21(cell * 3.1 + seed));
        vec3 wall_col = max(albedo, vec3(0.0));
        wall_col *= 0.84 + 0.22 * fract(v / (gh * 4.0) + seed);
        albedo = wall_col;
        if (shop > 0.5) {
            albedo = mix(albedo, vec3(0.11, 0.12, 0.15), 0.72);
            float awn = step(3.05, v) * step(v, 3.55);
            if (awn > 0.5) albedo = mix(vec3(0.85, 0.25, 0.35), vec3(0.95, 0.86, 0.58), step(0.5, fract(u / 1.6)));
            float band = step(0.55, f.y) * step(v, 3.4);
            vec3 shoplight = mix(vec3(1.0, 0.86, 0.62), vec3(0.55, 0.8, 1.0), hash21(cell * 7.0 + seed));
            emissive_col += shoplight * band * (0.16 + 0.30 * u_night) * (1.0 + 0.3 * hash21(cell * 5.0));
            emissive += band;
        } else if (window > 0.5) {
            albedo = mix(glass, vec3(0.07, 0.09, 0.12), 0.30);
            if (is_lit > 0.5) {
                emissive_col += warm * (0.30 + 0.22 * hash21(cell * 9.1 + seed));
                emissive += 1.0;
            }
        }
        if (u_lod > 1.5) {
            // HIGH: extra cornice shadowing + warmer shop glow.
            albedo *= 0.94 + 0.06 * step(0.9, fract(v / gh));
            emissive_col *= 1.10;
            albedo += vec3(0.012) * step(0.985, fract(v / gh));
        }
        }
    } else if (n.y > 0.5) {
        albedo = base * 0.46 + vec3(0.035);
        albedo *= 0.9 + 0.12 * hash21(floor(v_world.xz * 0.3) + seed);
    } else {
        albedo *= 0.5;
    }

    float diff = max(dot(n, u_sun_dir), 0.0);
    float sh = shadow_factor(vec4(v_world, 1.0));
    vec3 hemi = mix(u_ground_ambient, u_sky_ambient, clamp(n.y * 0.5 + 0.5, 0.0, 1.0));
    vec3 lighting = hemi + u_sun_color * diff * sh;
    float ao = mix(0.70, 1.0, smoothstep(0.0, 6.0, v_local.y));
    vec3 color = albedo * lighting * ao + emissive_col * emissive;
    f_color = vec4(fog_color_mix(color, v_world), 1.0);
}
"""

PROP_VS = """
#version 330
in vec3 in_pos;
in vec3 in_norm;
in vec3 i_off;
in vec3 i_dim;
in float i_yaw;
in vec3 i_color;
in vec4 i_meta;
out vec3 v_world;
out vec3 v_norm;
out vec3 v_color;
out vec4 v_meta;
out vec3 v_local;
uniform mat4 u_vp;

void main() {
    float c = cos(i_yaw), s = sin(i_yaw);
    mat3 r = mat3(c, 0.0, -s, 0.0, 1.0, 0.0, s, 0.0, c);
    vec3 lp = in_pos * i_dim;
    vec3 wp = r * lp + i_off;
    v_world = wp;
    v_norm = normalize(r * in_norm);
    v_color = i_color;
    v_meta = i_meta;
    v_local = lp;
    gl_Position = u_vp * vec4(wp, 1.0);
}
"""

PROP_FS = COMMON + """
in vec3 v_world;
in vec3 v_norm;
in vec3 v_color;
in vec4 v_meta;
in vec3 v_local;
out vec4 f_color;

void main() {
    vec3 n = normalize(v_norm);
    float diff = max(dot(n, u_sun_dir), 0.0);
    float sh = shadow_factor(vec4(v_world, 1.0));
    vec3 hemi = mix(u_ground_ambient, u_sky_ambient, clamp(n.y * 0.5 + 0.5, 0.0, 1.0));
    vec3 lighting = hemi + u_sun_color * diff * sh;
    vec3 color = v_color * lighting;
    float emis = v_meta.x;
    if (emis > 0.001) color += v_color * emis;
    if (u_wet > 0.01 && n.y > 0.4 && u_lod > 0.5) color += planar_reflect(v_world, n, 0.5 * u_wet);
    if (u_lod > 1.5) {
        vec3 view = normalize(u_cam_pos - v_world);
        vec3 hv = normalize(view + u_sun_dir);
        color += u_sun_color * pow(max(dot(n, hv), 0.0), 42.0) * 0.22 * sh;
    }
    f_color = vec4(fog_color_mix(color, v_world), 1.0);
}
"""

CHAR_VS = """
#version 330
in vec3 in_pos;
in vec3 in_norm;
in mat4 i_model;
in vec4 i_color;
out vec3 v_world;
out vec3 v_norm;
out vec4 v_color;
uniform mat4 u_vp;

void main() {
    vec4 wp = i_model * vec4(in_pos, 1.0);
    v_world = wp.xyz;
    v_norm = normalize(mat3(i_model) * in_norm);
    v_color = i_color;
    gl_Position = u_vp * wp;
}
"""

CHAR_FS = COMMON + """
in vec3 v_world;
in vec3 v_norm;
in vec4 v_color;
out vec4 f_color;

void main() {
    vec3 n = normalize(v_norm);
    float diff = max(dot(n, u_sun_dir), 0.0);
    float sh = shadow_factor(vec4(v_world, 1.0));
    vec3 hemi = mix(u_ground_ambient, u_sky_ambient, clamp(n.y * 0.5 + 0.5, 0.0, 1.0));
    vec3 color = v_color.rgb * (hemi + u_sun_color * diff * sh);
    color += v_color.rgb * v_color.a;
    f_color = vec4(fog_color_mix(color, v_world), 1.0);
}
"""

DEPTH_VS = """
#version 330
uniform mat4 u_light_vp;
in vec3 in_pos;
in vec3 in_norm;
in vec3 i_off;
in vec3 i_dim;
in float i_yaw;
void main() {
    float c = cos(i_yaw), s = sin(i_yaw);
    mat3 r = mat3(c, 0.0, -s, 0.0, 1.0, 0.0, s, 0.0, c);
    vec3 wp = r * (in_pos * i_dim) + i_off;
    gl_Position = u_light_vp * vec4(wp, 1.0);
}
"""

DEPTH_FS = """
#version 330
void main() {}
"""

GLOW_VS = """
#version 330
in vec3 in_pos;
in vec3 i_off;
in vec2 i_size;
in vec4 i_color;
out vec2 v_uv;
out vec4 v_color;
uniform mat4 u_vp;
void main() {
    vec3 wp = i_off + vec3(in_pos.x * i_size.x, 0.0, in_pos.z * i_size.y);
    v_uv = in_pos.xz + 0.5;
    v_color = i_color;
    gl_Position = u_vp * vec4(wp, 1.0);
}
"""

GLOW_FS = """
#version 330
in vec2 v_uv;
in vec4 v_color;
out vec4 f_color;
void main() {
    float d = length(v_uv - 0.5) * 2.0;
    float a = pow(clamp(1.0 - d, 0.0, 1.0), 2.2);
    f_color = vec4(v_color.rgb, a * v_color.a);
}
"""

ROAD_VS = """
#version 330
in vec3 in_pos;
in vec3 i_off;
in vec3 i_dim;
in float i_yaw;
in vec4 i_info;
out vec3 v_world;
out vec3 v_local;
out vec3 v_dim;
out vec4 v_info;
uniform mat4 u_vp;
void main() {
    float c = cos(i_yaw), s = sin(i_yaw);
    mat3 r = mat3(c, 0.0, -s, 0.0, 1.0, 0.0, s, 0.0, c);
    vec3 lp = vec3(in_pos.x * i_dim.x, 0.0, in_pos.z * i_dim.z);
    vec3 wp = r * lp + i_off;
    v_world = wp;
    v_local = lp;
    v_dim = i_dim;
    v_info = i_info;
    gl_Position = u_vp * vec4(wp, 1.0);
}
"""

ROAD_FS = COMMON + """
in vec3 v_world;
in vec3 v_local;
in vec3 v_dim;
in vec4 v_info;
out vec4 f_color;

void main() {
    float lanes = max(v_info.x, 1.0);
    float across = (v_dim.x > v_dim.z) ? v_local.z : v_local.x;
    float along = (v_dim.x > v_dim.z) ? v_local.x : v_local.z;
    float kind = v_info.y;
    vec3 col;
    if (kind > 2.5) {
        float d = length(v_world.xz);
        float urban = 1.0 - smoothstep(420.0, 1250.0, d);
        float slow = 0.5 + 0.5 * sin(v_world.x * 0.0031) * sin(v_world.z * 0.0027 + 1.3);
        vec3 grass = mix(vec3(0.15, 0.25, 0.11), vec3(0.22, 0.33, 0.15), slow);
        vec3 pave = vec3(0.44, 0.42, 0.40) * (0.94 + 0.06 * slow);
        vec3 col = mix(grass, pave, urban);
        float sh2 = shadow_factor(vec4(v_world, 1.0));
        vec3 lighting2 = u_sky_ambient * 0.8 + u_sun_color * max(u_sun_dir.y, 0.10) * 0.42 * mix(0.32, 1.0, sh2);
        col *= lighting2;
        f_color = vec4(fog_color_mix(col, v_world), 1.0);
        return;
    }
    if (kind > 1.5) {
        col = vec3(0.62, 0.64, 0.66);
        if (fract(along / 0.9) < 0.55) col = vec3(0.72, 0.73, 0.74);
    } else if (kind > 0.5) {
        col = vec3(0.40, 0.40, 0.42);
        vec2 g = abs(fract(v_local.xz / 1.4) - 0.5);
        col *= 0.9 + 0.1 * step(max(g.x, g.y), 0.47);
    } else {
        col = vec3(0.165, 0.17, 0.19);
        float halfw = max(((v_dim.x > v_dim.z) ? v_dim.z : v_dim.x) * 0.5, 0.5);
        float u = abs(across) / halfw;
        float dash = step(0.45, fract(along / 9.0));
        if (u < 0.03 && dash > 0.5) col = vec3(0.95, 0.88, 0.55);
        float lf = abs(fract(u * lanes) - 0.5);
        if (lf < 0.012 && u > 0.08) col = vec3(0.85, 0.87, 0.9);
        if (u > 0.955) col = vec3(0.8, 0.82, 0.85);
        float n = fract(sin(dot(floor(v_local.xz * 2.0), vec2(12.9898, 78.233))) * 43758.5453);
        col *= 0.9 + 0.15 * n;
        if (u_rt > 0.5) col += planar_reflect(v_world, vec3(0, 1, 0), 0.10);
        float wet = u_wet * v_info.w;
        if (wet > 0.01) {
            vec3 refl = planar_reflect(v_world, vec3(0, 1, 0), 0.9);
            col = mix(col, col * 0.5 + refl * 0.9, wet * 0.6);
        }
    }
    float sh = shadow_factor(vec4(v_world, 1.0));
    vec3 lighting = u_sky_ambient * 0.9 + u_sun_color * max(u_sun_dir.y, 0.0) * 0.5 * mix(0.32, 1.0, sh);
    col *= lighting;
    f_color = vec4(fog_color_mix(col, v_world), 1.0);
}
"""

WATER_VS = """
#version 330
in vec3 in_pos;
out vec3 v_world;
uniform mat4 u_vp;
uniform vec3 u_center;
uniform float u_size;
void main() {
    vec3 wp = u_center + vec3(in_pos.x * u_size, 0.0, in_pos.z * u_size);
    v_world = wp;
    gl_Position = u_vp * vec4(wp, 1.0);
}
"""

WATER_FS = COMMON + """
in vec3 v_world;
out vec4 f_color;
void main() {
    vec2 p = v_world.xz;
    float w1 = sin(p.x * 0.55 + u_time * 1.1) * cos(p.y * 0.5 - u_time * 0.9);
    float w2 = sin((p.x + p.y) * 0.22 - u_time * 1.4);
    vec3 n = normalize(vec3(w1 * 0.10 + w2 * 0.05, 1.0, w2 * 0.12 - w1 * 0.04));
    vec3 view = normalize(u_cam_pos - v_world);
    float fres = pow(1.0 - max(dot(view, n), 0.0), 3.0);
    vec3 deep = mix(vec3(0.02, 0.10, 0.14), vec3(0.03, 0.16, 0.22), u_night);
    vec3 sky = mix(u_fog_color, u_sun_color * 0.4 + u_sky_ambient, 0.6);
    vec3 col = mix(deep, sky, 0.25 + 0.7 * fres);
    col += planar_reflect(v_world, n, 0.6);
    col += pow(max(dot(reflect(-u_sun_dir, n), view), 0.0), 60.0) * u_sun_color * 1.5;
    f_color = vec4(fog_color_mix(col, v_world), 1.0);
}
"""

FULLSCREEN_VS = """
#version 330
in vec2 in_pos;
out vec2 v_uv;
void main() { v_uv = in_pos * 0.5 + 0.5; gl_Position = vec4(in_pos, 0.0, 1.0); }
"""

BRIGHT_FS = """
#version 330
in vec2 v_uv;
out vec4 f_color;
uniform sampler2D u_scene;
uniform float u_threshold;
void main() {
    vec3 c = texture(u_scene, v_uv).rgb;
    float l = max(max(c.r, c.g), c.b);
    float k = max(l - u_threshold, 0.0) / max(l, 0.0001);
    f_color = vec4(c * k, 1.0);
}
"""

BLUR_FS = """
#version 330
in vec2 v_uv;
out vec4 f_color;
uniform sampler2D u_tex;
uniform vec2 u_dir;
void main() {
    vec3 sum = vec3(0.0);
    float wsum = 0.0;
    for (int i = -6; i <= 6; i++) {
        float w = exp(-abs(float(i)) * 0.30);
        sum += texture(u_tex, v_uv + u_dir * float(i)).rgb * w;
        wsum += w;
    }
    f_color = vec4(sum / wsum, 1.0);
}
"""

DEPTHVIEW_FS = """
#version 330
in vec2 v_uv;
out vec4 f_color;
uniform sampler2D u_depth;
void main() {
    float d = texture(u_depth, v_uv).r;
    f_color = vec4(vec3(d), 1.0);
}
"""

COMPOSE_FS = """
#version 330
in vec2 v_uv;
out vec4 f_color;
uniform sampler2D u_scene;
uniform sampler2D u_bloom;
uniform float u_bloom_amount;
uniform float u_exposure;
uniform float u_night;
uniform float u_saturation;
uniform float u_time;
uniform vec2 u_res;

vec3 aces(vec3 x) {
    const float a = 2.51, b = 0.03, c = 2.43, d = 0.59, e = 0.14;
    return clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0);
}

void main() {
    vec3 col = texture(u_scene, v_uv).rgb;
    col += texture(u_bloom, v_uv).rgb * u_bloom_amount;
    col *= u_exposure;
    col = aces(col);
    float luma = dot(col, vec3(0.299, 0.587, 0.114));
    col = mix(vec3(luma), col, u_saturation);
    col = mix(col, col * vec3(1.03, 1.0, 1.06), 0.35);
    col = mix(col, col * vec3(1.04, 1.0, 0.96), 0.22 * (1.0 - u_night));
    vec2 q = v_uv - 0.5;
    col *= clamp(1.0 - dot(q, q) * 0.5, 0.0, 1.0);
    float d = fract(sin(dot(v_uv * u_res + u_time, vec2(12.9898, 78.233))) * 43758.5453) / 255.0;
    f_color = vec4(col + d, 1.0);
}
"""

SHAPE_VS = """
#version 330
in vec2 in_pos;
in vec4 i_rect;
in vec4 i_color;
in vec2 i_rad;
in float i_rot;
out vec2 v_uv;
out vec4 v_color;
out vec2 v_rad;
out vec2 v_size;
uniform vec2 u_res;
uniform vec2 u_off;
void main() {
    vec2 p = in_pos * 0.5 + 0.5;
    v_uv = p;
    v_color = i_color;
    v_rad = i_rad;
    v_size = i_rect.zw;
    vec2 local = p * i_rect.zw - i_rect.zw * 0.5;
    float ca = cos(i_rot), sa = sin(i_rot);
    local = vec2(local.x * ca - local.y * sa, local.x * sa + local.y * ca);
    vec2 screen = i_rect.xy + i_rect.zw * 0.5 + local + u_off;
    vec2 ndc = vec2(screen.x / u_res.x * 2.0 - 1.0, 1.0 - screen.y / u_res.y * 2.0);
    gl_Position = vec4(ndc, 0.0, 1.0);
}
"""

SHAPE_FS = """
#version 330
in vec2 v_uv;
in vec4 v_color;
in vec2 v_rad;
in vec2 v_size;
out vec4 f_color;
void main() {
    float r = min(v_rad.x, min(v_size.x, v_size.y) * 0.5);
    if (r > 0.5) {
        vec2 q = abs(v_uv - 0.5) * v_size - vec2(v_size.x, v_size.y) * 0.5 + vec2(r);
        float d = length(max(q, 0.0)) - r;
        float alpha = 1.0 - smoothstep(-1.0, 1.0, d);
        if (alpha <= 0.004) discard;
        f_color = vec4(v_color.rgb, v_color.a * alpha);
    } else {
        f_color = v_color;
    }
}
"""

TEXT_VS = """
#version 330
in vec2 in_pos;
in vec4 i_rect;
in vec4 i_uv;
in vec4 i_color;
out vec2 v_uv;
out vec4 v_color;
uniform vec2 u_res;
uniform vec2 u_off;
void main() {
    v_uv = mix(i_uv.xy, i_uv.zw, in_pos * 0.5 + 0.5);
    v_color = i_color;
    vec2 screen = i_rect.xy + u_off + (in_pos * 0.5 + 0.5) * i_rect.zw;
    vec2 ndc = vec2(screen.x / u_res.x * 2.0 - 1.0, 1.0 - screen.y / u_res.y * 2.0);
    gl_Position = vec4(ndc, 0.0, 1.0);
}
"""

TEXT_FS = """
#version 330
in vec2 v_uv;
in vec4 v_color;
out vec4 f_color;
uniform sampler2D u_atlas;
void main() {
    float a = texture(u_atlas, v_uv).r;
    if (a < 0.004) discard;
    f_color = vec4(v_color.rgb, v_color.a * a);
}
"""


class Camera:
    def __init__(self, width, height):
        self.pos = np.array([0, 10, -20], F32)
        self.target = np.array([0, 2, 0], F32)
        self.up = np.array([0, 1, 0], F32)
        self.fov = 66.0
        self.near = 0.12
        self.far = 6000.0
        self.width = width
        self.height = height
        self.view = np.eye(4, dtype=F32)
        self.proj = np.eye(4, dtype=F32)
        self.vp = np.eye(4, dtype=F32)
        self.inv_vp = np.eye(4, dtype=F32)
        self.planes = []

    def update(self):
        self.view = mx.look_at(self.pos, self.target, self.up)
        self.proj = mx.perspective(self.fov, max(self.width, 1) / max(self.height, 1), self.near, self.far)
        self.vp = (self.proj @ self.view).astype(F32)
        try:
            self.inv_vp = np.linalg.inv(self.vp).astype(F32)
        except np.linalg.LinAlgError:
            self.inv_vp = np.eye(4, dtype=F32)
        self.planes = mx.frustum_planes(self.vp)


class ChunkMesh:
    __slots__ = ("key", "vaos", "shadow_vaos", "center", "radius", "built", "visible", "dirty")

    def __init__(self, key):
        self.key = key
        self.vaos = {}
        self.shadow_vaos = {}
        self.center = np.zeros(3, F32)
        self.radius = 0.0
        self.built = False
        self.visible = False
        self.dirty = False


class Gfx:
    def __init__(self, ctx, width, height):
        self.ctx = ctx
        self.width = width
        self.height = height
        self.programs = {}
        self._build_programs()
        self._build_geometry()
        self.render_scale = 1.0
        self.quality = "medium"
        self.fog_density = 0.01
        self.sun_dir = mx.normalize((0.45, 0.62, 0.35))
        self.sun_color = np.array([1.0, 0.93, 0.8], F32)
        self.sky_ambient = np.array([0.34, 0.42, 0.55], F32)
        self.ground_ambient = np.array([0.12, 0.11, 0.10], F32)
        self.fog_color = np.array([0.62, 0.75, 0.9], F32)
        self.zenith = np.array([0.19, 0.40, 0.78], F32)
        self.horizon = np.array([0.72, 0.83, 0.92], F32)
        self.sunset_col = np.array([1.0, 0.56, 0.30], F32)
        self.sunset_amount = 0.0
        self.cloud = 0.5
        self.night = 0.0
        self.has_shadow = False
        self.rt = False
        self.wet = 0.0
        self.bloom = True
        self.time = 0.0
        self.lod = 1.0
        self.density = 1.0
        self.shadow_size = 2048
        self._targets(width, height)
        self._setup_shadow()

    # ------------------------------------------------------------------ setup
    def _prog(self, name, vs, fs):
        self.programs[name] = self.ctx.program(vertex_shader=vs, fragment_shader=fs)

    def _build_programs(self):
        self._prog("city", CITY_VS, CITY_FS)
        self._prog("prop", PROP_VS, PROP_FS)
        self._prog("char", CHAR_VS, CHAR_FS)
        self._prog("depth", DEPTH_VS, DEPTH_FS)
        self._prog("glow", GLOW_VS, GLOW_FS)
        self._prog("road", ROAD_VS, ROAD_FS)
        self._prog("water", WATER_VS, WATER_FS)
        self._prog("sky", FULLSCREEN_VS, SKY_FS)
        self._prog("bright", FULLSCREEN_VS, BRIGHT_FS)
        self._prog("blur", FULLSCREEN_VS, BLUR_FS)
        self._prog("compose", FULLSCREEN_VS, COMPOSE_FS)
        self._prog("depthview", FULLSCREEN_VS, DEPTHVIEW_FS)
        self._prog("shape", SHAPE_VS, SHAPE_FS)
        self._prog("text", TEXT_VS, TEXT_FS)

    def _build_geometry(self):
        self.geo = {
            "cube": self.ctx.buffer(_cube().tobytes()),
            "cube_center": self.ctx.buffer(_cube(centered=True).tobytes()),
            "quad": self.ctx.buffer(_quad().tobytes()),
            "plane": self.ctx.buffer(_plane().tobytes()),
            "cyl": self.ctx.buffer(_cylinder(10).tobytes()),
            "cone": self.ctx.buffer(_cone(10).tobytes()),
            "grid": self.ctx.buffer(_grid_plane(32).tobytes()),
        }
        self.fs_quad = self.ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], dtype="f4").tobytes())
        self.ui_quad = self.ctx.buffer(np.array(
            [-1, -1, 1, -1, 1, 1, -1, -1, 1, 1, -1, 1], dtype="f4").tobytes())
        self.geo_verts = {"cube": 36, "cube_center": 36, "quad": 6, "plane": 6, "cyl": 60, "cone": 30, "grid": 32 * 32 * 6}

    def draw_inst(self, vao, geom, count, mode=None):
        vao.render(moderngl.TRIANGLES, vertices=self.geo_verts.get(geom, 36), instances=count)

    def _targets(self, w, h):
        ctx = self.ctx
        sw, sh = max(1, int(w * self.render_scale)), max(1, int(h * self.render_scale))
        max_dim = 3200
        if max(sw, sh) > max_dim:
            f = max_dim / float(max(sw, sh))
            sw, sh = max(1, int(sw * f)), max(1, int(sh * f))
        self.scene_size = (sw, sh)
        self.scene_tex = ctx.texture((sw, sh), 4, dtype="f1")
        self.scene_tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.scene_tex.repeat_x = False
        self.scene_tex.repeat_y = False
        self.scene_depth = ctx.depth_texture((sw, sh))
        self.scene_fbo = ctx.framebuffer(color_attachments=[self.scene_tex], depth_attachment=self.scene_depth)
        bw, bh = max(1, sw // 2), max(1, sh // 2)
        self.bloom_tex = [ctx.texture((bw, bh), 4, dtype="f1") for _ in range(2)]
        for t in self.bloom_tex:
            t.filter = (moderngl.LINEAR, moderngl.LINEAR)
            t.repeat_x = False
            t.repeat_y = False
        self.bloom_fbo = [ctx.framebuffer(color_attachments=[t]) for t in self.bloom_tex]

    def _setup_shadow(self):
        ctx = self.ctx
        self.shadow_tex = ctx.depth_texture((self.shadow_size, self.shadow_size))
        self.shadow_tex.filter = (moderngl.NEAREST, moderngl.NEAREST)
        self.shadow_tex.repeat_x = False
        self.shadow_tex.repeat_y = False
        self.shadow_fbo = ctx.framebuffer(depth_attachment=self.shadow_tex)
        self.shadow_mat = np.eye(4, dtype=F32)

    def set_shadow_size(self, size):
        size = int(size)
        if size == self.shadow_size:
            return
        self.shadow_size = size
        try:
            self.shadow_tex.release()
            self.shadow_fbo.release()
        except Exception:
            pass
        self._setup_shadow()

    def set_pixelated(self, on):
        try:
            _f = moderngl.NEAREST if on else moderngl.LINEAR
            if getattr(self, "scene_tex", None) is not None:
                self.scene_tex.filter = (_f, _f)
            if getattr(self, "refl_tex", None) is not None:
                self.refl_tex.filter = (_f, _f)
        except Exception:
            pass

    def set_render_scale(self, scale):
        scale = max(0.35, min(1.5, float(scale)))
        if abs(scale - self.render_scale) < 1e-3:
            return
        self.render_scale = scale
        self._targets(self.width, self.height)

    def resize(self, w, h):
        if w == self.width and h == self.height:
            return
        self.width, self.height = w, h
        self._targets(w, h)
        self._release_reflection()

    def _release_reflection(self):
        if getattr(self, "refl_fbo", None) is not None:
            self.refl_fbo.release()
            self.refl_tex.release()
            self.refl_depth.release()
        self.refl_fbo = self.refl_tex = self.refl_depth = None

    def ensure_reflection(self):
        if getattr(self, "refl_fbo", None) is not None:
            return
        ctx = self.ctx
        w, h = max(64, self.scene_size[0] // 2), max(64, self.scene_size[1] // 2)
        self.refl_tex = ctx.texture((w, h), 4, dtype="f1")
        self.refl_tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.refl_tex.repeat_x = False
        self.refl_tex.repeat_y = False
        self.refl_depth = ctx.depth_texture((w, h))
        self.refl_fbo = ctx.framebuffer(color_attachments=[self.refl_tex], depth_attachment=self.refl_depth)

    # ------------------------------------------------------------------ uniforms
    def _common(self, prog, cam):
        p = prog
        vals = {
            "u_sun_dir": tuple(self.sun_dir), "u_sun_color": tuple(self.sun_color),
            "u_sky_ambient": tuple(self.sky_ambient), "u_ground_ambient": tuple(self.ground_ambient),
            "u_cam_pos": tuple(cam.pos), "u_fog_color": tuple(self.fog_color),
            "u_fog_density": self.fog_density, "u_night": self.night, "u_time": self.time,
            "u_rt": 1.0 if self.rt else 0.0, "u_has_shadow": 1.0 if self.has_shadow else 0.0,
            "u_screen": (float(self.scene_size[0]), float(self.scene_size[1])), "u_wet": self.wet,
            "u_lod": float(self.lod),
        }
        for k, v in vals.items():
            if k in p:
                p[k].value = v
        if "u_shadow_mat" in p:
            p["u_shadow_mat"].write(self.shadow_mat.astype("f4").tobytes(order="F"))
        if "u_shadow_map" in p:
            p["u_shadow_map"].value = 0
        if "u_reflection" in p:
            p["u_reflection"].value = 1
        if "u_vp" in p:
            p["u_vp"].write(cam.vp.astype("f4").tobytes(order="F"))

    # ------------------------------------------------------------------ VAOs
    def make_vao(self, prog_name, geometry, inst_bytes=None, count=0,
                 inst_fmt=None, inst_attrs=None, geom_fmt="3f 3f", geom_attrs=("in_pos", "in_norm")):
        prog = self.programs[prog_name]
        buf = self.geo[geometry]
        comps = [(buf, geom_fmt, *geom_attrs)]
        ibo = None
        if inst_bytes is not None and count:
            ibo = self.ctx.buffer(inst_bytes)
            if "/i" not in inst_fmt:
                inst_fmt = inst_fmt + "/i"
            comps.append((ibo, inst_fmt, *inst_attrs))
        vao = self.ctx.vertex_array(prog, comps)
        return vao, ibo, count

    def make_char_vao(self, inst_bytes, count):
        prog = self.programs["char"]
        ibo = self.ctx.buffer(inst_bytes)
        vao = self.ctx.vertex_array(prog, [
            (self.geo["cube_center"], "3f 3f", "in_pos", "in_norm"),
            (ibo, "16f 4f/i", "i_model", "i_color"),
        ])
        return vao, ibo, count

    def release(self, *objs):
        for o in objs:
            try:
                o.release()
            except Exception:
                pass

    # ------------------------------------------------------------------ shadow
    def shadow_begin(self, center, radius):
        ctx = self.ctx
        d = mx.normalize(self.sun_dir)
        eye = np.asarray(center, F32) + d * (radius * 2.2)
        view = mx.look_at(eye, center, (0, 1, 0))
        proj = mx.ortho(-radius, radius, -radius, radius, 1.0, radius * 4.5)
        self.shadow_mat = (proj @ view).astype(F32)
        self.shadow_fbo.use()
        ctx.viewport = (0, 0, self.shadow_size, self.shadow_size)
        ctx.clear(depth=1.0)
        ctx.enable(moderngl.DEPTH_TEST)
        ctx.enable(moderngl.CULL_FACE)
        ctx.cull_face = "back"

    def shadow_draw(self, vao):
        prog = self.programs["depth"]
        prog["u_light_vp"].write(self.shadow_mat.astype("f4").tobytes(order="F"))
        vao.render(moderngl.TRIANGLES)

    # ------------------------------------------------------------------ scene
    def bind_scene(self):
        self.scene_fbo.use()
        self.ctx.viewport = (0, 0, self.scene_size[0], self.scene_size[1])
        self.ctx.clear(0.0, 0.0, 0.0, 1.0, depth=1.0)
        self.ctx.enable(moderngl.DEPTH_TEST)
        self.ctx.depth_func = "<"
        self.ctx.enable(moderngl.CULL_FACE)
        self.ctx.cull_face = "back"
        self.ctx.disable(moderngl.BLEND)

    def draw_sky(self, cam):
        ctx = self.ctx
        prog = self.programs["sky"]
        if getattr(self, "_sky_vao", None) is None:
            self._sky_vao = ctx.vertex_array(prog, [(self.fs_quad, "2f", "in_pos")])
        ctx.disable(moderngl.DEPTH_TEST)
        ctx.disable(moderngl.CULL_FACE)
        prog["u_sun_dir"].value = tuple(self.sun_dir)
        prog["u_sun_color"].value = tuple(self.sun_color)
        prog["u_night"].value = self.night
        prog["u_time"].value = self.time
        prog["u_zenith"].value = tuple(self.zenith)
        prog["u_horizon"].value = tuple(self.horizon)
        prog["u_sunset"].value = tuple(self.sunset_col)
        prog["u_sunset_amount"].value = self.sunset_amount
        prog["u_cloud"].value = self.cloud
        prog["u_cam_pos"].value = tuple(cam.pos)
        prog["u_inv_vp"].write(cam.inv_vp.astype("f4").tobytes(order="F"))
        self._sky_vao.render(moderngl.TRIANGLES)
        ctx.enable(moderngl.DEPTH_TEST)

    def draw_ground(self):
        ctx = self.ctx
        prog = self.programs["road"]
        if getattr(self, "_ground_vao", None) is None:
            inst = np.zeros(1, dtype=[("off", "f4", 3), ("dim", "f4", 3), ("yaw", "f4", 1), ("info", "f4", 4)])
            inst["off"] = (0.0, -0.06, 0.0)
            inst["dim"] = (6200.0, 1.0, 6200.0)
            inst["info"] = (1, 3.0, 0, 0)
            ib = ctx.buffer(inst.tobytes())
            self._ground_ibo = ib
            self._ground_vao = ctx.vertex_array(prog, [
                (self.geo["grid"], "3f", "in_pos"),
                (ib, "3f 3f 1f 4f/i", "i_off", "i_dim", "i_yaw", "i_info"),
            ])
        self._common(prog, self._last_cam)
        self._ground_vao.render(moderngl.TRIANGLES, vertices=self.geo_verts["grid"], instances=1)

    # ------------------------------------------------------------------ post
    def render_post(self, exposure=1.0, saturation=1.02):
        ctx = self.ctx
        if getattr(self, "_fs_vaos", None) is None:
            self._fs_vaos = {}
            for name in ("bright", "blur", "compose"):
                self._fs_vaos[name] = ctx.vertex_array(self.programs[name], [(self.fs_quad, "2f", "in_pos")])
        ctx.disable(moderngl.DEPTH_TEST)
        ctx.disable(moderngl.CULL_FACE)
        ctx.disable(moderngl.BLEND)
        bloom_tex = self.bloom_tex[0]
        if self.bloom:
            bright = self.programs["bright"]
            self.bloom_fbo[0].use()
            ctx.viewport = (0, 0, self.bloom_tex[0].size[0], self.bloom_tex[0].size[1])
            self.scene_tex.use(0)
            bright["u_scene"].value = 0
            bright["u_threshold"].value = 0.8
            self._fs_vaos["bright"].render(moderngl.TRIANGLES)
            blur = self.programs["blur"]
            for src, dst, dx, dy in ((0, 1, 1.0, 0.0), (1, 0, 0.0, 1.0), (0, 1, 1.6, 0.0), (1, 0, 0.0, 1.6)):
                self.bloom_fbo[dst].use()
                self.bloom_tex[src].use(0)
                blur["u_tex"].value = 0
                blur["u_dir"].value = (dx / self.bloom_tex[0].size[0], dy / self.bloom_tex[0].size[1])
                self._fs_vaos["blur"].render(moderngl.TRIANGLES)
        ctx.screen.use()
        ctx.viewport = (0, 0, self.width, self.height)
        compose = self.programs["compose"]
        self.scene_tex.use(0)
        bloom_tex.use(1)
        compose["u_scene"].value = 0
        compose["u_bloom"].value = 1
        compose["u_bloom_amount"].value = 0.95 if self.bloom else 0.0
        compose["u_exposure"].value = exposure
        compose["u_night"].value = self.night
        compose["u_saturation"].value = saturation
        compose["u_time"].value = self.time
        compose["u_res"].value = (float(self.width), float(self.height))
        self._fs_vaos["compose"].render(moderngl.TRIANGLES)

    def screenshot(self):
        ctx = self.ctx
        ctx.screen.use()
        data = ctx.screen.read(components=3, alignment=1)
        return data
