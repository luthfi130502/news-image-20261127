#!/usr/bin/env python3
"""Draw one newspaper front page summing up world news of Friday 27 Nov 2026.

Writes /output/entry.png (1024x1024 PNG). Fully deterministic: no network,
no clock, no randomness; the same bytes come out of every run.
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "/output/entry.png"

PAPER = (246, 241, 229)
INK = (18, 18, 18)
RED = (158, 28, 28)
NAVY = (24, 38, 64)
GREY = (90, 86, 76)
LIGHT_RULE = (180, 172, 152)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_w, fill=INK, leading=None):
    lines = wrap(draw, text, fnt, max_w)
    lh = leading or int(fnt.size * 1.22)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def rule(draw, x0, y, x1, width=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def draw_lead_art(draw, x, y, w, h):
    """Stylised night scene over a Gulf skyline: drone silhouette, burst."""
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    # stars
    for sx, sy, r in [(60, 26, 2), (180, 14, 2), (300, 30, 3), (430, 18, 2),
                      (560, 28, 2), (700, 16, 3), (830, 26, 2), (900, 40, 2),
                      (120, 52, 2), (500, 48, 2), (760, 52, 2)]:
        draw.ellipse([x + sx - r, y + sy - r, x + sx + r, y + sy + r],
                     fill=(240, 235, 210))
    # skyline blocks
    base = y + h
    blocks = [(0, 90, 90, 150), (100, 60, 80, 180), (190, 100, 110, 140),
              (310, 70, 90, 170), (410, 110, 120, 130), (540, 80, 100, 160),
              (650, 55, 80, 185), (740, 95, 110, 145), (860, 70, 92, 170)]
    for bx, bh, bw, _ in blocks:
        draw.rectangle([x + bx, base - bh, x + bx + bw, base], fill=(12, 20, 38))
    # lit windows
    for wx, wy in [(20, 60), (130, 40), (230, 70), (340, 50), (460, 80),
                   (580, 55), (680, 40), (780, 70), (890, 50)]:
        draw.rectangle([x + wx, base - wy, x + wx + 8, base - wy + 10],
                       fill=(250, 200, 90))
    # explosion burst, right of centre
    cx, cy = x + int(w * 0.62), y + 58
    for r, col in [(46, (200, 60, 40)), (34, (240, 120, 50)),
                   (22, (250, 200, 110))]:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    # drone silhouette above the burst
    dx, dy = x + int(w * 0.30), y + 42
    draw.ellipse([dx - 26, dy - 6, dx + 26, dy + 6], fill=(8, 8, 10))
    draw.ellipse([dx - 40, dy - 10, dx - 22, dy - 2], fill=(8, 8, 10))
    draw.ellipse([dx + 22, dy - 10, dx + 40, dy - 2], fill=(8, 8, 10))
    draw.line([(dx - 34, dy - 14), (dx - 30, dy + 4)], fill=(8, 8, 10), width=3)
    draw.line([(dx + 34, dy - 14), (dx + 30, dy + 4)], fill=(8, 8, 10), width=3)
    draw.text((x + 14, y + h - 30), "KUWAIT CITY  •  THURSDAY NIGHT",
              font=font(SANS_BOLD, 17), fill=(240, 235, 210))

STORIES = [
    ("SAUDI ARABIA  •  ENERGY UNDER FIRE",
     "Houthis hit Aramco refinery",
     "A Houthi strike on the Jazan refinery kills one worker and halts part of "
     "operations; two missiles aimed at Riyadh are intercepted."),
    ("UKRAINE  •  WAR IN THE AIR",
     "Russia launches 155 drones",
     "Air defences down 110 of 155 drones fired overnight, but strikes hit 27 "
     "sites and kill one man in Zaporizhzhia; NATO jets scramble."),
    ("BRUSSELS  •  BUDGET DEADLOCK",
     "EU leaders fail on budget",
     "After 12 hours of talks EU leaders leave without a 2028\u20132034 budget deal; "
     "a \u20ac45bn loan for Ukraine is backed but undecided till December."),
    ("GAZA  •  STRIKES CONTINUE",
     "Ten killed in Gaza strikes",
     "Israeli strikes kill 10 Palestinians, hospital officials say, including "
     "senior Hamas figure Khaled Abu Nada \u2014 the third killed since Tuesday."),
    ("CONGO  •  EBOLA SURGE",
     "Ebola passes 12,000 cases",
     "Confirmed Ebola cases in Congo pass 12,000, with about 5,900 deaths \u2014 "
     "the second-largest outbreak on record \u2014 as fighting hampers responders."),
    ("UNITED STATES  •  THANKSGIVING",
     "Storms cut power to 800,000",
     "Thanksgiving storms batter both US coasts, leaving more than 800,000 homes "
     "without power at the peak of the holiday weekend."),
]


def draw_story(draw, x, y, w, kicker, headline, body):
    draw.text((x, y), kicker, font=font(SANS_BOLD, 15), fill=RED)
    y += 20
    y = draw_wrapped(draw, x, y, headline, font(SERIF, 26), w,
                     fill=INK, leading=30)
    y += 4
    y = draw_wrapped(draw, x, y, body, font(SANS, 18), w,
                     fill=(50, 48, 42), leading=23)
    return y


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 36
    right = W - mx

    # ---- masthead ----
    rule(d, mx, 24, right, 4)
    d.text((W // 2, 36), "THE WORLD TODAY",
           font=font(SERIF, 78), fill=INK, anchor="ma")
    rule(d, mx, 132, right, 2)
    d.text((W // 2, 140), "FRIDAY, 27 NOVEMBER 2026  •  ONE DAY IN WORLD NEWS",
           font=font(SANS_BOLD, 22), fill=RED, anchor="ma")
    rule(d, mx, 176, right, 2)

    # ---- lead story ----
    y = 188
    d.text((mx, y), "KUWAIT  •  LEAD STORY", font=font(SANS_BOLD, 18), fill=RED)
    y += 26
    y = draw_wrapped(d, mx, y,
                     "DRONE STRIKE ON KUWAIT BASE KILLS TWO ITALIANS",
                     font(SERIF, 52), right - mx, fill=INK, leading=56)
    y += 4
    y = draw_wrapped(d, mx, y,
                     "Italy and Kuwait blame Iran for the attack on a military "
                     "site; Tehran denies any role and offers a joint inquiry.",
                     font(SANS, 23), right - mx, fill=(50, 48, 42), leading=29)
    y += 10
    draw_lead_art(d, mx, y, right - mx, 112)
    y += 112 + 10
    rule(d, mx, y, right, 2)
    y += 12

    # ---- six stories, two columns ----
    col_w = (right - mx - 28) // 2
    col_x = [mx, mx + col_w + 28]
    # lay out stories column by column
    ys = [y, y]
    for i, (kicker, headline, body) in enumerate(STORIES):
        col = i % 2
        end = draw_story(d, col_x[col], ys[col], col_w, kicker, headline, body)
        ys[col] = end + 12
        if i % 2 == 1:
            rule(d, mx, max(ys) - 6, right, 1, fill=LIGHT_RULE)
    y = max(ys) + 2

    # ---- markets strip ----
    rule(d, mx, y, right, 2)
    y += 10
    d.text((mx, y), "MARKETS", font=font(SANS_BOLD, 18), fill=RED)
    y = draw_wrapped(d, mx + 110, y,
                     "Brent crude $97.71  •  Gold $3,565  •  Shanghai +3.7%  •  "
                     "NZ deadlocked 65\u201365",
                     font(SANS_BOLD, 19), right - mx - 110, fill=INK, leading=24)
    y += 12
    rule(d, mx, y, right, 2)

    # ---- footer ----
    d.text((W // 2, y + 10),
           "Friday 27 November 2026  •  The world in one picture",
           font=font(SANS, 19), fill=GREY, anchor="ma")
    return img


def main():
    os.makedirs("/output", exist_ok=True)
    img = build()
    img.save(OUT, format="PNG")


if __name__ == "__main__":
    main()
