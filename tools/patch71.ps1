import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if CLI.get("debug_shadow") and g.has_shadow:
            self.ctx.disable(moderngl.DEPTH_TEST)
            vao = self.gfx._fs_vaos["compose"]
            prog = g.programs["depthview"]
            if "u_depth" in prog:
                prog["u_depth"].value = 0
            g.shadow_tex.use(0)
            self.ctx.viewport = (0, 0, 300, 300)
            vao.render(moderngl.TRIANGLES, vertices=3)
            self.ctx.viewport = (0, 0, g.width, g.height)''','''        if CLI.get("debug_shadow") and g.has_shadow:
            self.ctx.disable(moderngl.DEPTH_TEST)
            prog = g.programs["depthview"]
            if getattr(self, "_dbg_vao", None) is None:
                self._dbg_vao = self.ctx.vertex_array(prog, [(g.fs_quad, "2f", "in_pos")])
            prog["u_depth"].value = 0
            g.shadow_tex.use(0)
            self.ctx.viewport = (0, 0, 300, 300)
            self._dbg_vao.render(moderngl.TRIANGLES, vertices=3)
            self.ctx.viewport = (0, 0, g.width, g.height)''')
p.write_text(s, encoding="utf-8")
print("ok")
