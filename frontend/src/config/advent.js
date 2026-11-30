/** Calendrier de l'Avent : ordre des cases (les défis et réponses sont servis par /api/advent/state). */
export const ADVENT_ORDER = [7, 15, 2, 19, 11, 4, 22, 9, 17, 1, 13, 6, 3, 24, 20, 14, 21, 10, 5, 18, 12, 16, 8, 23];

/** Jour de décembre à Paris (0 avant le 1er décembre, 25 après Noël jusqu'au 31). */
export function adventToday(now = new Date()) {
  const [y, m, d] = new Intl.DateTimeFormat("fr-CA", { timeZone: "Europe/Paris" }).format(now).split("-").map(Number);
  if (y !== 2026 || m < 12) return y > 2026 ? 25 : 0;
  return Math.min(d, 25);
}
