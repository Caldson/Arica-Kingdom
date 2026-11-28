import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''float shadow_factor(vec4 world) {
    if (u_has_shadow < 0.5) return 1.0;
    return 0.35;''','''float shadow_factor(vec4 world) {
    if (u_has_shadow < 0.5) return 1.0;''')
s = s.replace('vec3 pave = vec3(0.29, 0.285, 0.275) * (0.94 + 0.06 * slow);',
              'vec3 pave = vec3(0.44, 0.42, 0.40) * (0.94 + 0.06 * slow);')
s = s.replace('        col = vec3(0.115, 0.12, 0.135);', '        col = vec3(0.165, 0.17, 0.19);')
p.write_text(s, encoding="utf-8")
print("ok")
