import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        vec3 col = vec3(0.9, 0.9, 0.0);
        f_color = vec4(col, 1.0);
        return;''','''        vec3 col = mix(grass, pave, urban);
        vec3 lighting2 = u_sky_ambient * 0.8 + u_sun_color * max(u_sun_dir.y, 0.10) * 0.42;
        col *= lighting2;
        f_color = vec4(fog_color_mix(col, v_world), 1.0);
        return;''')
s = s.replace('''    if (kind > 1.5) {
        col = vec3(0.0, 0.0, 0.9);
        f_color = vec4(col, 1.0);
        return;
        col = vec3(0.62, 0.64, 0.66);''','''    if (kind > 1.5) {
        col = vec3(0.62, 0.64, 0.66);''')
s = s.replace('''    } else if (kind > 0.5) {
        f_color = vec4(0.0, 0.85, 0.0, 1.0);
        return;
        col = vec3(0.40, 0.40, 0.42);''','''    } else if (kind > 0.5) {
        col = vec3(0.40, 0.40, 0.42);''')
s = s.replace('''    } else {
        f_color = vec4(0.85, 0.0, 0.0, 1.0);
        return;
        col = vec3(0.115, 0.12, 0.135);''','''    } else {
        col = vec3(0.115, 0.12, 0.135);''')
p.write_text(s, encoding="utf-8")
print("ok")
