import pathlib
# ---------- gfx: geometry vertex counts + draw helper
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.fs_quad = self.ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], dtype="f4").tobytes())''',
'''        self.fs_quad = self.ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], dtype="f4").tobytes())
        self.geo_verts = {"cube": 36, "cube_center": 36, "quad": 6, "plane": 6, "cyl": 60, "cone": 30}

    def draw_inst(self, vao, geom, count, mode=None):
        vao.render(moderngl.TRIANGLES, vertices=self.geo_verts.get(geom, 36), instances=count)''')
p.write_text(s, encoding="utf-8")

# ---------- city: keep geometry with each vao and use draw_inst
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            vao, ibo, n = self.gfx.make_vao(prog, geom, data.tobytes(), len(data), fmt, attrs, gf, ga)
            lm["vaos"][key] = (vao, ibo, n)''','''            vao, ibo, n = self.gfx.make_vao(prog, geom, data.tobytes(), len(data), fmt, attrs, gf, ga)
            lm["vaos"][key] = (vao, ibo, n, geom)''')
s = s.replace('''            vao, ibo, n = self.gfx.make_vao(prog, geom, data.tobytes(), len(data), fmt, attrs, gf, ga)
            chunk.vaos[key] = (vao, ibo, n)''','''            vao, ibo, n = self.gfx.make_vao(prog, geom, data.tobytes(), len(data), fmt, attrs, gf, ga)
            chunk.vaos[key] = (vao, ibo, n, geom)''')
s = s.replace('''            for chunk in chunks:
                entry = chunk.vaos.get(key)
                if entry is not None:
                    entry[0].render(moderngl.TRIANGLES, instances=entry[2])
            for lm in landmarks:
                entry = lm["vaos"].get(key) if lm.get("vaos") else None
                if entry is not None:
                    entry[0].render(moderngl.TRIANGLES, instances=entry[2])''','''            for chunk in chunks:
                entry = chunk.vaos.get(key)
                if entry is not None:
                    gfx.draw_inst(entry[0], entry[3], entry[2])
            for lm in landmarks:
                entry = lm["vaos"].get(key) if lm.get("vaos") else None
                if entry is not None:
                    gfx.draw_inst(entry[0], entry[3], entry[2])''')
s = s.replace('''            for chunk in chunks:
                entry = chunk.vaos.get("glow")
                if entry is not None:
                    entry[0].render(moderngl.TRIANGLES, instances=entry[2])
            for lm in landmarks:
                entry = lm["vaos"].get("glow") if lm.get("vaos") else None
                if entry is not None:
                    entry[0].render(moderngl.TRIANGLES, instances=entry[2])''','''            for chunk in chunks:
                entry = chunk.vaos.get("glow")
                if entry is not None:
                    gfx.draw_inst(entry[0], entry[3], entry[2])
            for lm in landmarks:
                entry = lm["vaos"].get("glow") if lm.get("vaos") else None
                if entry is not None:
                    gfx.draw_inst(entry[0], entry[3], entry[2])''')
s = s.replace('''                entry = chunk.shadow_vaos.get(key)
                if entry is not None:
                    entry[0].render(moderngl.TRIANGLES, instances=entry[2])''','''                entry = chunk.shadow_vaos.get(key)
                if entry is not None:
                    gfx.draw_inst(entry[0], entry[3], entry[2])''')
s = s.replace('''            chunk.shadow_vaos[key] = (vao, ibo, len(data))''','''            chunk.shadow_vaos[key] = (vao, ibo, len(data), geom)''')
p.write_text(s, encoding="utf-8")

# ---------- text: explicit 3 vertices
p = pathlib.Path("src/arica/text.py")
s = p.read_text(encoding="utf-8")
s = s.replace('self.shape_vao.render(moderngl.TRIANGLES, instances=self.shape_n)',
              'self.shape_vao.render(moderngl.TRIANGLES, vertices=3, instances=self.shape_n)')
s = s.replace('self.text_vao.render(moderngl.TRIANGLES, instances=self.text_n)',
              'self.text_vao.render(moderngl.TRIANGLES, vertices=3, instances=self.text_n)')
p.write_text(s, encoding="utf-8")

# ---------- probes
for fn in ("tools/probe_render.py", "tools/probe_matrix.py"):
    p = pathlib.Path(fn)
    s = p.read_text(encoding="utf-8")
    s = s.replace('vao.render(moderngl.TRIANGLES, instances=n)', 'vao.render(moderngl.TRIANGLES, vertices=g.geo_verts.get(key, 36), instances=n)')
    p.write_text(s, encoding="utf-8")
print("ok")
