import { Link, useParams, Navigate } from "react-router-dom";
import { ArrowRight, Check } from "lucide-react";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import { useSeo } from "@/lib/seo";
import SEO from "@/content/publicSeo.json";

const BRAND = `${process.env.REACT_APP_BACKEND_URL}/api/static/livre_brand`;

export const GAMES = Object.fromEntries(Object.entries(SEO.games).map(([id, g]) => [id, { ...g, img: g.img ? `${BRAND}/${g.img}.webp` : null }]));

export default function GameShowcase({ game }) {
  const { gameId } = useParams();
  const id = game || gameId;
  const g = GAMES[id];
  useSeo(g ? { title: g.title, description: g.description, canonical: `https://generaquiz.fr/decouvrir/${id}` } : {});
  if (!g) return <Navigate to="/" replace />;
  return (
    <div className="min-h-screen bg-cream text-navy">
      <Navbar />
      <main className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-12 grid md:grid-cols-[1fr_auto] gap-10 items-center" data-testid={`game-showcase-${id}`}>
        <div>
          <h1 className="font-display text-4xl sm:text-5xl lg:text-6xl font-extrabold leading-tight">
            {g.h1[0]}<br /><span className="text-terracotta italic">{g.h1[1]}</span>
          </h1>
          <p className="mt-5 text-lg text-navy/80">{g.intro}</p>
          <ul className="mt-6 space-y-3">
            {g.points.map((p) => (
              <li key={p} className="flex gap-3 text-lg"><Check className="w-6 h-6 text-[#2F8F5B] shrink-0" />{p}</li>
            ))}
          </ul>
          <div className="mt-8 flex flex-col sm:flex-row gap-3">
            <Link to={`/register?next=${g.app}`} className="inline-flex items-center justify-center gap-2 bg-terracotta text-white font-bold text-lg px-7 py-4 rounded-full hover:opacity-90 min-h-[56px]" data-testid="game-showcase-cta">
              Essayer gratuitement <ArrowRight className="w-5 h-5" />
            </Link>
            <Link to="/tarifs" className="inline-flex items-center justify-center bg-white border-2 border-navy font-bold text-lg px-7 py-4 rounded-full hover:bg-navy hover:text-cream transition-colors min-h-[56px]" data-testid="game-showcase-pricing">
              Voir les tarifs
            </Link>
          </div>
          <p className="mt-8 text-navy/70">
            Envie d&apos;autres jeux ? Essayez le <Link to="/quiz-du-jour" className="font-bold text-terracotta underline">Quiz du Jour gratuit</Link> ou
            nos <Link to="/quiz-personnes-agees" className="font-bold text-terracotta underline">quiz pour personnes âgées</Link>.
          </p>
        </div>
        {g.img && <img src={g.img} alt="Couverture d'un Livre de Vie GénéraQuiz" className="w-56 lg:w-64 rounded-xl shadow-[8px_10px_0_rgba(30,58,95,0.25)] mx-auto" loading="lazy" />}
        {g.sections?.length > 0 && (
          <div className="md:col-span-2 grid sm:grid-cols-2 gap-5" data-testid="game-showcase-sections">
            {g.sections.map(([h, p]) => (
              <section key={h} className="bg-white rounded-3xl border-2 border-cream-dark p-6">
                <h2 className="font-display text-2xl font-bold">{h}</h2>
                <p className="mt-2 text-navy/80 text-lg">{p}</p>
              </section>
            ))}
          </div>
        )}
      </main>
      <Footer />
    </div>
  );
}
