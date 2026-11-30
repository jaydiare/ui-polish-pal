import { useQuery } from "@tanstack/react-query";
import { buildEbaySearchUrl } from "@/lib/vzla-helpers";

interface TalentPlayer { name: string; city: string; debut: number | null; last: number | null; hof: boolean; active: boolean }
interface TalentState { state: string; count: number; active: number; recent: number; topCities: string[]; players: TalentPlayer[] }
interface TalentMap {
  _meta: { total: number; active: number; recent: number };
  states: TalentState[];
  cities: { city: string; state: string; count: number }[];
}

function PlayerLink({ p }: { p: TalentPlayer }) {
  return (
    <a
      href={buildEbaySearchUrl(p.name, "Baseball")}
      target="_blank"
      rel="noopener noreferrer sponsored"
      className="text-vzla-yellow font-semibold no-underline hover:underline"
    >
      {p.name}
    </a>
  );
}

export default function BlogTalentMap() {
  const { data, isLoading, isError } = useQuery({
    queryKey: ["venezuela-talent-map"],
    queryFn: async () => {
      const r = await fetch("/data/venezuela-talent-map.json");
      if (!r.ok) throw new Error("load failed");
      return (await r.json()) as TalentMap;
    },
  });

  if (isLoading) return <p className="text-muted-foreground text-center py-8">Loading talent map…</p>;
  if (isError || !data) return <p className="text-muted-foreground text-center py-8">The talent map could not be loaded.</p>;

  const top = data.states.slice(0, 10);
  const max = top[0]?.count || 1;

  return (
    <div className="max-w-3xl mb-12 space-y-10">
      <section className="glass-panel p-6 rounded-xl" aria-labelledby="tm-states">
        <h2 id="tm-states" className="text-lg font-display font-bold text-flag-gradient mb-4">Top 10 States by MLB Players Produced</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-muted-foreground border-b border-border">
                <th scope="col" className="py-2 pr-2">#</th>
                <th scope="col" className="py-2 pr-2">State</th>
                <th scope="col" className="py-2 pr-2 text-right">MLB players</th>
                <th scope="col" className="py-2 pr-2 text-right">Active 2025+</th>
                <th scope="col" className="py-2 pr-2 text-right">Debuts since 2021</th>
                <th scope="col" className="py-2">Main cities</th>
              </tr>
            </thead>
            <tbody>
              {top.map((s, i) => (
                <tr key={s.state} className="border-b border-border/50 align-top">
                  <td className="py-2 pr-2 text-muted-foreground">{i + 1}</td>
                  <td className="py-2 pr-2 font-semibold text-foreground">
                    {s.state}
                    <div className="h-1.5 mt-1 rounded-full bg-vzla-yellow/80" style={{ width: `${(s.count / max) * 100}%` }} aria-hidden="true" />
                  </td>
                  <td className="py-2 pr-2 text-right tabular-nums">{s.count}</td>
                  <td className="py-2 pr-2 text-right tabular-nums">{s.active}</td>
                  <td className="py-2 pr-2 text-right tabular-nums">{s.recent}</td>
                  <td className="py-2 text-foreground/80">{s.topCities.join(", ")}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="glass-panel p-6 rounded-xl" aria-labelledby="tm-cities">
        <h2 id="tm-cities" className="text-lg font-display font-bold text-flag-gradient mb-4">Top 10 Cities</h2>
        <ol className="grid sm:grid-cols-2 gap-x-6 gap-y-2 text-sm list-none p-0">
          {data.cities.slice(0, 10).map((c, i) => (
            <li key={c.city} className="flex justify-between border-b border-border/50 py-1">
              <span><span className="text-muted-foreground mr-2">{i + 1}.</span><span className="font-semibold text-foreground">{c.city}</span> <span className="text-muted-foreground">({c.state})</span></span>
              <span className="tabular-nums">{c.count}</span>
            </li>
          ))}
        </ol>
      </section>

      <section aria-labelledby="tm-who">
        <h2 id="tm-who" className="text-xl font-display font-bold text-flag-gradient mb-2">Who Are They? Region by Region</h2>
        <p className="text-sm text-muted-foreground mb-6">Tap any name to see that player's cards on eBay.</p>
        <div className="space-y-6">
          {top.map((s) => {
            const notable = s.players.slice(0, 8);
            const active = s.players.filter((p) => p.active);
            return (
              <article key={s.state} className="glass-panel p-6 rounded-xl">
                <h3 className="text-base font-display font-bold text-foreground mb-3">{s.state} · {s.count} players</h3>
                <p className="text-xs uppercase tracking-wide text-muted-foreground mb-2">Longest MLB careers</p>
                <ul className="text-sm leading-7 mb-4 p-0 list-none">
                  {notable.map((p) => (
                    <li key={p.name}>
                      <PlayerLink p={p} />
                      <span className="text-muted-foreground"> · {p.city}{p.debut ? `, ${p.debut}–${p.active ? "present" : p.last}` : ""}{p.hof ? " · Hall of Fame" : ""}</span>
                    </li>
                  ))}
                </ul>
                {active.length > 0 && (
                  <>
                    <p className="text-xs uppercase tracking-wide text-muted-foreground mb-2">Active today ({active.length})</p>
                    <p className="text-sm leading-7">
                      {active.map((p, i) => (
                        <span key={p.name}>{i > 0 && ", "}<PlayerLink p={p} /></span>
                      ))}
                    </p>
                  </>
                )}
              </article>
            );
          })}
        </div>
      </section>
    </div>
  );
}
