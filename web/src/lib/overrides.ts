// Pages whose body the owner edited by hand. The file holds the page's <div class="doc"> block.
const files = import.meta.glob("../overrides/*.html", { query: "?raw", import: "default", eager: true }) as Record<string, string>;
const strip = (s: string) => s.replace(/<[^>]+>/g, "").replace(/&amp;/g, "&").replace(/\s+/g, " ").trim();
export function override(url: string) {
  const key = "../overrides/" + url.replace(/^\/|\/$/g, "").replace(/\//g, "-") + ".html";
  const html = files[key];
  if (!html) return null;
  const faqs = [...html.matchAll(/<details[^>]*><summary><h3>([\s\S]*?)<\/h3><\/summary><p>([\s\S]*?)<\/p><\/details>/g)].map((x) => ({ q: strip(x[1]), a: strip(x[2]) }));
  return { html, faqs };
}
