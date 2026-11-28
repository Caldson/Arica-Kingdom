import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        ibo = None
        if inst_bytes is not None and count:
            ibo = self.ctx.buffer(inst_bytes)
            comps.append((ibo, inst_fmt, *inst_attrs))''','''        ibo = None
        if inst_bytes is not None and count:
            ibo = self.ctx.buffer(inst_bytes)
            if "/i" not in inst_fmt:
                inst_fmt = inst_fmt + "/i"
            comps.append((ibo, inst_fmt, *inst_attrs))''')
p.write_text(s, encoding="utf-8")
print("ok")
