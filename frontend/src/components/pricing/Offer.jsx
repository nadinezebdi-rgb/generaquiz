import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Gift, Loader2, Lock } from "lucide-react";
import { ChristmasGarland, Snowfall } from "@/components/christmas/ChristmasDecor";
import { toast } from "sonner";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription } from "@/components/ui/dialog";
import { Checkbox } from "@/components/ui/checkbox";
import { api, formatError } from "@/lib/api";
import { startCheckout } from "@/lib/checkout";
import { offerPresentation, annualDiscountBadge, fmt, CHRISTMAS_OFFERS } from "@/config/pricing";

export function PeriodToggle({ period, setPeriod, promo, testPrefix = "pricing" }) {
  const btn = (value) => `inline-flex items-center gap-1.5 px-3 sm:px-5 py-2.5 rounded-full font-bold text-sm whitespace-nowrap transition-colors ${
    period === value ? "bg-navy text-cream" : "text-navy hover:bg-cream-dark"}`;
  return (
    <div className="flex justify-center mb-8">
      <div className="inline-flex flex-nowrap justify-center gap-1 bg-white border-2 border-cream-dark rounded-full p-1" role="tablist" data-testid={`${testPrefix}-toggle`}>
        <button type="button" role="tab" aria-selected={period === "monthly"} onClick={() => setPeriod("monthly")}
          className={btn("monthly")} data-testid={`${testPrefix}-toggle-monthly`}>Mensuel</button>
        <button type="button" role="tab" aria-selected={period === "yearly"} onClick={() => setPeriod("yearly")}
          className={btn("yearly")} data-testid={`${testPrefix}-toggle-yearly`}>
          Annuel
          <span className="bg-terracotta text-white text-[10px] uppercase tracking-wide px-1.5 sm:px-2 py-0.5 rounded-full whitespace-nowrap">
            2 mois offerts
          </span>
        </button>
      </div>
    </div>
  );
}

export function PromoHeader({ promo, testPrefix = "pricing" }) {
  return (
    <>
      <p className="text-lg text-navy/70">Sans engagement · Résiliable à tout moment · Support en français</p>
      {promo && (
        <a href="#offre-noel" className="inline-block mt-3 font-bold text-bordeaux text-base sm:text-lg underline-offset-4 hover:underline" data-testid={`${testPrefix}-promo-banner`}>
          🎄 Offre de Noël : 12 mois payés une seule fois, sans abonnement, jusqu&apos;au 31 décembre 2026
        </a>
      )}
    </>
  );
}

const NOEL_CARD = "https://customer-assets-jai6qajn.emergentagent.net/job_caricature-saas/artifacts/6527867ebfbef6f1_Quiz%20en%20famille%20.png";

export function ChristmasOffer({ onChoose, testPrefix = "pricing" }) {
  const cta = "flex-1 inline-flex items-center justify-center gap-2 bg-bordeaux border-2 border-[#F2C46D] text-cream font-bold px-5 py-3 rounded-full hover:opacity-90 transition-opacity min-h-[52px] text-center";
  return (
    <section id="offre-noel" className="relative overflow-hidden max-w-5xl mx-auto mb-14 scroll-mt-24 bg-[#13254A] rounded-[36px] px-4 sm:px-8 pt-14 pb-8" data-testid={`${testPrefix}-noel-section`}>
      <ChristmasGarland count={22} />
      <Snowfall count={26} />
      <img src={NOEL_CARD} alt="Carte cadeau Joyeux Noël GénéraQuiz : une année de jeux et de souvenirs à partager, Solo ou Famille"
        className="relative w-full rounded-[28px] shadow-warm border-4 border-mustard/60" loading="lazy" data-testid={`${testPrefix}-noel-card-image`} />
      <p className="relative mt-4 text-center text-cream font-bold" data-testid={`${testPrefix}-noel-terms`}>
        Offre de Noël jusqu&apos;au 31 décembre 2026 · payée une seule fois · valable 12 mois · sans renouvellement
      </p>
      <div className="relative mt-4 flex flex-col sm:flex-row gap-3 max-w-2xl mx-auto">
        {CHRISTMAS_OFFERS.map((o) => onChoose ? (
          <button key={o.id} type="button" onClick={() => onChoose(o.packageId)} className={cta} data-testid={`${testPrefix}-noel-cta-${o.id}`}>
            Carte {o.nom} · {fmt(o.prix, { integer: true })}
          </button>
        ) : (
          <Link key={o.id} to={`/app/pricing?pkg=${o.packageId}`} className={cta} data-testid={`${testPrefix}-noel-cta-${o.id}`}>
            Carte {o.nom} · {fmt(o.prix, { integer: true })}
          </Link>
        ))}
      </div>
      <p className="relative mt-4 text-center">
        <Link to="/offrir" className="inline-flex items-center gap-1.5 text-[#F2C46D] font-bold underline underline-offset-4 hover:text-white min-h-[44px]" data-testid={`${testPrefix}-noel-gift-link`}>
          <Gift className="w-4 h-4" /> Offrir à un proche
        </Link>
      </p>
    </section>
  );
}

export function PlanPrice({ plan, period }) {
  const pres = offerPresentation(plan, period);
  return (
    <div className="mb-4 sm:min-h-[118px]" data-testid={`plan-price-block-${plan.id}`}>
      {pres.pill && (
        <span className="inline-block bg-bordeaux text-cream text-xs font-extrabold uppercase tracking-wider px-3 py-1 rounded-full mb-2" data-testid={`plan-pill-${plan.id}`}>
          {pres.pill}
        </span>
      )}
      <p className="font-display text-3xl sm:text-4xl font-extrabold text-bordeaux leading-tight" data-testid={`plan-price-${plan.id}`}>
        {pres.main}{pres.unit && <span className="font-display text-xl font-extrabold">{pres.unit}</span>}
      </p>
      {pres.savings && <p className="text-sm font-bold text-navy mt-1.5" data-testid={`plan-savings-${plan.id}`}>{pres.savings}</p>}
      {pres.renewal && <p className="text-sm text-navy mt-1" data-testid={`plan-renewal-${plan.id}`}>{pres.renewal}</p>}
    </div>
  );
}

export function CheckoutRecap({ packageId, onClose }) {
  const [info, setInfo] = useState(null);
  const [accepted, setAccepted] = useState(false);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    setInfo(null); setAccepted(false);
    if (!packageId) return;
    api.get(`/pricing/summary/${packageId}`).then((r) => setInfo(r.data))
      .catch((e) => { toast.error(formatError(e.response?.data?.detail)); onClose(); });
  }, [packageId, onClose]);

  const pay = async () => {
    setBusy(true);
    await startCheckout(packageId, { acceptTerms: true, onError: (m) => { toast.error(m || "Impossible d'ouvrir le paiement."); setBusy(false); } });
  };

  const amount = info ? fmt(info.amount, { integer: true }) : "";
  return (
    <Dialog open={Boolean(packageId)} onOpenChange={(o) => !o && onClose()}>
      <DialogContent className="max-w-lg bg-cream border-2 border-cream-dark rounded-3xl" data-testid="checkout-recap">
        <DialogHeader>
          <DialogTitle className="font-display text-2xl font-extrabold text-navy">Récapitulatif avant paiement</DialogTitle>
          <DialogDescription className="sr-only">Vérifiez votre offre avant de saisir votre carte.</DialogDescription>
        </DialogHeader>
        {!info ? <Loader2 className="w-6 h-6 animate-spin text-navy mx-auto my-6" /> : (
          <div className="space-y-5">
            <p className="text-navy text-lg leading-relaxed bg-white border-2 border-cream-dark rounded-2xl p-4" data-testid="checkout-recap-text">{info.summary}</p>
            <label className="flex items-start gap-3 text-navy cursor-pointer" data-testid="checkout-recap-terms">
              <Checkbox checked={accepted} onCheckedChange={(v) => setAccepted(v === true)} className="mt-1 h-5 w-5 border-2 border-navy data-[state=checked]:bg-navy" data-testid="checkout-recap-checkbox" />
              <span>
                J&apos;accepte les <Link to="/cgv" target="_blank" className="underline font-semibold">conditions de vente</Link>
                {info.promo ? ` et le paiement unique de ${amount} pour 12 mois, sans renouvellement automatique.` : info.period === "yearly" ? ` et le renouvellement automatique à ${fmt(info.renew_amount, { integer: true })}/an, résiliable à tout moment.` : " et le prélèvement mensuel, résiliable à tout moment."}
              </span>
            </label>
            <button type="button" disabled={!accepted || busy} onClick={pay}
              className="w-full inline-flex items-center justify-center gap-2 bg-terracotta text-white font-bold text-lg px-6 py-3.5 rounded-full hover:bg-terracotta-dark transition-colors disabled:opacity-50 disabled:cursor-not-allowed min-h-[56px]"
              data-testid="checkout-recap-pay-btn">
              {busy ? <Loader2 className="w-5 h-5 animate-spin" /> : <Lock className="w-5 h-5" />} Payer {amount}
            </button>
            <p className="text-sm text-navy text-center">Paiement sécurisé par Stripe. Aucune option payante n&apos;est ajoutée.</p>
          </div>
        )}
      </DialogContent>
    </Dialog>
  );
}
