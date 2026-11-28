import pathlib
# bind shadow/reflection textures in City.draw
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    def draw(self, gfx, cam, chunks, landmarks):
        ctx = gfx.ctx''','''    def draw(self, gfx, cam, chunks, landmarks):
        ctx = gfx.ctx
        if gfx.has_shadow:
            gfx.shadow_tex.use(0)
        if gfx.rt and getattr(gfx, "refl_tex", None) is not None:
            gfx.refl_tex.use(1)''')
s = s.replace('''    def draw_far(self, gfx, cam):
        vaos = self.ensure_far()''','''    def draw_far(self, gfx, cam):
        vaos = self.ensure_far()
        if gfx.has_shadow:
            gfx.shadow_tex.use(0)
        if gfx.rt and getattr(gfx, "refl_tex", None) is not None:
            gfx.refl_tex.use(1)''')
# road subtle RT reflection
p2 = pathlib.Path("src/arica/gfx.py")
s2 = p2.read_text(encoding="utf-8")
s2 = s2.replace('''        float wet = u_wet * v_info.w;''','''        if (u_rt > 0.5) col += planar_reflect(v_world, vec3(0, 1, 0), 0.10);
        float wet = u_wet * v_info.w;''')
p2.write_text(s2, encoding="utf-8")
p.write_text(s, encoding="utf-8")

# app: reflection pass + bind
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if not CLI["no_city"]:
                self.city.draw(g, self.camera, self.visible_chunks, self.visible_landmarks)
                if self.preset == "high":
                    self.city.draw_far(g, self.camera)''','''        if g.rt:
                self.render_reflection(dt)
                g.bind_scene()
                g.draw_sky(self.camera)
                g._last_cam = self.camera
                g.draw_ground()
            if not CLI["no_city"]:
                self.city.draw(g, self.camera, self.visible_chunks, self.visible_landmarks)
                if self.preset == "high":
                    self.city.draw_far(g, self.camera)''')
s = s.replace('''    def _cap_fps(self, frametime):''','''    def render_reflection(self, dt):
        g = self.gfx
        g.ensure_reflection()
        cam = self.camera
        rc = self.refl_cam if getattr(self, "refl_cam", None) is not None else Camera(cam.width, cam.height)
        self.refl_cam = rc
        rc.width, rc.height = cam.width // 2, cam.height // 2
        rc.fov, rc.near, rc.far = cam.fov, cam.near, cam.far
        rc.pos = np.array([cam.pos[0], -cam.pos[1], cam.pos[2]], F32)
        rc.target = np.array([cam.target[0], -cam.target[1], cam.target[2]], F32)
        rc.update()
        g.refl_fbo.use()
        self.ctx.viewport = (0, 0, g.refl_tex.size[0], g.refl_tex.size[1])
        self.ctx.clear(0.02, 0.03, 0.05, 1.0, depth=1.0)
        self.ctx.enable(moderngl.DEPTH_TEST)
        self.ctx.enable(moderngl.CULL_FACE)
        self.ctx.cull_face = "front"
        g.rt = False
        g.draw_sky(rc)
        g._last_cam = rc
        g.draw_ground()
        if not CLI["no_city"]:
            self.city.draw(g, rc, self.visible_chunks, self.visible_landmarks)
        g.rt = True
        self.ctx.cull_face = "back"

    def _cap_fps(self, frametime):''')
p.write_text(s, encoding="utf-8")
print("ok")
