import pathlib
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
s = s.replace("import numpy as np\n", "import numpy as np\nimport moderngl\n", 1)
old_start = s.index("    # ---- draw")
old_end = s.index("\nclass Chunk:")
new_draw = '''    # ---- draw
    def draw(self, gfx, cam, chunks, landmarks):
        ctx = gfx.ctx
        for key in ("road", "city", "prop_cube", "prop_cyl", "prop_cone"):
            prog = gfx.programs[self._type_spec(key)[0]]
            gfx._common(prog, cam)
            for chunk in chunks:
                entry = chunk.vaos.get(key)
                if entry is not None:
                    entry[0].render(moderngl.TRIANGLES, instances=entry[2])
            for lm in landmarks:
                entry = lm["vaos"].get(key) if lm.get("vaos") else None
                if entry is not None:
                    entry[0].render(moderngl.TRIANGLES, instances=entry[2])
        # additive light pools
        if gfx.night > 0.05:
            prog = gfx.programs["glow"]
            gfx._common(prog, cam)
            ctx.enable(moderngl.BLEND)
            ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE
            ctx.depth_mask = False
            for chunk in chunks:
                entry = chunk.vaos.get("glow")
                if entry is not None:
                    entry[0].render(moderngl.TRIANGLES, instances=entry[2])
            for lm in landmarks:
                entry = lm["vaos"].get("glow") if lm.get("vaos") else None
                if entry is not None:
                    entry[0].render(moderngl.TRIANGLES, instances=entry[2])
            ctx.depth_mask = True
            ctx.disable(moderngl.BLEND)

    def draw_shadow(self, gfx, chunks, landmarks):
        prog = gfx.programs["depth"]
        prog["u_light_vp"].write(gfx.shadow_mat.astype("f4").tobytes(order="F"))
        for chunk in chunks:
            for key in ("city", "prop_cube", "prop_cyl", "prop_cone"):
                entry = chunk.shadow_vaos.get(key)
                if entry is not None:
                    entry[0].render(moderngl.TRIANGLES, instances=entry[2])
        for lm in landmarks:
            for key in ("city", "prop_cube", "prop_cyl", "prop_cone"):
                entry = lm.get("shadow_vaos", {}).get(key) if lm.get("shadow_vaos") else None
                if entry is not None:
                    entry[0].render(moderngl.TRIANGLES, instances=entry[2])

    def ensure_shadow_vaos(self, gfx, chunk, arrays_cache):
        if chunk.shadow_vaos:
            return
        prog = gfx.programs["depth"]
        for key in ("city", "prop_cube", "prop_cyl", "prop_cone"):
            data = arrays_cache.get(key)
            if data is None or len(data) == 0:
                continue
            geom = {"city": "cube", "prop_cube": "cube", "prop_cyl": "cyl", "prop_cone": "cone"}[key]
            ibo = gfx.ctx.buffer(data.tobytes())
            vao = gfx.ctx.vertex_array(prog, [
                (gfx.geo[geom], "3f 3f", "in_pos", "in_norm"),
                (ibo, CITY_FMT, "i_off", "i_dim", "i_yaw"),
            ])
            chunk.shadow_vaos[key] = (vao, ibo, len(data))

'''
s = s[:old_start] + new_draw + s[old_end:]
p.write_text(s, encoding="utf-8")
print("rewrote draw")
