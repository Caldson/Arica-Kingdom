import pathlib
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            ibo = gfx.ctx.buffer(data.tobytes())
            vao = gfx.ctx.vertex_array(prog, [
                (gfx.geo[geom], "3f", "in_pos"),
                (ibo, CITY_FMT + "/i", "i_off", "i_dim", "i_yaw"),
            ])''','''            n = len(data)
            packed = np.empty((n, 7), dtype="f4")
            flat = data.view("f4").reshape(n, -1)
            packed[:, 0:3] = flat[:, 0:3]
            packed[:, 3:6] = flat[:, 3:6]
            packed[:, 6] = flat[:, 6]
            ibo = gfx.ctx.buffer(packed.tobytes())
            vao = gfx.ctx.vertex_array(prog, [
                (gfx.geo[geom], "3f", "in_pos"),
                (ibo, "3f 3f 1f/i", "i_off", "i_dim", "i_yaw"),
            ])''')
p.write_text(s, encoding="utf-8")
print("ok")
