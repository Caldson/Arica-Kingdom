import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            self._ground_vao = ctx.vertex_array(prog, [
                (self.geo["quad"], "3f 3f", "in_pos", "in_norm"),
                (ib, "3f 3f 1f 4f/i", "i_off", "i_dim", "i_i_yaw", "i_info"),
            ])''','''            self._ground_vao = ctx.vertex_array(prog, [
                (self.geo["quad"], "3f", "in_pos"),
                (ib, "3f 3f 1f 4f/i", "i_off", "i_dim", "i_yaw", "i_info"),
            ])''')
s = s.replace('''                (self.geo["quad"], "3f 3f", "in_pos", "in_norm"),
                (ib, "3f 3f 1f 4f/i", "i_off", "i_dim", "i_yaw", "i_info"),''','''                (self.geo["quad"], "3f", "in_pos"),
                (ib, "3f 3f 1f 4f/i", "i_off", "i_dim", "i_yaw", "i_info"),''')
p.write_text(s, encoding="utf-8")
print("ok")
