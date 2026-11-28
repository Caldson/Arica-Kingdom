import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    float a = pow(clamp(1.0 - d, 0.0, 1.0), 2.2);
    f_color = vec4(v_color.rgb, a * v_color.a);''','''    float a = pow(clamp(1.0 - d, 0.0, 1.0), 2.2);
    f_color = vec4(1.0, 0.0, 1.0, 1.0);''')
p.write_text(s, encoding="utf-8")
print("ok")
