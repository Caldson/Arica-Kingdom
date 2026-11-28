import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")

# grid plane geometry helper
s = s.replace('''def _cylinder(seg=10):''','''def _grid_plane(seg=32):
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


def _cylinder(seg=10):''')

s = s.replace('''            "cone": self.ctx.buffer(_cone(10).tobytes()),
        }''','''            "cone": self.ctx.buffer(_cone(10).tobytes()),
            "grid": self.ctx.buffer(_grid_plane(32).tobytes()),
        }''')
s = s.replace('''        self.geo_verts = {"cube": 36, "cube_center": 36, "quad": 6, "plane": 6, "cyl": 60, "cone": 30}''',
'''        self.geo_verts = {"cube": 36, "cube_center": 36, "quad": 6, "plane": 6, "cyl": 60, "cone": 30, "grid": 32 * 32 * 6}''')
s = s.replace('''            inst["dim"] = (12400.0, 1.0, 12400.0)''','''            inst["dim"] = (6200.0, 1.0, 6200.0)''')
s = s.replace('''            self._ground_vao = ctx.vertex_array(prog, [
                (self.geo["quad"], "3f", "in_pos"),
                (ib, "3f 3f 1f 4f/i", "i_off", "i_dim", "i_yaw", "i_info"),
            ])''','''            self._ground_vao = ctx.vertex_array(prog, [
                (self.geo["grid"], "3f", "in_pos"),
                (ib, "3f 3f 1f 4f/i", "i_off", "i_dim", "i_yaw", "i_info"),
            ])''')
s = s.replace('''        self._ground_vao.render(moderngl.TRIANGLES)''','''        self._ground_vao.render(moderngl.TRIANGLES, vertices=self.geo_verts["grid"], instances=1)''')

# terrain shading rewrite
old = '''    if (kind > 2.5) {
        float d = length(v_world.xz);
        float urban = 1.0 - smoothstep(450.0, 1000.0, d);
        float n = fract(sin(dot(floor(v_world.xz * 0.12), vec2(12.9898, 78.233))) * 43758.5453);
        vec3 grass = mix(vec3(0.17, 0.30, 0.13), vec3(0.26, 0.43, 0.19), n);
        vec3 pave = vec3(0.33, 0.32, 0.30) * (0.85 + 0.25 * n);
        col = mix(grass, pave, urban * 0.82);
        float lighting2 = max(u_sun_dir.y, 0.15);
        col *= u_sky_ambient * 0.9 + u_sun_color * lighting2 * 0.45;
        f_color = vec4(fog_color_mix(col, v_world), 1.0);
        return;
    }'''
new = '''    if (kind > 2.5) {
        float d = length(v_world.xz);
        float urban = 1.0 - smoothstep(420.0, 1150.0, d);
        float n1 = fract(sin(dot(floor(v_world.xz * 0.05), vec2(12.9898, 78.233))) * 43758.5453);
        vec3 grass = mix(vec3(0.19, 0.30, 0.15), vec3(0.28, 0.40, 0.19), n1);
        vec3 pave = vec3(0.30, 0.295, 0.28) * (0.88 + 0.18 * n1);
        col = mix(grass, pave, urban * 0.85);
        vec3 lighting2 = u_sky_ambient * 0.85 + u_sun_color * max(u_sun_dir.y, 0.10) * 0.45;
        col *= lighting2;
        f_color = vec4(fog_color_mix(col, v_world), 1.0);
        return;
    }'''
s = s.replace(old, new)
p.write_text(s, encoding="utf-8")

# fog tweaks
p = pathlib.Path("src/arica/config.py")
s = p.read_text(encoding="utf-8")
s = s.replace('"fog_density": 0.028,', '"fog_density": 0.024,')
s = s.replace('"fog_density": 0.011,', '"fog_density": 0.0062,')
s = s.replace('"fog_density": 0.0035,', '"fog_density": 0.00125,')
p.write_text(s, encoding="utf-8")
print("ok")
