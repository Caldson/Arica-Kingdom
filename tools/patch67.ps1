import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        vec3 col = mix(grass, pave, urban);
        vec3 lighting2 = u_sky_ambient * 0.8 + u_sun_color * max(u_sun_dir.y, 0.10) * 0.42;
        col *= lighting2;''','''        vec3 col = mix(grass, pave, urban);
        float sh2 = shadow_factor(vec4(v_world, 1.0));
        vec3 lighting2 = u_sky_ambient * 0.8 + u_sun_color * max(u_sun_dir.y, 0.10) * 0.42 * mix(0.32, 1.0, sh2);
        col *= lighting2;''')
s = s.replace('''    vec3 lighting = u_sky_ambient * 0.9 + u_sun_color * max(u_sun_dir.y, 0.0) * 0.5;
    col *= lighting;
    f_color = vec4(fog_color_mix(col, v_world), 1.0);''','''    float sh = shadow_factor(vec4(v_world, 1.0));
    vec3 lighting = u_sky_ambient * 0.9 + u_sun_color * max(u_sun_dir.y, 0.0) * 0.5 * mix(0.32, 1.0, sh);
    col *= lighting;
    f_color = vec4(fog_color_mix(col, v_world), 1.0);''')
p.write_text(s, encoding="utf-8")
print("ok")
