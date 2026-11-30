/** Calendrier de l'Avent : un défi par jour (1 → 24 décembre) et une petite surprise « Le saviez-vous ? ». */
export const ADVENT_ORDER = [7, 15, 2, 19, 11, 4, 22, 9, 17, 1, 13, 6, 3, 24, 20, 14, 21, 10, 5, 18, 12, 16, 8, 23];

export const ADVENT_DAYS = {
  1: { q: "Qui chantait « Petit Papa Noël » dès 1946 ?", a: ["Tino Rossi", "Charles Trenet", "Luis Mariano", "Yves Montand"], good: 0, fact: "C'est l'un des disques les plus vendus de l'histoire en France. On l'entend encore à chaque réveillon !" },
  2: { q: "Dans quelle ville se tient le « Christkindelsmärik » ?", a: ["Colmar", "Strasbourg", "Metz", "Mulhouse"], good: 1, fact: "Le marché de Noël de Strasbourg existe depuis 1570 : c'est l'un des plus anciens d'Europe." },
  3: { q: "Quel dessert de Noël a la forme d'un morceau de bois ?", a: ["Le kouglof", "La galette", "La bûche", "Le far"], good: 2, fact: "Elle rappelle la vraie bûche que l'on faisait brûler dans la cheminée pendant la veillée." },
  4: { q: "Combien de desserts compte la tradition provençale ?", a: ["7", "10", "12", "13"], good: 3, fact: "Les 13 desserts représentent le Christ et les 12 apôtres : nougats, dattes, mendiants, pompe à l'huile…" },
  5: { q: "En quelle année a eu lieu le premier Téléthon en France ?", a: ["1980", "1987", "1992", "1995"], good: 1, fact: "Le Téléthon a lieu chaque année début décembre. Et vous, vous souvenez-vous de vos premiers dons ?" },
  6: { q: "Le 6 décembre, quel saint gâte les enfants dans l'Est ?", a: ["Saint Martin", "Saint Éloi", "Saint Nicolas", "Saint Jean"], good: 2, fact: "Il arrive avec son âne… et le Père Fouettard pour les enfants pas sages !" },
  7: { q: "En quelle année est sorti « Le Père Noël est une ordure » ?", a: ["1975", "1979", "1982", "1988"], good: 2, fact: "Le film de la troupe du Splendid est devenu un classique des fêtes à la télévision." },
  8: { q: "Quel arbre décore-t-on traditionnellement à Noël ?", a: ["Le chêne", "Le sapin", "Le bouleau", "Le houx"], good: 1, fact: "La plus ancienne trace écrite d'un sapin de Noël date de 1521, à Sélestat, en Alsace." },
  9: { q: "Sous quelle plante s'embrasse-t-on pour les fêtes ?", a: ["Le gui", "Le houx", "Le lierre", "Le laurier"], good: 0, fact: "Le gui porte bonheur. On dit « Au gui l'an neuf ! »" },
  10: { q: "Quel jouet de construction est né au Danemark en 1932 ?", a: ["Meccano", "Lego", "Kapla", "Playmobil"], good: 1, fact: "Son nom vient du danois « leg godt » : « joue bien »." },
  11: { q: "En quelle année sont nés les Playmobil ?", a: ["1960", "1968", "1974", "1985"], good: 2, fact: "Les premiers personnages étaient des chevaliers, des Indiens et des ouvriers de chantier." },
  12: { q: "« Vive le vent » est l'adaptation de quelle chanson ?", a: ["White Christmas", "Jingle Bells", "Douce nuit", "Let It Snow"], good: 1, fact: "Jingle Bells a d'abord été écrite… pour fêter Thanksgiving, aux États-Unis !" },
  13: { q: "Qui a rendu célèbre « White Christmas » ?", a: ["Frank Sinatra", "Elvis Presley", "Bing Crosby", "Dean Martin"], good: 2, fact: "Sa version de 1942 est l'un des disques les plus vendus au monde." },
  14: { q: "Comment s'appelle le renne au nez rouge ?", a: ["Comète", "Rudolph", "Tonnerre", "Éclair"], good: 1, fact: "Son nez qui brille guide le traîneau du Père Noël dans le brouillard." },
  15: { q: "Dans quelle ville se trouve le village officiel du Père Noël ?", a: ["Oslo", "Reykjavik", "Rovaniemi", "Stockholm"], good: 2, fact: "Rovaniemi, en Laponie finlandaise, est sur le cercle polaire arctique." },
  16: { q: "Le calisson est une spécialité de quelle ville ?", a: ["Aix-en-Provence", "Nice", "Montélimar", "Nancy"], good: 0, fact: "Il est fait de melon confit et d'amandes, sous un glaçage blanc." },
  17: { q: "De quelle ville vient le célèbre nougat ?", a: ["Lyon", "Nancy", "Nice", "Montélimar"], good: 3, fact: "Il y a le nougat blanc et le nougat noir : les deux font partie des 13 desserts !" },
  18: { q: "Dans quelle bande dessinée vit le village d'irréductibles Gaulois ?", a: ["Lucky Luke", "Astérix", "Iznogoud", "Tintin"], good: 1, fact: "Les albums d'Astérix ont été traduits en plus de 100 langues." },
  19: { q: "Comment appelle-t-on la messe de la nuit de Noël ?", a: ["Les vêpres", "La messe de minuit", "Les matines", "Les laudes"], good: 1, fact: "Au retour, on partageait souvent le premier repas du réveillon." },
  20: { q: "Quel conte d'Andersen se passe un soir de Saint-Sylvestre ?", a: ["La Petite Sirène", "La Reine des neiges", "La Petite Fille aux allumettes", "Le Vilain Petit Canard"], good: 2, fact: "Hans Christian Andersen l'a publié en 1845." },
  21: { q: "Qui a composé le ballet « Casse-Noisette » ?", a: ["Mozart", "Tchaïkovski", "Bizet", "Ravel"], good: 1, fact: "Créé en 1892 à Saint-Pétersbourg, il est joué partout dans le monde à Noël." },
  22: { q: "Dans « Maman, j'ai raté l'avion », comment s'appelle le garçon ?", a: ["Tommy", "Steven", "Kevin", "Brian"], good: 2, fact: "Le film de 1990 repasse à la télévision presque chaque année pendant les fêtes." },
  23: { q: "Que dépose-t-on devant la cheminée la veille de Noël ?", a: ["Ses souliers", "Une bougie", "Une clé", "Un bouquet"], good: 0, fact: "Autrefois, on y trouvait le matin une orange et quelques papillotes : un vrai trésor !" },
  24: { q: "Combien de rennes tirent le traîneau, sans compter Rudolph ?", a: ["6", "8", "10", "12"], good: 1, fact: "Joyeux Noël ! Et si vous offriez une année de souvenirs à partager ?", gift: true },
};

/** Jour de décembre à Paris (0 avant le 1er décembre, 25 après Noël jusqu'au 31). */
export function adventToday(now = new Date()) {
  const [y, m, d] = new Intl.DateTimeFormat("fr-CA", { timeZone: "Europe/Paris" }).format(now).split("-").map(Number);
  if (y !== 2026 || m < 12) return y > 2026 ? 25 : 0;
  return Math.min(d, 25);
}
