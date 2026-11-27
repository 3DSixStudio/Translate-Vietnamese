"""Generate icon.ico + ui/icon.png for Translate Vietnamese (run: python tools/make_icon.py)."""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 1024
FONTS = ["C:/Windows/Fonts/segoeuib.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]


def font(size):
    for f in FONTS:
        if os.path.isfile(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def make():
    grad = Image.new("RGB", (S, S))
    px = grad.load()
    c1, c2 = (124, 92, 255), (255, 159, 67)
    for y in range(S):
        for x in range(S):
            t = (x + y) / (2 * S - 2)
            px[x, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle((40, 40, S - 40, S - 40), 230, fill=255)
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    img.paste(grad.convert("RGBA"), (0, 0), mask)

    # chu "Ế" (chu Viet co dau) + bong
    f = font(620)
    txt = "Ế"
    d = ImageDraw.Draw(img)
    box = d.textbbox((0, 0), txt, font=f)
    w, h = box[2] - box[0], box[3] - box[1]
    x, y = (S - w) / 2 - box[0], (S - h) / 2 - box[1] + 10
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x + 10, y + 22), txt, font=f, fill=(40, 20, 90, 110))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(18)))
    ImageDraw.Draw(img).text((x, y), txt, font=f, fill=(255, 255, 255, 255))

    os.makedirs(os.path.join(ROOT, "ui"), exist_ok=True)
    img.resize((256, 256), Image.LANCZOS).save(os.path.join(ROOT, "ui", "icon.png"))
    img.save(os.path.join(ROOT, "icon.ico"), sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])


if __name__ == "__main__":
    make()
    print("icon.ico + ui/icon.png written")
