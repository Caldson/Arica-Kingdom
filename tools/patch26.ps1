import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        col = vec3(0.30, 0.32, 0.30);
        f_color = vec4(col, 1.0);''','''        col = vec3(0.30, 0.32, 0.30);
        f_color = vec4(fog_color_mix(col, v_world), 1.0);''')
p.write_text(s, encoding="utf-8")
print("ok")
