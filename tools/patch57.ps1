import pathlib
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            vao = gfx.ctx.vertex_array(prog, [
                (gfx.geo[geom], "3f 3f", "in_pos", "in_norm"),
                (ibo, CITY_FMT, "i_off", "i_dim", "i_yaw"),
            ])''','''            vao = gfx.ctx.vertex_array(prog, [
                (gfx.geo[geom], "3f", "in_pos"),
                (ibo, CITY_FMT + "/i", "i_off", "i_dim", "i_yaw"),
            ])''')
p.write_text(s, encoding="utf-8")
print("ok")
