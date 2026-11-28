import pathlib
p = pathlib.Path("tools/probe_render.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            geom = key if key != "city" else "cube"''','''            geom = {"city": "cube", "prop_cube": "cube", "prop_cyl": "cyl", "prop_cone": "cone", "road": "quad", "glow": "quad"}[key]''')
p.write_text(s, encoding="utf-8")
print("ok")
