"""Iteration 61 — avis Stripe signés obligatoires ; une session non payée n'active jamais l'accès."""
import asyncio
import json
import os
import sys
import uuid

import pytest
import requests
from bson import ObjectId

sys.path.insert(0, "/app/backend")
from dotenv import load_dotenv  # noqa: E402
load_dotenv("/app/backend/.env")
load_dotenv("/app/frontend/.env")

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL").rstrip("/")


def _forged(sid):
    return json.dumps({"id": "evt_forged", "type": "checkout.session.completed",
                       "data": {"object": {"id": sid, "payment_status": "paid", "status": "complete"}}})


@pytest.mark.parametrize("sig", ["", "t=1,v1=deadbeef"])
def test_forged_webhook_rejected(sig):
    r = requests.post(f"{BASE_URL}/api/webhook/stripe", data=_forged("cs_test_forged"),
                      headers={"Content-Type": "application/json", "Stripe-Signature": sig})
    assert r.status_code == 400


@pytest.mark.parametrize("payment_status,status,amount,meta_user", [
    ("unpaid", "open", 4900, None),
    ("paid", "complete", 100, None),          # montant insuffisant
    ("paid", "complete", 4900, "autre"),      # session d'un autre compte
])
def test_unpaid_or_mismatched_session_not_activated(monkeypatch, payment_status, status, amount, meta_user):
    import subscription as sub

    async def run():
        from motor.motor_asyncio import AsyncIOMotorClient
        db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
        monkeypatch.setattr(sub, "db", db)
        uid = ObjectId()
        sid = f"cs_test_TEST_{uuid.uuid4().hex}"

        class FakeSession:
            @staticmethod
            def retrieve(_):
                return {"id": sid, "subscription": None, "customer": None, "status": status,
                        "payment_status": payment_status, "amount_total": amount,
                        "metadata": {"user_id": meta_user or str(uid), "package_id": "solo_yearly_noel"}}

        class FakeStripe:
            class checkout:
                Session = FakeSession

        monkeypatch.setattr(sub, "_stripe", lambda: FakeStripe)
        await db.users.insert_one({"_id": uid, "email": f"test_wh61_{uuid.uuid4().hex[:6]}@example.com", "plan": "free"})
        await db.payment_transactions.insert_one({"session_id": sid, "user_id": str(uid), "package_id": "solo_yearly_noel",
                                                  "amount": 49.0, "currency": "eur", "mode": "payment",
                                                  "payment_status": "initiated", "status": "open"})
        try:
            await sub.activate_from_session(sid)
            return (await db.users.find_one({"_id": uid}), await db.payment_transactions.find_one({"session_id": sid}))
        finally:
            await db.users.delete_one({"_id": uid})
            await db.payment_transactions.delete_one({"session_id": sid})

    u, tx = asyncio.run(run())
    assert u["plan"] == "free"
    assert tx["payment_status"] == "initiated"


def test_noel_users_excluded_from_j7_email():
    src = open("/app/backend/daily_email.py").read()
    assert '"plan_package_id": {"$nin": ["solo_yearly_noel", "famille_v2_yearly_noel"]}' in src


def test_poster_rejects_unsupported_chars():
    r = requests.get(f"{BASE_URL}/api/livre/affiche.pdf", params={"prenom": "李"})
    assert r.status_code in (400, 429)
    if r.status_code == 400:
        assert "alphabet français" in r.json()["detail"]
