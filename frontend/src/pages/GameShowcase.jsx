import { Link, useParams, Navigate } from "react-router-dom";
import { ArrowRight, Check } from "lucide-react";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import { useSeo } from "@/lib/seo";

const BRAND = `${process.env.REACT_APP_BACKEND_URL}/api/static/livre_brand`;

export const GAMES = {
  "livre-de-vie": {
    title: "Livre de Vie : écrire ses souvenirs et les transmettre | GénéraQuiz",
    description: "Racontez vos souvenirs par écrit ou à voix haute, chapitre par chapitre, et transformez-les en un Livre de Vie à partager en famille, en PDF ou imprimé.",
    h1: ["Votre Livre de Vie,", "un trésor à transmettre"], app: "/app/livre", img: `${BRAND}/cover.webp`,
    intro: "Enfance, école, premier métier, mariage, voyages… Des questions simples vous guident chapitre par chapitre pour raconter votre histoire.",
    points: ["Écrivez ou dictez vos souvenirs à voix haute", "Ajoutez des photos et invitez vos proches à compléter", "Téléchargez votre livre en PDF, ou recevez-le imprimé en option"],
  },
  "mots-fleches": {
    title: "Mots fléchés en ligne pour seniors, gros caractères | GénéraQuiz",
    description: "Des grilles de mots fléchés nouvelles chaque jour, faciles à lire en gros caractères, sur des thèmes qui rappellent des souvenirs. À jouer sur tablette ou ordinateur.",
    h1: ["Mots fléchés", "en gros caractères"], app: "/app/mots-fleches",
    intro: "Une nouvelle grille chaque jour, pensée pour être lisible et agréable, avec des définitions sur les chansons, le cinéma et la vie d'autrefois.",
    points: ["Grilles faciles à lire, sur tablette ou ordinateur", "Des définitions pleines de souvenirs", "Un coup de pouce si une case résiste"],
  },
  charades: {
    title: "Charades pour seniors : devinettes à jouer en famille | GénéraQuiz",
    description: "Des charades amusantes pour exercer sa mémoire et rire en famille : mon premier, mon second, mon tout… Faciles à lire, avec indices et réponses.",
    h1: ["Charades", "à deviner en famille"], app: "/app/charades",
    intro: "« Mon premier est… mon tout est… » : des charades à résoudre seul ou à plusieurs, avec un indice si besoin.",
    points: ["Une nouvelle série régulièrement", "Des indices pour ne jamais rester bloqué", "Parfait pour une animation ou un repas de famille"],
  },
  atelier: {
    title: "Atelier Mémoire : raconter un souvenir pas à pas | GénéraQuiz",
    description: "L'Atelier Mémoire vous aide à raconter un souvenir en deux étapes simples, avec des questions qui font revenir les détails. Vos textes rejoignent votre Livre de Vie.",
    h1: ["Atelier Mémoire :", "un souvenir à la fois"], app: "/app/atelier",
    intro: "Choisissez un souvenir, répondez à quelques questions douces, et l'atelier vous aide à en faire un joli texte.",
    points: ["Deux étapes simples, sans pression", "Des questions qui font revenir les détails", "Vos souvenirs rejoignent votre Livre de Vie"],
  },
};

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
      </main>
      <Footer />
    </div>
  );
}
