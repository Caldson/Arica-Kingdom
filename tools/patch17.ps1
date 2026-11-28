import pathlib
p = pathlib.Path("tools/probe_render.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.ctx.enable(moderngl.DEPTH_TEST)
        self.ctx.enable(moderngl.CULL_FACE)''','''        self.ctx.enable(moderngl.DEPTH_TEST)
        self.ctx.disable(moderngl.CULL_FACE)''')
p.write_text(s, encoding="utf-8")
print("ok")
