import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
start = s.index("    if (kind > 2.5) {")
end = s.index("    if (kind > 1.5) {")
new = '''    if (kind > 2.5) {
        float d = length(v_world.xz);
        float urban = 1.0 - smoothstep(420.0, 1250.0, d);
        float slow = 0.5 + 0.5 * sin(v_world.x * 0.0031) * sin(v_world.z * 0.0027 + 1.3);
        vec3 grass = mix(vec3(0.15, 0.25, 0.11), vec3(0.22, 0.33, 0.15), slow);
        vec3 pave = vec3(0.29, 0.285, 0.275) * (0.94 + 0.06 * slow);
        vec3 col = mix(grass, pave, urban);
        vec3 lighting2 = u_sky_ambient * 0.8 + u_sun_color * max(u_sun_dir.y, 0.10) * 0.42;
        col *= lighting2;
        f_color = vec4(fog_color_mix(col, v_world), 1.0);
        return;
    }
'''
s = s[:start] + new + s[end:]
p.write_text(s, encoding="utf-8")
print("ok")
