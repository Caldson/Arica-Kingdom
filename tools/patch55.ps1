import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.fs_quad = self.ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], dtype="f4").tobytes())''','''        self.fs_quad = self.ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], dtype="f4").tobytes())
        self.ui_quad = self.ctx.buffer(np.array(
            [-1, -1, 1, -1, 1, 1, -1, -1, 1, 1, -1, 1], dtype="f4").tobytes())''')
p.write_text(s, encoding="utf-8")

p = pathlib.Path("src/arica/text.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''                    (self.gfx.fs_quad, "2f", "in_pos"),''','''                    (self.gfx.ui_quad, "2f", "in_pos"),''')
s = s.replace('''                        (self.gfx.fs_quad, "2f", "in_pos"),''','''                        (self.gfx.ui_quad, "2f", "in_pos"),''')
s = s.replace('self.shape_vao.render(moderngl.TRIANGLES, vertices=3, instances=self.shape_n)',
              'self.shape_vao.render(moderngl.TRIANGLES, vertices=6, instances=self.shape_n)')
s = s.replace('self.text_vao.render(moderngl.TRIANGLES, vertices=3, instances=self.text_n)',
              'self.text_vao.render(moderngl.TRIANGLES, vertices=6, instances=self.text_n)')
p.write_text(s, encoding="utf-8")
print("ok")
