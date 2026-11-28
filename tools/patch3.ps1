import pathlib
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''class Chunk:
    __slots__ = ("cx", "cz", "vaos", "ibos", "center", "radius", "built", "visible")

    def __init__(self, wx, wz):
        self.cx = wx
        self.cz = wz
        self.vaos = {}
        self.ibos = {}''','''class Chunk:
    __slots__ = ("cx", "cz", "vaos", "ibos", "shadow_vaos", "arrays", "center", "radius", "built", "visible")

    def __init__(self, wx, wz):
        self.cx = wx
        self.cz = wz
        self.vaos = {}
        self.ibos = {}
        self.shadow_vaos = {}
        self.arrays = {}''')
s = s.replace('''        arrays = self.chunk_arrays(cx, cz)
        for key, data in arrays.items():''','''        arrays = self.chunk_arrays(cx, cz)
        chunk.arrays = arrays
        for key, data in arrays.items():''')
s = s.replace('''    def ensure_shadow_vaos(self, gfx, chunk, arrays_cache):
        if chunk.shadow_vaos:
            return''','''    def ensure_shadow_vaos(self, gfx, chunk, arrays_cache=None):
        if chunk.shadow_vaos:
            return
        arrays_cache = arrays_cache or chunk.arrays''')
p.write_text(s, encoding="utf-8")
print("ok")
