#!/usr/bin/env python3
"""Generate the Doppio poster (1080x1350 PNG) for the make.fun bounty.

The poster: Doppio, the AI note taker for meetings, classes and calls.
Dark purple background, the Doppio logo (two overlapping discs + wordmark
with a coral second "p"), the hook "You talk. Doppio takes the notes.",
a waveform strip, a cream meeting-notes card showing the product in action
(speaker labels, a Bangla + English line mid-sentence, summary + action
items), three feature pills, and the free-tier footer.

Usage:
    python3 generate_poster.py [--out poster.png]

The output defaults to poster.png next to this script. Pillow is the only
dependency; fonts are picked from the system with fallbacks (Liberation
Sans Bold for the display type — the Outfit file on this machine is the
Thin weight — and Noto Sans Bengali for the Bangla line).
"""

from __future__ import annotations

import argparse
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350

# Palette, sampled from the poster's own colours.
BG = (47, 23, 73)        # deep purple background
CREAM = (247, 241, 229)   # cream type and the logo disc
CORAL = (242, 107, 79)    # coral accent (second "p", "the notes.", pills)
PEACH = (245, 169, 136)   # light coral, waveform bars and the subhead
CARD = (247, 241, 227)    # cream meeting-notes card
INK = (46, 24, 73)        # dark purple text on the card
CARD_LINE = (214, 202, 184)  # divider inside the card

OUTFIT = "/home/hatch/workspace/makefun/fonts/Outfit.ttf"
DEJAVU_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
LIBERATION_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
BENGALI_BOLD = "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
BENGALI_REGULAR = "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"


def load_font(paths: list[str], size: int) -> ImageFont.FreeTypeFont:
    """First usable font from the list, else Pillow's built-in bitmap font."""
    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size)


def display(size: int) -> ImageFont.FreeTypeFont:
    # Liberation Sans Bold first: the Outfit file here is the Thin weight,
    # and the poster needs a bold grotesque.
    return load_font([LIBERATION_BOLD, DEJAVU_BOLD, OUTFIT], size)


def bengali(size: int) -> ImageFont.FreeTypeFont:
    return load_font([BENGALI_BOLD, BENGALI_REGULAR, DEJAVU_BOLD], size)


def text_width(draw: ImageDraw.ImageDraw, text: str,
               font: ImageFont.FreeTypeFont) -> int:
    return int(draw.textlength(text, font=font))


def centred(draw: ImageDraw.ImageDraw, cx: int, y: int, text: str,
            font: ImageFont.FreeTypeFont, fill: tuple[int, int, int]) -> None:
    draw.text((cx, y), text, font=font, fill=fill, anchor="ma")


def draw_segments(draw: ImageDraw.ImageDraw, x: int, y: int,
                  segments: list[tuple[str, ImageFont.FreeTypeFont]]) -> None:
    """Draw (text, font) pieces left to right; used for the line that mixes
    Latin and Bangla, since no single font here covers both scripts."""
    for text, font in segments:
        draw.text((x, y), text, font=font, fill=INK, anchor="la")
        x += int(draw.textlength(text, font=font))


def draw_logo(draw: ImageDraw.ImageDraw) -> None:
    """Two overlapping discs + the wordmark, centred as one group."""
    font = display(112)
    # Measure the wordmark first so the whole group can be centred.
    dop = text_width(draw, "Dop", font)
    p = text_width(draw, "p", font)
    io = text_width(draw, "io", font)
    gap = 46
    disc_d = 104
    group_w = disc_d + gap + dop + p + io
    x0 = (W - group_w) // 2
    cy = 128  # vertical centre of the logo row
    # Cream disc, then the coral disc overlapping it down and right.
    draw.ellipse([x0, cy - disc_d // 2, x0 + disc_d, cy + disc_d // 2],
                 fill=CREAM)
    draw.ellipse([x0 + 40, cy - disc_d // 2 + 34,
                  x0 + 40 + disc_d, cy + disc_d // 2 + 34], fill=CORAL)
    # Wordmark: "Dop" cream, second "p" coral, "io" cream.
    tx = x0 + disc_d + gap
    draw.text((tx, cy), "Dop", font=font, fill=CREAM, anchor="lm")
    draw.text((tx + dop, cy), "p", font=font, fill=CORAL, anchor="lm")
    draw.text((tx + dop + p, cy), "io", font=font, fill=CREAM, anchor="lm")


def draw_headline(draw: ImageDraw.ImageDraw) -> None:
    font = display(118)
    centred(draw, W // 2, 268, "You talk.", font, CREAM)
    centred(draw, W // 2, 392, "Doppio takes", font, CREAM)
    centred(draw, W // 2, 516, "the notes.", font, CORAL)


def draw_waveform(draw: ImageDraw.ImageDraw) -> None:
    """One row of rounded vertical bars, coral and peach alternating."""
    heights = [18, 28, 40, 34, 48, 30, 58, 38, 52, 66, 44, 60,
               36, 70, 50, 62, 40, 56, 34, 64, 46, 54, 38, 60, 30, 20]
    bar_w, step = 14, 25
    total = (len(heights) - 1) * step + bar_w
    x = (W - total) // 2
    cy = 775
    # Small dots capping both ends of the row.
    draw.ellipse([x - 34, cy - 7, x - 20, cy + 7], fill=PEACH)
    draw.ellipse([x + total + 20, cy - 7, x + total + 34, cy + 7],
                 fill=PEACH)
    for i, h in enumerate(heights):
        colour = CORAL if i % 2 == 0 else PEACH
        bx = x + i * step
        draw.rounded_rectangle([bx, cy - h // 2, bx + bar_w, cy + h // 2],
                               radius=bar_w // 2, fill=colour)


def draw_check(draw: ImageDraw.ImageDraw, x: int, y: int, size: int,
               colour: tuple[int, int, int]) -> None:
    """A tick drawn as two strokes, so it needs no special glyph."""
    draw.line([(x, y + size // 2), (x + size // 3, y + size)],
              fill=colour, width=5)
    draw.line([(x + size // 3, y + size), (x + size, y)],
              fill=colour, width=5)


def draw_card(draw: ImageDraw.ImageDraw) -> None:
    x0, y0, x1, y1 = 70, 840, 1010, 1145
    draw.rounded_rectangle([x0, y0, x1, y1], radius=36, fill=CARD)
    pad = 48
    tx = x0 + pad
    # Card header.
    draw.text((tx, y0 + 32), "MEETING NOTES \u00b7 PRODUCT SYNC",
              font=display(34), fill=INK, anchor="la")
    # The transcript: speaker labels, one line mixing Bangla and English.
    # The Bangla words go in Noto Sans Bengali, the rest in the display
    # font, because neither font covers both scripts.
    draw.text((tx, y0 + 84), "Aisha:  Let's ship the onboarding flow Friday.",
              font=display(36), fill=INK, anchor="la")
    draw_segments(draw, tx, y0 + 134, [
        ("Rafi:  ", display(36)),
        ("\u0986\u09ae\u09bf", bengali(36)),
        (" agree ", display(36)),
        ("\u0995\u09b0\u09bf", bengali(36)),
        (" \u2014 let's do it.", display(36)),
    ])
    # Divider, then what the meeting produced.
    draw.line([(tx, y0 + 192), (x1 - pad, y0 + 192)], fill=CARD_LINE,
              width=2)
    draw_check(draw, tx, y0 + 212, 26, INK)
    draw.text((tx + 40, y0 + 206),
              "Summary + action items, right after the meeting",
              font=display(36), fill=INK, anchor="la")
    draw_check(draw, tx, y0 + 252, 26, INK)
    draw.text((tx + 40, y0 + 246),
              "Speaker labels \u00b7 Ask Doppio, with timestamps",
              font=display(36), fill=INK, anchor="la")


def draw_pills(draw: ImageDraw.ImageDraw) -> None:
    labels = ["60+ languages", "No bot joins", "Audio never kept"]
    font = display(38)
    widths = [text_width(draw, label, font) + 48 for label in labels]
    gap = 24
    x = (W - (sum(widths) + gap * (len(labels) - 1))) // 2
    y0, y1 = 1170, 1228
    for label, w in zip(labels, widths):
        draw.rounded_rectangle([x, y0, x + w, y1], radius=(y1 - y0) // 2,
                               outline=CORAL, width=3)
        draw.text((x + w // 2, (y0 + y1) // 2), label, font=font,
                  fill=CREAM, anchor="mm")
        x += w + gap


def draw_footer(draw: ImageDraw.ImageDraw) -> None:
    centred(draw, W // 2, 1250, "Try free \u2014 2 hours a month, no card",
            display(44), CREAM)
    centred(draw, W // 2, 1302, "heydoppio.com/?ref=makefun \u00b7 @heydoppio",
            display(40), CORAL)


def build_poster() -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw_logo(draw)
    draw_headline(draw)
    centred(draw, W // 2, 668, "AI note taker for meetings, classes & calls.",
            display(42), PEACH)
    draw_waveform(draw)
    draw_card(draw)
    draw_pills(draw)
    draw_footer(draw)
    return img


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out", default=None,
        help="where to write the PNG (default: poster.png next to this script)")
    args = parser.parse_args()
    out = args.out or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "poster.png")
    img = build_poster()
    img.save(out, "PNG")
    print(f"wrote {out} ({img.width}x{img.height})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
