"""Calendrier de l'Avent 2026 : un défi par jour, points par espace famille, tirage du palmarès le 24 décembre."""
import asyncio
import hashlib
import hmac
import io
import logging
import random
from datetime import datetime, timezone
from html import escape
from typing import Optional
from zoneinfo import ZoneInfo

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from pydantic import BaseModel, Field
from pymongo.errors import DuplicateKeyError

from advent_data import ADVENT_DAYS
from core import db, get_admin_user, get_current_user, logger as core_logger, FRONTEND_URL, JWT_SECRET, RESEND_API_KEY, SENDER_EMAIL

logger = logging.getLogger("quizdantan")
router = APIRouter(prefix="/advent", tags=["advent"])
PARIS = ZoneInfo("Europe/Paris")
YEAR = 2026
DRAW_AT = datetime(YEAR, 12, 24, 21, 0, tzinfo=PARIS)
PRIZES = [("famille", "carte cadeau Famille 12 mois"), ("solo", "carte cadeau Solo 12 mois"), ("solo", "carte cadeau Solo 12 mois")]


def advent_today(now: Optional[datetime] = None) -> int:
    d = (now or datetime.now(timezone.utc)).astimezone(PARIS)
    if d.year != YEAR or d.month < 12:
        return 25 if d.year > YEAR else 0
    return min(d.day, 25)


async def _optional_user(request: Request) -> Optional[dict]:
    try:
        return await get_current_user(request)
    except HTTPException:
        return None


def family_id_of(user: dict) -> str:
    return user.get("family_owner_id") or str(user["_id"])


async def ensure_advent_indexes() -> None:
    await db.advent_answers.create_index([("user_id", 1), ("day", 1)], unique=True)
    await db.advent_answers.create_index([("family_id", 1)])
    await db.advent_results.create_index("year", unique=True)


def _family_label(owner: Optional[dict]) -> str:
    parts = ((owner or {}).get("name") or "").split()
    if not parts:
        return "Une famille GénéraQuiz"
    return f"Famille de {parts[0]}" + (f" {parts[-1][0].upper()}." if len(parts) > 1 else "")


async def _scores() -> list[dict]:
    return await db.advent_answers.aggregate([
        {"$match": {"year": YEAR, "correct": True}},
        {"$group": {"_id": "$family_id", "points": {"$sum": 1}, "last": {"$max": "$created_at"}}},
        {"$sort": {"points": -1, "last": 1}},
    ]).to_list(5000)


@router.get("/state")
async def state(user: Optional[dict] = Depends(_optional_user)) -> dict:
    today = advent_today()
    mine = {}
    if user:
        async for a in db.advent_answers.find({"user_id": str(user["_id"]), "year": YEAR}):
            mine[a["day"]] = {"choice": a["choice"], "correct": a["correct"]}
    days = {}
    for n in range(1, min(today, 24) + 1):
        d = ADVENT_DAYS[n]
        reveal = n < today or n in mine
        days[n] = {"q": d["q"], "a": d["a"], **({"good": d["good"], "fact": d["fact"], "gift": d.get("gift", False)} if reveal else {})}
    family_points = None
    if user:
        family_points = await db.advent_answers.count_documents({"family_id": family_id_of(user), "year": YEAR, "correct": True})
    return {"today": today, "days": days, "mine": mine, "logged_in": bool(user), "family_points": family_points,
            "reminder": bool(user and user.get("advent_email_optin"))}


class AdventAnswer(BaseModel):
    day: int = Field(..., ge=1, le=24)
    choice: int = Field(..., ge=0, le=3)


@router.post("/answer")
async def answer(body: AdventAnswer, user: dict = Depends(get_current_user)) -> dict:
    if body.day != advent_today():
        raise HTTPException(status_code=400, detail="Cette case ne rapporte des points que le jour de son ouverture.")
    d = ADVENT_DAYS[body.day]
    correct = body.choice == d["good"]
    try:
        await db.advent_answers.insert_one({
            "user_id": str(user["_id"]), "family_id": family_id_of(user), "year": YEAR, "day": body.day,
            "choice": body.choice, "correct": correct, "created_at": datetime.now(timezone.utc)})
    except DuplicateKeyError:
        raise HTTPException(status_code=409, detail="Vous avez déjà répondu à la case du jour.")
    return {"correct": correct, "good": d["good"], "fact": d["fact"], "gift": d.get("gift", False)}


@router.get("/leaderboard")
async def leaderboard(user: Optional[dict] = Depends(_optional_user)) -> dict:
    scores = await _scores()
    top = scores[:10]
    owners = {str(u["_id"]): u async for u in db.users.find(
        {"_id": {"$in": [ObjectId(s["_id"]) for s in top if ObjectId.is_valid(s["_id"])]}}, {"name": 1})}
    rows = [{"rank": i + 1, "family": _family_label(owners.get(s["_id"])), "points": s["points"]} for i, s in enumerate(top)]
    me = None
    if user:
        fid = family_id_of(user)
        mine = next(((i + 1, s["points"]) for i, s in enumerate(scores) if s["_id"] == fid), None)
        me = {"rank": mine[0], "points": mine[1]} if mine else {"rank": None, "points": 0}
    result = await db.advent_results.find_one({"year": YEAR}, {"_id": 0, "winners": 1})
    winners = [{"rank": w["rank"], "family": w["family"], "points": w["points"], "prize": w["prize"]}
               for w in (result or {}).get("winners", [])]
    return {"top": rows, "me": me, "families": len(scores), "winners": winners, "draw_at": DRAW_AT.isoformat()}


def rank_with_random_ties(scores: list[dict], rng: random.Random) -> list[dict]:
    """Classement par points ; les ex æquo sont départagés par tirage au sort."""
    shuffled = scores[:]
    rng.shuffle(shuffled)
    return sorted(shuffled, key=lambda s: -s["points"])


async def _winner_email(owner: dict, rank: int, prize: str, code: str) -> None:
    from subscription import _mail, _send
    body = (f"<p>Bonjour {escape(owner.get('name') or '')},</p>"
            f"<p>Bravo ! Votre famille termine <strong>{rank}{'re' if rank == 1 else 'e'}</strong> du grand calendrier de l'Avent GénéraQuiz.</p>"
            f"<p>Vous gagnez une <strong>{prize}</strong>. Voici votre code :</p>"
            f"<p style='font-size:24px;font-weight:bold;letter-spacing:2px;color:#9E2F2F'>{escape(code)}</p>"
            f"<p>Pour l'utiliser : connectez-vous sur generaquiz.fr, puis Mon compte → « J'ai un code ». Vous pouvez aussi l'offrir à un proche.</p>"
            f"<p>Joyeux Noël en famille !</p>")
    await _send(owner["email"], "Vous avez gagné au calendrier de l'Avent GénéraQuiz !", _mail("Joyeux Noël !", body))


async def run_advent_draw(now: Optional[datetime] = None) -> Optional[dict]:
    """Tirage unique le 24/12 à 21 h : 1er → carte Famille, 2e et 3e → carte Solo."""
    from routers.gifts import _insert_gift
    if (now or datetime.now(timezone.utc)) < DRAW_AT:
        return None
    if await db.advent_results.find_one({"year": YEAR}):
        return None
    try:
        await db.advent_results.insert_one({"year": YEAR, "status": "drawing", "created_at": datetime.now(timezone.utc)})
    except DuplicateKeyError:
        return None
    scores = []
    for s in await _scores():
        owner = await db.users.find_one({"_id": ObjectId(s["_id"])}) if ObjectId.is_valid(s["_id"]) else None
        if owner and owner.get("role") not in ("admin", "superadmin"):
            scores.append({**s, "owner": owner})
    ranked = rank_with_random_ties(scores, random.SystemRandom())
    winners = []
    for i, (s, (offer, prize)) in enumerate(zip(ranked, PRIZES)):
        owner = s["owner"]
        gift = await _insert_gift({"offer": offer, "tier": "famille_v2" if offer == "famille" else "solo", "amount": 0, "currency": "eur",
                                   "theme": "noel_femme", "recipient_name": (owner.get("name") or "").split(" ")[0] or "Gagnant",
                                   "buyer_name": "GénéraQuiz", "message": "Bravo pour le calendrier de l'Avent !",
                                   "source": f"advent_{YEAR}", "order_id": f"advent_{YEAR}_{i + 1}"})
        await _winner_email(owner, i + 1, prize, gift["code"])
        winners.append({"rank": i + 1, "family_id": s["_id"], "family": _family_label(owner), "points": s["points"],
                        "prize": prize, "gift_id": gift["_id"]})
    await db.advent_results.update_one({"year": YEAR}, {"$set": {"status": "done", "winners": winners, "participants": len(scores)}})
    logger.info(f"[advent] tirage terminé : {len(winners)} gagnant(s) sur {len(scores)} famille(s)")
    return {"winners": winners}


# ------------------------------------------------------------------ rappel du matin (sur abonnement)
class ReminderPref(BaseModel):
    enabled: bool


@router.put("/reminder")
async def set_reminder(body: ReminderPref, user: dict = Depends(get_current_user)) -> dict:
    await db.users.update_one({"_id": user["_id"]}, {"$set": {"advent_email_optin": body.enabled}})
    return {"advent_email_optin": body.enabled}


def _unsub_sig(user_id: str) -> str:
    return hmac.new(JWT_SECRET.encode(), f"advent-unsub:{user_id}".encode(), hashlib.sha256).hexdigest()[:32]


@router.get("/desinscription", response_class=HTMLResponse)
async def unsubscribe(u: str, s: str):
    from evening_riddle import _page
    if not ObjectId.is_valid(u) or not hmac.compare_digest(s, _unsub_sig(u)):
        raise HTTPException(status_code=400, detail="Lien invalide")
    await db.users.update_one({"_id": ObjectId(u)}, {"$set": {"advent_email_optin": False}})
    return _page("Désinscription", "<h1 style='font-family:Georgia,serif;color:#1E3A5F'>C'est noté</h1>"
                 "<p style='font-size:18px'>Vous ne recevrez plus le rappel du calendrier de l'Avent. Vous pouvez le réactiver sous le calendrier.</p>")


def reminder_email(user: dict, day: int) -> tuple[str, str]:
    base = FRONTEND_URL.rstrip("/")
    uid = str(user["_id"])
    unsub = f"{base}/api/advent/desinscription?u={uid}&s={_unsub_sig(uid)}"
    q = ADVENT_DAYS[day]["q"]
    html = (f"<div style='font-family:Arial,sans-serif;color:#1A2530;max-width:560px;margin:auto;font-size:17px;line-height:1.55'>"
            f"<p style='color:#9E2F2F;font-weight:bold;text-transform:uppercase;letter-spacing:1px;font-size:13px'>Le grand calendrier de l'Avent · {day} décembre</p>"
            f"<h2 style='font-family:Georgia,serif;color:#1E3A5F;font-size:26px'>Votre case du jour est ouverte !</h2>"
            f"<p>Bonjour {escape(user.get('name') or '')},</p>"
            f"<p style='font-size:19px;background:#F4F1DE;border-radius:16px;padding:14px 18px'><strong>Le défi :</strong> {escape(q)}</p>"
            f"<p>Répondez aujourd'hui pour faire gagner 1 point à votre famille. À gagner le 24 décembre : des cartes cadeaux GénéraQuiz.</p>"
            f"<p style='margin:24px 0'><a href='{base}/#calendrier' style='background:#9E2F2F;color:#fff;padding:12px 24px;border-radius:999px;"
            f"text-decoration:none;font-weight:bold'>Ouvrir ma case</a></p>"
            f"<p style='font-size:13px'>Vous recevez cet e-mail car vous avez activé le rappel du calendrier. "
            f"<a href='{unsub}' style='color:#1A2530'>Ne plus le recevoir</a></p></div>")
    return f"🎄 Case n°{day} : votre défi du jour est ouvert", html


async def send_advent_reminders() -> dict:
    import resend
    day = advent_today()
    if not 1 <= day <= 24 or not RESEND_API_KEY:
        return {"sent": 0}
    sent = 0
    async for u in db.users.find({"advent_email_optin": True, "advent_reminder_sent_day": {"$ne": f"{YEAR}-12-{day:02d}"}}):
        subject, html = reminder_email(u, day)
        try:
            await asyncio.to_thread(resend.Emails.send, {"from": SENDER_EMAIL, "to": [u["email"]], "subject": subject, "html": html})
            await db.users.update_one({"_id": u["_id"]}, {"$set": {"advent_reminder_sent_day": f"{YEAR}-12-{day:02d}"}})
            sent += 1
        except Exception as e:
            core_logger.warning(f"[advent] rappel impossible à {u['email']} : {e}")
    core_logger.info(f"[advent] rappels du matin envoyés : {sent}")
    return {"sent": sent}


# ------------------------------------------------------------------ visuel « Les gagnants de l'Avent » (admin)
@router.get("/admin/gagnants.png")
async def winners_visual(format: str = "carre", _: dict = Depends(get_admin_user)) -> StreamingResponse:
    from advent_winners_visual import render_winners
    result = await db.advent_results.find_one({"year": YEAR})
    if not result or not result.get("winners"):
        raise HTTPException(status_code=404, detail="Le tirage n'a pas encore eu lieu (24 décembre, 21 h).")
    png = await asyncio.to_thread(render_winners, result["winners"], format == "story")
    return StreamingResponse(io.BytesIO(png), media_type="image/png", headers={
        "Content-Disposition": f'attachment; filename="gagnants-avent-generaquiz-{"story" if format == "story" else "carre"}.png"'})
