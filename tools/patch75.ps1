import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('vec3 pave = vec3(0.44, 0.42, 0.40) * (0.94 + 0.06 * slow);',
              'vec3 pave = vec3(0.9, 0.1, 0.1);')
p.write_text(s, encoding="utf-8")
print("ok")
