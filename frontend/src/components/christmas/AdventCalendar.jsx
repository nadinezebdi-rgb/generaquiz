import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { toast } from "sonner";
import { Bell, BookOpen, Cookie, Gift, Lock, Music, Snowflake, Star, TreePine, Trophy } from "lucide-react";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { ADVENT_DAYS, ADVENT_ORDER, adventToday } from "@/config/advent";

const STORE = "gq-advent-2026";
const COLORS = ["bg-[#F3E6CC] text-[#9E2F2F]", "bg-[#1F5E3B] text-[#F2C46D]", "bg-[#F3E6CC] text-[#9E2F2F]", "bg-[#1E3A6B] text-[#F2C46D]",
                "bg-[#C0392B] text-[#F7E3B5]", "bg-[#F3E6CC] text-[#1F5E3B]"];
const ICONS = [Star, TreePine, Snowflake, Bell, Music, Cookie, BookOpen, Trophy, Gift];

const readOpened = () => { try { return JSON.parse(localStorage.getItem(STORE)) || {}; } catch { return {}; } };

function DayChallenge({ day, onDone }) {
  const data = ADVENT_DAYS[day];
  const [pick, setPick] = useState(null);
  const done = pick !== null;
  return (
    <>
      <DialogHeader>
        <DialogTitle className="font-display text-2xl text-navy">{day} décembre · Le défi du jour</DialogTitle>
        <DialogDescription className="text-navy text-lg font-semibold">{data.q}</DialogDescription>
      </DialogHeader>
      <div className="grid gap-2 mt-2" role="group" aria-label="Réponses">
        {data.a.map((txt, i) => {
          const state = !done ? "border-cream-dark bg-white hover:border-navy" : i === data.good ? "border-[#2F8F5B] bg-[#2F8F5B] text-white" : i === pick ? "border-bordeaux bg-bordeaux/10" : "border-cream-dark bg-white opacity-60";
          return (
            <button key={txt} type="button" disabled={done} onClick={() => { setPick(i); onDone(); }}
              className={`text-left border-2 rounded-2xl px-4 py-3 min-h-[52px] font-semibold text-navy transition-colors ${state}`} data-testid={`advent-answer-${i}`}>
              {txt}
            </button>
          );
        })}
      </div>
      {done && (
        <div className="mt-4 rounded-2xl bg-[#FDF3E4] border-2 border-mustard p-4" role="status" data-testid="advent-surprise">
          <p className="font-bold text-navy">{pick === data.good ? "Bravo, bonne réponse !" : `C'était : ${data.a[data.good]}`}</p>
          <p className="mt-2 text-navy/85"><Gift className="inline w-4 h-4 mr-1 text-terracotta" /><strong>Petite surprise :</strong> {data.fact}</p>
          <Link to={data.gift ? "/offrir" : "/quiz-du-jour"} className="mt-3 inline-flex font-bold text-terracotta underline underline-offset-4" data-testid="advent-surprise-link">
            {data.gift ? "Offrir GénéraQuiz à un proche" : "Continuer avec le Quiz du Jour gratuit"}
          </Link>
        </div>
      )}
    </>
  );
}

export function AdventCalendar() {
  const today = adventToday();
  const [opened, setOpened] = useState(readOpened);
  const [day, setDay] = useState(null);
  useEffect(() => { localStorage.setItem(STORE, JSON.stringify(opened)); }, [opened]);

  const open = (n) => {
    if (n > today) {
      toast(today === 0 ? "Le calendrier s'ouvre le 1er décembre !" : `Patience ! Cette case s'ouvre le ${n} décembre.`);
      return;
    }
    setDay(n);
  };
  return (
    <div className="max-w-[420px] rounded-[28px] p-3 sm:p-4 bg-[#9E2F2F] border-4 border-[#D9A441] shadow-[0_20px_60px_rgba(0,0,0,0.45)]" data-testid="advent-calendar">
      <p className="mx-auto -mt-7 mb-3 w-fit bg-gradient-to-b from-[#F7D58B] to-[#D9A441] text-[#5A1F1F] font-display font-extrabold px-5 py-1.5 rounded-lg shadow">Le grand calendrier de l&apos;Avent</p>
      <div className="grid grid-cols-4 gap-2 sm:gap-3">
        {ADVENT_ORDER.map((n, i) => {
          const Icon = ICONS[n % ICONS.length];
          const isToday = n === today;
          const locked = n > today;
          return (
            <button key={n} type="button" onClick={() => open(n)} data-testid={`advent-day-${n}`}
              aria-label={locked ? `${n} décembre, pas encore ouvert` : `${n} décembre, ouvrir le défi`}
              className={`relative aspect-square rounded-xl border-2 border-dashed border-white/25 font-display font-extrabold text-2xl sm:text-3xl grid place-items-center transition-transform hover:-translate-y-0.5 ${n === 24 ? "bg-gradient-to-b from-[#F7D58B] to-[#D9A441] text-[#7A2E36]" : COLORS[i % COLORS.length]} ${isToday ? "ring-4 ring-[#F7D58B] animate-pulse" : ""}`}>
              {opened[n] ? <Icon className="w-7 h-7 sm:w-8 sm:h-8" /> : n}
              {locked && <Lock className="absolute bottom-1 right-1 w-3 h-3 opacity-50" aria-hidden="true" />}
            </button>
          );
        })}
      </div>
      <p className="mt-3 text-center text-cream/90 text-sm font-semibold" data-testid="advent-hint">
        {today === 0 ? "Première case le 1er décembre" : today > 24 ? "Joyeuses fêtes ! Toutes les cases sont ouvertes." : `Aujourd'hui : la case ${today}`}
      </p>
      <Dialog open={day !== null} onOpenChange={(v) => !v && setDay(null)}>
        <DialogContent className="max-w-md bg-cream" data-testid="advent-dialog">
          {day !== null && <DayChallenge key={day} day={day} onDone={() => setOpened((o) => ({ ...o, [day]: true }))} />}
        </DialogContent>
      </Dialog>
    </div>
  );
}
