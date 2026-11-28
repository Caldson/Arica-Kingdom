import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")

old_wall = '''    if (wall) {
        float u = abs(n.x) > 0.6 ? v_local.z : v_local.x;
        float v = v_local.y;
        float gw = 2.55, gh = 3.45;'''
new_wall = '''    if (wall) {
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
        } else {'''
assert old_wall in s
s = s.replace(old_wall, new_wall)

old_tail = '''        } else if (window > 0.5) {
            albedo = mix(glass, vec3(0.07, 0.09, 0.12), 0.30);
            if (is_lit > 0.5) {
                emissive_col += warm * (0.30 + 0.22 * hash21(cell * 9.1 + seed));
                emissive += 1.0;
            }
        }
    } else if (n.y > 0.5) {'''
new_tail = '''        } else if (window > 0.5) {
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
    } else if (n.y > 0.5) {'''
assert old_tail in s
s = s.replace(old_tail, new_tail)

# prop: low skips wet reflection, high adds specular
s = s.replace('''    if (u_wet > 0.01 && n.y > 0.4) color += planar_reflect(v_world, n, 0.5 * u_wet);''','''    if (u_wet > 0.01 && n.y > 0.4 && u_lod > 0.5) color += planar_reflect(v_world, n, 0.5 * u_wet);
    if (u_lod > 1.5) {
        vec3 view = normalize(u_cam_pos - v_world);
        vec3 hv = normalize(view + u_sun_dir);
        color += u_sun_color * pow(max(dot(n, hv), 0.0), 42.0) * 0.22 * sh;
    }''')
p.write_text(s, encoding="utf-8")
print("ok")
