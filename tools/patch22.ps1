import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        vec3 lighting2 = u_sky_ambient * 0.85 + u_sun_color * max(u_sun_dir.y, 0.10) * 0.45;
        col *= lighting2;
        f_color = vec4(fog_color_mix(col, v_world), 1.0);
        return;''','''        vec3 lighting2 = u_sky_ambient * 0.85 + u_sun_color * max(u_sun_dir.y, 0.10) * 0.45;
        col *= lighting2;
        col = vec3(fract(v_world.x * 0.01), fract(v_world.z * 0.01), 0.25);
        f_color = vec4(col, 1.0);
        return;''')
p.write_text(s, encoding="utf-8")
print("ok")
