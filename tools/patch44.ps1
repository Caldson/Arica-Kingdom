import pathlib
p = pathlib.Path("src/arica/text.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        ax, ay = self._alloc(w, h)
        try:
            self.draw.text((ax - x0, ay - y0), ch, font=font, fill=255)
        except Exception:
            return None
        u0 = ax / self.size
        v0 = ay / self.size
        u1 = (ax + w) / self.size
        v1 = (ay + h) / self.size''','''        pad = 2
        ax, ay = self._alloc(w + pad * 2, h + pad * 2)
        try:
            self.draw.text((ax + pad - x0, ay + pad - y0), ch, font=font, fill=255)
        except Exception:
            return None
        u0 = (ax + pad) / self.size
        v0 = (ay + pad) / self.size
        u1 = (ax + pad + w) / self.size
        v1 = (ay + pad + h) / self.size''')
s = s.replace('''        g = (u0, v0, u1, v1, float(x0), float(y0), float(w), float(h), advance)''','''        g = (u0, v0, u1, v1, float(x0), float(y0), float(w), float(h), advance)''')
p.write_text(s, encoding="utf-8")
print("ok")
