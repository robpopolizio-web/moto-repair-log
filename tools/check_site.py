"""Checks the built site (web/dist/client) against the SEO and uniqueness rules.

Usage: python3 tools/check_site.py web/dist/client
- Uniqueness: visible <main> text as 5-word shingles; for each indexable page, the share of its
  shingles found on its most similar indexable page (same brand, same type, plus a random sample).
  Rule: at least 40-50% unique, so overlap must stay under 0.5.
- SEO: title < 60 chars, description < 160, unique titles and descriptions, one H1, no skipped
  heading levels, canonical, OG title/description/image/type, JSON-LD parses, FAQPage matches the
  visible FAQ, at least 4 FAQs, 3+ internal links in the body, alt text on every <img>.
Writes web/src/data/dupes.json: thinner page of each over-limit pair, to be set noindex.
"""
import json, os, random, re, sys, html as H
from collections import defaultdict
from html.parser import HTMLParser

ROOT = sys.argv[1] if len(sys.argv) > 1 else "web/dist/client"
LIMIT = 0.5


class P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_main = 0; self.skip = 0; self.text = []; self.heads = []; self.links = []; self.imgs = []
        self.meta = {}; self.title = ""; self._t = False; self.ld = []; self._ld = False; self.canon = None
        self.faq_q = []; self._sum = False; self._buf = []; self.robots = ""
    def handle_starttag(self, tag, a):
        a = dict(a)
        if tag == "main": self.in_main += 1
        if tag in ("script", "style", "nav", "svg"): self.skip += 1
        if tag == "script" and a.get("type") == "application/ld+json": self._ld = True; self._buf = []
        if tag == "title" and not self.skip and not self.title: self._t = True
        if tag == "meta":
            k = a.get("property") or a.get("name")
            if k: self.meta[k] = a.get("content", "")
            if a.get("name") == "robots": self.robots = a.get("content", "")
        if tag == "link" and a.get("rel") == "canonical": self.canon = a.get("href")
        if re.fullmatch(r"h[1-6]", tag): self.heads.append(int(tag[1]))
        if tag == "a" and self.in_main and a.get("href", "").startswith("/"): self.links.append(a["href"])
        if tag == "img": self.imgs.append(a.get("alt"))
        if tag == "details": self._dstack = getattr(self, "_dstack", []) + ["sr-more" in (a.get("class") or "")]
        if tag == "summary" and not any(getattr(self, "_dstack", [])): self._sum = True; self._buf = []
    def handle_endtag(self, tag):
        if tag == "main": self.in_main -= 1
        if tag in ("script", "style", "nav", "svg"): self.skip = max(0, self.skip - 1)
        if tag == "script" and self._ld:
            self._ld = False
            try: self.ld.append(json.loads("".join(self._buf)))
            except Exception as e: self.ld.append({"_error": str(e)})
        if tag == "title": self._t = False
        if tag == "details" and getattr(self, "_dstack", []): self._dstack.pop()
        if tag == "summary" and self._sum: self._sum = False; self.faq_q.append(" ".join("".join(self._buf).split()))
    def handle_data(self, d):
        if self._ld or self._sum: self._buf.append(d)
        if self._t: self.title += d
        if self.in_main and not self.skip: self.text.append(d)


def shingles(text):
    w = re.findall(r"[a-z0-9]+(?:[.,'][a-z0-9]+)*", text.lower())
    return {" ".join(w[i:i + 5]) for i in range(len(w) - 4)}


pages = {}
for dp, _, fs in os.walk(ROOT):
    for f in fs:
        if f == "index.html":
            path = "/" + os.path.relpath(dp, ROOT).replace(os.sep, "/") + "/"
            path = path.replace("/./", "/")
            if path.startswith("/log/"): continue
            p = P(); p.feed(open(os.path.join(dp, f), encoding="utf-8").read())
            pages[path] = p
print(len(pages), "pages")

issues = defaultdict(list)
titles = defaultdict(list); descs = defaultdict(list)
for path, p in pages.items():
    t = H.unescape(p.title.strip()); d = p.meta.get("description", "")
    titles[t].append(path); descs[d].append(path)
    # model pages follow the owner's title templates (brand and model within the first 40 characters,
    # longer overall); every other page keeps the 60-character limit
    # brand pages follow the owner's template too: "Are X Motorcycles Reliable? What N ... Say & Common Problems|Issues"
    is_model = path.count("/") == 3 and not path.startswith(("/types/", "/blog/", "/about/", "/compare/", "/problems/", "/most-reliable-"))
    is_brand = t.startswith("Are ") and path.count("/") == 2
    if is_model:
        nm = t[7:].split(" Reliable?")[0] if t.startswith("Is the ") else t.split(" Common Problems")[0]
        if t.find(nm) + len(nm) > 40 and len(nm) <= 40: issues["model name past 40 characters in title"].append((path, t))
    elif is_brand:
        if not re.fullmatch(r"Are .+ (Motorcycles|Scooters) Reliable\? What (The|[\d,]+( Owner)?) (Records|Reports) Say & Common (Problems|Issues)", t):
            issues["brand title doesn't match the template"].append((path, t))
    elif len(t) > 60: issues["title over 60"].append((path, len(t)))
    if not d or len(d) > 160: issues["description missing or over 160"].append((path, len(d)))
    if p.heads.count(1) != 1: issues["H1 count not 1"].append((path, p.heads.count(1)))
    prev = 0
    for lvl in p.heads:
        if prev and lvl > prev + 1: issues["skipped heading level"].append((path, prev, lvl)); break
        prev = lvl
    if not p.canon and path != "/404/": issues["no canonical"].append(path)
    for k in ("og:title", "og:description", "og:image", "og:type"):
        if not p.meta.get(k): issues["missing " + k].append(path)
    if any("_error" in j for j in p.ld): issues["bad JSON-LD"].append(path)
    faq = [j for d in p.ld for j in d.get("@graph", [d]) if j.get("@type") == "FAQPage"]
    if path != "/404/":
        if not faq: issues["no FAQPage schema"].append(path)
        else:
            qs = [q["name"] for q in faq[0]["mainEntity"]]
            if len(qs) < 4: issues["fewer than 4 FAQs"].append((path, len(qs)))
            if [" ".join(x.split()) for x in qs] != p.faq_q[-len(qs):]: issues["FAQ schema differs from page"].append(path)
            for q in faq[0]["mainEntity"]:
                sents = len(re.findall(r"[.!?](\s|$)", q["acceptedAnswer"]["text"]))
                if sents < 3: issues["FAQ answer under 3 sentences"].append((path, q["name"][:60], sents))
    internal = {l.split("#")[0] for l in p.links if l.split("#")[0] not in ("/", path)}
    if path != "/404/" and len(internal) < 3: issues["fewer than 3 internal links"].append((path, len(internal)))
    if any(a is None for a in p.imgs): issues["img without alt"].append(path)
    if "—" in "".join(p.text) or "—" in t or "—" in d: issues["em dash"].append(path)
for t, ps in titles.items():
    if len(ps) > 1: issues["duplicate title"].append((t, ps[:3]))
for d, ps in descs.items():
    if len(ps) > 1: issues["duplicate description"].append((d[:60], ps[:3]))

# every outside site a page links to is in the Methodology page's source list (recall notices and Reddit comments
# count by their organisation; the privacy page only links to service providers' policies)
def org(u):
    h = re.sub(r"^https?://(www\.)?", "", u).split("/")[0]
    return next((o for o in ("nhtsa", "mlit.go.jp", "tc.gc.ca", "ec.europa.eu", "reddit.com") if o in h), h)
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "web", "src", "lib", "sources.ts")).read()
listed = {org(u) for u in re.findall(r'"(https?://[^"]+)"', _src)} | {"tc.gc.ca", "nationalarchives.gov.uk", "creativecommons.org"}
for dp, _, fs in os.walk(ROOT):
    path = dp[len(ROOT.rstrip("/")):] + "/"
    if "index.html" in fs and path not in ("/privacy/", "/log/"):
        for u in re.findall(r'<a [^>]*?href="(https?://[^"]+)"', open(os.path.join(dp, "index.html"), encoding="utf-8").read()):
            if "motorcycleproblems.org" not in u and org(u) not in listed: issues["source missing from the Methodology list"].append((path, u))

# FAQ questions reused across pages
qmap = defaultdict(list)
for path, p in pages.items():
    for q in p.faq_q: qmap[q].append(path)
for q, ps in qmap.items():
    if len(ps) > 1: issues["FAQ question reused"].append((q[:70], ps[:3]))

# ---------- uniqueness
ALL = "--all" in sys.argv
idx = {path: p for path, p in pages.items() if (ALL or "noindex" not in p.robots) and path != "/404/"}
S = {path: shingles(" ".join(p.text)) for path, p in idx.items()}
groups = defaultdict(list)
for path in S:
    parts = path.strip("/").split("/")
    groups[parts[0]].append(path)
    if len(parts) == 1: groups["top level"].append(path)      # brand pages are checked against each other too
random.seed(7)
allp = list(S)
worst = []
for path, a in S.items():
    if not a: continue
    seg = path.strip("/").split("/")
    cands = set(groups[seg[0]]) | set(random.sample(allp, min(60, len(allp))))
    if len(seg) == 1: cands |= set(groups["top level"])
    best, other = 0.0, None
    for o in cands:
        if o == path or not S[o]: continue
        c = len(a & S[o]) / len(a)
        if c > best: best, other = c, o
    worst.append((round(best, 3), path, other, len(a)))
worst.sort(reverse=True)
over = [w for w in worst if w[0] >= LIMIT]
print("\nUNIQUENESS: median overlap with nearest page", sorted(w[0] for w in worst)[len(worst) // 2])
print("pages with 50%+ overlap:", len(over))
for w in over[:25]: print("  ", w)

print("\nSEO ISSUES")
for k, v in sorted(issues.items(), key=lambda x: -len(x[1])):
    print(f"  {k}: {len(v)}", v[:3])

if ALL:
    # the thinner model page of each over-limit pair of model pages
    d = sorted({w[1] if w[3] <= len(S.get(w[2], ())) else w[2] for w in over if w[1].count("/") == 3 and w[2] and w[2].count("/") == 3 and not w[1].startswith(("/types/", "/blog/", "/about/"))})
    json.dump(d, open("web/src/data/dupes.json", "w"), indent=0)
    print("near-twin model pages to noindex:", len(d))
elif "--add" in sys.argv:
    old = set(json.load(open("web/src/data/dupes.json")))
    add = {w[1] if w[3] <= len(S.get(w[2], ())) else w[2] for w in over if w[2] and not w[1].startswith(("/types/", "/blog/", "/about/"))}
    json.dump(sorted(old | add), open("web/src/data/dupes.json", "w"), indent=0)
    print("added to noindex:", sorted(add))
