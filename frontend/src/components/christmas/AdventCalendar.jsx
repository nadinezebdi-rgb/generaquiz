import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { toast } from "sonner";
import { Bell, BookOpen, Cookie, Gift, Lock, Music, Snowflake, Star, TreePine, Trophy } from "lucide-react";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { api, formatError } from "@/lib/api";
import { ADVENT_ORDER } from "@/config/advent";
import { AdventLeaderboard } from "@/components/christmas/AdventLeaderboard";

const COLORS = ["bg-[#F3E6CC] text-[#9E2F2F]", "bg-[#1F5E3B] text-[#F2C46D]", "bg-[#F3E6CC] text-[#9E2F2F]", "bg-[#1E3A6B] text-[#F2C46D]",
                "bg-[#C0392B] text-[#F7E3B5]", "bg-[#F3E6CC] text-[#1F5E3B]"];
const ICONS = [Star, TreePine, Snowflake, Bell, Music, Cookie, BookOpen, Trophy, Gift];

function Surprise({ data, choice }) {
  return (
    <div className="mt-4 rounded-2xl bg-[#FDF3E4] border-2 border-mustard p-4" role="status" data-testid="advent-surprise">
      {choice !== undefined && (
        <p className="font-bold text-navy">{choice === data.good ? "Bravo, bonne réponse ! +1 point pour votre famille" : `C'était : ${data.a[data.good]}`}</p>
      )}
      <p className="mt-2 text-navy/85"><Gift className="inline w-4 h-4 mr-1 text-terracotta" /><strong>Petite surprise :</strong> {data.fact}</p>
      <Link to={data.gift ? "/offrir" : "/quiz-du-jour"} className="mt-3 inline-flex font-bold text-terracotta underline underline-offset-4" data-testid="advent-surprise-link">
        {data.gift ? "Offrir GénéraQuiz à un proche" : "Continuer avec le Quiz du Jour gratuit"}
      </Link>
    </div>
  );
}

function DayChallenge({ day, state, onAnswered }) {
  const [data, setData] = useState(state.days[day]);
  const [choice, setChoice] = useState(state.mine[day]?.choice);
  const [busy, setBusy] = useState(false);
  const isToday = day === state.today;
  const canAnswer = isToday && state.logged_in && choice === undefined;
  const revealed = data.good !== undefined;

  const answer = async (i) => {
    setBusy(true);
    try {
      const { data: res } = await api.post("/advent/answer", { day, choice: i });
      setData((d) => ({ ...d, good: res.good, fact: res.fact, gift: res.gift }));
      setChoice(i);
      onAnswered();
    } catch (e) {
      toast.error(formatError(e?.response?.data?.detail));
    } finally {
      setBusy(false);
    }
  };
  return (
    <>
      <DialogHeader>
        <DialogTitle className="font-display text-2xl text-navy">{day} décembre · Le défi du jour</DialogTitle>
        <DialogDescription className="text-navy text-lg font-semibold">{data.q}</DialogDescription>
      </DialogHeader>
      <div className="grid gap-2 mt-2" role="group" aria-label="Réponses">
        {data.a.map((txt, i) => {
          const style = !revealed ? "border-cream-dark bg-white hover:border-navy" : i === data.good ? "border-[#2F8F5B] bg-[#2F8F5B] text-white" : i === choice ? "border-bordeaux bg-bordeaux/10" : "border-cream-dark bg-white opacity-60";
          return (
            <button key={txt} type="button" disabled={!canAnswer || busy} onClick={() => answer(i)}
              className={`text-left border-2 rounded-2xl px-4 py-3 min-h-[52px] font-semibold text-navy transition-colors ${style}`} data-testid={`advent-answer-${i}`}>
              {txt}
            </button>
          );
        })}
      </div>
      {isToday && !state.logged_in && (
        <p className="mt-4 rounded-2xl bg-white border-2 border-cream-dark p-4 text-navy" data-testid="advent-login-hint">
          <Link to="/login" className="font-bold text-terracotta underline">Connectez-vous</Link> ou{" "}
          <Link to="/register" className="font-bold text-terracotta underline">créez un compte gratuit</Link> pour répondre et faire gagner des points à votre famille.
        </p>
      )}
      {!isToday && <p className="mt-3 text-sm text-navy/70" data-testid="advent-past-hint">Case passée : elle ne rapporte plus de points, mais la surprise est à vous !</p>}
      {revealed && <Surprise data={data} choice={choice} />}
    </>
  );
}

function ReminderToggle({ initial }) {
  const [on, setOn] = useState(initial);
  const [busy, setBusy] = useState(false);
  const toggle = async () => {
    setBusy(true);
    try {
      await api.put("/advent/reminder", { enabled: !on });
      setOn(!on);
      toast.success(!on ? "Vous recevrez un rappel chaque matin à 8 h" : "Rappel du matin désactivé");
    } catch (e) {
      toast.error(formatError(e?.response?.data?.detail));
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="mt-4 flex items-center justify-between gap-4 rounded-2xl bg-white/10 px-4 py-3 text-cream">
      <span className="text-sm font-semibold">Recevoir chaque matin un e-mail « Votre case du jour est ouverte »</span>
      <button type="button" role="switch" aria-checked={on} aria-label="Rappel du calendrier par e-mail" disabled={busy} onClick={toggle}
        data-testid="advent-reminder-toggle"
        className={`relative inline-flex h-8 w-14 shrink-0 items-center rounded-full transition-colors ${on ? "bg-[#F2C46D]" : "bg-white/30"} ${busy ? "opacity-60" : ""}`}>
        <span className={`inline-block h-6 w-6 transform rounded-full bg-white shadow transition-transform ${on ? "translate-x-7" : "translate-x-1"}`} />
      </button>
    </div>
  );
}

export function AdventCalendar() {
  const [state, setState] = useState(null);
  const [day, setDay] = useState(null);
  const [version, setVersion] = useState(0);
  const load = useCallback(() => api.get("/advent/state").then((r) => setState(r.data)).catch(() => {}), []);
  useEffect(() => { load(); }, [load]);

  if (!state) return <div className="max-w-[420px] aspect-[4/6] rounded-[28px] bg-[#9E2F2F]/60 animate-pulse" aria-hidden="true" />;
  const { today } = state;
  const open = (n) => {
    if (n > today) {
      toast(today === 0 ? "Le calendrier s'ouvre le 1er décembre !" : `Patience ! Cette case s'ouvre le ${n} décembre.`);
      return;
    }
    setDay(n);
  };
  return (
    <div className="max-w-[420px]">
      <div className="rounded-[28px] p-3 sm:p-4 bg-[#9E2F2F] border-4 border-[#D9A441] shadow-[0_20px_60px_rgba(0,0,0,0.45)]" data-testid="advent-calendar">
        <p className="mx-auto -mt-7 mb-3 w-fit bg-gradient-to-b from-[#F7D58B] to-[#D9A441] text-[#5A1F1F] font-display font-extrabold px-5 py-1.5 rounded-lg shadow">Le grand calendrier de l&apos;Avent</p>
        <div className="grid grid-cols-4 gap-2 sm:gap-3">
          {ADVENT_ORDER.map((n, i) => {
            const Icon = ICONS[n % ICONS.length];
            const locked = n > today;
            return (
              <button key={n} type="button" onClick={() => open(n)} data-testid={`advent-day-${n}`}
                aria-label={locked ? `${n} décembre, pas encore ouvert` : `${n} décembre, ouvrir le défi`}
                className={`relative aspect-square rounded-xl border-2 border-dashed border-white/25 font-display font-extrabold text-2xl sm:text-3xl grid place-items-center transition-transform hover:-translate-y-0.5 ${n === 24 ? "bg-gradient-to-b from-[#F7D58B] to-[#D9A441] text-[#7A2E36]" : COLORS[i % COLORS.length]} ${n === today ? "ring-4 ring-[#F7D58B] animate-pulse" : ""} ${n < today && !state.mine[n] ? "opacity-70" : ""}`}>
                {state.mine[n] ? <Icon className="w-7 h-7 sm:w-8 sm:h-8" /> : n}
                {locked && <Lock className="absolute bottom-1 right-1 w-3 h-3 opacity-50" aria-hidden="true" />}
              </button>
            );
          })}
        </div>
        <p className="mt-3 text-center text-cream/90 text-sm font-semibold" data-testid="advent-hint">
          {today === 0 ? "Première case le 1er décembre" : today > 24 ? "Joyeuses fêtes ! Toutes les cases sont ouvertes." : `Aujourd'hui : la case ${today}`}
          {state.family_points !== null && ` · Votre famille : ${state.family_points} point${state.family_points > 1 ? "s" : ""}`}
        </p>
      </div>
      {state.logged_in && today <= 24 && <ReminderToggle initial={state.reminder} />}
      <AdventLeaderboard version={version} />
      <Dialog open={day !== null} onOpenChange={(v) => !v && setDay(null)}>
        <DialogContent className="max-w-md bg-cream" data-testid="advent-dialog">
          {day !== null && <DayChallenge key={day} day={day} state={state} onAnswered={() => { load(); setVersion((v) => v + 1); }} />}
        </DialogContent>
      </Dialog>
    </div>
  );
}
