eout = lambda u: 1 - (1 - max(0., min(1., u))) ** 3
import cv2
DY = 0
R3 = '/home/claude/krak/r3d'; HP = '/home/claude/krak/'
PJ = {k: json.load(open(f'{HP}proj_{k}.json')) for k in ('ship','ear','erupt','dome','gauge','glass','globe','part','wall','end') if os.path.exists(f'{HP}proj_{k}.json')}
for _k in PJ:
    if True: PJ[_k] = {n: v[1:] + v[-1:] for n, v in PJ[_k].items()}      # projection was written with one frame lag
def pj(shot, name, t):
    a = PJ[shot][name]; f = clamp(t * 30, 0, len(a) - 1.001); i = int(f); u = f - i; j = min(i + 1, len(a) - 1)
    return (lerp(a[i][0], a[j][0], u) * 1080, lerp(a[i][1], a[j][1], u) * 1920)
def bg3d(shot, t):
    n = int(round(EVN[shot]['dur'] * 30)); k = max(0, min(int(round(t * 30)), n - 1)); im = cv2.imread(f'{R3}/{shot}/{k:04d}.jpg'); q = 1
    while im is None and q < 60: im = cv2.imread(f'{R3}/{shot}/{max(0, k - q):04d}.jpg'); q += 1
    im = cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_LANCZOS4)
    bl = cv2.GaussianBlur(im, (0, 0), 1.6); im = cv2.addWeighted(im, 1.45, bl, -0.45, 0)                    # crisp up after upscaling
    sm = cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA); hi = cv2.subtract(sm, (150, 150, 150, 0)); gl = cv2.resize(cv2.GaussianBlur(hi, (0, 0), 9), (1080, 1920)); im = cv2.addWeighted(im, 1, gl, 0.55, 0); CAMS['z'] += 0.04   # bloom
    return im
def glow(im, x, y, rx, ry, col, a, ang=0.0):
    """soft additive light blob on a BGR uint8 frame"""
    if a <= 0.01: return
    h, w = 480, 270; L = np.zeros((h, w, 3), np.float32)
    cv2.ellipse(L, (int(x / 4 * 16), int(y / 4 * 16)), (max(1, int(rx / 4 * 16)), max(1, int(ry / 4 * 16))), ang, 0, 360, tuple(float(c) * a for c in col[::-1]), -1, cv2.LINE_AA, 4)
    L = cv2.GaussianBlur(L, (0, 0), max(1.0, min(rx, ry) / 7)); im[:] = cv2.add(im, cv2.resize(L, (1080, 1920)).clip(0, 255).astype(np.uint8))
def canvas(im):
    im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB); return Image.fromarray(cv2.resize(im, (2160, 3840), interpolation=cv2.INTER_LINEAR))
def card(d, x0, y0, x1, y1, a=1.0):
    d.rounded_rectangle(B(x0, y0, x1, y1), s(30), fill=(8, 12, 26, int(190 * a)), outline=(150, 170, 215, int(90 * a)), width=si(2))
def txt(d, x, y, tx, size, col=WHITE, a=1.0, anchor='mm', med=False):
    a = clamp(a); f = font(FS if med else FB, size)
    if a <= .01: return
    if a > .99: d.text((s(x), s(y)), tx, font=f, fill=tuple(col)[:3], anchor=anchor); return
    bb = f.getbbox(tx, anchor=anchor); w, h = int(bb[2] - bb[0]) + 8, int(bb[3] - bb[1]) + 8; m = Image.new('L', (w, h), 0)      # PIL ignores alpha for text: blend by mask
    ImageDraw.Draw(m).text((4 - bb[0], 4 - bb[1]), tx, font=f, fill=int(255 * a), anchor=anchor); d._image.paste(tuple(col)[:3], (int(s(x) + bb[0] - 4), int(s(y) + bb[1] - 4)), m)
def bar(d, x0, y, x1, u, col, a=1.0, h=26):
    d.rounded_rectangle(B(x0, y - h / 2, x1, y + h / 2), s(h / 2), fill=(255, 255, 255, int(38 * a)))
    if u > 0.004: d.rounded_rectangle(B(x0, y - h / 2, x0 + max(h, (x1 - x0) * clamp(u)), y + h / 2), s(h / 2), fill=tuple(col) + (int(255 * a),))
def slow(d, tag, a=1.0):
    w = font(FB, 28).getlength(tag) / S; d.rounded_rectangle(B(540 - w / 2 - 40, 246, 540 + w / 2 + 24, 298), s(26), fill=(8, 12, 26, int(190 * a))); d.ellipse(B(540 - w / 2 - 24, 266, 540 - w / 2 - 12, 278), fill=(255, 80, 70, int(255 * a))); txt(d, 548, 272, tag, 28, (150, 210, 255), a)
def ring(d, x, y, r, a, col=(255, 255, 255), w=6):
    if a > .01: d.ellipse(B(x - r, y - r, x + r, y + r), outline=tuple(col) + (int(255 * a),), width=si(w))

