"""Visuel « Les gagnants de l'Avent » (carré 1080 × 1080 ou story 1080 × 1920) à partir des résultats du tirage."""
import io

from PIL import Image, ImageDraw

from make_daily_ads import font, logo

NAVY, GOLD, CREAM, BORDEAUX = "#13254A", "#F2C46D", "#F6EBD3", "#9E2F2F"
MEDALS = [("#F2C46D", "#5A1F1F"), ("#D7DCE3", "#13254A"), ("#D9A27A", "#4A2412")]
BULBS = ["#F2C46D", "#E05A5A", "#5FB37C", "#5B8FD9", "#F59BC4"]


def _garland(d, w, y0=24):
    for i in range(22):
        x = int((i + 0.5) * w / 22)
        y = y0 + int(14 * abs(((i % 4) - 1.5) / 1.5))
        d.ellipse((x - 9, y, x + 9, y + 26), fill=BULBS[i % 5])


def render_winners(winners: list[dict], story: bool = False) -> bytes:
    w, h = (1080, 1920) if story else (1080, 1080)
    im = Image.new("RGB", (w, h), NAVY)
    d = ImageDraw.Draw(im)
    for i in range(70):  # neige
        x, y, r = (i * 157) % w, (i * 263) % h, 3 + i % 4
        d.ellipse((x - r, y - r, x + r, y + r), fill="#C9D4E8")
    _garland(d, w)
    top = 140 if not story else 260
    d.rounded_rectangle((w / 2 - 290, top - 20, w / 2 + 290, top + 100), radius=40, fill=CREAM)
    logo(d, int(w / 2 - 245), top + 10, 1.0)
    t = top + (180 if not story else 240)
    d.text((w / 2, t), "Les gagnants", font=font("Playfair", 92 if not story else 112, "ExtraBold"), fill=GOLD, anchor="mm")
    d.text((w / 2, t + (100 if not story else 125)), "du calendrier de l'Avent", font=font("Playfair", 58 if not story else 70, "Bold"), fill=CREAM, anchor="mm")
    y = t + (190 if not story else 280)
    rh, gap = (130, 26) if not story else (190, 40)
    for i, win in enumerate(winners[:3]):
        bg, fg = MEDALS[i]
        d.rounded_rectangle((70, y, w - 70, y + rh), radius=rh // 2, fill=CREAM)
        cx, cy, r = 70 + rh // 2, y + rh // 2, rh // 2 - 14
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=bg)
        d.text((cx, cy), str(win["rank"]), font=font("Playfair", int(r * 1.1), "ExtraBold"), fill=fg, anchor="mm")
        name_size = 44 if not story else 58
        while name_size > 26 and d.textlength(win["family"], font=font("WorkSans", name_size, "Bold")) > w - 70 - 40 - (cx + r + 34):
            name_size -= 2
        d.text((cx + r + 34, cy - (20 if not story else 28)), win["family"], font=font("WorkSans", name_size, "Bold"), fill=NAVY, anchor="lm")
        d.text((cx + r + 34, cy + (28 if not story else 38)), f"{win['points']} points · {win['prize']}",
               font=font("WorkSans", 28 if not story else 36, "SemiBold"), fill=BORDEAUX, anchor="lm")
        y += rh + gap
    fh = 130 if not story else 230
    d.rectangle((0, h - fh, w, h), fill=BORDEAUX)
    d.text((w / 2, h - fh / 2 - (18 if not story else 30)), "Merci à toutes les familles et joyeux Noël !",
           font=font("WorkSans", 36 if not story else 46, "Bold"), fill=GOLD, anchor="mm")
    d.text((w / 2, h - fh / 2 + (28 if not story else 40)), "https://generaquiz.fr",
           font=font("WorkSans", 32 if not story else 46, "Bold"), fill="white", anchor="mm")
    out = io.BytesIO()
    im.save(out, "PNG", optimize=True)
    return out.getvalue()
