#!/usr/bin/env python3
"""Build one newspaper page summing up Sunday 6 December 2026.

Reads the scene photos and subset fonts shipped in assets/, composes a
1024x1024 front page with one lead story and five smaller stories, and
writes the finished page as a PNG. Everything is offline: the news text,
the photos and the fonts all live inside this repository.
"""

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
ASSETS = BASE / "assets"
FONTS = ASSETS / "fonts"

PAGE_W, PAGE_H = 1024, 1024
PAPER = (248, 244, 236)
INK = (26, 24, 22)
MUTED = (96, 88, 76)
ACCENT = (155, 28, 28)
RULE = (26, 24, 22)
HAIRLINE = (180, 172, 156)

# ---------------------------------------------------------------- stories
# Every story below was reported on Sunday 6 December 2026 (UTC) by the
# news organisation named in its source line. The paper itself is dated
# Sunday 6 December 2026, so each story carries that date.

LEAD = {
    "kicker": "LEAD STORY  •  FORT HOOD, TEXAS",
    "headline": "U.S. military executes Fort Hood gunman by firing squad",
    "deck": "First U.S. military execution in 65 years closes a 17-year chapter",
    "body": (
        "Former Army Maj. Nidal Hasan was executed by firing squad on Saturday "
        "at Fort Hood, Texas, the base where he killed 13 people and wounded "
        "more than 30 in 2009. The sentence, handed down in 2013, was carried "
        "out after years of appeals. Military officials said it was the first "
        "U.S. military execution since 1961."
    ),
    "caption": "U.S. soldiers at Fort Hood, Texas.",
    "source": "Reuters  •  NBC News  —  6 December 2026",
    "image": "lead.jpg",
}

SMALL = [
    {
        "kicker": "CHINA",
        "headline": "Tunnel fire in China kills 26",
        "body": (
            "A truck fire filled the Jikeng Tunnel in Fujian with thick smoke "
            "late on Friday. Twenty-six people, most of them bus passengers, "
            "were killed; 10 were injured."
        ),
        "source": "Xinhua  —  6 December 2026",
        "image": "tunnel.jpg",
    },
    {
        "kicker": "STRAIT OF HORMUZ",
        "headline": "U.S. F-16 goes down near Strait of Hormuz",
        "body": (
            "A U.S. Air Force F-16 crashed near the Strait of Hormuz on Friday "
            "and its pilot was rescued, U.S. Central Command said. The military "
            "is investigating the crash."
        ),
        "source": "The Associated Press  —  6 December 2026",
        "image": "f16.jpg",
    },
    {
        "kicker": "PAKISTAN",
        "headline": "Eight hostages killed in Pakistan mine siege",
        "body": (
            "Gunmen stormed Barrick's Reko Diq copper-gold mine in Balochistan "
            "and took dozens hostage. Eight hostages were killed; all seven "
            "attackers died."
        ),
        "source": "AP  •  CNN  —  6 December 2026",
        "image": "mine.jpg",
    },
]

WIDE = [
    {
        "kicker": "GAZA",
        "headline": "Gaza braces for another storm",
        "body": (
            "Gaza is bracing for a new storm after earlier storms affected "
            "220,000 Palestinians and damaged 103,000 tents."
        ),
        "source": "TRT World  —  6 December 2026",
        "image": "gaza.jpg",
    },
    {
        "kicker": "UKRAINE",
        "headline": "Ukraine hits Russian chemical plant",
        "body": (
            "Ukrainian missiles and drones struck the Redkino Experimental "
            "Plant in Russia's Tver region overnight, Kyiv's military said."
        ),
        "source": "The Kyiv Independent  —  6 December 2026",
        "image": "plant.jpg",
    },
]

FOOTER = (
    "Sources: Reuters  •  AP  •  NBC News  •  Xinhua  •  CCTV  •  CNN  •  "
    "TRT World  •  The Kyiv Independent  —  All stories reported "
    "Sunday 6 December 2026 (UTC)."
)


# ------------------------------------------------------------------- fonts
def load_font(name, size):
    """Load a bundled subset font, falling back to the system DejaVu."""
    for path in (FONTS / name, Path("/usr/share/fonts/truetype/dejavu") / name):
        try:
            return ImageFont.truetype(str(path), size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default(size)


SERIF_BOLD = lambda s: load_font("serif-bold.ttf", s)
SANS = lambda s: load_font("sans.ttf", s)
SANS_BOLD = lambda s: load_font("sans-bold.ttf", s)


# ------------------------------------------------------------------ helpers
def wrap(draw, text, font, max_width):
    """Split text into lines that fit max_width, word by word."""
    lines, current = [], ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fit_image(path, width, height):
    """Centre-crop an image to the target box, then resize to it."""
    img = Image.open(path).convert("RGB")
    w, h = img.size
    target = width / height
    if w / h > target:
        new_w = int(h * target)
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    else:
        new_h = int(w / target)
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))
    return img.resize((width, height), Image.LANCZOS)


def draw_lines(draw, lines, x, y, font, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def rule(draw, x0, x1, y, width=2, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ------------------------------------------------------------------- layout
def build_page(out_path):
    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(page)
    mx = 28                      # side margin
    right = PAGE_W - mx          # right edge of the text block

    # ---- masthead ------------------------------------------------------
    name_font = SERIF_BOLD(62)
    name = "THE SUNDAY WORLD"
    name_w = draw.textlength(name, font=name_font)
    draw.text(((PAGE_W - name_w) / 2, 16), name, font=name_font, fill=INK)
    rule(draw, mx, right, 92, width=3)
    rule(draw, mx, right, 97, width=1)

    date_font = SANS(15)
    left_tag = "SUNDAY 6 DECEMBER 2026"
    right_tag = "ONE PAGE  •  SIX STORIES"
    draw.text((mx, 106), left_tag, font=date_font, fill=INK)
    rw = draw.textlength(right_tag, font=date_font)
    draw.text((right - rw, 106), right_tag, font=date_font, fill=INK)
    rule(draw, mx, right, 132, width=2)

    # ---- lead story ----------------------------------------------------
    y = 146
    kicker_font = SANS_BOLD(13)
    draw.text((mx, y), LEAD["kicker"], font=kicker_font, fill=ACCENT)
    y += 22

    head_font = SERIF_BOLD(40)
    head_lines = wrap(draw, LEAD["headline"], head_font, right - mx)
    y = draw_lines(draw, head_lines, mx, y, head_font, INK, 48)
    y += 6

    deck_font = SANS(17)
    draw.text((mx, y), LEAD["deck"], font=deck_font, fill=MUTED)
    y += 30

    img_w, img_h = 560, 200
    page.paste(fit_image(ASSETS / LEAD["image"], img_w, img_h), (mx, y))
    caption_font = SANS(12)
    draw.text((mx, y + img_h + 8), LEAD["caption"],
              font=caption_font, fill=MUTED)

    text_x = mx + img_w + 16
    text_w = right - text_x
    body_font = SANS(15)
    body_lines = wrap(draw, LEAD["body"], body_font, text_w)
    by = draw_lines(draw, body_lines, text_x, y, body_font, INK, 22)
    by += 10
    rule(draw, text_x, right, by, width=1, fill=HAIRLINE)
    by += 8
    source_font = SANS_BOLD(12)
    draw.text((text_x, by), LEAD["source"], font=source_font, fill=ACCENT)

    lead_bottom = y + img_h + 30
    rule(draw, mx, right, lead_bottom, width=2)

    # ---- three small stories ------------------------------------------
    card_w = 312
    gap = 16
    y = lead_bottom + 14
    small_bottom = y
    for i, story in enumerate(SMALL):
        x = mx + i * (card_w + gap)
        page.paste(fit_image(ASSETS / story["image"], card_w, 90),
                   (x, y))
        cy = y + 90 + 8
        draw.text((x, cy), story["kicker"], font=kicker_font, fill=ACCENT)
        cy += 20
        h_font = SANS_BOLD(19)
        h_lines = wrap(draw, story["headline"], h_font, card_w)
        cy = draw_lines(draw, h_lines, x, cy, h_font, INK, 23)
        cy += 4
        b_font = SANS(13)
        b_lines = wrap(draw, story["body"], b_font, card_w)
        cy = draw_lines(draw, b_lines, x, cy, b_font, INK, 16)
        cy += 6
        s_font = SANS_BOLD(11)
        draw.text((x, cy), story["source"], font=s_font, fill=ACCENT)
        small_bottom = max(small_bottom, cy + 14)
    rule(draw, mx, right, small_bottom + 8, width=2)

    # ---- two wide stories ---------------------------------------------
    y = small_bottom + 22
    wide_w = 476
    for i, story in enumerate(WIDE):
        x = mx + i * (wide_w + gap)
        img_box_w, img_box_h = 190, 112
        page.paste(fit_image(ASSETS / story["image"],
                             img_box_w, img_box_h), (x, y))
        tx = x + img_box_w + 12
        tw = x + wide_w - tx
        draw.text((tx, y), story["kicker"], font=kicker_font, fill=ACCENT)
        h_font = SANS_BOLD(18)
        h_lines = wrap(draw, story["headline"], h_font, tw)
        hy = draw_lines(draw, h_lines, tx, y + 20, h_font, INK, 22)
        b_font = SANS(13)
        b_lines = wrap(draw, story["body"], b_font, tw)
        by = draw_lines(draw, b_lines, tx, hy + 4, b_font, INK, 17)
        s_font = SANS_BOLD(11)
        draw.text((tx, by + 6), story["source"], font=s_font, fill=ACCENT)

    # ---- footer ---------------------------------------------------------
    foot_font = SANS(11)
    fw = draw.textlength(FOOTER, font=foot_font)
    rule(draw, mx, right, PAGE_H - 34, width=1, fill=HAIRLINE)
    draw.text(((PAGE_W - fw) / 2, PAGE_H - 26), FOOTER,
              font=foot_font, fill=MUTED)

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    page.save(out, "PNG", optimize=True)
    return out


if __name__ == "__main__":
    target = os.environ.get("ENTRY_PNG", "/output/entry.png")
    build_page(target)
    print(f"wrote {target}")
