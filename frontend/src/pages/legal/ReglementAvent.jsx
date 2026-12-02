import LegalLayout from "@/components/LegalLayout";

const H2 = ({ children }) => <h2 className="font-display text-2xl font-bold text-navy mt-6 mb-3">{children}</h2>;

export default function ReglementAvent() {
  return (
    <LegalLayout title="Règlement du calendrier de l'Avent 2026" lastUpdated="30 novembre 2026" testId="reglement-avent-page">
      <section>
        <H2>1. Organisateur</H2>
        <p>Le jeu « Le grand calendrier de l&apos;Avent » est organisé par GénéraQuiz (generaquiz.fr), joignable à
          <a href="mailto:contact.generaquiz@gmail.com" className="text-terracotta underline ml-1">contact.generaquiz@gmail.com</a>.</p>
      </section>
      <section>
        <H2>2. Durée</H2>
        <p>Du 1er décembre 2026 à 0 h au 24 décembre 2026 à 23 h 59 (heure de Paris).</p>
      </section>
      <section>
        <H2>3. Participation gratuite</H2>
        <p>Le jeu est gratuit et sans obligation d&apos;achat. Il est ouvert à toute personne disposant d&apos;un compte GénéraQuiz, y compris un compte gratuit.
          Les comptes de l&apos;équipe GénéraQuiz ne peuvent pas gagner.</p>
      </section>
      <section>
        <H2>4. Déroulement et points</H2>
        <ul className="list-disc pl-6 space-y-2">
          <li>Chaque jour, une case s&apos;ouvre avec une question à 4 réponses. Une seule réponse par compte et par jour.</li>
          <li>Une bonne réponse donnée le jour même rapporte 1 point. Les cases des jours passés ne rapportent plus de points.</li>
          <li>Les points de tous les membres d&apos;un même espace famille (le bénéficiaire et ses proches) sont additionnés. Un compte sans espace famille forme sa propre famille.</li>
        </ul>
      </section>
      <section>
        <H2>5. Gagnants et lots</H2>
        <ul className="list-disc pl-6 space-y-2">
          <li>Le classement est arrêté le 24 décembre 2026 à 21 h. En cas d&apos;égalité, les familles ex æquo sont départagées par tirage au sort automatique.</li>
          <li>1re famille : une carte cadeau Famille 12 mois (valeur 79 €). 2e et 3e familles : une carte cadeau Solo 12 mois (valeur 49 € chacune).</li>
          <li>Le code est envoyé par e-mail au titulaire de l&apos;espace famille. Il n&apos;est ni échangeable ni remboursable en argent.</li>
        </ul>
      </section>
      <section>
        <H2>6. Données personnelles</H2>
        <p>Seuls le prénom et l&apos;initiale du nom du titulaire de l&apos;espace famille apparaissent dans le palmarès. Les réponses servent uniquement au classement.</p>
      </section>
      <section>
        <H2>7. Fraude</H2>
        <p>Toute tentative de fraude (comptes multiples créés pour cumuler des points, automatisation…) entraîne l&apos;exclusion du jeu.</p>
      </section>
    </LegalLayout>
  );
}
