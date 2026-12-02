import { Link } from "react-router-dom";
import { ArrowRight, Check, Heart, Eye, Users, Building2 } from "lucide-react";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import { useSeo } from "@/lib/seo";
import { themePath } from "@/pages/ThemeShowcase";

const URL = "https://generaquiz.fr/quiz-personnes-agees";
const THEMES = [
  ["culture-70-ans", "Années 60-70"], ["annees-50-60", "Années 50-60"], ["chansons", "Chansons d'antan"],
  ["cinema", "Cinéma"], ["objets-antan", "Objets d'antan"], ["histoire-france", "Histoire de France"],
  ["cuisine-terroir", "Cuisine & Terroir"], ["voyages-france", "Régions de France"], ["bien-vieillir", "Bien vieillir"],
  ["annees-80", "Années 80"],
];
const FAQ = [
  ["Le quiz est-il vraiment gratuit ?", "Oui. Le Quiz du Jour (5 questions) se joue gratuitement, sans carte bancaire. Un compte gratuit permet aussi de jouer chaque jour à plusieurs thèmes."],
  ["Les questions sont-elles adaptées aux personnes âgées ?", "Oui : grands caractères, quatre réponses au choix, pas de chronomètre stressant et des thèmes qui parlent aux souvenirs : chansons, cinéma, objets d'autrefois, régions de France."],
  ["Peut-on jouer en EHPAD ou en club senior ?", "Oui. Une offre dédiée aux animateurs permet de projeter le quiz sur grand écran et de jouer en groupe."],
  ["Faut-il savoir se servir d'un ordinateur ?", "Non, il suffit de toucher la bonne réponse sur une tablette, un téléphone ou un ordinateur. Un mode « grands caractères » est disponible."],
];
const BENEFITS = [
  [Heart, "Faire revivre les souvenirs", "Chaque question rappelle une époque, une chanson, un objet… et lance la conversation."],
  [Eye, "Confortable à lire", "Grands caractères, contrastes forts, boutons larges, sans publicité envahissante."],
  [Users, "À jouer en famille", "Les petits-enfants défient les grands-parents, même à distance."],
  [Building2, "Idéal en animation", "Clubs, résidences seniors et EHPAD : un jeu collectif clé en main."],
];

export default function QuizSeniors() {
  useSeo({
    title: "Quiz gratuit pour personnes âgées : questions de culture et de souvenirs | GénéraQuiz",
    description: "Quiz gratuit pour personnes âgées et seniors : chansons d'antan, cinéma, années 60, objets d'autrefois. Grands caractères, sans chronomètre, à jouer seul, en famille ou en EHPAD.",
    canonical: URL,
    keywords: "quiz personnes âgées gratuit, quizz seniors, quiz ehpad, jeu mémoire seniors, quiz années 60",
    jsonLd: {
      "@context": "https://schema.org", "@type": "FAQPage",
      mainEntity: FAQ.map(([q, a]) => ({ "@type": "Question", name: q, acceptedAnswer: { "@type": "Answer", text: a } })),
    },
  });
  return (
    <div className="min-h-screen bg-cream text-navy">
      <Navbar />
      <main className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-12" data-testid="quiz-seniors-page">
        <span className="inline-block bg-mustard/30 text-navy font-bold px-4 py-1.5 rounded-full text-sm mb-4">100 % gratuit pour commencer</span>
        <h1 className="font-display text-4xl sm:text-5xl lg:text-6xl font-extrabold leading-tight" data-testid="quiz-seniors-h1">
          Quiz gratuit pour <span className="text-terracotta italic">personnes âgées</span>
        </h1>
        <p className="mt-5 text-lg text-navy/80 max-w-3xl">
          Des questions faciles à lire sur les chansons, le cinéma, les objets d&apos;autrefois et l&apos;histoire de France.
          Pour jouer seul, en famille ou en animation, sur tablette, téléphone ou ordinateur.
        </p>
        <div className="mt-8 flex flex-col sm:flex-row gap-3">
          <Link to="/quiz-du-jour" className="inline-flex items-center justify-center gap-2 bg-terracotta text-white font-bold text-lg px-7 py-4 rounded-full hover:opacity-90 min-h-[56px]" data-testid="quiz-seniors-cta-daily">
            Jouer au Quiz du Jour gratuit <ArrowRight className="w-5 h-5" />
          </Link>
          <Link to="/register" className="inline-flex items-center justify-center bg-white border-2 border-navy text-navy font-bold text-lg px-7 py-4 rounded-full hover:bg-navy hover:text-cream transition-colors min-h-[56px]" data-testid="quiz-seniors-cta-register">
            Créer un compte gratuit
          </Link>
        </div>

        <section className="mt-16 grid sm:grid-cols-2 gap-5">
          {BENEFITS.map(([Icon, t, d]) => (
            <div key={t} className="bg-white rounded-3xl border-2 border-cream-dark p-6">
              <Icon className="w-7 h-7 text-terracotta" />
              <h2 className="mt-3 font-display text-xl font-bold">{t}</h2>
              <p className="mt-1 text-navy/75">{d}</p>
            </div>
          ))}
        </section>

        <section className="mt-16 grid md:grid-cols-2 gap-8 text-lg text-navy/85" data-testid="quiz-seniors-howto">
          <div>
            <h2 className="font-display text-3xl font-extrabold text-navy">Pour qui sont ces quiz ?</h2>
            <p className="mt-3">Pour les personnes âgées qui aiment se souvenir, chercher, apprendre et partager. Pour les familles qui veulent jouer avec leurs parents ou grands-parents, même à distance. Et pour les animateurs de clubs, de résidences seniors et d&apos;EHPAD qui cherchent une activité simple et conviviale.</p>
            <p className="mt-3">Les questions parlent d&apos;une époque : la radio, les premières télévisions, les vacances en 4L, les chansons de Piaf ou de Brel. Elles sont faciles à lire et ne demandent aucune connaissance particulière.</p>
          </div>
          <div>
            <h2 className="font-display text-3xl font-extrabold text-navy">Comment on joue ?</h2>
            <ol className="mt-3 space-y-2 list-decimal pl-6">
              <li>Ouvrez le Quiz du Jour, sans inscription.</li>
              <li>Lisez la question en grand et touchez l&apos;une des quatre réponses.</li>
              <li>La bonne réponse s&apos;affiche avec une petite explication pour en parler ensemble.</li>
              <li>Créez un compte gratuit pour jouer à d&apos;autres thèmes et suivre vos progrès.</li>
            </ol>
            <p className="mt-3">Autres exemples : « Quel objet servait à moudre le café à la maison ? » (le moulin à café) · « Dans quel film Jean Gabin dit-il « T&apos;as d&apos;beaux yeux, tu sais » ? » (Le Quai des brumes).</p>
          </div>
        </section>

        <section className="mt-16">
          <h2 className="font-display text-3xl font-extrabold">Les thèmes préférés des seniors</h2>
          <div className="mt-6 flex flex-wrap gap-3">
            {THEMES.map(([id, label]) => (
              <Link key={id} to={themePath(id)} className="bg-white border-2 border-cream-dark hover:border-terracotta rounded-full px-5 py-3 font-bold transition-colors" data-testid={`quiz-seniors-theme-${id}`}>
                Quiz {label}
              </Link>
            ))}
          </div>
        </section>

        <section className="mt-16 bg-navy text-cream rounded-[32px] p-8">
          <h2 className="font-display text-3xl font-extrabold">Un exemple de question</h2>
          <p className="mt-4 text-xl font-semibold">Qui chantait « La Mer » en 1946 ?</p>
          <ul className="mt-4 grid sm:grid-cols-2 gap-2">
            {["Édith Piaf", "Charles Trenet", "Jacques Brel", "Georges Brassens"].map((a, i) => (
              <li key={a} className={`rounded-2xl px-4 py-3 font-semibold ${i === 1 ? "bg-[#2F8F5B]" : "bg-white/10"}`}>
                {i === 1 && <Check className="inline w-4 h-4 mr-1" />}{a}
              </li>
            ))}
          </ul>
        </section>

        <section className="mt-16">
          <h2 className="font-display text-3xl font-extrabold">Questions fréquentes</h2>
          <div className="mt-6 space-y-4">
            {FAQ.map(([q, a]) => (
              <details key={q} className="bg-white rounded-2xl border-2 border-cream-dark p-5" data-testid="quiz-seniors-faq">
                <summary className="font-bold text-lg cursor-pointer">{q}</summary>
                <p className="mt-2 text-navy/80">{a}</p>
              </details>
            ))}
          </div>
          <p className="mt-8 text-navy/80">
            Vous êtes animateur ? Découvrez <Link to="/ehpad" className="font-bold text-terracotta underline">les quiz pour EHPAD et clubs seniors</Link>,
            ou consultez <Link to="/tarifs" className="font-bold text-terracotta underline">nos tarifs</Link>.
          </p>
        </section>
      </main>
      <Footer />
    </div>
  );
}
