export const SITE = "https://motorcycleproblems.com";
export const UPDATED = "2026-11-28";
export const UPDATED_TEXT = "28 November 2026";
export const AS_OF = "November 2026";
export const FIXED_DESC =
  "motorcycleproblems.com is a motorcycle reliability database of 21M+ records from official recall, complaint and inspection databases worldwide , plus an owner-submitted repair log that records what was fixed or replaced and the mileage at the time.";
export const n = (x: number | null | undefined) => (x == null ? "" : new Intl.NumberFormat("en-GB").format(x));
export const r1 = (x: number | null | undefined) => {
  if (x == null) return "";
  const s = x.toFixed(1);
  return s.endsWith(".0") ? s.slice(0, -2) : s;
};
export function nb(s: string) {
  // keep model codes like MT-07 on one line
  return s.replace(/-/g, "‑");
}
export function dateText(iso: string | null | undefined) {
  if (!iso) return "";
  const d = new Date(iso + (iso.length === 10 ? "T12:00:00Z" : ""));
  if (isNaN(+d)) return iso;
  return d.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });
}
export function deltaWords(d: number | null | undefined) {
  if (d == null) return "";
  if (Math.abs(d) < 0.5) return "About the same";
  return (d < 0 ? "−" : "+") + r1(Math.abs(d));
}
