import { useState } from "react";
import { Printer } from "lucide-react";

const BRAND = `${process.env.REACT_APP_BACKEND_URL}/api/static/livre_brand`;

function PosterDownload({ defaultName }) {
  const [prenom, setPrenom] = useState(defaultName === "Vous" ? "" : defaultName);
  const href = `${process.env.REACT_APP_BACKEND_URL}/api/livre/affiche.pdf?prenom=${encodeURIComponent(prenom.trim())}`;
  return (
    <div className="mt-6 flex flex-col sm:flex-row sm:items-end gap-3" data-testid="livre-poster">
      <label className="flex flex-col gap-1 text-navy font-semibold">
        Prénom sur la couverture de l&apos;affiche
        <input value={prenom} onChange={(e) => setPrenom(e.target.value)} maxLength={24} placeholder="Jean-Jacques"
          className="bg-white border-2 border-cream-dark rounded-full px-4 py-2.5 min-h-[48px] text-base focus:outline-none focus:border-navy"
          data-testid="livre-poster-name-input" />
      </label>
      <a href={href} download
        className="inline-flex items-center justify-center gap-2 bg-navy text-cream font-bold px-5 py-3 rounded-full hover:bg-navy-dark transition-colors min-h-[48px]"
        data-testid="livre-poster-download">
        <Printer className="w-5 h-5" /> Télécharger l&apos;affiche à imprimer
      </a>
      <p className="text-sm text-navy/70 sm:pb-3">Format A4, pour votre club ou votre résidence.</p>
    </div>
  );
}

const STEPS = [
  { n: 1, title: "Racontez", text: "Par écrit ou à voix haute.", bg: "bg-[#F9CDB8]" },
  { n: 2, title: "Rassemblez", text: "Vos petits et grands moments.", bg: "bg-[#F7DB8A]" },
  { n: 3, title: "Transmettez", text: "Votre histoire à vos proches.", bg: "bg-[#D6E8B8]" },
];

function Persona({ name, quote, img, ring, bubble, testid }) {
  return (
    <figure className="flex flex-col items-center text-center" data-testid={testid}>
      <img src={`${BRAND}/${img}.webp`} alt={`${name}, illustration`} loading="lazy"
        className={`w-36 h-36 lg:w-44 lg:h-44 object-cover rounded-3xl border-4 ${ring} shadow-soft`} />
      <figcaption className="mt-2 font-bold text-navy">{name}</figcaption>
      <p className={`mt-2 ${bubble} rounded-2xl px-4 py-2 text-navy font-semibold text-sm`}>« {quote} »</p>
    </figure>
  );
}

export function LivreBookCover({ name }) {
  return (
    <div className="relative w-52 lg:w-60 aspect-[848/1264] rounded-r-xl rounded-l-md overflow-hidden shadow-[8px_10px_0_rgba(30,58,95,0.25)] border-l-8 border-[#0F2340] -rotate-1 hover:rotate-0 transition-transform duration-500" data-testid="livre-hero-cover">
      <img src={`${BRAND}/cover.webp`} alt="Couverture de votre Livre de Vie" className="absolute inset-0 w-full h-full object-cover" />
      <div className="absolute inset-x-0 top-[9%] text-center px-3">
        <p className="font-display text-[#F6EBD3] text-3xl lg:text-4xl font-extrabold leading-none">Mon livre<br />de vie,</p>
        <p className="mt-3 mx-auto w-fit max-w-full bg-[#9E2F2F] text-[#F7D58B] font-display italic font-extrabold text-xl lg:text-2xl px-4 py-1.5 rounded-md truncate" data-testid="livre-hero-cover-name">
          {name}
        </p>
      </div>
      <p className="absolute inset-x-0 bottom-[3%] text-center font-display italic text-[#F6EBD3] text-sm">Mes souvenirs, notre histoire.</p>
    </div>
  );
}

export function LivreHero({ name }) {
  return (
    <section className="relative overflow-hidden bg-[#FDF3E4] border-2 border-cream-dark rounded-[32px] p-6 sm:p-10 mb-10" data-testid="livre-hero">
      <div className="absolute -right-24 -top-24 w-96 h-96 rounded-full bg-mustard/25" aria-hidden />
      <div className="relative">
        <h2 className="font-display text-3xl sm:text-4xl lg:text-5xl font-extrabold text-navy leading-tight">
          Votre Livre de Vie,<br /><span className="text-terracotta">un trésor à transmettre.</span>
        </h2>
        <p className="mt-3 text-navy/80 text-base sm:text-lg max-w-xl">Vos souvenirs deviennent un livre à partager avec ceux que vous aimez.</p>
        <div className="mt-8 grid grid-cols-2 md:grid-cols-[1fr_auto_1fr] items-center gap-6">
          <Persona name="Suzanne" quote="Je raconte mes souvenirs." img="suzanne" ring="border-[#E9967A]" bubble="bg-[#F9CDB8]/70" testid="livre-hero-suzanne" />
          <div className="col-span-2 md:col-span-1 order-first md:order-none flex justify-center"><LivreBookCover name={name} /></div>
          <Persona name="Pierre" quote="Je les partage en famille." img="pierre" ring="border-[#A9CF8A]" bubble="bg-[#D6E8B8]/80" testid="livre-hero-pierre" />
        </div>
        <ol className="mt-8 grid sm:grid-cols-3 gap-4" data-testid="livre-hero-steps">
          {STEPS.map((s) => (
            <li key={s.n} className={`${s.bg} rounded-2xl p-5`} data-testid={`livre-hero-step-${s.n}`}>
              <p className="flex items-center gap-2 font-bold text-navy text-lg">
                <span className="w-7 h-7 rounded-full bg-navy text-cream text-sm grid place-items-center">{s.n}</span>{s.title}
              </p>
              <p className="mt-2 text-navy/85">{s.text}</p>
            </li>
          ))}
        </ol>
        <PosterDownload defaultName={name} />
      </div>
    </section>
  );
}
