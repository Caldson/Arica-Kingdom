import pathlib
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    def _road_sidewalk(self, b, a, e, coord, width, horizontal):
        half = width * 0.5''','''    def _road_sidewalk(self, b, a, e, coord, width, horizontal):
        if True:
            return
        half = width * 0.5''')
p.write_text(s, encoding="utf-8")
print("ok")
