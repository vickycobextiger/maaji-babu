import os, sys, math, subprocess, json, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pappu_chars import pappu, guest

W, H, FPS, SR = 1080, 1920, 30, 44100
T = os.path.dirname(os.path.abspath(__file__))
EP = json.load(open(sys.argv[1], encoding="utf-8"))   # episode.json
A = sys.argv[2]                                         # folder with l01.wav, l02.wav ...
OUTFILE = sys.argv[3]
SERIES = "पप्पू का घर"
KIND = EP.get("guest", "chor")            # chor | malik | recovery | padosi
GUEST = EP.get("guest_name", "चोर")       # name tag
NIGHT = EP.get("scene", "night") == "night"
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
LINES = [(L["who"], "l%02d" % (i + 1), L["text"], L["p"], L["g"]) for i, L in enumerate(EP["lines"])]
GAP = {k: 0.2 for _, k, _, _, _ in LINES}
GAP[LINES[-1][1]] = 0.0

def trim(x):
    a = np.abs(x); thr = 0.02 * (a.max() + 1e-9)
    idx = np.where(a > thr)[0]
    if len(idx) == 0: return x
    s0 = max(0, idx[0] - int(0.05 * SR)); s1 = min(len(x), idx[-1] + int(0.1 * SR))
    return x[s0:s1]

clips = {}
for who, key, text, _, _ in LINES + [("P", "b6", "", "", "")]:
    path = f"{A}/{key}.wav" if key != "b6" else (f"{A}/outro.wav" if os.path.exists(f"{A}/outro.wav") else f"{T}/audio/outro_pappu.wav")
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
def p_spr(e, m):
    k = ("P", e, m)
    if k not in SPR: SPR[k] = pappu(e, m)
    return SPR[k]
def g_spr(e, m):
    k = ("G", e, m)
    if k not in SPR: SPR[k] = guest(KIND, e, m)
    return SPR[k]

# ---------------- background ----------------
def make_bg():
    top, bot = (np.array([30, 38, 84]), np.array([66, 74, 134])) if NIGHT else (np.array([190, 232, 226]), np.array([140, 204, 200]))
    g = np.linspace(0, 1, H)[:, None, None]
    bg = Image.fromarray(np.repeat((top * (1 - g) + bot * g).astype(np.uint8), W, axis=1))
    d = ImageDraw.Draw(bg)
    ink = (22, 24, 50) if NIGHT else (60, 80, 84)
    # cracks and peeling plaster
    pl = (84, 92, 150) if NIGHT else (214, 240, 234)
    d.polygon([(30, 1180), (120, 1150), (150, 1230), (90, 1300), (20, 1270)], fill=pl)
    d.line([(560, 740), (590, 800), (565, 850), (600, 920)], fill=ink, width=5)
    # floor
    d.rectangle([0, 1690, W, H], fill=(58, 48, 74) if NIGHT else (190, 150, 110))
    d.line([(0, 1690), (W, 1690)], fill=ink, width=8)
    for x in range(-200, W + 300, 170):
        d.line([(x, 1690), (x - 160, H)], fill=(46, 38, 60) if NIGHT else (168, 130, 92), width=4)
    # window
    d.rounded_rectangle([60, 770, 300, 1030], 14, fill=(16, 20, 52) if NIGHT else (150, 214, 250), outline=(110, 74, 50), width=14)
    d.ellipse([190, 800, 260, 870], fill=(255, 244, 190) if NIGHT else (255, 222, 90))
    d.line([(180, 770), (180, 1030)], fill=(110, 74, 50), width=9)
    # empty almirah, door open
    d.rectangle([440, 960, 690, 1690], fill=(120, 78, 50), outline=ink, width=8)
    d.rectangle([462, 984, 668, 1670], fill=(52, 34, 30))
    for y in (1150, 1320, 1490): d.rectangle([462, y, 668, y + 14], fill=(120, 78, 50))
    # cobweb inside
    for a in (0, 22, 45, 68, 90):
        ra = math.radians(a); d.line([(462, 984), (462 + 130 * math.cos(ra), 984 + 130 * math.sin(ra))], fill=(200, 200, 210), width=3)
    for q in (45, 85, 120): d.arc([462 - q, 984 - q, 462 + q, 984 + q], 0, 90, fill=(200, 200, 210), width=3)
    # room cobweb, top right
    for a in (90, 112, 135, 158, 180):
        ra = math.radians(a); d.line([(W, 740), (W + 190 * math.cos(ra), 740 + 190 * math.sin(ra))], fill=(170, 176, 210), width=3)
    for q in (60, 115, 170): d.arc([W - q, 740 - q, W + q, 740 + q], 90, 180, fill=(170, 176, 210), width=3)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.ellipse([90, 1795, 490, 1855], fill=(0, 0, 0, 90))
    bg = Image.alpha_composite(bg.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(8)))
    hd = ImageDraw.Draw(bg)
    hd.rounded_rectangle([150, 60, 930, 200], 70, fill=(255, 200, 40), outline=(255, 255, 255), width=8)
    hd.text((540, 128), SERIES, font=font(88), fill=(30, 34, 80), anchor="mm")
    sub = EP.get("subtitle", ""); sf = font(44, False); sw = sf.getlength(sub) / 2 + 40
    hd.rounded_rectangle([540 - sw, 210, 540 + sw, 280], 35, fill=(255, 255, 255))
    hd.text((540, 244), sub, font=sf, fill=(30, 34, 80), anchor="mm")
    return bg

BG = make_bg()

# ---------------- bubbles ----------------
P_HEAD = (290, 960)
G_HEAD = (790, 960)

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
    im = Image.new("RGBA", (W, 820), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0 = (W - bw) // 2
    y0 = 345
    col = (40, 96, 190) if who == "P" else (190, 50, 50)
    head = P_HEAD if who == "P" else G_HEAD
    # tail
    tx = int(np.clip(head[0], x0 + 80, x0 + bw - 80))
    tip = (head[0] + (40 if who == "P" else -40), min(y0 + bh + 100, 800))
    d.polygon([(tx - 40, y0 + bh - 10), (tx + 40, y0 + bh - 10), tip], fill=(0, 0, 0))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 50, fill=(255, 255, 255), outline=(0, 0, 0), width=8)
    d.polygon([(tx - 30, y0 + bh - 14), (tx + 30, y0 + bh - 14), (tip[0], tip[1] - 22)], fill=(255, 255, 255))
    # name tag
    name = "पप्पू" if who == "P" else GUEST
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
    d.text((490, 120), EP.get("stamp1", ""), font=font(96), fill=(168, 26, 52), anchor="mm", stroke_width=3, stroke_fill=(255, 255, 255))
    d.text((490, 250), EP.get("stamp2", ""), font=font(110), fill=(20, 20, 20), anchor="mm")
    return im.rotate(4, resample=Image.BICUBIC, expand=True)
STAMP = make_stamp()

# ---------------- end card ----------------
def circ(sprite, size, ring):
    ph = Image.new("RGBA", (400, 400), (255, 236, 170, 255))
    ph.alpha_composite(sprite.crop((60, 20, 460, 420)))
    ph = ph.convert("RGB").resize((size, size), Image.LANCZOS)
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
    arr = (np.array([255, 196, 50]) * (1 - g) + np.array([240, 110, 50]) * g).astype(np.uint8)
    bg = Image.fromarray(np.repeat(arr, W, axis=1)).convert("RGBA")
    d = ImageDraw.Draw(bg)
    rnd = random.Random(3)
    for _ in range(90):
        x, y, r = rnd.randint(0, W), rnd.randint(0, H), rnd.randint(6, 16)
        d.ellipse([x - r, y - r, x + r, y + r], fill=rnd.choice([(255, 240, 120), (255, 255, 255), (120, 230, 200), (255, 200, 230)]))
    d.text((540, 230), SERIES, font=font(120), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(120, 10, 40))
    return bg
END_BG = make_end_bg()
C_MAA = circ(pappu("smirk", 0), 400, (40, 96, 190))
C_BABU = circ(guest(KIND, "shock", 0), 400, (190, 50, 50))

def end_frame(tt):
    fr = END_BG.copy()
    d = ImageDraw.Draw(fr)
    def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
    # circles slide in
    for im, cx, cy, delay, name, col in ((C_MAA, 290, 700, 0.0, "पप्पू", (40, 96, 190)), (C_BABU, 790, 760, 0.15, GUEST, (190, 50, 50))):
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
        d.text((540, y), "फॉलो कीजिए!", font=font(100), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(120, 10, 40))
        d.text((540, y + 130), "कल कौन फँसेगा?", font=font(72, False), fill=(255, 245, 200), anchor="mm", stroke_width=4, stroke_fill=(120, 10, 40))
        d.text((540, y + 235), "अपने कंजूस दोस्त को भेजो", font=font(64), fill=(255, 230, 90), anchor="mm", stroke_width=4, stroke_fill=(120, 10, 40))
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
        me, be, speaking, L = timeline[0]["me"], timeline[0]["be"], None, None
    else:
        i, L = st
        me, be = L["me"], L["be"]
        speaking = L["who"] if tt < L["t1"] else None
    def mopen(who):
        if speaking != who: return 0
        e = envs[L["key"]]
        k = int((tt - L["t0"]) * FPS)
        return int(k < len(e) and e[k])
    mm, bm = mopen("P"), mopen("G")
    scared = be == "shock"
    # pappu
    py = 790 + 3 * math.sin(tt * 2.2) - (7 * abs(math.sin(tt * 14)) if speaking == "P" else 0)
    fr.alpha_composite(p_spr(me, mm), (30, int(py)))
    # guest: walks off once his pose is "gone"
    gx, gy, ge = 535 + (6 * math.sin(tt * 55) if scared else 0), 790 + 3 * math.sin(tt * 2.6 + 1) - (9 * abs(math.sin(tt * 16)) if speaking == "G" else 0), be
    if be == "gone" and L is not None and st[0] > 0:
        k = (tt - L["t0"]) / 0.6
        if k < 1 and timeline[st[0] - 1]["be"] != "gone":
            ge = timeline[st[0] - 1]["be"].replace("cry", "sad"); gx += 560 * k * k; gy -= 20 * abs(math.sin(tt * 18))
    if ge != "gone":
        gs = g_spr(ge, bm)
        if gx > W - gs.width: gs = gs.crop((0, 0, max(1, W - int(gx)), gs.height))
        fr.alpha_composite(gs, (int(gx), int(gy)))
    # bubble (stays until next line)
    if L is not None and tt < STAMP0:
        im, (cx, cy) = bubble(L["key"], L["who"], L["text"])
        a = (tt - L["t0"]) / 0.18
        if a < 1:
            s = 0.6 + 0.4 * (1 - (1 - a) ** 2) + 0.08 * math.sin(a * math.pi)
            sw, sh = int(W * s), int(820 * s)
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
            fr.alpha_composite(ims, (W // 2 - sw // 2, 530 - sh // 2))
    # zoom punch on the last line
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
