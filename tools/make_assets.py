"""Generate store cover, logo and icon for Arica Kingdom."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(ROOT, "shots")
ASSETS = os.path.join(ROOT, "assets")
os.makedirs(ASSETS, exist_ok=True)

FONT = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_R = r"C:\Windows\Fonts\msyh.ttc"


def font(size, bold=True):
    try:
        return ImageFont.truetype(FONT if bold else FONT_R, size)
    except Exception:
        return ImageFont.load_default()


def fit_cover(src):
    img = Image.open(src).convert("RGB")
    w, h = img.size
    target_ratio = 16 / 9
    if w / h < target_ratio:
        new_w = int(h * target_ratio)
        canvas = Image.new("RGB", (new_w, h))
        canvas.paste(img, ((new_w - w) // 2, 0))
        img = canvas
    return img


def add_gradient(img, top_alpha=150, bottom_alpha=205):
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for y in range(h):
        t = y / h
        a = int(top_alpha * (1 - t) ** 1.5 + bottom_alpha * t ** 1.8)
        d.line([(0, y), (w, y)], fill=(6, 9, 18, min(240, a)))
    return Image.alpha_composite(img.convert("RGBA"), overlay)


def make_cover():
    base = fit_cover(os.path.join(SHOTS, "hero2.png")).resize((1920, 1080), Image.LANCZOS)
    img = add_gradient(base, 120, 230)
    # warm vignette / sunset tint
    tint = Image.new("RGBA", img.size, (255, 150, 90, 26))
    img = Image.alpha_composite(img, tint)
    d = ImageDraw.Draw(img)
    W, H = img.size
    # flag bar
    d.rectangle([80, 96, 96, 560], fill=(20, 154, 220, 255))
    d.rectangle([96, 96, 116, 560], fill=(190, 225, 245, 255))
    d.rectangle([116, 96, 132, 560], fill=(36, 170, 80, 255))
    title = "ARICA KINGDOM"
    f = font(108)
    d.text((168, 92), title, font=f, fill=(255, 250, 240, 255))
    f2 = font(44)
    d.text((172, 226), "OPEN WORLD  ·  SURVIVAL  ·  0.2.0v", font=font(26), fill=(150, 190, 220, 220))
    d.text((172, 272), "自由 3D 第三人称 · 城市生存", font=f2, fill=(255, 214, 150, 255))
    d.text((172, 336), "伊吾市术枯区 · 154 平方公里开放城市", font=font(30), fill=(215, 222, 232, 235))
    # feature chips
    chips = ["真实时间与天气", "可进入地铁与商店", "三档画质 · 帧率显示"]
    x = 172
    for c in chips:
        tw = d.textlength(c, font=font(24))
        d.rounded_rectangle([x, 400, x + tw + 34, 448], radius=24, fill=(10, 14, 24, 170),
                            outline=(255, 255, 255, 80), width=2)
        d.text((x + 17, 410), c, font=font(24), fill=(235, 240, 248, 255))
        x += tw + 50
    # bottom info
    d.text((172, 830), "版本 0.2.0v", font=font(28), fill=(255, 230, 180, 240))
    d.text((172, 872), "Windows · 独立显卡推荐 · 750.00 VTX", font=font(26), fill=(190, 200, 214, 235))
    # logo badge bottom right
    logo = make_icon(300)
    img.alpha_composite(logo, (W - 380, H - 380))
    img.convert("RGB").save(os.path.join(ASSETS, "cover.png"))
    img.convert("RGB").save(os.path.join(SHOTS, "cover.png"))
    print("cover saved")


def make_icon(size=512):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # sunset disc
    d.ellipse([size * 0.08, size * 0.08, size * 0.92, size * 0.92], fill=(255, 160, 90, 255))
    # sky gradient
    grad = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(size):
        t = y / size
        r = int(255 - 90 * t)
        g = int(170 - 90 * t)
        b = int(110 - 40 * t)
        gd.line([(0, y), (size, y)], fill=(r, g, b, 255))
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse([size * 0.08, size * 0.08, size * 0.92, size * 0.92], fill=255)
    img = Image.composite(grad, img, mask)
    d = ImageDraw.Draw(img)
    # sea
    d.rectangle([size * 0.08, size * 0.62, size * 0.92, size * 0.92], fill=(22, 90, 120, 255))
    # skyline
    blocks = [(0.14, 0.44, 0.24, 0.72), (0.24, 0.36, 0.34, 0.72), (0.34, 0.48, 0.44, 0.72),
              (0.46, 0.30, 0.58, 0.72), (0.58, 0.42, 0.68, 0.72), (0.68, 0.38, 0.78, 0.72),
              (0.78, 0.50, 0.86, 0.72)]
    for (x0, y0, x1, y1) in blocks:
        d.rectangle([size * x0, size * y0, size * x1, size * y1], fill=(24, 32, 52, 255))
    # palm
    cx, cy = size * 0.7, size * 0.66
    d.line([(cx, cy), (cx - 8, cy - size * 0.2)], fill=(36, 28, 20, 255), width=int(size * 0.018))
    for ang in (-0.9, -0.35, 0.25, 0.8):
        import math
        ex = cx - 8 + math.cos(ang - 1.57) * size * 0.11
        ey = cy - size * 0.2 + math.sin(ang - 1.57) * size * 0.11
        d.line([(cx - 8, cy - size * 0.2), (ex, ey)], fill=(28, 90, 55, 255), width=int(size * 0.016))
    # monogram
    d.text((size * 0.13, size * 0.70), "AK", font=font(int(size * 0.2)), fill=(255, 248, 235, 255))
    return img


def make_logo(size=(1024, 320)):
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.text((10, 40), "ARICA", font=font(150), fill=(255, 246, 232, 255))
    d.text((10, 178), "K I N G D O M", font=font(64), fill=(255, 176, 110, 255))
    return img


if __name__ == "__main__":
    make_cover()
    icon = make_icon(512)
    icon.save(os.path.join(ASSETS, "icon.png"))
    icon.resize((256, 256), Image.LANCZOS).save(os.path.join(ASSETS, "icon256.png"))
    icon.resize((64, 64), Image.LANCZOS).save(os.path.join(ASSETS, "icon64.png"))
    # ICO with multiple sizes
    icon.save(os.path.join(ASSETS, "icon.ico"),
              sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    make_logo().save(os.path.join(ASSETS, "logo.png"))
    # DLC thumbnails
    variants = {
        "arica-kingdom-dlc-raytracing.png": ((90, 170, 255), "光追 RAY TRACING"),
        "arica-kingdom-dlc-shadows.png": ((255, 190, 90), "影子 SHADOWS"),
        "arica-kingdom-dlc-lighting.png": ((190, 140, 255), "光影同捆包 LIGHTING"),
    }
    for name, (col, label) in variants.items():
        im = Image.new("RGB", (800, 450), (16, 20, 30))
        dd = ImageDraw.Draw(im)
        for y in range(450):
            t = y / 450
            c = tuple(int(v * (0.4 + 0.6 * t)) for v in col)
            dd.line([(0, y), (800, y)], fill=c)
        dd.rectangle([0, 330, 800, 450], fill=(10, 12, 18))
        dd.text((40, 350), label, font=font(44), fill=(255, 255, 255))
        dd.text((40, 300), "Arica Kingdom", font=font(26), fill=(255, 255, 255))
        im.save(os.path.join(ASSETS, name))
    print("assets done")
