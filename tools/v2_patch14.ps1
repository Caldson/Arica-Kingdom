import pathlib
p = pathlib.Path("src/arica/loot.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.vao.render(moderngl.TRIANGLES, vertices=36, instances=self.n)''','''        if not getattr(self, "_logged", False):
            self._logged = True
            print("BOTTLEDRAW", self.n, "first", self.visible[0])
        self.vao.render(moderngl.TRIANGLES, vertices=36, instances=self.n)''')
p.write_text(s, encoding="utf-8")
print("ok")
