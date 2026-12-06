"""Render entry.png: a one-page newspaper for Saturday, 5 December 2026.

The picture is a 1024x1024 front page drawn entirely with Pillow
primitives (lines, rectangles, ellipses, polygons). No photographs
and no downloaded art are used, so the output is fully reproducible:
running this script again produces the same picture.

Usage: python3 render.py   (writes entry.png next to this file)
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FONT_ROOT = Path("/usr/share/fonts/truetype/noto")

# Palette: warm paper, near-black ink, one accent per story.
PAPER = (246, 241, 230)
CARD = (255, 255, 255)
INK = (24, 22, 20)
MUTED = (92, 84, 74)
CRIMSON = (158, 24, 36)
OCEAN = (24, 66, 110)
EMBER = (178, 84, 18)
FOREST = (26, 102, 62)
VIOLET = (96, 44, 116)
OCHRE = (168, 118, 16)
SLATE = (52, 62, 78)

SERIF_BOLD = "NotoSerif-Bold.ttf"
SANS_BOLD = "NotoSans-Bold.ttf"
SANS = "NotoSans-Regular.ttf"
SANS_ITALIC = "NotoSans-Italic.ttf"


def typeface(name, size):
    return ImageFont.truetype(str(FONT_ROOT / name), size)


def wrap_lines(draw, text, face, max_width):
    """Greedy word wrap measured with the real font metrics."""
    lines = []
    current = ""
    for word in text.split():
        candidate = word if not current else current + " " + word
        if draw.textlength(candidate, font=face) <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_wrapped(draw, x, y, text, face, max_width, colour, line_step):
    for line in wrap_lines(draw, text, face, max_width):
        draw.text((x, y), line, font=face, fill=colour)
        y += line_step
    return y


def centred(draw, y, text, face, colour):
    width = draw.textlength(text, font=face)
    draw.text(((1024 - width) / 2, y), text, font=face, fill=colour)


def section_label(draw, x, y, label, colour):
    face = typeface(SANS_BOLD, 16)
    width = int(draw.textlength(label, font=face)) + 20
    draw.rounded_rectangle([x, y, x + width, y + 25], radius=4, fill=colour)
    draw.text((x + 10, y + 4), label, font=face, fill=(255, 255, 255))


def card(draw, box, colour):
    draw.rounded_rectangle(box, radius=9, fill=CARD, outline=colour, width=3)


# ---------------------------------------------------------------- icons
# Each icon receives a bounding box (x, y, w, h) and draws only with
# primitive shapes. They are deliberately simple so they stay readable
# when the page is shrunk to 300 pixels wide.

def icon_mine(draw, x, y, w, h):
    """Copper hills, a headframe tower and a sun."""
    ground = y + h - 6
    draw.ellipse([x + w - 52, y + 4, x + w - 18, y + 38], fill=(238, 176, 64))
    draw.polygon([(x + 2, ground), (x + 70, y + 34), (x + 132, ground)],
                 fill=(150, 108, 70))
    draw.polygon([(x + 96, ground), (x + 172, y + 22), (x + w - 4, ground)],
                 fill=(116, 82, 52))
    # headframe: two legs, cross braces, wheel
    tx = x + 118
    draw.line([tx - 16, ground, tx - 4, y + 30], fill=SLATE, width=5)
    draw.line([tx + 16, ground, tx + 4, y + 30], fill=SLATE, width=5)
    draw.line([tx - 12, ground - 22, tx + 12, ground - 22], fill=SLATE, width=3)
    draw.line([tx - 12, ground - 22, tx + 9, y + 34], fill=SLATE, width=3)
    draw.line([tx + 12, ground - 22, tx - 9, y + 34], fill=SLATE, width=3)
    draw.ellipse([tx - 9, y + 20, tx + 9, y + 38], outline=SLATE, width=4)
    draw.line([x + 2, ground, x + w - 2, ground], fill=INK, width=3)


def icon_tunnel(draw, x, y, w, h):
    """Tunnel mouth with flame tongues and smoke curls."""
    base = y + h - 4
    cx = x + w // 2
    mouth_top = y + 10
    draw.rectangle([x + 10, y + 6, x + w - 10, base], fill=(96, 96, 104))
    draw.pieslice([cx - 52, mouth_top, cx + 52, base + 22], start=180,
                  end=360, fill=(40, 38, 40))
    draw.rectangle([cx - 52, mouth_top + 15, cx + 52, base],
                   fill=(40, 38, 40))
    for fx, fh in [(-30, 15), (-10, 21), (10, 18), (28, 12)]:
        draw.polygon([(cx + fx - 9, base - 2), (cx + fx, base - fh),
                      (cx + fx + 9, base - 2)], fill=(232, 116, 26))
        draw.polygon([(cx + fx - 4, base - 2), (cx + fx, base - fh + 8),
                      (cx + fx + 4, base - 2)], fill=(250, 196, 70))
    for sx in (cx - 34, cx + 6, cx + 36):
        draw.arc([sx - 8, y + 1, sx + 10, y + 11], start=300, end=120,
                 fill=MUTED, width=3)


def icon_stat_boxes(draw, x, y, w, h, stats, colour):
    """Row of big-number boxes, e.g. casualty figures."""
    gap = 8
    box_w = (w - gap * (len(stats) - 1)) // len(stats)
    for i, (number, caption) in enumerate(stats):
        bx = x + i * (box_w + gap)
        draw.rounded_rectangle([bx, y, bx + box_w, y + h], radius=6,
                               fill=(248, 240, 238), outline=colour, width=2)
        if h >= 48:
            size = 22 if len(number) <= 5 else 19
        else:
            size = 17 if len(number) <= 5 else 15
        face = typeface(SANS_BOLD, size)
        tw = draw.textlength(number, font=face)
        draw.text((bx + (box_w - tw) / 2, y + 3), number, font=face,
                  fill=colour)
        cap_face = typeface(SANS, 12)
        cap_lines = wrap_lines(draw, caption, cap_face, box_w - 8)
        cap_y = y + h - 3 - len(cap_lines) * 12
        for line in cap_lines:
            cw = draw.textlength(line, font=cap_face)
            draw.text((bx + (box_w - cw) / 2, cap_y), line, font=cap_face,
                      fill=INK)
            cap_y += 12


def icon_strait(draw, x, y, w, h):
    """A tanker between two headlands, with a question mark of doubt."""
    sea = y + h - 8
    draw.polygon([(x + 2, y + 6), (x + 54, sea), (x + 2, sea)], fill=(140, 118, 84))
    draw.polygon([(x + w - 2, y + 6), (x + w - 54, sea), (x + w - 2, sea)],
                 fill=(140, 118, 84))
    hull_x = x + w // 2 - 52
    draw.rectangle([hull_x, sea - 12, hull_x + 104, sea - 3], fill=SLATE)
    draw.polygon([(hull_x + 104, sea - 12), (hull_x + 120, sea - 3),
                  (hull_x + 104, sea - 3)], fill=SLATE)
    draw.rectangle([hull_x + 8, sea - 20, hull_x + 28, sea - 12], fill=SLATE)
    for i in range(3):
        draw.ellipse([hull_x + 38 + i * 19, sea - 17,
                      hull_x + 50 + i * 19, sea - 12], fill=(168, 178, 192))
    for wx in range(x + 6, x + w - 20, 24):
        draw.arc([wx, sea - 2, wx + 22, sea + 8], start=200, end=340,
                 fill=OCEAN, width=3)
    qface = typeface(SERIF_BOLD, 22)
    draw.text((x + 26, y - 1), "?", font=qface, fill=CRIMSON)


def icon_columns(draw, x, y, w, h):
    """Courthouse columns under a pediment, with a star."""
    cx = x + w // 2
    top = y + 8
    base = y + h - 3
    draw.polygon([(cx - 62, top + 9), (cx + 62, top + 9), (cx, top - 5)],
                 fill=SLATE)
    draw.rectangle([cx - 62, top + 9, cx + 62, top + 13], fill=SLATE)
    for i in range(5):
        col_x = cx - 50 + i * 25
        draw.rectangle([col_x - 4, top + 15, col_x + 4, base - 5],
                       fill=(120, 130, 148))
    draw.rectangle([cx - 62, base - 6, cx + 62, base], fill=SLATE)
    star = []
    import math
    for i in range(10):
        angle = -math.pi / 2 + i * math.pi / 5
        radius = 7 if i % 2 == 0 else 3
        star.append((cx + radius * math.cos(angle),
                     top + 1 + radius * math.sin(angle)))
    draw.polygon(star, fill=(255, 255, 255))


def icon_ballot_drum(draw, x, y, w, h):
    """A Gambian ballot drum with marbles dropping in."""
    cx = x + w // 2
    drum_top = y + 16
    drum_bottom = y + h - 2
    draw.line([cx, y + 7, cx, drum_top], fill=SLATE, width=5)
    draw.ellipse([cx - 6, y + 1, cx + 6, y + 13], fill=CRIMSON)
    draw.rounded_rectangle([cx - 44, drum_top, cx + 44, drum_bottom],
                           radius=6, fill=(36, 110, 70), outline=INK, width=2)
    draw.rectangle([cx - 44, drum_top + 5, cx + 44, drum_top + 9],
                   fill=(255, 255, 255))
    draw.ellipse([cx - 8, drum_top + 12, cx + 8, drum_top + 20],
                 fill=(255, 255, 255))
    for mx, my in [(cx - 66, y + h - 14), (cx - 52, y + h - 7),
                   (cx + 56, y + h - 12), (cx + 68, y + h - 5)]:
        draw.ellipse([mx - 6, my - 6, mx + 6, my + 6], fill=CRIMSON)


def icon_wheat(draw, x, y, w, h):
    """Wheat stalks under a sun: food security."""
    draw.ellipse([x + 4, y + 2, x + 28, y + 26], fill=(238, 176, 64))
    base = y + h - 4
    step = max(14, (w - 58) // 3)
    for i in range(4):
        sx = x + 46 + i * step
        lean = (i - 1) * 3
        draw.line([sx, base, sx + lean, y + 13], fill=OCHRE, width=3)
        for j in range(3):
            gy = y + 13 + j * 8
            draw.ellipse([sx + lean - 9, gy, sx + lean - 1, gy + 7],
                         fill=(212, 160, 52))
            draw.ellipse([sx + lean + 1, gy, sx + lean + 9, gy + 7],
                         fill=(212, 160, 52))
    draw.line([x + 48, base, x + w - 8, base], fill=FOREST, width=3)


# ---------------------------------------------------------------- panels

def story_card(draw, box, colour, label, headline, body, source, icon=None):
    x0, y0, x1, y1 = box
    card(draw, box, colour)
    pad = 14
    inner_w = x1 - x0 - 2 * pad
    section_label(draw, x0 + pad, y0 + 9, label, colour)
    y = draw_wrapped(draw, x0 + pad, y0 + 42, headline,
                     typeface(SANS_BOLD, 24), inner_w, INK, 27)
    if icon is not None:
        icon(draw, x0 + pad, y + 2, inner_w, 36)
        y += 41
    y = draw_wrapped(draw, x0 + pad, y + 3, body,
                     typeface(SANS, 15), inner_w, INK, 17)
    draw.text((x0 + pad, y + 2), source, font=typeface(SANS_ITALIC, 13),
              fill=MUTED)


def wide_card(draw, box, colour, label, headline, body, icon=None):
    """Short bottom-row card: icon sits beside the headline."""
    x0, y0, x1, y1 = box
    card(draw, box, colour)
    pad = 14
    inner_w = x1 - x0 - 2 * pad
    section_label(draw, x0 + pad, y0 + 9, label, colour)
    if icon is not None:
        icon(draw, x1 - pad - 120, y0 + 40, 120, 42)
    draw_wrapped(draw, x0 + pad, y0 + 42, headline,
                 typeface(SANS_BOLD, 22), inner_w - 132, INK, 25)
    draw_wrapped(draw, x0 + pad, y0 + 88, body,
                 typeface(SANS, 15), inner_w, INK, 17)


def build_page():
    img = Image.new("RGB", (1024, 1024), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead
    d.line([28, 14, 996, 14], fill=INK, width=4)
    centred(d, 20, "THE SATURDAY WORLD", typeface(SERIF_BOLD, 52), INK)
    centred(d, 78, "SATURDAY, 5 DECEMBER 2026", typeface(SANS_BOLD, 30),
            CRIMSON)
    centred(d, 112, "The day's world news on a single page",
            typeface(SANS_ITALIC, 16), MUTED)
    d.line([28, 134, 996, 134], fill=INK, width=2)

    # Lead: Reko Diq attack (Pakistan)
    card(d, (28, 144, 996, 356), CRIMSON)
    section_label(d, 42, 152, "LEAD  ·  PAKISTAN — BALOCHISTAN", CRIMSON)
    y = draw_wrapped(d, 42, 186, "Reko Diq attack: 8 hostages killed",
                     typeface(SANS_BOLD, 34), 640, INK, 38)
    y = draw_wrapped(
        d, 42, y + 3,
        "Gunmen stormed the Reko Diq copper-gold camp in Chagai on the "
        "night of 4–5 December. Pakistan said three foreign workers — "
        "an Australian and two South Africans — and five Pakistanis "
        "were killed; seven attackers and one soldier also died.",
        typeface(SANS, 17), 640, INK, 21)
    d.text((42, y + 4), "Sources: Dawn, BBC", font=typeface(SANS_ITALIC, 15),
           fill=MUTED)
    icon_mine(d, 700, 186, 272, 92)
    icon_stat_boxes(d, 700, 288, 272, 54,
                    [("8", "hostages killed"), ("7", "attackers killed"),
                     ("1,000+", "evacuated")], CRIMSON)

    # Row two: China tunnel fire | Ukraine toll
    story_card(
        d, (28, 364, 504, 578), EMBER, "ASIA  ·  CHINA",
        "Tunnel fire kills 26 — deadliest in years",
        "A trailer's tyres caught fire in Fujian's Jikeng tunnel late "
        "Friday. Most of the 26 dead were on a bus of about 40 "
        "people; 10 others went to hospital.",
        "Sources: AFP, CCTV via Dawn", icon=icon_tunnel)
    story_card(
        d, (520, 364, 996, 578), OCEAN, "EUROPE  ·  UKRAINE WAR",
        "MI6: 600,000+ Russian troops killed",
        "MI6 chief Blaise Metreweli said Russia took just over 0.3% "
        "of Ukraine this year. Russian attacks overnight and "
        "Saturday killed at least 10 people in Ukraine, officials "
        "said.",
        "Source: AP",
        icon=lambda dr, x, y, w, h: icon_stat_boxes(
            dr, x, y, w, h,
            [("600k+", "killed"), ("1.6m", "casualties"),
             ("50k", "per month")], OCEAN))

    # Row three: Doha Iran warning | Fort Hood execution
    story_card(
        d, (28, 586, 504, 800), VIOLET, "MIDDLE EAST  ·  US–IRAN WAR",
        "Doha warns: no exit plan for Iran war",
        "Iran's Araghchi warned \u201cat any moment things can go out "
        "of control\u201d; Qatar said talks sometimes stall. A US "
        "F-16 was lost near Hormuz on 4 Dec; its pilot was rescued.",
        "Sources: AP, Anadolu", icon=icon_strait)
    story_card(
        d, (520, 586, 996, 800), SLATE, "AMERICAS  ·  UNITED STATES",
        "Fort Hood gunman executed by firing squad",
        "Former Army Maj. Nidal Hasan killed 13 people at Fort Hood "
        "in 2009. His was the first US military execution since "
        "1961, and the first by firing squad since 1945.",
        "Source: AP", icon=icon_columns)

    # Bottom row: Gambia election | FAO food appeal
    wide_card(
        d, (28, 808, 504, 952), FOREST, "AFRICA  ·  GAMBIA VOTES",
        "Gambians vote with marbles",
        "About 1.15 million voters dropped marbles into candidate "
        "drums at 1,773 polling stations. Incumbent Adama Barrow "
        "seeks a third term; results expected Sunday. (AP)",
        icon=icon_ballot_drum)
    wide_card(
        d, (520, 808, 996, 952), OCHRE, "FOOD & CLIMATE  ·  UN APPEAL",
        "UN food appeal: $2.99bn",
        "The FAO seeks help for 80m people in 54 countries in "
        "2027, with $73.8m planned for Pakistan. Food funding fell "
        "59% in 2022–25 as El Niño looms. (Dawn/FAO)",
        icon=icon_wheat)

    # Footer: sport ticker + sources line
    d.line([28, 958, 996, 958], fill=INK, width=2)
    ticker = ("SPORT IN BRIEF — Women's World Cup playoffs: Ghana beat "
              "Papua New Guinea 7–0 (Zakaria scored five); South Africa "
              "beat Uzbekistan 3–0. (Reuters)")
    draw_wrapped(d, 28, 963, ticker, typeface(SANS, 14), 968, INK, 17)
    footer = ("SATURDAY, 5 DECEMBER 2026  ·  Sources: AP · AFP · Reuters · "
              "Dawn · BBC · CCTV · Anadolu  ·  Drawn with Pillow; "
              "no photographs")
    face = typeface(SANS, 12)
    width = d.textlength(footer, font=face)
    d.text(((1024 - width) / 2, 1001), footer, font=face, fill=MUTED)
    return img


def main():
    out = BASE / "entry.png"
    build_page().save(out, format="PNG", optimize=True)
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
