"""Plan du site dynamique (/api/sitemap.xml) : pages publiques + articles « conseils bien vieillir », avec <lastmod>."""
from datetime import datetime, timezone
from xml.sax.saxutils import escape

from fastapi import APIRouter
from fastapi.responses import Response

from core import db

router = APIRouter(tags=["seo"])
SITE = "https://generaquiz.fr"
UPDATED = "2026-12-02"  # dernière mise à jour du contenu des pages statiques
PAGES = [
    ("/", "daily", "1.0"), ("/quiz-du-jour", "daily", "0.9"), ("/tarifs", "weekly", "0.9"), ("/quiz-personnes-agees", "weekly", "0.9"),
    ("/ehpad", "weekly", "0.8"), ("/offrir", "weekly", "0.8"), ("/pourquoi", "monthly", "0.6"), ("/contact", "yearly", "0.4"),
    ("/bien-vieillir", "weekly", "0.8"), ("/bien-vieillir/stimulation-cognitive", "monthly", "0.7"),
    ("/bien-vieillir/entretenir-sa-memoire", "monthly", "0.7"), ("/bien-vieillir/rompre-isolement", "monthly", "0.7"),
    ("/bien-vieillir/aidants-familiaux", "monthly", "0.7"), ("/bien-vieillir/activites-ehpad", "monthly", "0.7"),
    ("/voyages-france", "weekly", "0.8"),
    *[(f"/decouvrir/{c}", "weekly", "0.8") for c in ("annees-50-60", "chansons", "cinema", "objets-antan", "histoire-france",
                                                      "cuisine-terroir", "culture-40-ans", "culture-70-ans", "annees-80", "annees-2010")],
    *[(f"/decouvrir/{g}", "monthly", "0.7") for g in ("livre-de-vie", "mots-fleches", "mots-meles", "charades", "atelier")],
    ("/reglement-avent", "monthly", "0.3"), ("/cgu", "yearly", "0.2"), ("/cgv", "yearly", "0.2"), ("/confidentialite", "yearly", "0.2"),
]


def _url(path: str, lastmod: str, freq: str, prio: str) -> str:
    return (f"  <url><loc>{escape(SITE + path)}</loc><lastmod>{lastmod}</lastmod>"
            f"<changefreq>{freq}</changefreq><priority>{prio}</priority></url>")


@router.get("/sitemap.xml")
async def sitemap() -> Response:
    today = datetime.now(timezone.utc).date().isoformat()
    tips = await db.daily_tips.find({"date_key": {"$lte": today}}, {"date_key": 1, "_id": 0}).sort("date_key", -1).to_list(1000)
    latest_tip = tips[0]["date_key"] if tips else UPDATED
    daily = {"/": today, "/quiz-du-jour": today}
    rows = [_url(p, daily.get(p, UPDATED), f, pr) for p, f, pr in PAGES]
    rows.append(_url("/conseils-bien-vieillir", latest_tip, "daily", "0.8"))
    rows += [_url(f"/conseils-bien-vieillir/{t['date_key']}", t["date_key"], "yearly", "0.5") for t in tips]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(rows) + "\n</urlset>\n"
    return Response(xml, media_type="application/xml", headers={"Cache-Control": "public, max-age=3600"})
