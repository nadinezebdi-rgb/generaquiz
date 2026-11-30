"""Iteration 62 — calendrier de l'Avent : points du jour seulement, par espace famille, tirage du 24/12 avec lots."""
import asyncio
import os
import random
import sys
import uuid
from datetime import datetime, timezone

import pytest
from bson import ObjectId
from fastapi import HTTPException

sys.path.insert(0, "/app/backend")
from dotenv import load_dotenv  # noqa: E402
load_dotenv("/app/backend/.env")


def test_advent_today_paris():
    from routers.advent import advent_today
    assert advent_today(datetime(2026, 11, 30, 22, 59, tzinfo=timezone.utc)) == 0
    assert advent_today(datetime(2026, 11, 30, 23, 1, tzinfo=timezone.utc)) == 1  # minuit à Paris
    assert advent_today(datetime(2026, 12, 24, 12, tzinfo=timezone.utc)) == 24
    assert advent_today(datetime(2026, 12, 28, 12, tzinfo=timezone.utc)) == 25


def test_ties_are_shuffled():
    from routers.advent import rank_with_random_ties
    scores = [{"_id": "a", "points": 3}, {"_id": "b", "points": 5}, {"_id": "c", "points": 3}]
    firsts = {tuple(s["_id"] for s in rank_with_random_ties(scores, random.Random(seed))) for seed in range(30)}
    assert all(order[0] == "b" for order in firsts)
    assert {("b", "a", "c"), ("b", "c", "a")} <= firsts


def test_full_flow(monkeypatch):
    import routers.advent as adv
    import routers.gifts as gifts

    async def run():
        from motor.motor_asyncio import AsyncIOMotorClient
        db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
        monkeypatch.setattr(adv, "db", db)
        monkeypatch.setattr(gifts, "db", db)
        await db.advent_answers.create_index([("user_id", 1), ("day", 1)], unique=True)
        sent = []

        async def fake_mail(owner, rank, prize, code):
            sent.append((owner["email"], rank, prize, code))
        monkeypatch.setattr(adv, "_winner_email", fake_mail)
        tag = uuid.uuid4().hex[:6]
        owner = {"_id": ObjectId(), "email": f"test_adv_{tag}_o@example.com", "name": "Lucienne Martin"}
        proche = {"_id": ObjectId(), "email": f"test_adv_{tag}_p@example.com", "name": "Paul", "family_owner_id": str(owner["_id"])}
        solo = {"_id": ObjectId(), "email": f"test_adv_{tag}_s@example.com", "name": "Jean Dupont"}
        await db.users.insert_many([owner, proche, solo])
        backup = await db.advent_results.find_one({"year": adv.YEAR})
        try:
            monkeypatch.setattr(adv, "advent_today", lambda now=None: 3)
            good = adv.ADVENT_DAYS[3]["good"]
            r1 = await adv.answer(adv.AdventAnswer(day=3, choice=good), owner)
            r2 = await adv.answer(adv.AdventAnswer(day=3, choice=good), proche)
            r3 = await adv.answer(adv.AdventAnswer(day=3, choice=(good + 1) % 4), solo)
            assert r1["correct"] and r2["correct"] and not r3["correct"]
            with pytest.raises(HTTPException) as dup:
                await adv.answer(adv.AdventAnswer(day=3, choice=good), owner)
            assert dup.value.status_code == 409
            with pytest.raises(HTTPException) as past:
                await adv.answer(adv.AdventAnswer(day=2, choice=0), solo)
            assert past.value.status_code == 400

            st = await adv.state(proche)
            assert st["family_points"] == 2 and st["days"][3]["good"] == good
            anon = await adv.state(None)
            assert "good" not in anon["days"][3] and anon["days"][2]["good"] is not None

            board = await adv.leaderboard(owner)
            mine = next(r for r in board["top"] if r["family"] == "Famille de Lucienne M.")
            assert mine["points"] == 2 and board["me"]["points"] == 2

            if backup is None:
                assert await adv.run_advent_draw(datetime(2026, 12, 20, tzinfo=timezone.utc)) is None
                res = await adv.run_advent_draw(datetime(2026, 12, 24, 21, 30, tzinfo=timezone.utc))
                w = next(x for x in res["winners"] if x["family_id"] == str(owner["_id"]))
                assert any(s[0] == owner["email"] for s in sent)
                gift = await db.gift_codes.find_one({"_id": w["gift_id"]})
                assert gift["status"] == "available" and gift["source"] == "advent_2026"
                assert await adv.run_advent_draw(datetime(2026, 12, 25, tzinfo=timezone.utc)) is None  # une seule fois
        finally:
            await db.users.delete_many({"_id": {"$in": [owner["_id"], proche["_id"], solo["_id"]]}})
            await db.advent_answers.delete_many({"user_id": {"$in": [str(owner["_id"]), str(proche["_id"]), str(solo["_id"])]}})
            if backup is None:
                await db.advent_results.delete_many({"year": adv.YEAR})
                await db.gift_codes.delete_many({"source": "advent_2026"})

    asyncio.run(run())
