"""Shared basics for @daily.thermodynamics renders (rebuilt 15.12.2026)."""
import math
from PIL import ImageFont

W, H, S, FPS = 1080, 1920, 2, 30
FB = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
FS = '/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
BG = (10, 14, 26)
WHITE = (245, 247, 252)
YELLOW = (255, 214, 60)
ORANGE = (255, 150, 50)
CYAN = (90, 210, 255)
GREEN = (110, 225, 120)
GREY = (140, 150, 175)
CUR = [0]

_F = {}
def font(path, size):
    key = (path, int(size))
    if key not in _F: _F[key] = ImageFont.truetype(path, max(4, int(size * S)))
    return _F[key]

def s(v): return v * S
def si(v): return max(1, int(round(v * S)))
def B(x0, y0, x1, y1): return [s(min(x0, x1)), s(min(y0, y1)), s(max(x0, x1)), s(max(y0, y1))]
def clamp(v, a=0.0, b=1.0): return a if v < a else b if v > b else v
def lerp(a, b, u): return a + (b - a) * u
def lerpc(a, b, u):
    u = clamp(u); return tuple(int(round(x + (y - x) * u)) for x, y in zip(a, b))
def ease(u):
    u = clamp(u); return 1 - (1 - u) ** 3
def easeio(u):
    u = clamp(u); return 3 * u * u - 2 * u * u * u
def prog(t, t0, t1):
    if t1 <= t0: return 1.0 if t >= t1 else 0.0
    return clamp((t - t0) / (t1 - t0))

def rich_parts(txt):
    """'a *b c* d' -> [(text, emph)]"""
    out = []; emph = False
    for k, seg in enumerate(txt.split('*')):
        if seg: out.append((seg, emph))
        emph = not emph
    return out

def rich(d, x, y, txt, size, col=WHITE, ecol=YELLOW, anchor='mm', a=255):
    f = font(FB, size); parts = rich_parts(txt)
    tw = sum(f.getlength(p) for p, _ in parts)
    xx = s(x) - (tw / 2 if anchor[0] == 'm' else 0)
    for p, e in parts:
        d.text((xx, s(y)), p, font=f, fill=(ecol if e else col) + (a,), anchor='l' + anchor[1])
        xx += f.getlength(p)
    return tw / S

def over(c, lay, xy=(0, 0)):
    """alpha-blend an RGBA layer onto c (works for RGB and RGBA canvases)"""
    if c.mode == 'RGBA': c.alpha_composite(lay, xy)
    else: c.paste(lay, xy, lay)
