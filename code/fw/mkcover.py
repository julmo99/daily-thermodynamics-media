"""Cover: big two-line question in a dark box + small tag pill, on a clean frame (NOCAPS=1 NOTITLE=1)."""
import sys
sys.path.insert(0, '/home/claude/fw')
from PIL import Image, ImageDraw, ImageFont
FB = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'

def _fit(text, size, maxw):
    while size > 30:
        f = ImageFont.truetype(FB, size)
        if f.getlength(text) <= maxw: return f
        size -= 2
    return ImageFont.truetype(FB, size)

def make(frame, l1, l2, tag, out, color=(255, 170, 60), y=300):
    im = Image.open(frame).convert('RGBA').resize((1080, 1920))
    d = ImageDraw.Draw(im, 'RGBA')
    f1 = _fit(l1, 76, 950); f2 = _fit(l2, 96, 950)
    h1, h2 = f1.size * 1.15, f2.size * 1.15
    bh = h1 + h2 + 110; y0 = y - bh / 2
    d.rounded_rectangle([30, y0, 1050, y0 + bh], 46, fill=(14, 19, 34, 238))
    d.text((540, y0 + 40 + h1 / 2), l1, font=f1, fill=(255, 255, 255), anchor='mm')
    d.text((540, y0 + 40 + h1 + h2 / 2), l2, font=f2, fill=color, anchor='mm')
    ft = ImageFont.truetype(FB, 30); tw = ft.getlength(tag)
    ty = y0 + bh - 28
    d.rounded_rectangle([540 - tw / 2 - 40, ty - 24, 540 + tw / 2 + 24, ty + 24], 24, fill=(14, 19, 34), outline=color, width=3)
    d.ellipse([540 - tw / 2 - 26, ty - 7, 540 - tw / 2 - 12, ty + 7], fill=color)
    d.text((540 + 8, ty), tag, font=ft, fill=(255, 255, 255), anchor='mm')
    im.convert('RGB').save(out, quality=92)

if __name__ == '__main__':
    make(*sys.argv[1:6])
