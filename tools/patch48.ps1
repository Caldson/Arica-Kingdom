import pathlib
p = pathlib.Path("src/arica/text.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        pad = 2
        ax, ay = self._alloc(w + pad * 2, h + pad * 2)
        try:
            self.draw.text((ax + pad - x0, ay + pad - y0), ch, font=font, fill=255)
        except Exception:
            return None''','''        pad = 2
        cw, chh = w + pad * 2, h + pad * 2
        ax, ay = self._alloc(cw, chh)
        try:
            tile = Image.new("L", (cw, chh), 0)
            ImageDraw.Draw(tile).text((pad - x0, pad - y0), ch, font=font, fill=255)
            self.img.paste(tile, (ax, ay))
        except Exception:
            return None''')
s = s.replace('''        self.tex.filter = (moderngl.NEAREST, moderngl.NEAREST)''','''        self.tex.filter = (moderngl.LINEAR, moderngl.LINEAR)''')
p.write_text(s, encoding="utf-8")
print("ok")
