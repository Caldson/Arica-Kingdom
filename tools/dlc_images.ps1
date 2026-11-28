import pathlib
from PIL import Image, ImageDraw, ImageFont
root = pathlib.Path("assets")
colors = {1: (219, 43, 33), 2: (143, 236, 240), 3: (110, 240, 110), 4: (230, 130, 65), 5: (235, 115, 180), 6: (20, 25, 140)}
textcol = {1: (255,255,255), 2: (0,0,0), 3: (0,0,0), 4: (0,0,0), 5: (0,0,0), 6: (255,255,255)}
font = None
for f in [r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf"]:
    try: font = ImageFont.truetype(f, 360); break
    except Exception: pass
for n, col in colors.items():
    im = Image.new("RGB", (600, 600), col)
    d = ImageDraw.Draw(im)
    if font:
        bbox = d.textbbox((0,0), str(n), font=font)
        w, h = bbox[2]-bbox[0], bbox[3]-bbox[1]
        d.text(((600-w)/2 - bbox[0], (600-h)/2 - bbox[1]), str(n), font=font, fill=textcol[n])
    im.save(root / f"arica-kingdom-dlc-metro-{n}.png")
# collection
im = Image.new("RGB", (600, 600), (18, 20, 28))
d = ImageDraw.Draw(im)
for i, n in enumerate(range(2, 7)):
    x = 40 + (i % 3) * 180
    y = 90 + (i // 3) * 190
    d.rounded_rectangle([x, y, x+150, y+150], 18, fill=colors[n])
    f2 = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 110) if font else None
    if f2:
        bb = d.textbbox((0,0), str(n), font=f2)
        d.text((x+75-(bb[2]-bb[0])/2-bb[0], y+75-(bb[3]-bb[1])/2-bb[1]), str(n), font=f2, fill=textcol[n])
im.save(root / "arica-kingdom-dlc-metro-collection.png")
print("dlc images done")
