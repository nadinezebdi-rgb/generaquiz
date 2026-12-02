import { useRef, useState } from "react";
import { Volume2, VolumeX } from "lucide-react";
import { AdventCalendar } from "@/components/christmas/AdventCalendar";

const ADVENT_VIDEO = "https://customer-assets-jai6qajn.emergentagent.net/job_caricature-saas/artifacts/8d98a2848466cc75_calendrier-avent-noel-musique.mp4";
const BULBS = ["#F2C46D", "#E05A5A", "#5FB37C", "#5B8FD9", "#F59BC4"];

/** Guirlande lumineuse comme sur la carte cadeau. */
export function ChristmasGarland({ count = 28 }) {
  return (
    <div className="pointer-events-none absolute inset-x-0 top-0 h-12 overflow-hidden" aria-hidden="true" data-testid="xmas-garland">
      <svg className="absolute inset-x-0 top-0 w-full h-8" preserveAspectRatio="none" viewBox="0 0 100 10">
        <path d="M0 2 Q 6.25 8 12.5 2 T 25 2 T 37.5 2 T 50 2 T 62.5 2 T 75 2 T 87.5 2 T 100 2" fill="none" stroke="#1E3A5F" strokeOpacity="0.35" strokeWidth="0.35" />
      </svg>
      {Array.from({ length: count }, (_, i) => {
        const x = (i + 0.5) * (100 / count);
        const y = 2 + 6 * Math.abs(Math.sin(((x % 12.5) / 12.5) * Math.PI)) * 0.55;
        return (
          <span key={i} className={`xmas-bulb absolute w-2.5 h-3.5 rounded-full ${i % 2 ? "hidden sm:block" : ""}`}
            style={{ left: `${x}%`, top: `${y * 3}px`, background: BULBS[i % BULBS.length], color: BULBS[i % BULBS.length], animationDelay: `${(i % 5) * 0.35}s` }} />
        );
      })}
    </div>
  );
}

/** Neige légère (désactivée si l'utilisateur limite les animations). */
export function Snowfall({ count = 24 }) {
  return (
    <div className="pointer-events-none absolute inset-0 overflow-hidden" aria-hidden="true" data-testid="xmas-snow">
      {Array.from({ length: count }, (_, i) => (
        <span key={i} className="xmas-flake absolute -top-4 rounded-full bg-white"
          style={{ left: `${(i * 37) % 100}%`, width: 4 + (i % 3) * 2, height: 4 + (i % 3) * 2,
                   animationDuration: `${9 + (i % 6) * 2}s`, animationDelay: `${(i * 0.7) % 9}s`, opacity: 0.55 + (i % 3) * 0.12 }} />
      ))}
    </div>
  );
}

function Holly({ className = "" }) {
  return (
    <svg viewBox="0 0 64 40" className={className} aria-hidden="true">
      <path d="M30 22 C 18 6, 6 14, 2 8 C 6 20, 14 18, 10 30 C 18 24, 24 30, 30 22Z" fill="#2E7D4F" />
      <path d="M34 22 C 46 6, 58 14, 62 8 C 58 20, 50 18, 54 30 C 46 24, 40 30, 34 22Z" fill="#3C9461" />
      <circle cx="28" cy="25" r="5" fill="#C0392B" /><circle cx="36" cy="25" r="5" fill="#D64541" /><circle cx="32" cy="18" r="5" fill="#B03027" />
    </svg>
  );
}

/** Houx dans les coins du hero. */
export function HeroHolly() {
  return (
    <>
      <Holly className="pointer-events-none absolute left-3 top-10 w-20 h-12 -rotate-12 opacity-90 hidden sm:block" />
      <Holly className="pointer-events-none absolute right-4 bottom-20 w-24 h-14 rotate-[160deg] opacity-80 hidden lg:block" />
    </>
  );
}

/** Section vidéo « Le grand calendrier de l'Avent ». */
export function AdventVideo() {
  const ref = useRef(null);
  const [muted, setMuted] = useState(true);
  const toggle = () => {
    const v = ref.current;
    v.muted = !v.muted;
    setMuted(v.muted);
    if (!v.muted) v.play();
  };
  return (
    <section id="calendrier" className="relative overflow-hidden bg-[#13254A] py-16 lg:py-24 scroll-mt-20" data-testid="advent-section">
      <ChristmasGarland />
      <Snowfall count={30} />
      <div className="relative max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 grid md:grid-cols-2 gap-10 items-start">
        <div className="text-cream">
          <span className="inline-flex items-center gap-2 bg-[#F2C46D] text-[#13254A] text-xs font-extrabold uppercase tracking-wider px-3 py-1 rounded-full">Compte à rebours de Noël</span>
          <h2 className="mt-4 font-display text-3xl sm:text-4xl lg:text-5xl font-extrabold leading-tight">
            Le grand calendrier <span className="text-[#F2C46D]">de l&apos;Avent</span>
          </h2>
          <p className="mt-4 text-cream/85 text-base sm:text-lg max-w-md">Une case par jour… et un cadeau au bout. Ouvrez la case du jour : un défi, une surprise… et des points pour votre famille. À gagner le 24 décembre : des cartes cadeaux GénéraQuiz !</p>
          <Holly className="mt-4 mb-8 w-20 h-12" />
          <AdventCalendar />
        </div>
        <div className="relative mx-auto w-full max-w-[340px]">
          <div className="rounded-[28px] p-2 bg-gradient-to-b from-[#F2C46D] to-[#B8862F] shadow-[0_20px_60px_rgba(0,0,0,0.45)]">
            <video ref={ref} src={ADVENT_VIDEO} className="w-full aspect-[9/16] rounded-[22px] bg-[#13254A] object-cover"
              autoPlay muted loop playsInline preload="metadata" aria-label="Vidéo du grand calendrier de l'Avent GénéraQuiz" data-testid="advent-video" />
          </div>
          <button type="button" onClick={toggle} data-testid="advent-sound-toggle"
            className="mt-4 mx-auto flex items-center gap-2 bg-white/90 text-[#13254A] font-bold text-sm px-4 py-2.5 rounded-full hover:bg-white transition-colors min-h-[44px]">
            {muted ? <VolumeX className="w-4 h-4" /> : <Volume2 className="w-4 h-4" />} {muted ? "Activer le son" : "Couper le son"}
          </button>
        </div>
      </div>
    </section>
  );
}
