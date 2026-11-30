// One linked JSON-LD graph per page. Templates describe their own page; the shared nodes live here.
// Never add AggregateRating or Review for the reliability score: it is our own figure, not user ratings.
import { SITE, PUBLISHED, UPDATED, FIXED_DESC } from "./fmt";
import { plain } from "./md";
import brandLinks from "./brandLinks.json";

export const abs = (path: string) => SITE + path;
export const ref = (path: string, hash = "") => ({ "@id": SITE + path + hash });
export const ORG = ref("/", "#org");
export const WEBSITE = ref("/", "#website");
export const MARC = ref("/about/", "#marc");
export const DATASET = ref("/about/methodology/", "#dataset");
export const ogImage = SITE + "/og.png";

const shared = [
  { "@type": "WebSite", ...WEBSITE, name: "motorcycleproblems.org", url: SITE + "/", description: FIXED_DESC, inLanguage: "en", publisher: ORG },
  { "@type": "Organization", ...ORG, name: "motorcycleproblems.org", url: SITE + "/", logo: SITE + "/favicon.svg",
    description: "An independent motorcycle reliability database. Not linked to any maker, dealer or insurer.",
    contactPoint: { "@type": "ContactPoint", contactType: "customer support", url: SITE + "/contact/" } },
  { "@type": "Person", ...MARC, name: "Marc", url: SITE + "/about/", worksFor: ORG,
    description: "Runs motorcycleproblems.org, an independent motorcycle reliability database.",
    knowsAbout: ["Motorcycle reliability", "Motorcycle recalls", "Roadworthiness inspections"] },
];

// Google wants a time and time zone with every date
export const stamp = (day: string) => `${day}T00:00:00+00:00`;

// A plain Thing on purpose. Google reads Motorcycle, Vehicle and Product as products and
// reports an error unless they have offers, reviews or ratings, which this site doesn't have.
export const bikeNode = (path: string, name: string) => ({ "@type": "Thing", ...ref(path, "#bike"), name, url: abs(path) });

export const brandNode = (slug: string, name: string) => {
  const sameAs = (brandLinks as Record<string, string[]>)[slug];
  return { "@type": "Brand", ...ref(`/${slug}/`, "#brand"), name, url: abs(`/${slug}/`), ...(sameAs ? { sameAs } : {}) };
};

/** An ItemList whose count always equals the items it lists. */
export const listNode = (path: string, name: string, items: { url: string; name: string }[], ranked = false) => ({
  "@type": "ItemList", ...ref(path, "#list"), name, numberOfItems: items.length,
  ...(ranked ? { itemListOrder: "https://schema.org/ItemListOrderDescending" } : {}),
  itemListElement: items.map((x, i) => ({ "@type": "ListItem", position: i + 1, url: abs(x.url), name: x.name })),
});

export const articleNode = (path: string, type: string, headline: string, description: string, extra: object = {}, published = PUBLISHED) => ({
  "@type": type, ...ref(path, "#article"), headline, description, datePublished: stamp(published), dateModified: stamp(UPDATED),
  isPartOf: ref(path), mainEntityOfPage: ref(path), author: MARC, publisher: ORG, image: ogImage, inLanguage: "en", ...extra,
});

export interface PageSchema {
  type?: string;
  crumbs?: [string, string][];
  faqs?: { q: string; a: string }[];
  about?: object;
  mainEntity?: object;
  nodes?: object[];
  published?: string;   // for pages added after launch
}

export function buildGraph(path: string, title: string, description: string, p: PageSchema) {
  const crumbs = p.crumbs ? [["Home", "/"], ...p.crumbs] : [];
  return {
    "@context": "https://schema.org",
    "@graph": [
      { "@type": p.type ?? "WebPage", ...ref(path), url: abs(path), name: title, description, inLanguage: "en",
        isPartOf: WEBSITE, publisher: ORG, datePublished: stamp(p.published ?? PUBLISHED), dateModified: stamp(UPDATED),
        ...(crumbs.length ? { breadcrumb: ref(path, "#breadcrumb") } : {}),
        ...(p.about ? { about: p.about } : {}), ...(p.mainEntity ? { mainEntity: p.mainEntity } : {}) },
      ...(p.nodes ?? []),
      ...(crumbs.length ? [{ "@type": "BreadcrumbList", ...ref(path, "#breadcrumb"),
        itemListElement: crumbs.map(([name, url], i) => ({ "@type": "ListItem", position: i + 1, name, item: abs(url) })) }] : []),
      ...(p.faqs?.length ? [{ "@type": "FAQPage", ...ref(path, "#faq"), isPartOf: ref(path),
        mainEntity: p.faqs.map((f) => ({ "@type": "Question", name: f.q, acceptedAnswer: { "@type": "Answer", text: plain(f.a) } })) }] : []),
      ...shared,
    ],
  };
}
