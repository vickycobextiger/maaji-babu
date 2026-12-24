"""Cartoon sprites for "पप्पू का घर": Pappu and whoever gets stuck at his house today."""
import math
from PIL import Image
from chars import Pen, S, OUT, _c

W, H = 520, 1060
SK, SKD = (214, 152, 108), (184, 122, 82)
SK2, SK2D = (178, 116, 78), (150, 92, 58)
HAIR = (34, 26, 26)
WHITE = (250, 250, 245)
MOUTH = (120, 28, 38)


def _arm(p, pts, skin, sleeve=None):
    p.line(pts, skin, 42)
    if sleeve:
        a, b = pts[0], pts[1]
        p.line([a, (a[0] + (b[0] - a[0]) * .55, a[1] + (b[1] - a[1]) * .55)], sleeve, 50)
    x, y = pts[-1]
    p.ell((x - 28, y - 26, x + 28, y + 30), skin)


def _face(p, cx, skin, skd, expr, mouth):
    # brows
    b = {"deadpan": (0, 0), "smirk": (-6, 4), "sad": (12, -8), "cry": (12, -8), "shock": (-22, -22), "angry": (-8, 14), "normal": (0, 0), "phone": (-6, 4)}[expr]
    p.line([(cx - 88, 196 + b[0]), (cx - 34, 196 + b[1])], HAIR, 11, ow=0)
    p.line([(cx + 34, 196 + b[1]), (cx + 88, 196 + b[0])], HAIR, 11, ow=0)
    for ex in (cx - 58, cx + 58):
        if expr == "cry":
            p.arc((ex - 26, 222, ex + 26, 268), 190, 350, w=8)
            p.poly([(ex - 9, 262), (ex + 9, 262), (ex + 13, 345), (ex - 13, 345)], (120, 200, 255), ow=0)
            p.ell((ex - 16, 326, ex + 16, 360), (120, 200, 255), ow=0)
            continue
        r = 35 if expr == "shock" else 28
        p.ell((ex - r, 240 - r, ex + r, 240 + r), WHITE, ow=4)
        q = 8 if expr == "shock" else 13
        p.ell((ex - q, 246 - q, ex + q, 246 + q), (28, 20, 20), ow=0)
        if expr in ("deadpan", "smirk", "phone"):  # sleepy lids
            p.d.chord(_c((ex - 31, 208, ex + 31, 272)), 180, 360, fill=skin)
            p.line([(ex - 31, 240), (ex + 31, 240)], OUT, 6, ow=0)
    p.arc((cx - 18, 262, cx + 18, 302), 20, 160, fill=skd, w=6)
    if mouth:
        r = (34, 28) if expr in ("shock", "cry", "angry") else (30, 19)
        p.ell((cx - r[0], 334 - r[1], cx + r[0], 334 + r[1]), MOUTH, ow=4)
        p.ell((cx - 16, 334 + r[1] - 17, cx + 16, 334 + r[1] - 3), (226, 96, 106), ow=0)
    elif expr in ("smirk", "phone"):
        p.line([(cx - 32, 330), (cx + 8, 338), (cx + 42, 318)], MOUTH, 7, ow=0)
    elif expr in ("sad", "cry", "angry"):
        p.arc((cx - 30, 326, cx + 30, 366), 200, 340, fill=MOUTH, w=7)
    elif expr == "shock":
        p.ell((cx - 18, 318, cx + 18, 352), MOUTH, ow=4)
    else:
        p.line([(cx - 28, 332), (cx + 28, 332)], MOUTH, 7, ow=0)


def pappu(expr="deadpan", mouth=0):
    """expr: deadpan | smirk | sad | shock | phone"""
    p = Pen(W, H); cx = 260
    for x in (205, 275):  # legs, slippers
        p.rrect((x, 860, x + 42, 1010), 16, SK)
        p.ell((x - 24, 992, x + 50, 1036), (60, 120, 220))
    # checked lungi
    p.poly([(165, 640), (355, 640), (385, 910), (135, 910)], (52, 104, 178))
    for i in range(1, 6):
        x0, x1 = 165 + i * 32, 135 + i * 42
        p.line([(x0, 645), (x1, 905)], (240, 200, 90), 4, ow=0)
    for y in (700, 765, 830):
        d = (y - 640) * .11
        p.line([(165 - d + 5, y), (355 + d - 5, y)], (240, 200, 90), 4, ow=0)
    _arm(p, [(165, 440), (120, 560), (135, 680)], SK)
    if expr != "phone":
        _arm(p, [(355, 440), (400, 560), (385, 680)], SK)
    # vest with a hole
    p.rrect((160, 400, 360, 665), 34, WHITE)
    p.d.chord(_c((205, 350, 315, 480)), 0, 180, fill=SK, outline=OUT, width=int(5 * S))
    p.ell((292, 560, 322, 588), SK, ow=3)
    p.line([(185, 620), (215, 600)], (205, 205, 200), 4, ow=0)
    p.rrect((234, 350, 286, 425), 14, SKD, ow=4)
    p.d.rectangle(_c((239, 405, 281, 440)), fill=SK)
    # head
    p.ell((cx - 150, 225, cx - 112, 290), SK); p.ell((cx + 112, 225, cx + 150, 290), SK)
    p.ell((cx - 130, 95, cx + 130, 385), SK)
    p.poly([(cx - 134, 215), (cx - 150, 130), (cx - 112, 138), (cx - 104, 62), (cx - 58, 92), (cx - 22, 34), (cx + 14, 84),
            (cx + 66, 40), (cx + 78, 96), (cx + 134, 78), (cx + 122, 138), (cx + 152, 160), (cx + 134, 215), (cx + 96, 158),
            (cx + 40, 168), (cx - 14, 146), (cx - 62, 172), (cx - 100, 160)], HAIR)
    for a, b in ((-60, 366), (-40, 374), (-14, 378), (14, 378), (40, 374), (60, 366)):  # stubble
        p.ell((cx + a - 2, b - 12, cx + a + 2, b - 8), (110, 74, 54), ow=0)
    _face(p, cx, SK, SKD, expr, mouth)
    if expr == "phone":
        p.rrect((cx + 118, 200, cx + 160, 320), 10, (30, 30, 40), ow=4)
        _arm(p, [(355, 440), (450, 420), (412, 300)], SK)
    return p.done()


def guest(kind="chor", expr="normal", mouth=0):
    """kind: chor | malik | recovery | padosi     expr: normal | shock | sad | cry | angry | smirk | gone"""
    p = Pen(W, H); cx = 260
    if expr == "gone":
        return p.done()
    top, pant = {"chor": (WHITE, (44, 44, 54)), "malik": ((244, 226, 180), (250, 250, 245)),
                 "recovery": ((150, 196, 240), (54, 58, 84)), "padosi": ((238, 120, 70), (112, 84, 62))}[kind]
    if kind == "chor":  # sack on back
        p.ell((330, 430, 510, 690), (166, 122, 76)); p.poly([(372, 440), (425, 385), (455, 445)], (166, 122, 76))
        p.rrect((398, 545, 452, 598), 6, (206, 90, 70), ow=3)
    for x in (188, 270):
        p.rrect((x, 640, x + 66, 1000), 18, pant)
        p.ell((x - 18, 984, x + 70, 1036), (70, 44, 34))
    up = expr == "shock"
    L = [(165, 440), (85, 370), (90, 250)] if up else [(165, 440), (112, 550), (140, 640)]
    R = [(355, 440), (435, 370), (430, 250)] if up else [(355, 440), (402, 555), (388, 680)]
    if kind == "malik" and expr == "angry": R = [(355, 440), (440, 400), (450, 270)]
    _arm(p, R, SK2, top)
    p.rrect((158, 400, 362, 860 if kind == "malik" else 670), 36, top)
    if kind == "chor":
        for y in range(440, 660, 46):
            p.d.rectangle(_c((163, y, 357, y + 21)), fill=(40, 40, 48))
    if kind == "malik":
        for y in (470, 510, 550): p.ell((254, y, 266, y + 12), (200, 150, 60), ow=2)
    if kind == "recovery":
        p.poly([(244, 412), (276, 412), (284, 560), (260, 596), (236, 560)], (190, 40, 50), ow=4)
        p.rrect((345, 690, 480, 800), 12, (110, 70, 44)); p.arc((385, 660, 440, 720), 180, 360, w=8)
    if kind == "padosi":
        for y in (450, 520, 590):
            for x in (190, 240, 300): p.ell((x, y, x + 22, y + 22), (255, 226, 120), ow=0)
    if not up and expr != "cry" and kind == "chor":  # torch
        p.rrect((58, 610, 150, 650), 8, (90, 96, 110)); p.poly([(58, 604), (24, 590), (24, 670), (58, 656)], (250, 214, 70))
    _arm(p, L, SK2, top)
    if expr == "cry":  # offers a note
        p.rrect((60, 590, 165, 650), 5, (150, 200, 150), ow=4)
        from PIL import ImageFont; import os
        f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "baloo800.ttf"), 34 * S)
        p.d.text((108 * S, 621 * S), "500", font=f, fill=(30, 80, 40), anchor="mm")
    p.rrect((234, 350, 286, 418), 14, SK2D, ow=4)
    if kind == "malik":
        p.ell((cx - 152, 160, cx - 90, 262), (165, 165, 165)); p.ell((cx + 90, 160, cx + 152, 262), (165, 165, 165))
    p.ell((cx - 150, 225, cx - 112, 290), SK2); p.ell((cx + 112, 225, cx + 150, 290), SK2)
    p.ell((cx - 130, 95, cx + 130, 385), SK2)
    if kind == "chor":
        p.d.chord(_c((cx - 136, 62, cx + 136, 300)), 180, 360, fill=(40, 40, 50), outline=OUT, width=5 * S)
        p.rrect((cx - 142, 158, cx + 142, 190), 14, (62, 62, 76))
        p.rrect((cx - 128, 202, cx + 128, 280), 34, (30, 30, 38), ow=0)
    elif kind == "malik":
        pass  # bald on top, side hair drawn behind the head
    else:
        p.d.chord(_c((cx - 134, 78, cx + 134, 285)), 180, 360, fill=HAIR, outline=OUT, width=5 * S)
        if kind == "padosi": p.ell((cx - 30, 40, cx + 70, 120), HAIR)
    _face(p, cx, SK2, SK2D, expr, mouth)
    if kind == "malik":
        p.poly([(cx, 296), (cx - 70, 322), (cx - 84, 300), (cx - 30, 286)], (120, 120, 120), ow=3)
        p.poly([(cx, 296), (cx + 70, 322), (cx + 84, 300), (cx + 30, 286)], (120, 120, 120), ow=3)
    if kind == "recovery":
        for ex in (cx - 58, cx + 58):
            p.d.ellipse(_c((ex - 42, 200, ex + 42, 282)), outline=(40, 40, 60), width=7 * S)
        p.line([(cx - 16, 238), (cx + 16, 238)], (40, 40, 60), 6, ow=0)
    if expr == "shock":
        p.poly([(cx + 132, 120), (cx + 118, 158), (cx + 124, 172), (cx + 140, 172), (cx + 146, 158)], (140, 210, 255), ow=3)
    return p.done()
