"""Annonce du 1er décembre : « Le calendrier de l'Avent commence : jouez en famille et gagnez » (carré, story, story animée)."""
import subprocess

from PIL import Image, ImageDraw

from advent_winners_visual import _garland
from make_daily_ads import ROOT, font, logo
from make_story_music import MUSIC

NAVY, GOLD, CREAM, BORDEAUX = "#13254A", "#F2C46D", "#F6EBD3", "#9E2F2F"
ORDER = [7, 15, 2, 19, 11, 4, 22, 9, 17, 1, 13, 6, 3, 24, 20, 14, 21, 10, 5, 18, 12, 16, 8, 23]
CELLS = [("#F3E6CC", "#9E2F2F"), ("#1F5E3B", "#F2C46D"), ("#F3E6CC", "#9E2F2F"), ("#1E3A6B", "#F2C46D"), ("#C0392B", "#F7E3B5"), ("#F3E6CC", "#1F5E3B")]
OUT = ROOT / "2026-12-01"


def calendar(d, x, y, cell, gap):
    w = 4 * cell + 3 * gap + 2 * 22
    h = 6 * cell + 5 * gap + 2 * 22
    d.rounded_rectangle((x, y, x + w, y + h), radius=28, fill=BORDEAUX, outline="#D9A441", width=6)
    f = font("Playfair", int(cell * 0.45), "ExtraBold")
    for i, n in enumerate(ORDER):
        cx, cy = x + 22 + (i % 4) * (cell + gap), y + 22 + (i // 4) * (cell + gap)
        bg, fg = ("#F2C46D", "#7A2E36") if n == 24 else CELLS[i % len(CELLS)]
        d.rounded_rectangle((cx, cy, cx + cell, cy + cell), radius=14, fill=bg)
        if n == 1:
            d.rounded_rectangle((cx - 5, cy - 5, cx + cell + 5, cy + cell + 5), radius=18, outline="#F7D58B", width=7)
        d.text((cx + cell / 2, cy + cell / 2), str(n), font=f, fill=fg, anchor="mm")
    return w, h


def render(story):
    w, h = (1080, 1920) if story else (1080, 1080)
    im = Image.new("RGB", (w, h), NAVY)
    d = ImageDraw.Draw(im)
    for i in range(80):
        x, y, r = (i * 157) % w, (i * 263) % h, 3 + i % 4
        d.ellipse((x - r, y - r, x + r, y + r), fill="#C9D4E8")
    _garland(d, w)
    if story:
        d.rounded_rectangle((w / 2 - 290, 200, w / 2 + 290, 320), radius=40, fill=CREAM)
        logo(d, int(w / 2 - 245), 230, 1.0)
        d.rounded_rectangle((w / 2 - 330, 380, w / 2 + 330, 450), radius=36, fill=GOLD)
        d.text((w / 2, 415), "DÈS AUJOURD'HUI · 1er DÉCEMBRE", font=font("WorkSans", 32, "Bold"), fill=NAVY, anchor="mm")
        d.text((w / 2, 540), "Le calendrier", font=font("Playfair", 104, "ExtraBold"), fill=CREAM, anchor="mm")
        d.text((w / 2, 660), "de l'Avent commence !", font=font("Playfair", 72, "ExtraBold"), fill=GOLD, anchor="mm")
        d.text((w / 2, 765), "Jouez en famille et gagnez", font=font("WorkSans", 52, "Bold"), fill=CREAM, anchor="mm")
        cw, ch = calendar(d, (w - (4 * 100 + 3 * 16 + 44)) // 2, 840, 100, 16)
        y = 840 + ch + 50
        d.text((w / 2, y), "Une case par jour, un défi, une surprise", font=font("WorkSans", 40, "SemiBold"), fill=CREAM, anchor="mm")
        d.text((w / 2, y + 62), "À gagner le 24/12 : 1 carte Famille + 2 cartes Solo", font=font("WorkSans", 38, "Bold"), fill=GOLD, anchor="mm")
        fh = 200
    else:
        d.rounded_rectangle((50, 80, 450, 170), radius=34, fill=CREAM)
        logo(d, 75, 95, 0.8)
        d.rounded_rectangle((50, 205, 520, 260), radius=28, fill=GOLD)
        d.text((285, 233), "DÈS LE 1er DÉCEMBRE", font=font("WorkSans", 28, "Bold"), fill=NAVY, anchor="mm")
        d.text((50, 290), "Le calendrier", font=font("Playfair", 74, "ExtraBold"), fill=CREAM)
        d.text((50, 380), "de l'Avent", font=font("Playfair", 74, "ExtraBold"), fill=CREAM)
        d.text((50, 470), "commence !", font=font("Playfair", 74, "ExtraBold"), fill=GOLD)
        d.text((50, 590), "Jouez en famille", font=font("WorkSans", 44, "Bold"), fill=CREAM)
        d.text((50, 645), "et gagnez !", font=font("WorkSans", 44, "Bold"), fill=CREAM)
        d.text((50, 735), "Une case par jour : un défi et une surprise.", font=font("WorkSans", 26, "SemiBold"), fill=CREAM)
        d.text((50, 775), "À gagner le 24/12 : 1 carte Famille", font=font("WorkSans", 28, "Bold"), fill=GOLD)
        d.text((50, 812), "+ 2 cartes Solo 12 mois", font=font("WorkSans", 28, "Bold"), fill=GOLD)
        calendar(d, 600, 190, 92, 12)
        fh = 130
    d.rectangle((0, h - fh, w, h), fill=BORDEAUX)
    d.text((w / 2, h - fh / 2 - (20 if not story else 32)), "Gratuit, il suffit d'un compte", font=font("WorkSans", 32 if not story else 44, "SemiBold"), fill=GOLD, anchor="mm")
    d.text((w / 2, h - fh / 2 + (26 if not story else 40)), "https://generaquiz.fr", font=font("WorkSans", 36 if not story else 52, "Bold"), fill="white", anchor="mm")
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    render(False).save(OUT / "annonce-carre.png", optimize=True)
    render(True).save(OUT / "annonce-story.png", optimize=True)
    # Story animée : léger zoom avant de 12 s + musique musette en fondu.
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(OUT / "annonce-story.png"), "-i", str(MUSIC),
                    "-filter_complex",
                    "[0:v]scale=2160:3840,zoompan=z='min(1+0.0006*on,1.07)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=360:s=1080x1920:fps=30,"
                    "fade=t=in:st=0:d=0.6,format=yuv420p[v];"
                    "[1:a]atrim=0:12,volume=0.6,afade=t=in:st=0:d=0.5,afade=t=out:st=10.5:d=1.5[a]",
                    "-map", "[v]", "-map", "[a]", "-t", "12", "-c:v", "libx264", "-crf", "22", "-preset", "medium",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(OUT / "annonce-story-musique.mp4")], check=True)
    print(sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
