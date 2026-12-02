"""APScheduler central pour GénéraQuiz.

Regroupe tous les jobs cron en un seul endroit, ce qui rend `server.py` et
`daily_email.py` beaucoup plus légers et rend la matrice horaire immédiatement
lisible d'un coup d'œil.

Matrice horaire (Europe/Paris) :

  Heure     Job                                     Cadence
  ─────     ───                                     ───────
  02:30     Conseil du jour Bien vieillir (Claude)  chaque jour
  03:00     Régénération quiz Mistral               chaque jour
  03:30     Génération grille Mots Mêlés            chaque jour
  04:00     Génération charades Mistral             chaque jour
  04:30     Génération grille Mots Fléchés          chaque jour
  05:00     Auto-seed paliers (queue serialisée)    chaque jour
  07:30     Rapport du matin aux admins             chaque jour
  09:00     E-mail « Quiz du jour »                 chaque jour
  10:00     E-mail J-7 renouvellement Premium       chaque jour
  20:00     Rappel « fin de saison » ligues         chaque dimanche
  00:05     Clôture hebdomadaire des ligues         chaque lundi

Chaque job est ajouté avec `misfire_grace_time=3600` : si l'app est redémarrée
juste sur l'horaire prévu, le job passe quand même dans l'heure suivante.
"""
from __future__ import annotations

from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from core import logger


_scheduler: AsyncIOScheduler | None = None


def start_scheduler() -> None:
    """Démarre APScheduler et enregistre tous les jobs.

    Idempotent : un appel supplémentaire ne relance pas un second scheduler.
    Les imports des fonctions de jobs sont locaux à cette fonction pour éviter
    les cycles d'import au chargement du module.
    """
    global _scheduler
    if _scheduler is not None:
        return

    # Imports locaux — évite tout import cycle entre server ↔ scheduler ↔ jobs.
    from daily_email import (
        send_expiration_emails,
        send_league_reminders,
        send_morning_emails,
    )
    from routers.gamification import settle_finished_week
    from routers.palier_weekly import pick_weekly_challenge
    from weekly_reminders import send_weekly_challenge_reminders
    from mistral_client import regenerate_all as mistral_regen
    from wordsearch_mistral import generate_one_grid_from_mistral
    from charades_mistral import generate_nightly_charades
    from fleches_mistral import generate_nightly_fleches
    from topup_paliers_job import topup_all_categories_nightly
    from daily_tips import daily_tip_job
    from morning_report import send_admin_morning_report
    from family_report import send_inactivity_alerts, send_weekly_family_reports
    from subscription import send_renewal_reminders, sync_renewals
    from evening_riddle import prepare_tonight, send_evening_riddle_emails
    from routers.gifts import close_expired_christmas_checkouts, retry_pending_gift_pdfs
    from routers.advent import run_advent_draw, send_advent_reminders

    _scheduler = AsyncIOScheduler(timezone="Europe/Paris")
    _schedule(_scheduler, run_advent_draw, hour=21, minute=5, job_id="advent_draw_2026")
    _schedule(_scheduler, send_advent_reminders, hour=8, minute=0, job_id="advent_morning_reminder")

    # -- Génération nocturne (03:00 → 04:30 Paris) ------------------------------
    _schedule(_scheduler, daily_tip_job,             hour=2,  minute=30, job_id="daily_tip_generate")
    _schedule(_scheduler, mistral_regen,             hour=3,  minute=0,  job_id="mistral_regenerate_all")
    _schedule(_scheduler, generate_one_grid_from_mistral, hour=3, minute=30, job_id="wordsearch_generate_nightly")
    _schedule(_scheduler, generate_nightly_charades, hour=4,  minute=0,  job_id="charades_generate_nightly")
    _schedule(_scheduler, generate_nightly_fleches,  hour=4,  minute=30, job_id="fleches_generate_nightly")
    _schedule(_scheduler, topup_all_categories_nightly, hour=5, minute=0, job_id="paliers_topup_nightly")

    # -- E-mails transactionnels (09:00 & 10:00 Paris) --------------------------
    _schedule(_scheduler, send_admin_morning_report, hour=7,  minute=30, job_id="admin_morning_report")
    _schedule(_scheduler, send_morning_emails,       hour=9,  minute=0,  job_id="daily_quiz_email")
    _schedule(_scheduler, send_expiration_emails,    hour=10, minute=0,  job_id="premium_expiration_email_j7")
    _schedule(_scheduler, prepare_tonight,           hour=16, minute=30, job_id="evening_riddle_prepare")
    _schedule(_scheduler, send_evening_riddle_emails, hour=18, minute=0, job_id="evening_riddle_email")
    _schedule(_scheduler, send_renewal_reminders,    hour=10, minute=15, job_id="subscription_renewal_reminder_j30")
    _schedule(_scheduler, sync_renewals,             hour=6,  minute=0,  job_id="subscription_sync_renewals")
    _schedule(_scheduler, send_inactivity_alerts,    hour=11, minute=0,  job_id="family_inactivity_alert")
    _schedule(_scheduler, send_weekly_family_reports, day_of_week="sun", hour=10, minute=0, job_id="family_weekly_report_sunday")

    # -- Ligues (dimanche 20:00 + lundi 00:05 Paris) ----------------------------
    _schedule(_scheduler, send_league_reminders,     day_of_week="sun", hour=20, minute=0, job_id="league_reminder_sunday_20h")
    _schedule(_scheduler, settle_finished_week,      day_of_week="mon", hour=0,  minute=5, job_id="leagues_weekly_settle")
    _schedule(_scheduler, pick_weekly_challenge,     day_of_week="mon", hour=0,  minute=10, job_id="weekly_palier_pick")
    _schedule(_scheduler, send_weekly_challenge_reminders, day_of_week="sun", hour=19, minute=0, job_id="weekly_palier_reminder")

    _scheduler.add_job(close_expired_christmas_checkouts, "interval", minutes=5,
                       id="christmas_gift_checkout_closure", replace_existing=True,
                       next_run_time=datetime.now(_scheduler.timezone), max_instances=1)
    _scheduler.add_job(retry_pending_gift_pdfs, "interval", minutes=2,
                       id="gift_pdf_retry", replace_existing=True,
                       next_run_time=datetime.now(_scheduler.timezone), max_instances=1)

    _scheduler.start()
    logger.info(
        "[scheduler] démarré — 19 jobs actifs "
        "(conseil du jour 02:30 · quiz 03:00 · wordsearch 03:30 · charades 04:00 · fléchés 04:30 · auto-seed paliers 05:00 · "
        "rapport admin 07:30 · email quotidien 09:00 · relance J-7 10:00 · rappel renouvellement J-30 10:15 · énigme du soir 16:30 (e-mail 18:00) · synchro abonnements 06:00 · alerte inactivité famille 11:00 · rapport famille dim 10:00 · rappel ligues dim 20:00 · rappel défi dim 19:00 · "
        "clôture ligues lun 00:05 · défi hebdo palier lun 00:10, Europe/Paris)"
    )


def stop_scheduler() -> None:
    """Arrête APScheduler proprement (shutdown non bloquant)."""
    global _scheduler
    if _scheduler is not None:
        _scheduler.shutdown(wait=False)
        _scheduler = None


def _schedule(sched: AsyncIOScheduler, func, *, job_id: str, **cron_kwargs) -> None:
    """Helper interne : ajoute un job avec les réglages par défaut GénéraQuiz.

    Réglages appliqués :
      - timezone Europe/Paris
      - `replace_existing=True` pour un rechargement idempotent
      - `misfire_grace_time=3600` (1 h) pour absorber un redémarrage tardif
    """
    sched.add_job(
        func,
        CronTrigger(timezone="Europe/Paris", **cron_kwargs),
        id=job_id,
        replace_existing=True,
        misfire_grace_time=3600,
    )
