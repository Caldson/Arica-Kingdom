import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''float shadow_factor(vec4 world) {
    if (u_has_shadow < 0.5) return 1.0;''','''float shadow_factor(vec4 world) {
    if (u_has_shadow < 0.5) return 1.0;
    return 0.35;''')
p.write_text(s, encoding="utf-8")
print("ok")
