// Extra links so every indexable model is linked from at least two other indexable pages.
// Worked out at build time from the model data; it adds links only and changes no figures.
import models from "../data/models.json";
import brands from "../data/brands.json";
import types from "../data/types.json";
import { override } from "./overrides";

const NEED = 2;       // indexable pages that should link to each model
const PER_PAGE = 2;   // most extra links one page can carry
// Models with no type or engine size in the data: the pages that should link to them.
const BY_HAND: Record<string, string[]> = {
  "/niu/nqi/": ["/vmoto/cpa/", "/zero/fx/"],                                   // electric
  "/vmoto/cpa/": ["/niu/nqi/", "/zero/fxs/"],                                  // electric
  "/polaris/victory-unspecified/": ["/victory/hammer/", "/victory/vegas/"],    // Polaris built Victory
};
const all = models as any[];
const open = all.filter((m) => !m.noindex);
const inlinks = new Map<string, Set<string>>(open.map((m) => [m.url, new Set<string>()]));
const add = (to: string, from: string) => inlinks.get(to)?.add(from);
for (const m of open) if (!override(m.url)) for (const s of m.siblings) add(s.url, m.url);
for (const x of [...(brands as any[]), ...(types as any[])]) if (!x.noindex) for (const m of [...x.models, ...(x.mixed ?? [])]) add(m.url, x.url);

const score = (a: any, b: any) => {
  let s = a.brandSlug === b.brandSlug ? 4 : 0;
  if (a.types.some((t: string) => b.types.includes(t))) s += 3;
  if (a.cc && b.cc) { const d = Math.abs(a.cc - b.cc) / Math.max(a.cc, b.cc); s += d < 0.05 ? 3 : d < 0.15 ? 2 : d < 0.3 ? 1 : 0; }
  return s;
};
const extra = new Map<string, { url: string; name: string; score: number | null }[]>();
for (const m of open) {
  const have = inlinks.get(m.url)!;
  if (have.size >= NEED) continue;
  const hand = BY_HAND[m.url];
  const donors = open
    .filter((d) => (!hand || hand.includes(d.url)) && d !== m && !have.has(d.url) && !override(d.url) && (extra.get(d.url)?.length ?? 0) < PER_PAGE && d.copy.sections.some((s: any) => s.kind === "verdict"))
    .map((d) => ({ d, s: score(m, d) })).filter((x) => hand || x.s >= 3)
    .sort((x, y) => y.s - x.s || x.d.url.localeCompare(y.d.url));
  for (const { d } of donors.slice(0, NEED - have.size)) {
    extra.set(d.url, [...(extra.get(d.url) ?? []), { url: m.url, name: m.name, score: m.score?.v ?? null }]);
    have.add(d.url);
  }
}
export const alsoCompare = (url: string) => extra.get(url) ?? [];
