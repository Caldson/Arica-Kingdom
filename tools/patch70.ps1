import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''COMPOSE_FS = """''','''DEPTHVIEW_FS = """
#version 330
in vec2 v_uv;
out vec4 f_color;
uniform sampler2D u_depth;
void main() {
    float d = texture(u_depth, v_uv).r;
    f_color = vec4(vec3(d), 1.0);
}
"""

COMPOSE_FS = """''')
s = s.replace('''        self._prog("compose", FULLSCREEN_VS, COMPOSE_FS)''','''        self._prog("compose", FULLSCREEN_VS, COMPOSE_FS)
        self._prog("depthview", FULLSCREEN_VS, DEPTHVIEW_FS)''')
s = s.replace('''        self.shadow_tex.filter = (moderngl.LINEAR, moderngl.LINEAR)''','''        self.shadow_tex.filter = (moderngl.NEAREST, moderngl.NEAREST)''')
p.write_text(s, encoding="utf-8")

p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        g.render_post(self.exposure, 1.03)''','''        g.render_post(self.exposure, 1.03)
        if CLI.get("debug_shadow") and g.has_shadow:
            self.ctx.disable(moderngl.DEPTH_TEST)
            vao = self.gfx._fs_vaos["compose"]
            prog = g.programs["depthview"]
            if "u_depth" in prog:
                prog["u_depth"].value = 0
            g.shadow_tex.use(0)
            self.ctx.viewport = (0, 0, 300, 300)
            vao.render(moderngl.TRIANGLES, vertices=3)
            self.ctx.viewport = (0, 0, g.width, g.height)''')
p.write_text(s, encoding="utf-8")

p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
s = s.replace('    parser.add_argument("--debug-text", action="store_true")', '    parser.add_argument("--debug-text", action="store_true")\n    parser.add_argument("--debug-shadow", action="store_true")')
s = s.replace('    app.CLI["debug_text"] = args.debug_text', '    app.CLI["debug_text"] = args.debug_text\n    app.CLI["debug_shadow"] = args.debug_shadow')
p.write_text(s, encoding="utf-8")
print("ok")
