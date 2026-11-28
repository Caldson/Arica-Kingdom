import pathlib
p = pathlib.Path("src/arica/text.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        try:
            tile = Image.new("L", (cw, chh), 0)
            ImageDraw.Draw(tile).text((pad - x0, pad - y0), ch, font=font, fill=255)
            self.img.paste(tile, (ax, ay))
        except Exception:
            return None''','''        try:
            tile = Image.new("L", (cw, chh), 0)
            ImageDraw.Draw(tile).text((pad - x0, pad - y0), ch, font=font, fill=255)
            prev = self.img.crop((ax, ay, ax + cw, ay + chh))
            if prev.getbbox() is not None:
                print("ATLAS OVERLAP", repr(ch), px, (ax, ay, cw, chh), "existing bbox", prev.getbbox())
            self.img.paste(tile, (ax, ay))
        except Exception:
            return None''')
p.write_text(s, encoding="utf-8")
print("ok")
