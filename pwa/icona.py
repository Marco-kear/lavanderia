# Icona del gioco: una lavatrice con la biancheria colorata (usata dal sito e dall'app Android)
from PIL import Image, ImageDraw

def icon(S, scale, bg=True):
    K = 4; N = S * K
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if bg:
        for y in range(N):
            t = y / N
            c = tuple(int(a + (b - a) * t) for a, b in zip((88, 165, 255), (36, 104, 222)))
            d.line([(0, y), (N, y)], fill=c + (255,))
    w = N * scale; x0 = (N - w) / 2; y0 = (N - w * 1.08) / 2; h = w * 1.08
    sh = w * .045
    d.rounded_rectangle([x0 + sh, y0 + sh * 1.4, x0 + w + sh, y0 + h + sh * 1.4], radius=w * .14, fill=(10, 40, 100, 70))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=w * .14, fill=(244, 247, 251, 255))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h * .22], radius=w * .14, fill=(47, 74, 107, 255))
    d.rectangle([x0, y0 + h * .12, x0 + w, y0 + h * .22], fill=(47, 74, 107, 255))
    d.ellipse([x0 + w * .74, y0 + h * .07, x0 + w * .82, y0 + h * .07 + w * .08], fill=(59, 227, 122, 255))
    d.rounded_rectangle([x0 + w * .12, y0 + h * .085, x0 + w * .5, y0 + h * .135], radius=w * .02, fill=(255, 255, 255, 120))
    cx = x0 + w / 2; cy = y0 + h * .6; R1 = w * .34
    d.ellipse([cx - R1, cy - R1, cx + R1, cy + R1], fill=(185, 195, 207, 255))
    R2 = R1 * .8
    d.ellipse([cx - R2, cy - R2, cx + R2, cy + R2], fill=(43, 108, 196, 255))
    for (ox, oy, r, col) in [(-.32, .18, .42, (255, 162, 43)), (.3, .22, .4, (255, 83, 87)), (0, -.2, .45, (162, 117, 255)), (.05, .45, .3, (37, 192, 122))]:
        rr = R2 * r; px = cx + ox * R2; py = cy + oy * R2
        d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=col + (255,))
    d.arc([cx - R2 * .72, cy - R2 * .72, cx + R2 * .72, cy + R2 * .72], 200, 260, fill=(255, 255, 255, 170), width=int(w * .03))
    return im.resize((S, S), Image.LANCZOS)


def rounded(im, r):
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], radius=r, fill=255)
    im = im.convert('RGBA'); im.putalpha(m); return im
