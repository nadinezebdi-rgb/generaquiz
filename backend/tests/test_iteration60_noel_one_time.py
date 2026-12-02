"""Iteration 60 — Offre de Noël = carte 12 mois en paiement unique ; annuel normal 69/99 vendable."""
import asyncio
import os
import sys
import uuid
from datetime import datetime, timezone

import pytest
import requests
from bson import ObjectId

sys.path.insert(0, "/app/backend")
from dotenv import load_dotenv  # noqa: E402
load_dotenv("/app/backend/.env")
load_dotenv("/app/frontend/.env")

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL").rstrip("/")


@pytest.fixture(scope="module")
def user_session():
    s = requests.Session()
    email = f"test_noel60_{uuid.uuid4().hex[:8]}@example.com"
    r = s.post(f"{BASE_URL}/api/auth/register", json={"email": email, "password": "TestPass123!", "name": "TEST_Noel60"})
    if r.status_code not in (200, 201):
        pytest.skip(f"register failed {r.status_code} {r.text}")
    s.headers.update({"Authorization": f"Bearer {r.json()['access_token']}"})
    s.email = email
    s.user_id = r.json()["user"]["id"]
    yield s
    s.delete(f"{BASE_URL}/api/auth/account")


# Récapitulatif public
class TestSummary:
    @pytest.mark.parametrize("pid,amt,name", [("solo_yearly_noel", 49, "Solo"), ("famille_v2_yearly_noel", 79, "Famille")])
    def test_noel_one_time_summary(self, pid, amt, name):
        r = requests.get(f"{BASE_URL}/api/pricing/summary/{pid}")
        assert r.status_code == 200
        d = r.json()
        assert d["amount"] == amt and d["renew_amount"] is None and d["promo"] is True
        assert d["summary"].startswith(f"Offre de Noël {name} : {amt} € payés une seule fois pour 12 mois")
        assert "aucun renouvellement automatique" in d["summary"]
        assert "/an" not in d["summary"]

    @pytest.mark.parametrize("pid,amt,name", [("solo_yearly", 69, "Solo"), ("famille_v2_yearly", 99, "Famille")])
    def test_normal_yearly_sellable(self, pid, amt, name):
        r = requests.get(f"{BASE_URL}/api/pricing/summary/{pid}")
        assert r.status_code == 200
        d = r.json()
        assert d["amount"] == amt and d["renew_amount"] == amt and d["promo"] is False
        assert d["summary"].startswith(f"{name} annuel : {amt} € aujourd'hui pour 12 mois")
        assert f"renouvellement automatique à {amt} €/an" in d["summary"]

    @pytest.mark.parametrize("pid", ["heritage_yearly", "gift_solo", "nope"])
    def test_blocked(self, pid):
        assert requests.get(f"{BASE_URL}/api/pricing/summary/{pid}").status_code == 400


# Checkout HTTP + transaction mode persisted
class TestCheckout:
    @pytest.mark.parametrize("pid,mode", [("solo_yearly_noel", "payment"), ("famille_v2_yearly_noel", "payment"),
                                          ("solo_yearly", "subscription"), ("famille_v2_yearly", "subscription"),
                                          ("solo_monthly", "subscription")])
    def test_session_mode(self, user_session, pid, mode):
        r = user_session.post(f"{BASE_URL}/api/checkout/session",
                              json={"package_id": pid, "origin_url": BASE_URL, "accept_terms": True})
        assert r.status_code == 200, r.text
        d = r.json()
        assert d["url"].startswith("https://") and d["session_id"].startswith("cs_")
        from pymongo import MongoClient
        c = MongoClient(os.environ["MONGO_URL"])
        tx = c[os.environ["DB_NAME"]].payment_transactions.find_one({"session_id": d["session_id"]})
        assert tx and tx["mode"] == mode and tx["package_id"] == pid and tx["payment_status"] == "initiated"
        st = user_session.get(f"{BASE_URL}/api/checkout/status/{d['session_id']}")
        assert st.status_code == 200, st.text
        assert st.json()["payment_status"] in ("unpaid", "initiated")

    def test_without_terms(self, user_session):
        r = user_session.post(f"{BASE_URL}/api/checkout/session", json={"package_id": "solo_yearly_noel", "origin_url": BASE_URL})
        assert r.status_code == 400


# Unitaire : kwargs Stripe
def _capture(monkeypatch, pid):
    import subscription as sub
    captured = {}

    class FakeSession:
        @staticmethod
        def create(**kw):
            captured.update(kw)
            return {"id": "cs_x", "url": "https://x"}

    class FakeStripe:
        class checkout:
            Session = FakeSession

    monkeypatch.setattr(sub, "_stripe", lambda: FakeStripe)
    sub.create_checkout_session(sub.PACKAGES[pid], pid, {"_id": "u1", "email": "t@example.com"}, "https://o")
    return captured


def test_kwargs_noel_payment(monkeypatch):
    k = _capture(monkeypatch, "famille_v2_yearly_noel")
    assert k["mode"] == "payment" and "subscription_data" not in k
    pd = k["line_items"][0]["price_data"]
    assert len(k["line_items"]) == 1 and pd["unit_amount"] == 7900 and "recurring" not in pd


def test_kwargs_yearly_subscription(monkeypatch):
    k = _capture(monkeypatch, "solo_yearly")
    assert k["mode"] == "subscription"
    pd = k["line_items"][0]["price_data"]
    assert pd["unit_amount"] == 6900 and pd["recurring"]["interval"] == "year"
    assert "trial_end" not in k["subscription_data"]


# Unitaire : activation paiement unique (Stripe retrieve + e-mail mockés)
def test_activation_one_time(monkeypatch):
    import subscription as sub
    sent = []

    class FakeSession:
        @staticmethod
        def retrieve(sid):
            return {"id": sid, "subscription": None, "customer": None, "status": "complete", "payment_status": "paid"}

    class FakeStripe:
        class checkout:
            Session = FakeSession

    monkeypatch.setattr(sub, "_stripe", lambda: FakeStripe)

    async def fake_send(to, subject, html):
        sent.append((subject, html))
        return True
    monkeypatch.setattr(sub, "_send", fake_send)

    async def run():
        from motor.motor_asyncio import AsyncIOMotorClient
        db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
        monkeypatch.setattr(sub, "db", db)
        uid = ObjectId()
        sid = f"cs_test_TEST_{uuid.uuid4().hex}"
        await db.users.insert_one({"_id": uid, "email": f"test_act60_{uuid.uuid4().hex[:6]}@example.com",
                                   "name": "TEST_Act60", "plan": "free"})
        await db.payment_transactions.insert_one({"session_id": sid, "user_id": str(uid), "package_id": "solo_yearly_noel",
                                                  "amount": 49.0, "currency": "eur", "mode": "payment",
                                                  "payment_status": "initiated", "status": "open"})
        try:
            await sub.activate_from_session(sid)
            await sub.activate_from_session(sid)  # idempotent
            u = await db.users.find_one({"_id": uid})
            tx = await db.payment_transactions.find_one({"session_id": sid})
            return u, tx
        finally:
            await db.users.delete_one({"_id": uid})
            await db.payment_transactions.delete_one({"session_id": sid})

    u, tx = asyncio.run(run())
    assert tx["payment_status"] == "paid"
    assert u["plan"] == "premium" and u["plan_auto_renew"] is False and u["plan_renews_at"] is None
    start = datetime.fromisoformat(u["plan_started_at"])
    exp = datetime.fromisoformat(u["plan_expires_at"])
    assert exp.year == start.year + 1 and exp.month == start.month and exp.day == start.day
    assert u["plan_renewal_amount"] is None and u["stripe_subscription_id"] is None
    subjects = [s for s, _ in sent]
    assert len(sent) == 2, subjects  # confirmation + activation, une seule fois malgré 2 appels
    conf = sent[0][1]
    assert "offre de Noël" in sent[0][0] and "paiement unique" in conf and "Aucun, rien ne sera prélevé" in conf
    assert "résilier" not in conf
