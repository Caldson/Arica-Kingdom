import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        col = vec3(fract(v_world.x * 0.01), fract(v_world.z * 0.01), 0.25);
        f_color = vec4(col, 1.0);''','''        col = vec3(1.0, 0.0, 1.0);
        f_color = vec4(col, 1.0);''')
p.write_text(s, encoding="utf-8")
print("ok")
