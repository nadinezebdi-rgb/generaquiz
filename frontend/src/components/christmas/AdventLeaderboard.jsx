import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Trophy } from "lucide-react";
import { toast } from "sonner";
import { api, formatError } from "@/lib/api";
import { useAuth } from "@/contexts/AuthContext";

function WinnersVisuals() {
  const save = async (format) => {
    try {
      const { data } = await api.get(`/advent/admin/gagnants.png?format=${format}`, { responseType: "blob" });
      const url = URL.createObjectURL(data);
      Object.assign(document.createElement("a"), { href: url, download: `gagnants-avent-${format}.png` }).click();
      URL.revokeObjectURL(url);
    } catch (e) {
      toast.error(formatError(e?.response?.data?.detail) || "Visuel indisponible");
    }
  };
  return (
    <div className="mt-3 flex flex-wrap gap-2" data-testid="advent-admin-visuals">
      {[["carre", "Visuel carré"], ["story", "Visuel story"]].map(([f, label]) => (
        <button key={f} type="button" onClick={() => save(f)} data-testid={`advent-admin-visual-${f}`}
          className="bg-navy text-cream text-sm font-bold px-4 py-2 rounded-full hover:opacity-90">{label} des gagnants</button>
      ))}
    </div>
  );
}

const MEDALS = ["bg-[#F2C46D] text-[#5A1F1F]", "bg-[#D7DCE3] text-navy", "bg-[#D9A27A] text-[#4A2412]"];

export function AdventLeaderboard({ version }) {
  const [board, setBoard] = useState(null);
  const { user } = useAuth();
  useEffect(() => { api.get("/advent/leaderboard").then((r) => setBoard(r.data)).catch(() => {}); }, [version]);
  if (!board) return null;
  const done = board.winners.length > 0;
  const rows = done ? board.winners : board.top;
  return (
    <div className="mt-6 rounded-[24px] bg-cream text-navy p-5" data-testid="advent-leaderboard">
      <h3 className="font-display text-xl font-extrabold flex items-center gap-2">
        <Trophy className="w-5 h-5 text-terracotta" /> {done ? "Les gagnants de l'Avent" : "Le palmarès des familles"}
      </h3>
      <p className="text-sm text-navy/75 mt-1" data-testid="advent-prizes">
        À gagner : 1 carte cadeau Famille 12 mois pour la 1re famille, 1 carte Solo 12 mois pour la 2e et la 3e. Tirage au sort entre ex æquo le 24 décembre à 21 h.
      </p>
      {rows.length === 0 ? (
        <p className="mt-3 font-semibold" data-testid="advent-leaderboard-empty">Aucune famille classée pour l&apos;instant : soyez la première !</p>
      ) : (
        <ol className="mt-3 space-y-1.5">
          {rows.map((r) => (
            <li key={r.rank} className="flex items-center gap-3" data-testid={`advent-rank-${r.rank}`}>
              <span className={`w-7 h-7 rounded-full grid place-items-center text-sm font-extrabold ${MEDALS[r.rank - 1] || "bg-white"}`}>{r.rank}</span>
              <span className="flex-1 font-semibold truncate">{r.family}</span>
              <span className="font-bold">{r.points} pt{r.points > 1 ? "s" : ""}</span>
              {r.prize && <span className="text-xs font-bold text-terracotta">{r.prize}</span>}
            </li>
          ))}
        </ol>
      )}
      {board.me && !done && (
        <p className="mt-3 text-sm font-bold" data-testid="advent-my-rank">
          {board.me.rank ? `Votre famille : ${board.me.rank}e sur ${board.families} (${board.me.points} pt${board.me.points > 1 ? "s" : ""})` : "Votre famille n'a pas encore de point."}
        </p>
      )}
      {done && ["admin", "superadmin"].includes(user?.role) && <WinnersVisuals />}
      <Link to="/reglement-avent" className="mt-3 inline-block text-sm underline text-navy/80" data-testid="advent-rules-link">Règlement du jeu</Link>
    </div>
  );
}
