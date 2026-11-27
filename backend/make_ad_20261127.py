"""Publicité du 27/11 : défi « Qui chantait La Mer ? » (carré + story, question + réponse)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent / "static" / "marketing" / "2026-11-27"
OUT.mkdir(parents=True, exist_ok=True)
MASCOT = Path(__file__).parent / "static" / "mascots" / "chansons.png"
CREAM, NAVY, TERRA, BORDEAUX, GOLD, GREEN = "#F3EAD3", "#1E3A5F", "#E07A5F", "#7A2E36", "#F2C46D", "#2F8F5B"
ANSWERS = [("A", "Édith Piaf"), ("B", "Charles Trenet"), ("C", "Jacques Brel"), ("D", "Georges Brassens")]


def font(kind, size, weight):
    f = ImageFont.truetype(f"/tmp/fonts/{kind}.ttf", size)
    f.set_variation_by_name(weight)
    return f


def logo(d, x, y, s=1.0):
    r = int(30 * s)
    d.ellipse((x, y, x + 2 * r, y + 2 * r), fill=TERRA)
    d.ellipse((x + int(24 * s), y, x + int(24 * s) + 2 * r, y + 2 * r), fill=NAVY)
    d.text((x + int(42 * s), y + r), "GQ", font=font("Playfair", int(24 * s), "Bold"), fill=GOLD, anchor="mm")
    f = font("Playfair", int(40 * s), "Bold")
    tx = x + int(100 * s)
    d.text((tx, y + r), "Généra", font=f, fill=NAVY, anchor="lm")
    d.text((tx + d.textlength("Généra", font=f), y + r), "Quiz", font=f, fill=TERRA, anchor="lm")


def pill(d, box, letter, text, state, size):
    fill, fg, border = "white", NAVY, "#E5D8BC"
    if state == "good":
        fill, fg, border = GREEN, "white", GREEN
    elif state == "dim":
        fg = "#9AA6B2"
    d.rounded_rectangle(box, radius=(box[3] - box[1]) // 2, fill=fill, outline=border, width=4)
    cy = (box[1] + box[3]) // 2
    cr = (box[3] - box[1]) // 2 - 12
    cx = box[0] + 18 + cr
    d.ellipse((cx - cr, cy - cr, cx + cr, cy + cr), fill="white" if state == "good" else NAVY)
    d.text((cx, cy), letter, font=font("WorkSans", int(size * 0.8), "Bold"), fill=GREEN if state == "good" else "white", anchor="mm")
    f = font("WorkSans", size, "SemiBold")
    tx = cx + cr + 24
    d.text((tx, cy), text, font=f, fill=fg, anchor="lm")
    if state == "good":
        k = size * 0.45
        x0 = tx + d.textlength(text, font=f) + size * 0.8
        d.line([(x0, cy), (x0 + k * 0.7, cy + k * 0.7), (x0 + k * 1.9, cy - k * 0.8)], fill="white", width=max(5, size // 7), joint="curve")


def render(w, h, reveal, name):
    im = Image.new("RGB", (w, h), CREAM)
    d = ImageDraw.Draw(im)
    story = h > w
    d.ellipse((w - 520, -260, w + 260, 520), fill="#EEDDB3")
    m = 60
    logo(d, m, m + (40 if story else 0))
    # badge
    by = 170 if not story else 260
    bf = font("WorkSans", 30 if not story else 38, "Bold")
    btxt = "Bonne réponse !" if reveal else "Petit défi du jour"
    bw = d.textlength(btxt, font=bf) + 60
    d.rounded_rectangle((m, by, m + bw, by + (60 if not story else 72)), radius=40, fill=GREEN if reveal else TERRA)
    d.text((m + 30, by + (30 if not story else 36)), btxt, font=bf, fill="white", anchor="lm")
    # question
    qf = font("Playfair", 78 if not story else 104, "ExtraBold")
    qy = by + (100 if not story else 130)
    d.text((m, qy), "Qui chantait", font=qf, fill=NAVY)
    d.text((m, qy + (90 if not story else 122)), "« La Mer » ?", font=qf, fill=TERRA)
    # Yvette
    ms = 470 if not story else 470
    mascot = Image.open(MASCOT).convert("RGB").resize((ms, ms))
    mask = Image.new("L", (ms, ms), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, ms, ms), fill=255)
    if story:
        mx, my = (w - ms) // 2, qy + 290
    else:
        mx, my = w - ms - 30, h - ms - 150
    d.ellipse((mx - 10, my - 10, mx + ms + 10, my + ms + 10), fill=GOLD)
    im.paste(mascot, (mx, my), mask)
    nf = font("WorkSans", 28 if not story else 36, "Bold")
    tag = "Yvette la Chanteuse"
    tw = d.textlength(tag, font=nf) + 44
    tx = mx + ms // 2 - tw // 2
    ty = my + ms - 20
    d.rounded_rectangle((tx, ty, tx + tw, ty + (50 if not story else 62)), radius=30, fill=NAVY)
    d.text((tx + tw / 2, ty + (25 if not story else 31)), tag, font=nf, fill=CREAM, anchor="mm")
    # answers
    if story:
        px0, pw, ph, gap, py = m, w - 2 * m, 100, 20, my + ms + 80
        size = 46
    else:
        px0, pw, ph, gap, py = m, 520, 84, 20, qy + 220
        size = 34
    for i, (letter, txt) in enumerate(ANSWERS):
        state = ("good" if letter == "B" else "dim") if reveal else "normal"
        y = py + i * (ph + gap)
        pill(d, (px0, y, px0 + pw, y + ph), letter, txt, state, size)
    # footer
    fh = 120 if not story else 200
    d.rectangle((0, h - fh, w, h), fill=NAVY)
    if reveal:
        line1, line2 = "Charles Trenet, 1946. À vous de jouer :", "generaquiz.fr/quiz-du-jour"
    else:
        line1, line2 = "Votre réponse en commentaire, puis", "le Quiz du Jour gratuit : generaquiz.fr"
    if story:
        d.text((m, h - fh + 45), line1, font=font("WorkSans", 40, "SemiBold"), fill=GOLD)
        d.text((m, h - fh + 105), line2, font=font("WorkSans", 46, "Bold"), fill="white")
    else:
        d.text((m, h - fh + 22), line1, font=font("WorkSans", 28, "SemiBold"), fill=GOLD)
        d.text((m, h - fh + 62), line2, font=font("WorkSans", 32, "Bold"), fill="white")
    im.save(OUT / name, "PNG", optimize=True)


for reveal, suffix in ((False, "question"), (True, "reponse")):
    render(1080, 1080, reveal, f"carre-{suffix}.png")
    render(1080, 1920, reveal, f"story-{suffix}.png")
print(sorted(p.name for p in OUT.iterdir()))
