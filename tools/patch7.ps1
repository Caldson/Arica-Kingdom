import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace("COMMON + \"\"\"\n#version 330", "COMMON + \"\"\"")
start = s.find("def _with_common(body: str) -> str:")
end = s.find("class Camera:")
if start != -1:
    s = s[:start] + s[end:]
p.write_text(s, encoding="utf-8")
print("ok")
