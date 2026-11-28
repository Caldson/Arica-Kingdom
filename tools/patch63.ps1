import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    f_color = vec4(1.0, 0.0, 1.0, 1.0);''','''    f_color = vec4(v_color.rgb, a * v_color.a);''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
s = s.replace('b.glow_i(x + ax * 1.8, 0.19, z + az * 1.8, 16.0, 16.0, (1.0, 0.78, 0.46), 1.0)',
              'b.glow_i(x + ax * 1.8, 0.19, z + az * 1.8, 20.0, 20.0, (1.0, 0.78, 0.46), 3.0)')
p.write_text(s, encoding="utf-8")
print("ok")
