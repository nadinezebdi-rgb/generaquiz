"""Musique de fond des stories (fal.ai via clé universelle) + mixage tic-tac / « ding » dans la vidéo du jour."""
import math
import os
import struct
import subprocess
import sys
import time
import wave
from pathlib import Path
from urllib.parse import urlparse

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")
EMERGENT_LLM_KEY = os.environ["EMERGENT_LLM_KEY"]
# Fal Universal Key : inférence en file d'attente via le proxy Emergent uniquement (pas d'API Plateforme Fal).
CONTROL_BASE = os.environ.get("INTEGRATION_PROXY_URL", "https://integrations.emergentagent.com").rstrip("/") + "/api/v1/fal"
ENDPOINT = "fal-ai/elevenlabs/music"
ROOT = Path(__file__).parent / "static" / "marketing"
MUSIC = ROOT / "musique-musette.mp3"
PROMPT = ("Cheerful, playful French musette instrumental: bright accordion melody, light acoustic guitar, upright bass "
          "and soft brushed drums, nostalgic bistro feeling, warm and happy, steady upbeat tempo, family-friendly, "
          "clean ending.")


def _headers(extra=None):
    h = {"Authorization": f"Bearer {EMERGENT_LLM_KEY}", "Content-Type": "application/json"}
    if os.environ.get("job_id"):
        h["X-App-ID"] = h["X-Job-ID"] = os.environ["job_id"]
    return {**h, **(extra or {})}


def _trusted(url):
    u, base = urlparse(url), urlparse(CONTROL_BASE + "/queue/")
    if u.scheme != base.scheme or u.netloc != base.netloc or not u.path.startswith(base.path):
        raise RuntimeError("URL de file d'attente non fiable")
    return url


def _get(url, deadline):
    for attempt in range(5):
        try:
            return requests.get(url, headers=_headers(), timeout=min(60, max(1, deadline - time.monotonic())))
        except (requests.ConnectTimeout, requests.ReadTimeout, requests.ConnectionError):
            if attempt == 4 or time.monotonic() > deadline:
                raise
            time.sleep(2 ** attempt)


def generate_music(seconds=15):
    r = requests.post(f"{CONTROL_BASE}/proxy", headers=_headers({"X-Fal-Target-Url": f"https://queue.fal.run/{ENDPOINT}"}),
                      json={"prompt": PROMPT, "force_instrumental": True, "music_length_ms": seconds * 1000,
                            "output_format": "mp3_44100_128"}, timeout=60)
    if r.status_code == 402:
        raise RuntimeError("Crédit de la clé universelle insuffisant")
    r.raise_for_status()
    sub = r.json()
    status_url, response_url = _trusted(sub["status_url"]), _trusted(sub["response_url"])
    deadline = time.monotonic() + 600
    while time.monotonic() < deadline:
        s = _get(status_url, deadline)
        s.raise_for_status()
        st = (s.json().get("status") or "").upper()
        if st in {"COMPLETED", "OK"}:
            res = _get(response_url, deadline)
            res.raise_for_status()
            audio = requests.get(res.json()["audio"]["url"], timeout=60)
            audio.raise_for_status()
            MUSIC.write_bytes(audio.content)
            return MUSIC
        if st in {"FAILED", "CANCELLED", "CANCELED", "ERROR"}:
            raise RuntimeError(f"Génération musicale échouée : {st}")
        time.sleep(3)
    raise RuntimeError("Génération musicale trop longue")


def sfx_track(path, total=14.0, sr=44100):
    """Tic-tac pendant le compte à rebours (1,3 → 6,3 s) et carillon à la révélation (6,3 s)."""
    n = int(total * sr)
    buf = [0.0] * n

    def add(t0, freq, dur, vol, decay):
        for i in range(int(dur * sr)):
            j = int(t0 * sr) + i
            if j < n:
                buf[j] += vol * math.sin(2 * math.pi * freq * i / sr) * math.exp(-decay * i / sr)
    for k in range(10):
        add(1.3 + k * 0.5, 2200 if k % 2 == 0 else 1600, 0.05, 0.35, 60)
    for f, d in ((1046.5, 0), (1318.5, 0.08), (1568.0, 0.16)):
        add(6.3 + d, f, 1.4, 0.28, 3)
    with wave.open(str(path), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v)) * 32000)) for v in buf))


def mix(day):
    folder = ROOT / day
    sfx = folder / "sfx.wav"
    sfx_track(sfx)
    out = folder / "story-anime-musique.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(folder / "story-anime.mp4"), "-i", str(MUSIC), "-i", str(sfx),
                    "-filter_complex",
                    "[1:a]atrim=0:14,volume=0.55,afade=t=in:st=0:d=0.6,afade=t=out:st=12.6:d=1.4[m];"
                    "[m][2:a]amix=inputs=2:duration=first:normalize=0[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", "14",
                    "-movflags", "+faststart", str(out)], check=True)
    sfx.unlink()
    print(out, out.stat().st_size)


if __name__ == "__main__":
    if not MUSIC.exists():
        print("musique :", generate_music())
    for d in sys.argv[1:]:
        mix(d)
