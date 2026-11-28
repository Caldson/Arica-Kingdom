import pathlib
p = pathlib.Path("tools/probe_render.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        g.bind_scene()
        g.draw_sky(self.cam)
        g._last_cam = self.cam
        g.draw_ground()''','''        g.scene_fbo.use()
        self.ctx.viewport = (0, 0, g.scene_size[0], g.scene_size[1])
        self.ctx.clear(0.5, 0.0, 0.0, 1.0)
        self.ctx.enable(moderngl.DEPTH_TEST)
        self.ctx.enable(moderngl.CULL_FACE)
        g._last_cam = self.cam''')
s = s.replace('''            vao.render(moderngl.TRIANGLES, vertices=g.geo_verts.get(key, 36), instances=n)''','''            geom = key if key != "city" else "cube"
            vao.render(moderngl.TRIANGLES, vertices=g.geo_verts[geom], instances=n)''')
p.write_text(s, encoding="utf-8")
print("ok")
