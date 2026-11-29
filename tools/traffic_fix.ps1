import pathlib
p = pathlib.Path("src/arica/traffic.py")
s = p.read_text(encoding="utf-8")
s = s.replace("from .mathx import sc, tx, ry", "from .mathx import rotate_y as ry, scale as sc, translate as tx")
p.write_text(s, encoding="utf-8")
print("ok")
