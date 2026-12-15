EXTRA = globals().get('SCENE_EXTRA', {})
# ====================================================================== part_b: frame composition + rendering
NOCAPS = os.environ.get('NOCAPS') == '1'
NOTITLE = os.environ.get('NOTITLE') == '1'

def draw_title(d, txt, t, t0, y, size):
    a = 1.0 if t0 < 0 else ease(prog(t, t0, t0 + 0.3))
    if a <= 0.01: return
    sc = 0.85 + 0.15 * a
    sz = int(size * sc); f = font(FB, sz)
    tw = sum(f.getlength(p) for p, _ in rich_parts(txt)) / S
    bw, bh = tw + 90, sz * 1.55
    d.rounded_rectangle(B(540 - bw / 2, y - bh / 2, 540 + bw / 2, y + bh / 2), s(bh / 2.2), fill=(18, 25, 44, int(245 * a)))
    rich(d, 540, y, txt, sz, a=int(255 * a))

def compose(c, t):
    z = CAMS['z']; cx, cy = CAMS['cx'], CAMS['cy']; sx, sy = CAMS['sx'], CAMS['sy']
    if c.mode != 'RGBA': c = c.convert('RGBA')
    bgc = Image.new('RGBA', c.size, BG + (255,)); bgc.alpha_composite(c); c = bgc
    a_ = 1 / z
    cpar = -(s(cx) + s(sx)) / z + s(cx)
    fpar = -(s(DY) + s(cy) + s(sy)) / z + s(cy)
    out = c.transform((s(W), s(H)), Image.AFFINE, (a_, 0, cpar, 0, a_, fpar), resample=Image.BILINEAR, fillcolor=BG + (255,))
    d = ImageDraw.Draw(out, 'RGBA')
    if not NOTITLE:
        for (txt, tt, t0, y, size) in TQ: draw_title(d, txt, tt, t0, y, size)
    if not NOCAPS: draw_caps(d, t)
    if CAMS['vig'] > 0.01:
        lay = Image.new('RGBA', out.size, CAMS['vcol'] + (0,)); lay.putalpha(vig_mask().point(lambda v: int(v * CAMS['vig'])))
        out.alpha_composite(lay)
    if CAMS['flash'] > 0.01:
        out.alpha_composite(Image.new('RGBA', out.size, CAMS['fcol'] + (int(255 * CAMS['flash']),)))
    return out.convert('RGB').reduce(S)

def frame(i, t):
    CUR[0] = i; dur = TIM[i][0]
    cam_reset(t, dur); TQ.clear()
    random.seed(int(t * 1000) + i * 7919)
    c = SCRIPT[i][0](t, dur)
    return compose(c, t)

def render_scene(i):
    dur = TIM[i][0]; n = int(round(dur * FPS))
    tmp = f'{OUT}/s{i}.tmp.mp4'; fin = f'{OUT}/s{i}.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp], stdin=subprocess.PIPE)
    for k in range(n):
        im = frame(i, k / FPS)
        p.stdin.write(im.tobytes())
    p.stdin.close(); rc = p.wait()
    if rc == 0: os.replace(tmp, fin)
    print('scene', i, 'frames', n, 'rc', rc)
