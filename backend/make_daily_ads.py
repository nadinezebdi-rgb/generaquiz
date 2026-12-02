"""Publicités « Petit défi du jour » : carré + story, question + réponse, un personnage par jour."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent / "static" / "marketing"
MASCOTS = Path(__file__).parent / "static" / "mascots"
CREAM, NAVY, TERRA, BORDEAUX, GOLD, GREEN = "#F3EAD3", "#1E3A5F", "#E07A5F", "#7A2E36", "#F2C46D", "#2F8F5B"
DAYS = {
    "2026-11-27": dict(q=("Qui chantait", "« La Mer » ?"), mascot="chansons", who="Yvette la Chanteuse",
                       answers=["Édith Piaf", "Charles Trenet", "Jacques Brel", "Georges Brassens"], good="B",
                       fact="Charles Trenet, 1946. À vous de jouer :"),
    "2026-11-28": dict(q=("« T'as d'beaux yeux,", "tu sais » : quel film ?"), mascot="cinema", who="Marcel le Projectionniste",
                       answers=["Les Enfants du paradis", "Le Quai des brumes", "La Grande Illusion", "Hôtel du Nord"], good="B",
                       fact="Jean Gabin, Le Quai des brumes (1938). À vous :"),
    "2026-11-29": dict(q=("Quel fromage fond", "dans la tartiflette ?"), mascot="cuisine-terroir", who="Chef Bernard",
                       answers=["Le comté", "Le reblochon", "Le beaufort", "La tomme"], good="B",
                       fact="Le reblochon de Savoie, bien sûr ! À vous :"),
    "2026-11-30": dict(q=("Bonne nuit les petits :", "comment s'appelle l'ours ?"), mascot="annees-50-60", who="Robert le Téléspectateur",
                       answers=["Nounours", "Casimir", "Colargol", "Pimprenelle"], good="A",
                       fact="Nounours, avec Nicolas et Pimprenelle. À vous :"),
}


def font(kind, size, weight):
    f = ImageFont.truetype(str(Path(__file__).parent / "assets" / "fonts" / f"{kind}.ttf"), size)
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


def render(day, w, h, reveal, name):
    cfg = DAYS[day]
    out = ROOT / day
    out.mkdir(parents=True, exist_ok=True)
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
    size = 78 if not story else 104
    while size > 40 and max(d.textlength(t, font=font("Playfair", size, "ExtraBold")) for t in cfg["q"]) > w - 2 * m:
        size -= 2
    qf = font("Playfair", size, "ExtraBold")
    qy = by + (100 if not story else 130)
    d.text((m, qy), cfg["q"][0], font=qf, fill=NAVY)
    d.text((m, qy + (90 if not story else 122)), cfg["q"][1], font=qf, fill=TERRA)
    # Yvette
    ms = 470 if not story else 470
    mascot = Image.open(MASCOTS / f"{cfg['mascot']}.png").convert("RGB").resize((ms, ms))
    mask = Image.new("L", (ms, ms), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, ms, ms), fill=255)
    if story:
        mx, my = (w - ms) // 2, qy + 290
    else:
        mx, my = w - ms - 30, h - ms - 150
    d.ellipse((mx - 10, my - 10, mx + ms + 10, my + ms + 10), fill=GOLD)
    im.paste(mascot, (mx, my), mask)
    nf = font("WorkSans", 28 if not story else 36, "Bold")
    tag = cfg["who"]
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
    for i, txt in enumerate(cfg["answers"]):
        letter = "ABCD"[i]
        state = ("good" if letter == cfg["good"] else "dim") if reveal else "normal"
        y = py + i * (ph + gap)
        pill(d, (px0, y, px0 + pw, y + ph), letter, txt, state, size)
    # footer
    fh = 120 if not story else 200
    d.rectangle((0, h - fh, w, h), fill=NAVY)
    if reveal:
        line1, line2 = cfg["fact"], "generaquiz.fr/quiz-du-jour"
    else:
        line1, line2 = "Votre réponse en commentaire, puis", "le Quiz du Jour gratuit : generaquiz.fr"
    if story:
        d.text((m, h - fh + 45), line1, font=font("WorkSans", 40, "SemiBold"), fill=GOLD)
        d.text((m, h - fh + 105), line2, font=font("WorkSans", 46, "Bold"), fill="white")
    else:
        d.text((m, h - fh + 22), line1, font=font("WorkSans", 28, "SemiBold"), fill=GOLD)
        d.text((m, h - fh + 62), line2, font=font("WorkSans", 32, "Bold"), fill="white")
    im.save(out / name, "PNG", optimize=True)


if __name__ == "__main__":
    import sys
    for day in sys.argv[1:] or DAYS:
        for reveal, suffix in ((False, "question"), (True, "reponse")):
            render(day, 1080, 1080, reveal, f"carre-{suffix}.png")
            render(day, 1080, 1920, reveal, f"story-{suffix}.png")
        print(day, sorted(p.name for p in (ROOT / day).iterdir()))
