import pathlib
p = pathlib.Path("src/arica/text.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''self.text_arr = np.zeros(self._text_max, dtype=[("pos", "f4", 2), ("rect", "f4", 4), ("uv", "f4", 4), ("color", "f4", 4)])''',
              '''self.text_arr = np.zeros(self._text_max, dtype=[("rect", "f4", 4), ("uv", "f4", 4), ("color", "f4", 4)])''')
s = s.replace('''self.shape_arr = np.zeros(self._shape_max, dtype=[("pos", "f4", 2), ("rect", "f4", 4), ("color", "f4", 4), ("rad", "f4", 2)])''',
              '''self.shape_arr = np.zeros(self._shape_max, dtype=[("rect", "f4", 4), ("color", "f4", 4), ("rad", "f4", 2)])''')
s = s.replace('        a["pos"][i] = (0, 0)\n', '')
s = s.replace('''(self._shape_ibo, "2f 4f 4f 2f/i", "pos", "i_rect", "i_color", "i_rad"),''',
              '''(self._shape_ibo, "4f 4f 2f/i", "i_rect", "i_color", "i_rad"),''')
s = s.replace('''(self._text_ibo, "2f 4f 4f 4f/i", "pos", "i_rect", "i_uv", "i_color"),''',
              '''(self._text_ibo, "4f 4f 4f/i", "i_rect", "i_uv", "i_color"),''')
p.write_text(s, encoding="utf-8")
print("ok")
