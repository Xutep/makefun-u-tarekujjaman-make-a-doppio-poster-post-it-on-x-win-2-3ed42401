#!/usr/bin/env python3
"""Generate the Doppio poster (1080x1350 PNG) for the make.fun bounty.

Original design, drawn fresh in this session with Pillow. All copy uses only
the facts from the bounty brief. The Doppio logo is rendered exactly as the
brief's SVG specifies (same geometry and colours), with the dark-background
variant (text #F3EEE9 instead of #3B2C56) and Outfit 700.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUTFIT = os.path.expanduser("~/workspace/makefun/fonts/Outfit.ttf")
BENGALI = "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"

W, H = 1080, 1350          # final size
S = 2                      # supersample factor
w, h = W * S, H * S

PURPLE = (0x3B, 0x2C, 0x56)
PURPLE_LT = (0x4E, 0x3C, 0x6E)
CREAM = (0xF3, 0xEE, 0xE9)
CORAL = (0xF0, 0x66, 0x4A)
PEACH = (0xF4, 0xA4, 0x7E)
INK = (0x2E, 0x21, 0x44)


def outfit(size, weight=700):
    f = ImageFont.truetype(OUTFIT, size)
    f.set_variation_by_axes([weight])
    return f


def text_size(draw, text, font):
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0], box[3] - box[1]


def draw_centered(draw, cx, y, text, font, fill):
    tw, th = text_size(draw, text, font)
    draw.text((cx - tw / 2, y), text, font=font, fill=fill)
    return th


def draw_logo(draw, cx, y, width):
    """Render the official Doppio logo per the brief's SVG (viewBox 330x100).

    Two overlapping circles (purple disc, coral disc with a peach disc clipped
    to the purple one) plus 'Doppio' in Outfit 700, second 'p' in coral.
    Dark-background variant: wordmark in cream.
    """
    k = width / 330.0
    # The logo block is 330 wide; anchor its left edge at cx - width/2.
    x0 = cx - width / 2
    # Dark background variant (brief): every #3B2C56 becomes #F3EEE9, so the
    # big disc is cream here, not purple-on-purple.
    # Purple disc: centre (42,46) r26
    draw.ellipse([x0 + (42 - 26) * k, y + (46 - 26) * k,
                  x0 + (42 + 26) * k, y + (46 + 26) * k], fill=CREAM)
    # Coral disc: centre (62,58) r22
    draw.ellipse([x0 + (62 - 22) * k, y + (58 - 22) * k,
                  x0 + (62 + 22) * k, y + (58 + 22) * k], fill=CORAL)
    # Peach disc clipped to the purple disc: draw on a mask-limited layer.
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([x0 + (62 - 22) * k, y + (58 - 22) * k,
                x0 + (62 + 22) * k, y + (58 + 22) * k], fill=PEACH + (255,))
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([x0 + (42 - 26) * k, y + (46 - 26) * k,
                x0 + (42 + 26) * k, y + (46 + 26) * k], fill=255)
    base = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    base.paste(layer, (0, 0), mask)
    img.paste(Image.alpha_composite(img.convert("RGBA"), base).convert("RGB"), (0, 0))
    # Wordmark: 'Dop' cream + 'p' coral + 'io' cream, Outfit 700, 50px at (100,68).
    font = outfit(int(50 * k), 700)
    tx, ty = x0 + 100 * k, y + 68 * k
    # textbbox y origin is the top; anchor by baseline approx: use anchor='ls'.
    for part, fill in (("Dop", CREAM), ("p", CORAL), ("io", CREAM)):
        draw.text((tx, ty), part, font=font, fill=fill, anchor="ls")
        tw, _ = text_size(draw, part, font)
        tx += tw


img = Image.new("RGB", (w, h), PURPLE)
draw = ImageDraw.Draw(img)

# --- subtle background dots, like a starfield of notes -----------------------
import random
random.seed(20261127)
for _ in range(90):
    x = random.randint(0, w)
    y = random.randint(0, h)
    r = random.randint(2, 5) * S // 2
    draw.ellipse([x - r, y - r, x + r, y + r], fill=(0x4E, 0x3C, 0x6E))

# --- logo -------------------------------------------------------------------
draw_logo(draw, w // 2, 64 * S, 540 * S)

# --- headline ---------------------------------------------------------------
y = 252 * S
f_head = outfit(100 * S, 700)
draw_centered(draw, w // 2, y, "You talk.", f_head, CREAM)
y += 112 * S
draw_centered(draw, w // 2, y, "Doppio takes", f_head, CREAM)
y += 112 * S
draw_centered(draw, w // 2, y, "the notes.", f_head, CORAL)
y += 130 * S

f_sub = outfit(44 * S, 600)
draw_centered(draw, w // 2, y, "AI note taker for meetings, classes & calls.",
               f_sub, PEACH)
y += 78 * S

# --- waveform strip ---------------------------------------------------------
bars = [10, 22, 34, 48, 30, 55, 70, 44, 62, 80, 58, 36, 66, 88, 52, 74,
        40, 60, 28, 46, 68, 38, 54, 24, 42, 16]
bw, gap = 14 * S, 12 * S
total = len(bars) * bw + (len(bars) - 1) * gap
x = (w - total) // 2
cy = y + 34 * S
for bh in bars:
    bh *= S
    col = CORAL if bh > 55 * S else PEACH
    draw.rounded_rectangle([x, cy - bh // 2, x + bw, cy + bh // 2],
                           radius=bw // 2, fill=col)
    x += bw + gap
y = cy + 62 * S

# --- meeting-notes card -----------------------------------------------------
card_x0, card_x1 = 72 * S, (1080 - 72) * S
card_y0, card_y1 = y, y + 330 * S
draw.rounded_rectangle([card_x0, card_y0, card_x1, card_y1],
                       radius=28 * S, fill=CREAM)
cx_pad = 44 * S
ty = card_y0 + 28 * S
f_card_head = outfit(32 * S, 700)
draw.text((card_x0 + cx_pad, ty), "MEETING NOTES  ·  PRODUCT SYNC",
          font=f_card_head, fill=PURPLE)
ty += 56 * S
f_card = outfit(38 * S, 600)
draw.text((card_x0 + cx_pad, ty), "Aisha:  Let's ship the onboarding flow Friday.",
          font=f_card, fill=INK)
ty += 56 * S
# Mixed Bangla + English line: Bengali font for the Bangla words only,
# Outfit for the Latin word (the Bengali font has no Latin glyphs).
f_bn = ImageFont.truetype(BENGALI, 38 * S)
tx = card_x0 + cx_pad
for part, font in (("Rafi:  ", f_card), ("আমি ", f_bn), ("agree", f_card),
                   (" করি", f_bn), ("  — let's do it.", f_card)):
    draw.text((tx, ty), part, font=font, fill=INK)
    tw, _ = text_size(draw, part, font)
    tx += tw
ty += 56 * S
draw.line([card_x0 + cx_pad, ty, card_x1 - cx_pad, ty],
          fill=(0xD8, 0xD0, 0xC8), width=2 * S)
ty += 22 * S
f_card_b = outfit(36 * S, 700)
draw.text((card_x0 + cx_pad, ty),
          "✓  Summary + action items, right after the meeting",
          font=f_card_b, fill=PURPLE)
ty += 52 * S
draw.text((card_x0 + cx_pad, ty),
          "✓  Speaker labels  ·  Ask Doppio, with timestamps",
          font=f_card_b, fill=PURPLE)
y = card_y1 + 26 * S

# --- feature pills ----------------------------------------------------------
pills = ["60+ languages", "No bot joins", "Audio never kept"]
f_pill = outfit(36 * S, 700)
pill_ws = []
for p in pills:
    pw, _ = text_size(draw, p, f_pill)
    pill_ws.append(pw + 52 * S)
gap = 18 * S
total = sum(pill_ws) + gap * (len(pills) - 1)
x = (w - total) // 2
for p, pw in zip(pills, pill_ws):
    draw.rounded_rectangle([x, y, x + pw, y + 66 * S], radius=33 * S,
                           outline=PEACH, width=3 * S)
    tw, th = text_size(draw, p, f_pill)
    draw.text((x + (pw - tw) / 2, y + (66 * S - th) / 2), p,
              font=f_pill, fill=CREAM)
    x += pw + gap
y += 66 * S + 30 * S

# --- footer -----------------------------------------------------------------
f_free = outfit(40 * S, 700)
draw_centered(draw, w // 2, y, "Try free — 2 hours a month, no card",
              f_free, CREAM)
y += 58 * S
f_url = outfit(42 * S, 700)
draw_centered(draw, w // 2, y, "heydoppio.com/?ref=makefun  ·  @heydoppio",
              f_url, CORAL)

img = img.resize((W, H), Image.LANCZOS)
img.save(os.path.join(HERE, "poster.png"))
print("saved poster.png", img.size)
