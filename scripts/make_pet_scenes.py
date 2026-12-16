"""Make 7 cinematic 1920x1080 screensaver scenes from one photo of your pet.

    pip install pillow
    python scripts/make_pet_scenes.py --photo my-dog.png --name Sassy --subtitle "Saint Bernard" --out scenes

The pet is cut out of its photo and placed on the right of each scene. The top-left corner stays dark for the
screensaver's clock and the caption ("Sassy's TV") sits bottom-left, inside the area the slow zoom never crops.

Cut-out modes (--mode):
  auto   a PNG with transparency is used as it is; anything else is treated as "plain" (default)
  alpha  use the PNG's transparency. Best results: on an iPhone, touch and hold the pet in Photos and choose
         "Copy" / "Share" (Lift Subject), or use any background remover, and save as PNG
  plain  remove a fairly even background (a wall, a sheet, the sky) by flooding it in from the edges
  sky    the cartoon sky / sun / green hills background of examples/sassy/sassy-source.png
"""
import argparse, math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageOps

W, H = 1920, 1080


def find_font(names):
    dirs = [r"C:\Windows\Fonts", "/System/Library/Fonts", "/Library/Fonts", "/usr/share/fonts/truetype/dejavu",
            "/usr/share/fonts/truetype/liberation", os.path.expanduser("~/.fonts")]
    for d in dirs:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                return p
    return None


TITLE_FONT = find_font(["seguisb.ttf", "SFNSDisplay.ttf", "HelveticaNeue.ttc", "DejaVuSans-Bold.ttf",
                        "LiberationSans-Bold.ttf"])
SUB_FONT = find_font(["segoeuisl.ttf", "segoeui.ttf", "SFNSText.ttf", "HelveticaNeue.ttc", "DejaVuSans.ttf",
                      "LiberationSans-Regular.ttf"])


def font(path, size):
    return ImageFont.truetype(path, size) if path else ImageFont.load_default()


# ---------- cut-out ----------

def tidy(mask):
    mask = mask.filter(ImageFilter.MedianFilter(7))
    mask = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MinFilter(3))
    return mask.filter(ImageFilter.GaussianBlur(1.6))


def edge_connected(candidate):
    """Keep only background candidates that touch the picture's edge, so dark patches inside the pet stay."""
    w, h = candidate.size
    pad = Image.new("L", (w + 2, h + 2), 255)
    pad.paste(candidate.filter(ImageFilter.MedianFilter(5)), (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128)
    return pad.crop((1, 1, w + 1, h + 1)).point(lambda v: 0 if v == 128 else 255)


def cutout(path, mode, tolerance=18):
    img = Image.open(path)
    if mode == "auto":
        mode = "alpha" if img.mode in ("RGBA", "LA") or "transparency" in img.info else "plain"
    if mode == "alpha":
        pet = img.convert("RGBA")
        mask = pet.getchannel("A")
    else:
        rgb = img.convert("RGB")
        w, h = rgb.size
        px = rgb.load()
        cand = Image.new("L", (w, h), 0)
        cp = cand.load()
        if mode == "sky":
            for y in range(h):
                for x in range(w):
                    r, g, b = px[x, y]
                    sky = b > r + 28 and b >= g - 5
                    grass = g > r + 25 and g > b + 10
                    sun = r > 225 and g > 195 and b < 140 and r - b > 90
                    cp[x, y] = 255 if (sky or grass or sun) else 0
        else:  # plain: flood the background in from many points along the edges
            marked = rgb.copy()
            seeds = [(x, 0) for x in range(0, w, 40)] + [(x, h - 1) for x in range(0, w, 40)] + \
                    [(0, y) for y in range(0, h, 40)] + [(w - 1, y) for y in range(0, h, 40)]
            for s in seeds:
                if marked.getpixel(s) != (255, 0, 255):
                    ImageDraw.floodfill(marked, s, (255, 0, 255), thresh=tolerance)
            mp = marked.load()
            for y in range(h):
                for x in range(w):
                    cp[x, y] = 255 if mp[x, y] == (255, 0, 255) else 0
        mask = edge_connected(cand)
        pet = rgb.convert("RGBA")
    mask = tidy(mask)
    pet.putalpha(mask)
    box = mask.point(lambda v: 255 if v > 40 else 0).getbbox()
    if not box:
        raise SystemExit("could not find the pet in the photo: try --mode alpha with a transparent PNG")
    return pet.crop(box)


# ---------- scene pieces ----------

def gradient(stops):
    bg = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):
        t = y / (H - 1)
        for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
            if t0 <= t <= t1:
                k = (t - t0) / (t1 - t0) if t1 > t0 else 0
                k = k * k * (3 - 2 * k)
                d.line([(0, y), (W, y)], fill=tuple(int(c0[i] + (c1[i] - c0[i]) * k) for i in range(3)))
                break
    return bg.convert("RGBA")


def blob(bg, box, color, alpha, blur):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse(box, fill=alpha)
    layer = Image.new("RGBA", (W, H), color + (255,))
    layer.putalpha(m.filter(ImageFilter.GaussianBlur(blur)))
    return Image.alpha_composite(bg, layer)


def overlay(bg, draw_fn, blur=0):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    if blur:
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
    return Image.alpha_composite(bg, layer)


def mountains(base, seed, peaks):
    def f(d):
        rnd = random.Random(seed)
        pts, x = [(0, H)], -100
        while x < W + 200:
            pts.append((x, base - rnd.randint(*peaks)))
            x += rnd.randint(160, 320)
            pts.append((x, base - rnd.randint(0, peaks[0] // 2)))
            x += rnd.randint(120, 240)
        pts.append((W, H))
        d.polygon(pts, fill=(255, 255, 255, 255))
    return f


def ridge(bg, color, base, seed, peaks, blur):
    m = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    mountains(base, seed, peaks)(ImageDraw.Draw(m))
    layer = Image.new("RGBA", (W, H), color + (255,))
    layer.putalpha(m.getchannel("A").filter(ImageFilter.GaussianBlur(blur)))
    return Image.alpha_composite(bg, layer)


def bokeh(color, n, seed, ymin=0.5, amax=26):
    def f(d):
        rnd = random.Random(seed)
        for _ in range(n):
            r = rnd.randint(22, 64)
            cx, cy = rnd.randint(0, W), rnd.randint(int(H * ymin), H)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color + (rnd.randint(10, amax),))
    return f


def dots(seed, n, sizes, alphas, ymax=1.0, skew=1.0):
    def f(d):
        rnd = random.Random(seed)
        for _ in range(n):
            x, y = rnd.randint(0, W), int(rnd.random() ** skew * H * ymax)
            s = rnd.choice(sizes)
            d.ellipse((x, y, x + s, y + s), fill=(255, 255, 255, rnd.randint(*alphas)))
    return f


def aurora(bg):
    calm = Image.new("L", (W, H), 255)
    ImageDraw.Draw(calm).ellipse((-500, -400, 1100, 650), fill=60)  # keep the clock corner calm
    calm = calm.filter(ImageFilter.GaussianBlur(160))
    for col, y0, amp, ph in [((60, 230, 170), 250, 70, 0.0), ((130, 90, 230), 330, 90, 1.7),
                             ((80, 200, 220), 200, 50, 3.1)]:
        m = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(m)
        for x in range(0, W, 4):
            y = y0 + amp * math.sin(x / 260 + ph) + 30 * math.sin(x / 90 + ph * 2)
            d.line([(x, y - 110), (x, y + 30)], fill=int(120 + 60 * math.sin(x / 140 + ph)), width=5)
        m = Image.composite(m.filter(ImageFilter.GaussianBlur(38)), Image.new("L", (W, H), 0), calm)
        layer = Image.new("RGBA", (W, H), col + (255,))
        layer.putalpha(m.point(lambda v: int(v * 0.75)))
        bg = Image.alpha_composite(bg, layer)
    return bg


def rays(origin, color):
    def f(d):
        ox, oy = origin
        for i in range(14):
            a = math.radians(160 + i * 6.5)
            d.polygon([(ox, oy), (ox + 2600 * math.cos(a - 0.02), oy + 2600 * math.sin(a - 0.02)),
                       (ox + 2600 * math.cos(a + 0.02), oy + 2600 * math.sin(a + 0.02))], fill=color + (14,))
    return f


def rain(seed, n=500):
    def f(d):
        rnd = random.Random(seed)
        for _ in range(n):
            x, y, l = rnd.randint(-100, W), rnd.randint(-50, H), rnd.randint(18, 46)
            d.line([(x, y), (x + l * 0.18, y + l)], fill=(200, 225, 255, rnd.randint(30, 90)), width=2)
    return f


def place(bg, pet, rim_rgb, rim=0.28, flip=False, mono=False, h=1000, right=170):
    if flip:
        pet = ImageOps.mirror(pet)
    if mono:
        a = pet.getchannel("A")
        pet = ImageEnhance.Contrast(ImageOps.grayscale(pet.convert("RGB"))).enhance(1.25).convert("RGBA")
        pet.putalpha(a)
    pet = pet.resize((int(pet.width * h / pet.height), h), Image.LANCZOS)
    if pet.width > W * 0.55:  # very wide pets: keep them on the right half
        pet = pet.resize((int(W * 0.55), int(pet.height * W * 0.55 / pet.width)), Image.LANCZOS)
    dx, dy = W - pet.width - right, H - pet.height + 40
    M = 120
    apad = Image.new("L", (pet.width + 2 * M, pet.height + 2 * M), 0)
    apad.paste(pet.getchannel("A"), (M, M))
    glow = Image.new("RGBA", apad.size, rim_rgb + (0,))
    glow.putalpha(apad.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * rim)))
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.paste(glow, (dx - M, dy - M))
    bg = Image.alpha_composite(bg, canvas)
    bg.alpha_composite(pet, (dx, dy))
    return bg


def finish(bg, title, subtitle, out, vignette=140):
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    for i in range(60):
        t = i / 60
        vd.rectangle((int(t * 260), int(t * 150), W - int(t * 260), H - int(t * 150)), outline=int(vignette * (1 - t)))
    bg = Image.composite(Image.new("RGBA", (W, H), (0, 0, 0, 255)), bg, vig.filter(ImageFilter.GaussianBlur(90)))
    cap = Image.new("L", (W, H), 0)
    ImageDraw.Draw(cap).ellipse((-500, 700, 1100, 1500), fill=130)
    bg = Image.composite(Image.new("RGBA", (W, H), (0, 0, 0, 255)), bg, cap.filter(ImageFilter.GaussianBlur(140)))
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(txt)
    td.text((250, 840), title, font=font(TITLE_FONT, 54), fill=(255, 255, 255, 245))
    if subtitle:
        td.text((252, 912), subtitle, font=font(SUB_FONT, 30), fill=(255, 255, 255, 165))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.putalpha(txt.getchannel("A").filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.5)))
    Image.alpha_composite(Image.alpha_composite(bg, sh), txt).convert("RGB").save(out, "JPEG", quality=93)
    print("wrote", out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--photo", required=True)
    ap.add_argument("--name", required=True, help="the pet's name; the caption reads \"<name>'s TV\"")
    ap.add_argument("--title", help="caption instead of \"<name>'s TV\"")
    ap.add_argument("--subtitle", default="", help="line under the caption on the first scene, e.g. the breed")
    ap.add_argument("--mode", default="auto", choices=["auto", "alpha", "plain", "sky"])
    ap.add_argument("--tolerance", type=int, default=18,
                    help="plain mode: how different from the background a colour must be to count as the pet "
                         "(lower it if white or pale fur gets eaten, raise it if background is left)")
    ap.add_argument("--out", default="scenes")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    pet = cutout(a.photo, a.mode, a.tolerance)
    title = a.title or f"{a.name}\u2019s TV"
    slug = "".join(c for c in a.name.lower() if c.isalnum()) or "pet"
    o = lambda n, s: os.path.join(a.out, f"{n}-{slug}-{s}.jpg")

    bg = gradient([(0, (10, 16, 32)), (0.55, (38, 46, 78)), (1, (196, 128, 74))])
    bg = blob(bg, (1080, 380, 1860, 1160), (255, 186, 110), 170, 160)
    bg = overlay(bg, bokeh((255, 214, 160), 14, 7), 6)
    finish(place(bg, pet, (255, 200, 140)), title, a.subtitle or "Dusk", o("01", "dusk"))

    bg = gradient([(0, (3, 6, 18)), (0.6, (14, 22, 56)), (1, (34, 48, 96))])
    bg = overlay(bg, dots(3, 260, [1, 1, 1, 2, 2, 3], (70, 230), 0.75, 1.6), 0.6)
    bg = blob(bg, (1150, 250, 1900, 1000), (120, 150, 255), 120, 170)
    finish(place(bg, pet, (150, 175, 255), 0.3, flip=True), title, "Starry night", o("02", "stars"))

    bg = gradient([(0, (2, 10, 18)), (0.6, (6, 32, 44)), (1, (10, 40, 46))])
    bg = overlay(bg, dots(11, 160, [1, 1, 1, 2, 2, 3], (70, 230), 0.75, 1.6), 0.6)
    bg = ridge(aurora(bg), (6, 16, 22), 1010, 5, (120, 260), 1)
    finish(place(bg, pet, (110, 240, 200), 0.26), title, "Northern lights", o("03", "aurora"))

    bg = gradient([(0, (16, 26, 44)), (0.55, (58, 82, 112)), (1, (150, 178, 204))])
    bg = ridge(bg, (96, 120, 152), 820, 21, (200, 400), 4)
    bg = blob(bg, (-300, 600, 2200, 1300), (170, 195, 220), 90, 120)
    bg = ridge(bg, (40, 58, 84), 980, 8, (90, 220), 2)
    bg = overlay(bg, dots(4, 220, [2, 3, 3, 4, 5, 7], (60, 190)), 2.5)
    bg = overlay(place(bg, pet, (230, 240, 255), 0.3), dots(9, 260, [2, 3, 3, 4, 5, 7], (60, 190)), 0.8)
    finish(bg, title, "Snowy mountains", o("04", "alps"))

    bg = gradient([(0, (22, 10, 26)), (0.45, (92, 36, 56)), (0.8, (214, 108, 60)), (1, (250, 170, 80))])
    bg = blob(bg, (1000, 500, 1600, 1100), (255, 200, 110), 220, 120)
    bg = overlay(bg, rays((1300, 820), (255, 220, 150)), 30)
    bg = overlay(bg, bokeh((255, 220, 140), 16, 13), 7)
    finish(place(bg, pet, (255, 210, 130), 0.34, flip=True), title, "Golden hour", o("05", "golden"))

    bg = blob(gradient([(0, (8, 8, 9)), (1, (34, 34, 36))]), (1050, 120, 1880, 1000), (120, 120, 124), 200, 190)
    finish(place(bg, pet, (255, 255, 255), 0.12, mono=True), title, "Portrait", o("06", "portrait"), 170)

    bg = gradient([(0, (6, 14, 22)), (0.6, (18, 46, 60)), (1, (40, 92, 104))])
    bg = blob(bg, (1120, 300, 1880, 1080), (90, 200, 210), 110, 170)
    bg = overlay(overlay(bg, bokeh((150, 230, 255), 18, 21, 0.4, 30), 8), rain(2), 1)
    finish(place(bg, pet, (140, 220, 235), 0.26), title, "Monsoon evening", o("07", "monsoon"))


if __name__ == "__main__":
    main()
