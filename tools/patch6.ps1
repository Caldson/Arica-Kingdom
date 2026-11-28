import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('COMMON = """\nuniform vec3 u_sun_dir;', 'COMMON = """\n#version 330\nuniform vec3 u_sun_dir;')
marker = 'class Camera:'
inject = '''def _with_common(body: str) -> str:
    body = body.replace("#version 330", "", 1)
    return COMMON + body


CITY_FS = _with_common(CITY_FS)
PROP_FS = _with_common(PROP_FS)
CHAR_FS = _with_common(CHAR_FS)
ROAD_FS = _with_common(ROAD_FS)
WATER_FS = _with_common(WATER_FS)


'''
s = s.replace(marker, inject + marker)
p.write_text(s, encoding="utf-8")
print("patched shaders")
