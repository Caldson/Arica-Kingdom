import pathlib
p = pathlib.Path("tools/make_assets.py")
s = p.read_text(encoding="utf-8")
s = s.replace('base = fit_cover(os.path.join(SHOTS, "hero1.png")).resize((1920, 1080), Image.LANCZOS)',
              'base = fit_cover(os.path.join(SHOTS, "hero2.png")).resize((1920, 1080), Image.LANCZOS)')
s = s.replace('''    f2 = font(44)
    d.text((172, 226), "A R I C A   K I N G D O M", font=font(22), fill=(150, 190, 220, 220))''','''    f2 = font(44)
    d.text((172, 226), "OPEN WORLD  ·  SURVIVAL  ·  0.1.0v", font=font(26), fill=(150, 190, 220, 220))''')
p.write_text(s, encoding="utf-8")
print("ok")
