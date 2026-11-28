import pathlib
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    @staticmethod
    def _type_spec(key):
        if key == "city":
            return "city", "cube", CITY_FMT, CITY_ATTRS
        if key == "prop_cube":
            return "prop", "cube", CITY_FMT, CITY_ATTRS
        if key == "prop_cyl":
            return "prop", "cyl", CITY_FMT, CITY_ATTRS
        if key == "prop_cone":
            return "prop", "cone", CITY_FMT, CITY_ATTRS
        if key == "road":
            return "road", "quad", "3f 3f 1f 4f", ("i_off", "i_dim", "i_yaw", "i_info")
        if key == "glow":
            return "glow", "quad", "3f 2f 4f", ("i_off", "i_size", "i_color")
        raise KeyError(key)''','''    @staticmethod
    def _type_spec(key):
        gf, ga = "3f 3f", ("in_pos", "in_norm")
        if key == "city":
            return "city", "cube", CITY_FMT, CITY_ATTRS, gf, ga
        if key == "prop_cube":
            return "prop", "cube", CITY_FMT, CITY_ATTRS, gf, ga
        if key == "prop_cyl":
            return "prop", "cyl", CITY_FMT, CITY_ATTRS, gf, ga
        if key == "prop_cone":
            return "prop", "cone", CITY_FMT, CITY_ATTRS, gf, ga
        if key == "road":
            return "road", "quad", "3f 3f 1f 4f", ("i_off", "i_dim", "i_yaw", "i_info"), "3f", ("in_pos",)
        if key == "glow":
            return "glow", "quad", "3f 2f 4f", ("i_off", "i_size", "i_color"), "3f", ("in_pos",)
        raise KeyError(key)''')
# landmark build loop
s = s.replace('''            prog, geom, fmt, attrs = self._type_spec(key)
            vao, ibo, n = self.gfx.make_vao(prog, geom, data.tobytes(), len(data), fmt, attrs)
            lm["vaos"][key] = (vao, ibo, n)''','''            prog, geom, fmt, attrs, gf, ga = self._type_spec(key)
            vao, ibo, n = self.gfx.make_vao(prog, geom, data.tobytes(), len(data), fmt, attrs, gf, ga)
            lm["vaos"][key] = (vao, ibo, n)''')
# chunk build loop
s = s.replace('''            prog, geom, fmt, attrs = self._type_spec(key)
            vao, ibo, n = self.gfx.make_vao(prog, geom, data.tobytes(), len(data), fmt, attrs)
            chunk.vaos[key] = (vao, ibo, n)''','''            prog, geom, fmt, attrs, gf, ga = self._type_spec(key)
            vao, ibo, n = self.gfx.make_vao(prog, geom, data.tobytes(), len(data), fmt, attrs, gf, ga)
            chunk.vaos[key] = (vao, ibo, n)''')
p.write_text(s, encoding="utf-8")
print("ok")
