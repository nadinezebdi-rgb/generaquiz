"""Story animée du 27/11 : question, compte à rebours 5→1, révélation, carte de fin (MP4 1080×1920)."""
import math
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw
from make_daily_ads import ROOT, DAYS, font, logo, NAVY, TERRA, GOLD, CREAM, GREEN

W, H, FPS = 1080, 1920, 30
BLANK = Image.new("RGB", (W, H), CREAM)


def end_card(t):
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    a = min(1, t / 0.4)
    y = int(80 * (1 - a))
    d.rounded_rectangle((250, 520 + y, 830, 700 + y), radius=50, fill=CREAM)
    logo(d, 295, 562 + y, 1.6)
    d.text((W / 2, 850 + y), "Jouez dès aujourd'hui", font=font("Playfair", 84, "ExtraBold"), fill=GOLD, anchor="mm")
    d.text((W / 2, 950 + y), "sur GénéraQuiz !", font=font("Playfair", 84, "ExtraBold"), fill=GOLD, anchor="mm")
    d.text((W / 2, 1070 + y), "Le Quiz du Jour gratuit, 5 questions", font=font("WorkSans", 44, "SemiBold"), fill=CREAM, anchor="mm")
    d.rounded_rectangle((140, 1180 + y, W - 140, 1300 + y), radius=60, fill=TERRA)
    d.text((W / 2, 1240 + y), "https://generaquiz.fr", font=font("WorkSans", 54, "Bold"), fill="white", anchor="mm")
    return im


def countdown(base, remaining, frac):
    im = base.copy()
    d = ImageDraw.Draw(im)
    cx, cy, r = 880, 300, 120
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill="white", outline="#E5D8BC", width=6)
    d.arc((cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10), -90, -90 + 360 * (1 - frac), fill=TERRA, width=22)
    scale = 1 + 0.25 * max(0, 1 - frac * 4)  # petit « pop » à chaque seconde
    d.text((cx, cy - 6), str(remaining), font=font("Playfair", int(120 * scale), "ExtraBold"), fill=NAVY, anchor="mm")
    d.text((cx, cy + r + 40), "Réfléchissez…", font=font("WorkSans", 38, "Bold"), fill=NAVY, anchor="mm")
    return im


def frame(t, Q, R, good_row):
    if t < 0.8:
        return Image.blend(BLANK, Q, t / 0.8)
    if t < 1.3:
        return Q
    if t < 6.3:
        e = t - 1.3
        return countdown(Q, 5 - int(e), e % 1)
    if t < 6.6:
        flash = Image.new("RGB", (W, H), "white")
        return Image.blend(flash, R, (t - 6.3) / 0.3)
    if t < 10.5:
        im = R.copy()
        pulse = (math.sin((t - 6.6) * 6) + 1) / 2
        d = ImageDraw.Draw(im)
        # halo autour de la bonne réponse (ligne B)
        y0 = 1230 + good_row * 120
        d.rounded_rectangle((52, y0 - 8, W - 52, y0 + 108), radius=58, outline=GOLD, width=int(4 + 6 * pulse))
        return im
    if t < 10.9:
        return Image.blend(R, end_card(0), (t - 10.5) / 0.4)
    return end_card(t - 10.9)


def make(day):
    Q = Image.open(ROOT / day / "story-question.png").convert("RGB")
    R = Image.open(ROOT / day / "story-reponse.png").convert("RGB")
    good_row = "ABCD".index(DAYS[day]["good"])
    out = ROOT / day / "story-anime.mp4"
    total = 14.0
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "22",
                          "-c:a", "aac", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    for i in range(int(total * FPS)):
        p.stdin.write(frame(i / FPS, Q, R, good_row).tobytes())
    p.stdin.close()
    p.wait()
    print(out, out.stat().st_size)


if __name__ == "__main__":
    import sys
    for day in sys.argv[1:] or DAYS:
        make(day)
