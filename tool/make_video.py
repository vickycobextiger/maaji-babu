import os, sys, math, subprocess, json, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chars import maaji, babu, chappal, Pen

W, H, FPS, SR = 1080, 1920, 30, 44100
T = os.path.dirname(os.path.abspath(__file__))
EP = json.load(open(sys.argv[1], encoding="utf-8"))   # episode.json
A = sys.argv[2]                                         # folder with l01.wav, l02.wav ...
OUTFILE = sys.argv[3]
MODE = sys.argv[4] if len(sys.argv) > 4 else "full"
V = os.path.dirname(os.path.abspath(OUTFILE)) or "."
F8 = f"{T}/fonts/baloo800.ttf"
F7 = f"{T}/fonts/baloo700.ttf"

def font(sz, b=True):
    return ImageFont.truetype(F8 if b else F7, sz, layout_engine=ImageFont.Layout.RAQM)

def load_wav(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

# ---------------- script ----------------
LINES = [(L["who"], "l%02d" % (i + 1), L["text"], L["me"], L["be"]) for i, L in enumerate(EP["lines"])]
GAP = {k: 0.2 for _, k, _, _, _ in LINES}
GAP[LINES[-1][1]] = 0.0

def trim(x):
    a = np.abs(x); thr = 0.02 * (a.max() + 1e-9)
    idx = np.where(a > thr)[0]
    if len(idx) == 0: return x
    s0 = max(0, idx[0] - int(0.05 * SR)); s1 = min(len(x), idx[-1] + int(0.1 * SR))
    return x[s0:s1]

clips = {}
for who, key, text, _, _ in LINES + [("B", "b6", "", "", "")]:
    path = f"{A}/{key}.wav" if key != "b6" else (f"{A}/outro.wav" if os.path.exists(f"{A}/outro.wav") else f"{T}/audio/outro.wav")
    if os.path.exists(path):
        clips[key] = trim(load_wav(path))
    else:  # placeholder silence while voice is pending
        clips[key] = np.zeros(int(SR * max(1.0, 0.085 * len(text))), np.float32)
        print("placeholder", key)

t = 0.4
timeline = []
for who, key, text, me, be in LINES:
    d = len(clips[key]) / SR
    timeline.append(dict(who=who, key=key, text=text, me=me, be=be, t0=t, t1=t + d))
    t += d + GAP[key]
STAMP0 = t + 0.15
STAMP1 = STAMP0 + 1.8
END0 = STAMP1
END1 = END0 + 0.5 + len(clips["b6"]) / SR + 1.3
TOTAL = END1
NF = int(round(TOTAL * FPS))
print("total", round(TOTAL, 2), "frames", NF)

# ---------------- lip sync envelopes ----------------
def envelope(x):
    n = int(math.ceil(len(x) / SR * FPS))
    hop = SR // FPS
    r = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    if r.max() <= 0:
        return np.zeros(n, bool)
    o = r > 0.22 * r.max()
    # alternate open/closed for a talky look
    out = o.copy()
    for i in range(n):
        if o[i] and (i // 2) % 2 == 1 and r[i] < 0.6 * r.max():
            out[i] = False
    return out
envs = {k: envelope(v) for k, v in clips.items()}

# ---------------- sprites ----------------
SPR = {}
def maa_spr(e, m):
    k = ("M", e, m)
    if k not in SPR: SPR[k] = maaji(e, m)
    return SPR[k]
def babu_spr(e, m):
    k = ("B", e, m)
    if k not in SPR: SPR[k] = babu(e, m, phone=True)
    return SPR[k]

# ---------------- background ----------------
def make_bg():
    bg = Image.new("RGB", (W, H))
    top, bot = np.array([255, 232, 200]), np.array([250, 200, 150])
    g = np.linspace(0, 1, H)[:, None, None]
    arr = (top * (1 - g) + bot * g).astype(np.uint8)
    arr = np.repeat(arr, W, axis=1)
    bg = Image.fromarray(arr)
    d = ImageDraw.Draw(bg)
    # wallpaper motif
    for y in range(300, 1700, 120):
        for x in range((y // 120) % 2 * 60, W, 120):
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(246, 206, 160))
    # dado band
    d.rectangle([0, 1480, W, 1500], fill=(200, 120, 70))
    d.rectangle([0, 1500, W, 1720], fill=(236, 170, 110))
    # floor
    d.rectangle([0, 1720, W, H], fill=(170, 105, 62))
    for x in range(-200, W + 200, 140):
        d.line([(x, 1720), (x - 140, H)], fill=(150, 90, 52), width=4)
    d.line([(0, 1720), (W, 1720)], fill=(120, 70, 40), width=6)
    # window
    d.rounded_rectangle([680, 760, 1020, 1120], 20, fill=(150, 210, 245), outline=(120, 70, 40), width=14)
    d.ellipse([880, 800, 960, 880], fill=(255, 230, 120))
    d.line([(850, 760), (850, 1120)], fill=(120, 70, 40), width=10)
    d.line([(680, 940), (1020, 940)], fill=(120, 70, 40), width=10)
    # curtains
    d.polygon([(660, 740), (750, 740), (720, 1150), (660, 1150)], fill=(230, 80, 90))
    d.polygon([(950, 740), (1040, 740), (1040, 1150), (980, 1150)], fill=(230, 80, 90))
    d.rectangle([640, 728, 1060, 744], fill=(120, 70, 40))
    # wall clock
    d.ellipse([60, 760, 190, 890], fill=(255, 255, 255), outline=(120, 70, 40), width=10)
    d.line([(125, 825), (125, 785)], fill=(40, 30, 30), width=6)
    d.line([(125, 825), (155, 840)], fill=(40, 30, 30), width=6)
    # plant
    d.polygon([(960, 1640), (1060, 1640), (1045, 1760), (975, 1760)], fill=(200, 90, 50), outline=(110, 50, 30))
    for a in range(-60, 70, 25):
        r = math.radians(a - 90)
        d.ellipse([1010 + 110 * math.cos(r) - 30, 1640 + 110 * math.sin(r) - 50, 1010 + 110 * math.cos(r) + 30, 1640 + 110 * math.sin(r) + 50], fill=(70, 160, 80))
    # shadows under feet
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse([120, 1800, 540, 1860], fill=(0, 0, 0, 70))
    sd.ellipse([620, 1800, 960, 1855], fill=(0, 0, 0, 70))
    bg = Image.alpha_composite(bg.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(8)))
    # header
    hd = ImageDraw.Draw(bg)
    hd.rounded_rectangle([110, 60, 970, 200], 70, fill=(168, 26, 52), outline=(255, 255, 255), width=8)
    hd.text((540, 128), "माँ जी और बाबू", font=font(84), fill=(255, 220, 90), anchor="mm", stroke_width=4, stroke_fill=(90, 10, 25))
    hd.rounded_rectangle([250, 210, 830, 280], 35, fill=(255, 255, 255))
    hd.text((540, 244), EP.get("subtitle", ""), font=font(44, False), fill=(168, 26, 52), anchor="mm")
    return bg

BG = make_bg()

# ---------------- bubbles ----------------
MAA_HEAD = (330, 900)
BABU_HEAD = (790, 1150)

def wrap(text, f, maxw):
    words, lines, cur = text.split(" "), [], ""
    for w_ in words:
        tryl = (cur + " " + w_).strip()
        if f.getlength(tryl) <= maxw: cur = tryl
        else: lines.append(cur); cur = w_
    lines.append(cur)
    return lines

BUB = {}
def bubble(key, who, text):
    if key in BUB: return BUB[key]
    f = font(70)
    lines = wrap(text, f, 820)
    lh = 98
    bw = int(max(f.getlength(l) for l in lines)) + 110
    bw = max(bw, 420)
    bh = lh * len(lines) + 90
    im = Image.new("RGBA", (W, 700), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0 = (W - bw) // 2
    y0 = 340 - 60 * max(0, len(lines) - 2)
    col = (168, 26, 52) if who == "M" else (110, 140, 20)
    head = MAA_HEAD if who == "M" else BABU_HEAD
    # tail
    tx = int(np.clip(head[0], x0 + 80, x0 + bw - 80))
    tip = (head[0] + (40 if who == "M" else -40), y0 + bh + 110)
    d.polygon([(tx - 40, y0 + bh - 10), (tx + 40, y0 + bh - 10), tip], fill=(0, 0, 0))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 50, fill=(255, 255, 255), outline=(0, 0, 0), width=8)
    d.polygon([(tx - 30, y0 + bh - 14), (tx + 30, y0 + bh - 14), (tip[0], tip[1] - 22)], fill=(255, 255, 255))
    # name tag
    name = "माँ जी" if who == "M" else "बाबू"
    nf = font(44)
    nw = int(nf.getlength(name)) + 50
    d.rounded_rectangle([x0 + 30, y0 - 38, x0 + 30 + nw, y0 + 30], 30, fill=col, outline=(255, 255, 255), width=5)
    d.text((x0 + 30 + nw // 2, y0 - 4), name, font=nf, fill=(255, 255, 255), anchor="mm")
    for i, l in enumerate(lines):
        d.text((W // 2, y0 + 60 + i * lh + lh // 2 - 10), l, font=f, fill=(30, 20, 20), anchor="mm")
    BUB[key] = (im, (W // 2, y0 + bh // 2))
    return BUB[key]

# ---------------- stamp ----------------
def make_stamp():
    im = Image.new("RGBA", (980, 360), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 960, 340], 40, fill=(255, 214, 40), outline=(0, 0, 0), width=10)
    d.text((440, 120), EP.get("stamp1", ""), font=font(96), fill=(168, 26, 52), anchor="mm", stroke_width=3, stroke_fill=(255, 255, 255))
    d.text((440, 250), EP.get("stamp2", ""), font=font(110), fill=(20, 20, 20), anchor="mm")
    p = Pen(980, 360)
    chappal(p, 820, 180, -25)
    ch = p.done()
    im.alpha_composite(ch)
    return im.rotate(4, resample=Image.BICUBIC, expand=True)
STAMP = make_stamp()

# ---------------- end card ----------------
def circ(path, size, ring):
    ph = Image.open(path).convert("RGB").resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(m).ellipse([0, 0, size * 4 - 1, size * 4 - 1], fill=255)
    m = m.resize((size, size), Image.LANCZOS)
    out = Image.new("RGBA", (size + 40, size + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    d.ellipse([0, 0, size + 39, size + 39], fill=ring)
    d.ellipse([10, 10, size + 29, size + 29], fill=(255, 255, 255))
    out.paste(ph, (20, 20), m)
    return out

def make_end_bg():
    g = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array([255, 150, 60]) * (1 - g) + np.array([230, 60, 110]) * g).astype(np.uint8)
    bg = Image.fromarray(np.repeat(arr, W, axis=1)).convert("RGBA")
    d = ImageDraw.Draw(bg)
    rnd = random.Random(3)
    for _ in range(90):
        x, y, r = rnd.randint(0, W), rnd.randint(0, H), rnd.randint(6, 16)
        d.ellipse([x - r, y - r, x + r, y + r], fill=rnd.choice([(255, 240, 120), (255, 255, 255), (120, 230, 200), (255, 200, 230)]))
    d.text((540, 230), "माँ जी और बाबू", font=font(110), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(120, 10, 40))
    return bg
END_BG = make_end_bg()
C_MAA = circ(f"{T}/img/maa_toon.png", 400, (168, 26, 52))
C_BABU = circ(f"{T}/img/babu_toon.png", 400, (140, 170, 20))

def end_frame(tt):
    fr = END_BG.copy()
    d = ImageDraw.Draw(fr)
    def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
    # circles slide in
    for im, cx, cy, delay, name, col in ((C_MAA, 290, 700, 0.0, "माँ जी", (168, 26, 52)), (C_BABU, 790, 760, 0.15, "बाबू", (110, 140, 20))):
        k = ease((tt - delay) / 0.45)
        if k <= 0: continue
        s = 0.3 + 0.7 * k + 0.04 * math.sin(max(0, tt - delay) * 5) * (k >= 1)
        sz = int(im.width * s)
        ims = im.resize((sz, sz), Image.LANCZOS)
        fr.alpha_composite(ims, (int(cx - sz / 2), int(cy - sz / 2)))
        if k > 0.9:
            nf = font(56)
            nw = int(nf.getlength(name)) + 60
            d.rounded_rectangle([cx - nw // 2, cy + 200, cx + nw // 2, cy + 280], 40, fill=col, outline=(255, 255, 255), width=5)
            d.text((cx, cy + 238), name, font=nf, fill=(255, 255, 255), anchor="mm")
    k = ease((tt - 0.4) / 0.4)
    if k > 0:
        y = 1200 + (1 - k) * 80
        d.text((540, y), "को फॉलो कीजिए!", font=font(100), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(120, 10, 40))
        d.text((540, y + 130), "कल की कहानी के लिए", font=font(72, False), fill=(255, 245, 200), anchor="mm", stroke_width=4, stroke_fill=(120, 10, 40))
        d.text((540, y + 235), "अपनी मम्मी को भेजो 😂".replace(" 😂", ""), font=font(64), fill=(255, 230, 90), anchor="mm", stroke_width=4, stroke_fill=(120, 10, 40))
    k = ease((tt - 0.8) / 0.4)
    if k > 0:
        s = 1 + 0.06 * math.sin(tt * 7)
        bw, bh = int(520 * s), int(140 * s)
        cx, cy = 540, 1740
        d.rounded_rectangle([cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2], bh // 2, fill=(255, 255, 255), outline=(120, 10, 40), width=8)
        d.text((cx, cy), "+ FOLLOW", font=font(int(78 * s)), fill=(230, 40, 80), anchor="mm")
        # pointing hand-ish arrow
        ay = 1600 + 12 * math.sin(tt * 8)
        d.polygon([(540, ay + 40), (500, ay - 10), (580, ay - 10)], fill=(255, 255, 255))
        d.rectangle([525, ay - 60, 555, ay - 8], fill=(255, 255, 255))
    return fr

# ---------------- frame composer ----------------
def state_at(tt):
    cur = None
    for i, L in enumerate(timeline):
        if tt >= L["t0"]: cur = (i, L)
    return cur

def frame(fi):
    tt = fi / FPS
    if tt >= END0:
        return end_frame(tt - END0).convert("RGB")
    fr = BG.copy()
    st = state_at(tt)
    if st is None:
        me, be, speaking, L = "normal", "smug", None, None
    else:
        i, L = st
        me, be = L["me"], L["be"]
        speaking = L["who"] if tt < L["t1"] else None
    def mopen(who):
        if speaking != who: return 0
        e = envs[L["key"]]
        k = int((tt - L["t0"]) * FPS)
        return int(k < len(e) and e[k])
    mm, bm = mopen("M"), mopen("B")
    scared = be == "scared"
    # maa
    ms = maa_spr(me, mm)
    my = 660 + 3 * math.sin(tt * 2.2) - (8 * abs(math.sin(tt * 14)) if speaking == "M" else 0)
    fr.alpha_composite(ms, (10, int(my)))
    # babu
    bs = babu_spr(be, bm)
    bx = 555 + (7 * math.sin(tt * 55) if scared else 0)
    by = 920 + 3 * math.sin(tt * 2.6 + 1) - (10 * abs(math.sin(tt * 16)) if speaking == "B" else 0)
    if scared:
        by -= 25 * max(0, 1 - (tt - timeline[-1]["t0"]) * 3)
    fr.alpha_composite(bs, (int(bx), int(by)))
    # bubble (stays until next line)
    if L is not None and tt < STAMP0:
        im, (cx, cy) = bubble(L["key"], L["who"], L["text"])
        a = (tt - L["t0"]) / 0.18
        if a < 1:
            s = 0.6 + 0.4 * (1 - (1 - a) ** 2) + 0.08 * math.sin(a * math.pi)
            sw, sh = int(W * s), int(700 * s)
            ims = im.resize((sw, sh), Image.BILINEAR)
            fr.alpha_composite(ims, (int(cx - cx * s), int(cy - cy * s)))
        else:
            fr.alpha_composite(im)
    # stamp
    if tt >= STAMP0:
        a = (tt - STAMP0) / 0.28
        s = min(1.0, a) * 1.0 + (0.12 * math.sin(min(a, 1) * math.pi))
        if s > 0.02:
            sw, sh = int(STAMP.width * s), int(STAMP.height * s)
            ims = STAMP.resize((sw, sh), Image.BILINEAR)
            fr.alpha_composite(ims, (W // 2 - sw // 2, 520 - sh // 2))
    # zoom punch on maa's last line
    m5 = timeline[-1]
    z = 0
    if m5["t0"] <= tt < m5["t0"] + 0.5:
        a = (tt - m5["t0"]) / 0.5
        z = 0.10 * math.sin(a * math.pi) + 0.04 * a
    elif tt >= m5["t0"] + 0.5:
        z = 0.04
    if z > 0:
        s = 1 + z
        big = fr.resize((int(W * s), int(H * s)), Image.BILINEAR)
        ox, oy = int((W * s - W) * 0.35), int((H * s - H) * 0.6)
        fr = big.crop((ox, oy, ox + W, oy + H))
    return fr.convert("RGB")

# ---------------- audio ----------------
def build_audio():
    n = int(TOTAL * SR) + SR
    voice = np.zeros(n, np.float32)
    def put(buf, x, t0, g=1.0):
        i = int(t0 * SR); buf[i:i + len(x)] += x[: max(0, n - i)] * g
    for L in timeline:
        put(voice, clips[L["key"]], L["t0"])
    put(voice, clips["b6"], END0 + 0.5)
    sfx = np.zeros(n, np.float32)
    tt = np.arange(int(0.07 * SR)) / SR
    pop = (np.sin(2 * np.pi * (700 + 900 * tt / tt[-1]) * tt) * np.exp(-tt * 45)).astype(np.float32) * 0.25
    for L in timeline:
        put(sfx, pop, L["t0"])
    m5 = timeline[-1]["t0"]
    rng = np.random.default_rng(1)
    w_ = int(0.4 * SR); tw = np.arange(w_) / SR
    noise = rng.standard_normal(w_).astype(np.float32)
    # whoosh: band-ish noise with swelling envelope
    k = np.ones(30) / 30
    whoosh = np.convolve(noise, k, mode="same") * np.sin(np.pi * tw / tw[-1]) ** 2 * 0.6
    put(sfx, whoosh.astype(np.float32), max(0, m5 - 0.25))
    # thwack + boing for stamp
    tb = np.arange(int(0.35 * SR)) / SR
    thump = (np.sin(2 * np.pi * 90 * tb) * np.exp(-tb * 18) * 0.8 + rng.standard_normal(len(tb)) * np.exp(-tb * 60) * 0.4).astype(np.float32)
    put(sfx, thump, STAMP0)
    tb2 = np.arange(int(0.6 * SR)) / SR
    boing = (np.sin(2 * np.pi * (220 + 60 * np.sin(2 * np.pi * 12 * tb2)) * tb2) * np.exp(-tb2 * 5) * 0.3).astype(np.float32)
    put(sfx, boing, STAMP0 + 0.1)
    # ding at end card
    td = np.arange(int(0.8 * SR)) / SR
    ding = ((np.sin(2 * np.pi * 1320 * td) + 0.5 * np.sin(2 * np.pi * 1980 * td)) * np.exp(-td * 6) * 0.18).astype(np.float32)
    put(sfx, ding, END0)
    # music: plucked chords, Karplus-Strong
    def pluck(freq, dur, amp):
        N = int(SR / freq); buf = rng.uniform(-1, 1, N).astype(np.float32)
        out = np.zeros(int(dur * SR), np.float32)
        for i in range(len(out)):
            out[i] = buf[i % N]
            buf[i % N] = 0.996 * 0.5 * (buf[i % N] + buf[(i + 1) % N])
        return out * amp
    notes = {"C": [261.6, 329.6, 392.0], "G": [196.0, 246.9, 293.7], "Am": [220.0, 261.6, 329.6], "F": [174.6, 220.0, 261.6]}
    beat = 60 / 108
    cache = {}
    music = np.zeros(n, np.float32)
    prog = ["C", "G", "Am", "F"]
    t0, bi = 0.0, 0
    patt = [0, 2, 1, 2, 0, 2, 1, 2]
    while t0 < TOTAL:
        ch = prog[(bi // 8) % 4]
        f = notes[ch][patt[bi % 8]] * (1 if bi % 2 == 0 else 2)
        key = round(f, 1)
        if key not in cache: cache[key] = pluck(f, 0.5, 0.22)
        put(music, cache[key], t0)
        if bi % 8 == 0:
            if ("b", ch) not in cache: cache[("b", ch)] = pluck(notes[ch][0] / 2, 1.2, 0.35)
            put(music, cache[("b", ch)], t0)
        t0 += beat / 2; bi += 1
    # duck music under voice
    env = np.abs(voice)
    win = int(0.15 * SR)
    env = np.convolve(env, np.ones(win) / win, mode="same")
    duck = 1 - 0.55 * np.clip(env / 0.02, 0, 1)
    mix = voice * 1.0 + sfx + music * 0.35 * duck
    mix = mix[: int(TOTAL * SR)]
    peak = np.max(np.abs(mix))
    if peak > 0.95: mix *= 0.95 / peak
    pcm = (mix * 32767).astype(np.int16)
    import wave
    with wave.open(os.path.join(V, "mix.wav"), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(pcm.tobytes())

if __name__ == "__main__":
    if MODE == "stills":
        pts = [timeline[0]["t0"] + 0.5, timeline[len(timeline)//2]["t0"] + 0.3, timeline[-1]["t0"] + 0.6, STAMP0 + 0.6, END0 + 1.8]
        ims = [frame(int(p * FPS)).resize((360, 640)) for p in pts]
        c = Image.new("RGB", (360 * len(ims), 640))
        for j, im in enumerate(ims): c.paste(im, (j * 360, 0))
        c.save(OUTFILE, quality=85)
        print("stills ok")
    else:
        build_audio()
        tmp = OUTFILE + ".tmp.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-i", os.path.join(V, "mix.wav"), "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                               "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
        for fi in range(NF):
            ff.stdin.write(frame(fi).tobytes())
        ff.stdin.close()
        if ff.wait() == 0:
            os.replace(tmp, OUTFILE)
            print("done", round(TOTAL, 1), "sec")
