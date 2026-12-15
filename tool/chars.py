"""Cartoon sprites for Maa ji and Babu, drawn with PIL at 2x and downscaled."""
import os
from PIL import Image, ImageDraw, ImageFont
import math

S = 2  # supersample
OUT = (40, 28, 30)  # outline colour
OW = 5  # outline width (1x)

def _c(v):
    return [int(x * S) for x in v]

class Pen:
    def __init__(self, w, h):
        self.img = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)
        self.w, self.h = w, h

    def ell(self, box, fill, ow=OW, outline=OUT):
        self.d.ellipse(_c(box), fill=fill, outline=outline if ow else None, width=int(ow * S))

    def rrect(self, box, r, fill, ow=OW, outline=OUT):
        self.d.rounded_rectangle(_c(box), radius=int(r * S), fill=fill, outline=outline if ow else None, width=int(ow * S))

    def poly(self, pts, fill, ow=OW, outline=OUT):
        p = [(x * S, y * S) for x, y in pts]
        self.d.polygon(p, fill=fill)
        if ow:
            self.d.line(p + [p[0]], fill=outline, width=int(ow * S), joint="curve")

    def line(self, pts, fill, w, outline=OUT, ow=OW):
        p = [(x * S, y * S) for x, y in pts]
        if ow:
            self.d.line(p, fill=outline, width=int((w + 2 * ow) * S), joint="curve")
            for x, y in (p[0], p[-1]):
                r = (w / 2 + ow) * S
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=outline)
        self.d.line(p, fill=fill, width=int(w * S), joint="curve")
        for x, y in p:
            r = w / 2 * S
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def arc(self, box, a0, a1, fill=OUT, w=OW):
        self.d.arc(_c(box), a0, a1, fill=fill, width=int(w * S))

    def done(self):
        return self.img.resize((self.w, self.h), Image.LANCZOS)


SKIN_M = (176, 112, 74)
SKIN_M_SH = (150, 92, 58)
SAREE = (168, 26, 52)
SAREE_D = (130, 16, 40)
GOLD = (240, 186, 60)
BLOUSE = (34, 110, 74)
HAIR = (30, 24, 26)


def chappal(p, cx, cy, ang):
    """Blue rubber hawai chappal centred at cx,cy rotated by ang degrees."""
    tmp = Pen(220, 220)
    tmp.ell((65, 10, 155, 210), (60, 120, 220), ow=6)
    tmp.ell((80, 30, 140, 190), (235, 240, 250), ow=0)
    tmp.line([(84, 95), (110, 55), (136, 95)], (40, 90, 200), 12, ow=4)
    im = tmp.img.rotate(ang, resample=Image.BICUBIC, expand=False)
    p.img.alpha_composite(im, (int((cx - 110) * S), int((cy - 110) * S)))


def maaji(expr="normal", mouth=0):
    """expr: normal | eyebrow | hip | angry. mouth 0 closed, 1 open."""
    W, H = 640, 1180
    p = Pen(W, H)
    cx = 320
    # --- arms behind body for raised pose drawn later
    # saree skirt
    p.poly([(190, 690), (450, 690), (520, 1150), (120, 1150)], SAREE)
    p.d.rectangle(_c((124, 1100, 516, 1132)), fill=GOLD)
    for i in range(8):
        x = 160 + i * 46
        p.ell((x, 1104, x + 22, 1126), (200, 60, 70), ow=0)
    # pleats
    for x in (290, 320, 350):
        p.line([(x, 720), (x + (x - 320) * 0.5, 1095)], SAREE_D, 4, ow=0)
    # sandals
    p.ell((215, 1130, 300, 1170), (120, 70, 40))
    p.ell((340, 1130, 425, 1170), (120, 70, 40))
    # left arm (viewer left)
    if expr == "hip":
        p.line([(200, 430), (110, 560), (195, 690)], SKIN_M, 52)
        p.ell((170, 660, 230, 720), SKIN_M)
        for k in range(3):
            p.ell((150 + k * 6, 605 + k * 12, 200 + k * 6, 625 + k * 12), [(230, 40, 60), GOLD, (40, 140, 90)][k], ow=2)
    else:
        p.line([(205, 430), (175, 560), (165, 700)], SKIN_M, 52)
        p.ell((135, 680, 195, 745), SKIN_M)
        for k in range(3):
            p.ell((138, 640 + k * 12, 196, 660 + k * 12), [(230, 40, 60), GOLD, (40, 140, 90)][k], ow=2)
    # right arm
    if expr == "angry":
        p.line([(440, 430), (530, 300), (560, 170)], SKIN_M, 52)
        for k in range(3):
            p.ell((532, 205 + k * 12, 590, 225 + k * 12), [(230, 40, 60), GOLD, (40, 140, 90)][k], ow=2)
        chappal(p, 565, 105, -20)
        p.ell((530, 140, 595, 200), SKIN_M)
    else:
        p.line([(435, 430), (465, 560), (475, 700)], SKIN_M, 52)
        p.ell((445, 680, 505, 745), SKIN_M)
        for k in range(3):
            p.ell((444, 640 + k * 12, 502, 660 + k * 12), [(230, 40, 60), GOLD, (40, 140, 90)][k], ow=2)
    # torso (blouse + saree wrap)
    p.poly([(205, 410), (435, 410), (455, 700), (185, 700)], SAREE)
    # blouse sleeves
    p.ell((180, 400, 250, 480), BLOUSE)
    p.ell((390, 400, 460, 480), BLOUSE)
    # midriff hint
    p.poly([(330, 560), (440, 560), (445, 610), (330, 610)], SKIN_M, ow=3)
    # pallu across chest
    p.poly([(200, 412), (275, 410), (455, 640), (455, 700), (400, 700)], SAREE_D, ow=4)
    p.line([(270, 412), (455, 650)], GOLD, 12, ow=0)
    p.line([(203, 420), (400, 698)], GOLD, 8, ow=0)
    # neck
    p.rrect((288, 360, 352, 425), 18, SKIN_M_SH, ow=4)
    # mangalsutra
    p.arc((265, 360, 375, 470), 20, 160, fill=(20, 20, 20), w=6)
    p.ell((309, 455, 331, 478), GOLD, ow=3)
    # hair back + bun
    p.ell((cx - 150, 85, cx + 150, 370), HAIR)
    p.ell((cx - 60, 40, cx + 60, 140), HAIR)
    p.arc((cx - 40, 55, cx + 40, 125), 200, 340, fill=(90, 85, 90), w=5)
    # ears
    p.ell((cx - 150, 245, cx - 112, 300), SKIN_M)
    p.ell((cx + 112, 245, cx + 150, 300), SKIN_M)
    p.ell((cx - 146, 290, cx - 132, 304), GOLD, ow=2)
    p.ell((cx + 132, 290, cx + 146, 304), GOLD, ow=2)
    # face
    p.ell((cx - 130, 120, cx + 130, 385), SKIN_M)
    # hair front with middle parting
    p.d.chord(_c((cx - 132, 100, cx + 132, 300)), 180, 360, fill=HAIR)
    p.line([(cx, 112), (cx, 150)], (120, 40, 40), 5, ow=0)  # sindoor
    p.arc((cx - 132, 100, cx + 132, 300), 180, 360, fill=OUT, w=OW)
    # grey streak
    p.arc((cx - 110, 115, cx + 40, 260), 200, 250, fill=(170, 165, 170), w=7)
    # bindi
    p.ell((cx - 10, 190, cx + 10, 210), (210, 20, 40), ow=2)
    # eyebrows
    if expr == "angry":
        p.line([(cx - 95, 215), (cx - 30, 238)], HAIR, 10, ow=0)
        p.line([(cx + 30, 238), (cx + 95, 215)], HAIR, 10, ow=0)
    elif expr in ("eyebrow", "hip"):
        p.line([(cx - 95, 228), (cx - 35, 228)], HAIR, 9, ow=0)
        p.arc((cx + 30, 195, cx + 100, 245), 200, 330, fill=HAIR, w=9)
    else:
        p.arc((cx - 100, 205, cx - 30, 250), 200, 330, fill=HAIR, w=9)
        p.arc((cx + 30, 205, cx + 100, 250), 200, 330, fill=HAIR, w=9)
    # eyes
    for ex in (cx - 62, cx + 62):
        if expr in ("eyebrow", "hip") and ex < cx:
            p.line([(ex - 20, 268), (ex + 20, 268)], OUT, 6, ow=0)  # squint one eye
            continue
        p.ell((ex - 22, 248, ex + 22, 290), (255, 255, 255), ow=3)
        dx = 4 if expr != "angry" else 0
        p.ell((ex - 10 + dx, 258, ex + 10 + dx, 282), (35, 25, 25), ow=0)
        p.ell((ex - 4 + dx, 260, ex + 2 + dx, 266), (255, 255, 255), ow=0)
    # glasses (cat-eye, like the photo)
    for ex in (cx - 62, cx + 62):
        p.d.rounded_rectangle(_c((ex - 48, 238, ex + 48, 300)), radius=int(26 * S), outline=(70, 40, 30), width=int(8 * S))
    p.line([(cx - 14, 258), (cx + 14, 258)], (70, 40, 30), 6, ow=0)
    # nose
    p.arc((cx - 18, 280, cx + 18, 325), 20, 160, fill=SKIN_M_SH, w=6)
    # cheeks
    p.ell((cx - 105, 300, cx - 65, 330), (205, 110, 100), ow=0)
    p.ell((cx + 65, 300, cx + 105, 330), (205, 110, 100), ow=0)
    # mouth
    if mouth:
        if expr == "angry":
            p.ell((cx - 38, 325, cx + 38, 375), (110, 20, 30), ow=4)
            p.d.rectangle(_c((cx - 26, 330, cx + 26, 340)), fill=(255, 255, 255))
        else:
            p.ell((cx - 32, 330, cx + 32, 368), (120, 25, 35), ow=4)
            p.ell((cx - 18, 350, cx + 18, 366), (220, 90, 100), ow=0)
    else:
        if expr == "angry":
            p.line([(cx - 34, 350), (cx, 342), (cx + 34, 350)], (110, 30, 40), 7, ow=0)
        elif expr in ("eyebrow", "hip"):
            p.line([(cx - 30, 348), (cx + 10, 350), (cx + 36, 338)], (110, 30, 40), 7, ow=0)
        else:
            p.arc((cx - 36, 310, cx + 36, 360), 20, 160, fill=(110, 30, 40), w=7)
    return p.done()


SKIN_B = (226, 168, 124)
SKIN_B_SH = (200, 140, 100)
POLO = (196, 220, 60)
POLO_D = (160, 186, 40)
SHORTS = (40, 52, 96)


def babu(expr="smug", mouth=0, phone=True):
    """expr: smug | shy | sad | defiant | scared."""
    W, H = 470, 920
    p = Pen(W, H)
    cx = 235
    # legs
    p.rrect((165, 720, 210, 860), 18, SKIN_B)
    p.rrect((260, 720, 305, 860), 18, SKIN_B)
    p.ell((140, 840, 220, 890), (220, 50, 50))
    p.ell((250, 840, 330, 890), (220, 50, 50))
    p.line([(160, 852), (205, 852)], (255, 255, 255), 6, ow=0)
    p.line([(262, 852), (318, 852)], (255, 255, 255), 6, ow=0)
    # shorts
    p.rrect((145, 615, 325, 750), 22, SHORTS)
    p.line([(235, 680), (235, 750)], OUT, 4, ow=0)
    # arms
    if expr == "scared":
        p.line([(150, 430), (80, 330), (95, 230)], SKIN_B, 40)
        p.line([(320, 430), (390, 330), (375, 230)], SKIN_B, 40)
        p.ell((70, 200, 120, 250), SKIN_B)
        p.ell((350, 200, 400, 250), SKIN_B)
    else:
        # right arm (viewer right) down
        p.line([(320, 430), (345, 540), (340, 620)], SKIN_B, 40)
        p.ell((315, 600, 365, 650), SKIN_B)
    # torso polo
    p.rrect((140, 395, 330, 650), 40, POLO)
    p.ell((122, 395, 192, 470), POLO)
    p.ell((278, 395, 348, 470), POLO)
    # collar
    p.poly([(190, 392), (235, 450), (205, 470), (175, 410)], (220, 236, 120), ow=4)
    p.poly([(280, 392), (235, 450), (265, 470), (295, 410)], (220, 236, 120), ow=4)
    for y in (470, 500, 530):
        p.ell((228, y, 242, y + 14), POLO_D, ow=2)
    if expr != "scared":
        if phone:
            # left arm bent holding phone in front
            p.line([(150, 430), (115, 560), (185, 578)], SKIN_B, 40)
            p.rrect((165, 470, 245, 600), 12, (30, 30, 40), ow=4)
            glow = (90, 200, 255)
            p.rrect((175, 482, 235, 588), 6, glow, ow=0)
            f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "baloo800.ttf"), int(34 * S))
            p.d.text(((205) * S, (512) * S), "AI", font=f, fill=(255, 255, 255), anchor="mm", stroke_width=int(2 * S), stroke_fill=(20, 60, 160))
            p.ell((172, 555, 222, 605), SKIN_B)
        else:
            p.line([(150, 430), (125, 540), (130, 620)], SKIN_B, 40)
            p.ell((105, 600, 155, 650), SKIN_B)
    # neck
    p.rrect((212, 355, 258, 405), 14, SKIN_B_SH, ow=4)
    # ears
    p.ell((cx - 150, 215, cx - 110, 280), SKIN_B)
    p.ell((cx + 110, 215, cx + 150, 280), SKIN_B)
    # head
    p.ell((cx - 135, 95, cx + 135, 375), SKIN_B)
    # hair: spiky
    spikes = [(cx - 140, 215), (cx - 150, 150), (cx - 120, 160), (cx - 120, 95), (cx - 80, 120), (cx - 60, 55), (cx - 20, 100),
              (cx + 10, 40), (cx + 35, 95), (cx + 75, 55), (cx + 85, 115), (cx + 130, 90), (cx + 118, 150), (cx + 150, 150),
              (cx + 138, 215), (cx + 110, 175), (cx + 40, 160), (cx - 30, 170), (cx - 100, 170)]
    p.poly(spikes, (36, 28, 26))
    # eyebrows
    eb = {
        "smug": [((cx - 85, 185), (cx - 35, 175)), ((cx + 35, 175), (cx + 85, 185))],
        "shy": [((cx - 85, 178), (cx - 35, 188)), ((cx + 35, 188), (cx + 85, 178))],
        "sad": [((cx - 85, 195), (cx - 35, 178)), ((cx + 35, 178), (cx + 85, 195))],
        "defiant": [((cx - 85, 178), (cx - 35, 196)), ((cx + 35, 196), (cx + 85, 178))],
        "scared": [((cx - 85, 170), (cx - 35, 160)), ((cx + 35, 160), (cx + 85, 170))],
    }[expr]
    for a, b in eb:
        p.line([a, b], (36, 28, 26), 9, ow=0)
    # eyes
    for ex in (cx - 58, cx + 58):
        if expr == "smug":
            p.ell((ex - 28, 205, ex + 28, 265), (255, 255, 255), ow=4)
            p.ell((ex - 13, 225, ex + 13, 255), (30, 22, 20), ow=0)
            p.d.chord(_c((ex - 30, 200, ex + 30, 268)), 180, 360, fill=SKIN_B)
            p.line([(ex - 30, 234), (ex + 30, 234)], OUT, 5, ow=0)
        elif expr == "scared":
            p.ell((ex - 34, 195, ex + 34, 275), (255, 255, 255), ow=4)
            p.ell((ex - 7, 228, ex + 7, 244), (30, 22, 20), ow=0)
        else:
            p.ell((ex - 28, 205, ex + 28, 265), (255, 255, 255), ow=4)
            dy = 12 if expr in ("shy", "sad") else 0
            p.ell((ex - 15, 218 + dy, ex + 15, 250 + dy), (30, 22, 20), ow=0)
            p.ell((ex - 7, 222 + dy, ex, 230 + dy), (255, 255, 255), ow=0)
    # nose
    p.arc((cx - 12, 262, cx + 12, 292), 30, 150, fill=SKIN_B_SH, w=5)
    # cheeks
    blush = (240, 120, 120) if expr in ("shy", "scared") else (235, 150, 130)
    p.ell((cx - 115, 280, cx - 75, 305), blush, ow=0)
    p.ell((cx + 75, 280, cx + 115, 305), blush, ow=0)
    # mouth
    if mouth:
        if expr == "sad":
            p.ell((cx - 18, 312, cx + 18, 340), (120, 30, 40), ow=4)
        elif expr == "scared":
            p.ell((cx - 30, 305, cx + 30, 355), (120, 30, 40), ow=4)
        else:
            p.d.chord(_c((cx - 40, 290, cx + 40, 355)), 0, 180, fill=(120, 30, 40), outline=OUT, width=int(4 * S))
            p.ell((cx - 18, 330, cx + 18, 350), (230, 100, 110), ow=0)
    else:
        if expr == "smug":
            p.line([(cx - 30, 318), (cx + 10, 322), (cx + 38, 306)], (120, 40, 40), 6, ow=0)
        elif expr == "shy":
            p.line([(cx - 25, 322), (cx - 10, 316), (cx + 5, 322), (cx + 20, 316)], (120, 40, 40), 5, ow=0)
        elif expr == "sad":
            p.arc((cx - 28, 312, cx + 28, 350), 200, 340, fill=(120, 40, 40), w=6)
        elif expr == "scared":
            p.ell((cx - 22, 310, cx + 22, 345), (120, 30, 40), ow=4)
        else:
            p.line([(cx - 30, 322), (cx + 30, 322)], (120, 40, 40), 6, ow=0)
    # sweat drop
    if expr in ("shy", "scared"):
        p.poly([(cx + 128, 150), (cx + 115, 185), (cx + 120, 198), (cx + 136, 198), (cx + 141, 185)], (140, 210, 255), ow=3)
    return p.done()


if __name__ == "__main__":
    row = Image.new("RGBA", (640 * 4 + 470 * 5, 1180), (250, 230, 210, 255))
    x = 0
    for e in ("normal", "eyebrow", "hip", "angry"):
        row.alpha_composite(maaji(e, 1 if e == "angry" else 0), (x, 0)); x += 640
    for e in ("smug", "shy", "sad", "defiant", "scared"):
        row.alpha_composite(babu(e, 1 if e in ("defiant", "scared") else 0), (x, 260)); x += 470
    row.convert("RGB").resize((row.width // 3, row.height // 3)).save("/home/claude/v/img/sheet.jpg")
