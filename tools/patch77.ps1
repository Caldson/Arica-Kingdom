import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        float u = abs(across) * 2.0;''','''        float halfw = max(((v_dim.x > v_dim.z) ? v_dim.z : v_dim.x) * 0.5, 0.5);
        float u = abs(across) / halfw;''')
s = s.replace('vec3 pave = vec3(0.9, 0.1, 0.1);', 'vec3 pave = vec3(0.44, 0.42, 0.40) * (0.94 + 0.06 * slow);')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    def _road_sidewalk(self, b, a, e, coord, width, horizontal):
        if True:
            return
        half = width * 0.5''','''    def _road_sidewalk(self, b, a, e, coord, width, horizontal):
        half = width * 0.5''')
p.write_text(s, encoding="utf-8")
print("ok")
