import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        col = vec3(urban, length(v_world.xz) / 1200.0, 0.1);
        f_color = vec4(col, 1.0);''','''        col = vec3(0.30, 0.32, 0.30);
        f_color = vec4(col, 1.0);''')
p.write_text(s, encoding="utf-8")
print("ok")
