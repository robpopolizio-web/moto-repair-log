// Reliability score helpers shared by the Astro pages and the homepage (which builds HTML strings).
import { esc } from "./md";
import { n } from "./fmt";

export interface RankRow { name: string; url: string; score: number | null; conf?: string | null; own?: boolean; classic?: boolean; tests?: number; s?: string; types?: string[] }

export const METHOD_URL = "/about/methodology/#score";

const axisHtml = `<div class="sr-axis" aria-hidden="true"><span></span><span></span><span class="sr-ticks"><em style="left:0" data-l="0"></em><em style="left:50%" data-l="50 = average"></em><em style="left:100%" data-l="100"></em></span><span></span></div>`;

export const confText = (c?: string | null) => (c === "high" ? "High confidence" : c === "medium" ? "Medium confidence" : "Low confidence");

/** Ranked meter list: rank, name, bar, score. Rows without a score of their own are left out (they are listed in the tables). */
export function rankHtml(rows: RankRow[], opts: { label: string; limit?: number; unit: string; ends?: [number, number]; restNote?: string }): string {
  const ranked = rows.filter((r) => r.score != null && r.own !== false).sort((a, b) => (b.score as number) - (a.score as number) || (b.tests ?? 0) - (a.tests ?? 0));
  const limit = opts.limit ?? 15;
  const li = (r: RankRow, i: number) => {
    const lo = r.conf === "low";
    const tip = `${r.score} out of 100 · ${confText(r.conf)}${r.tests ? ` · ${n(r.tests)} inspections` : ""}${r.classic ? " · Classic" : ""}`;
    return `<li${r.s != null ? ` data-s="${esc(r.s)}" data-types="${esc((r.types ?? []).join(" "))}"` : ""}><a class="sr-row" href="${esc(r.url)}" data-tip="${esc(tip)}">`
      + `<span class="sr-no">${i + 1}</span>`
      + `<span class="sr-name">${esc(r.name)}${r.classic ? ` <span class="sr-tag">Classic</span>` : ""}</span>`
      + `<span class="sr-track" aria-hidden="true"><i class="${lo ? "lo" : ""}" style="--v:${r.score}%"></i></span>`
      + `<b class="sr-v">${r.score}</b>`
      + `<span class="vh">, ${confText(r.conf).toLowerCase()}</span></a></li>`;
  };
  if (opts.ends && ranked.length > opts.ends[0] + opts.ends[1] + 2) {
    const [top, bottom] = opts.ends, from = ranked.length - bottom;
    const gap = `<p class="sr-gap">${ranked.length - top - bottom} more ${esc(opts.unit)} in between${opts.restNote ? `: ${esc(opts.restNote)}` : ""}</p>`;
    return `<div class="srank-wrap">${axisHtml}<ol class="srank" aria-label="${esc(opts.label)}: best ${top}">${ranked.slice(0, top).map(li).join("")}</ol>${gap}`
      + `<ol class="srank" start="${from + 1}" aria-label="${esc(opts.label)}: lowest ${bottom}">${ranked.slice(from).map((r, i) => li(r, i + from)).join("")}</ol></div>`;
  }
  const head = ranked.slice(0, limit).map(li).join("");
  const rest = ranked.slice(limit).map((r, i) => li(r, i + limit)).join("");
  return `<div class="srank-wrap">${axisHtml}<ol class="srank" aria-label="${esc(opts.label)}">${head}</ol>`
    + (rest ? `<details class="sr-more"><summary>Show all ${ranked.length} ${esc(opts.unit)}</summary><ol class="srank" start="${limit + 1}">${rest}</ol></details>` : "")
    + `</div>`;
}

export const rankedCount = (rows: RankRow[]) => rows.filter((r) => r.score != null && r.own !== false).length;

/** The rows rankHtml actually draws (all of them, or the best and worst in "ends" mode). */
export function shownRows(rows: RankRow[], ends?: [number, number]): RankRow[] {
  const ranked = rows.filter((r) => r.score != null && r.own !== false).sort((a, b) => (b.score as number) - (a.score as number) || (b.tests ?? 0) - (a.tests ?? 0));
  if (ends && ranked.length > ends[0] + ends[1] + 2) return [...ranked.slice(0, ends[0]), ...ranked.slice(ranked.length - ends[1])];
  return ranked;
}
