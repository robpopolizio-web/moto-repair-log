"""Writes the page copy for every model, brand and bike-type page from that page's own data.

Rules (Desktop/Motorcycle index/model-page-template.md and business-info.md):
plain words, short sentences, no em dashes, answer capsules after question headings,
every figure from the records, verdicts not analysis, nothing obvious, honest hedges.
Paragraphs may use **bold** and [anchor](url); web/src/lib/md.ts turns them into HTML.
"""
import hashlib, math, re
from collections import Counter, defaultdict

METHOD = "/about/methodology/"
NHTSA_LOOKUP = "https://www.nhtsa.gov/recalls"
DVSA_LOOKUP = "https://www.check-vehicle-recalls.service.gov.uk/"
AS_OF = "November 2026"
MIN_C = 10

PART_WORD = {
    "Tyre": "tyres", "Headlight": "the headlight", "Brakes": "the brakes", "Brake performance": "braking power",
    "Tail light": "the tail light", "Turn signal": "the indicators", "Horn": "the horn", "Reflectors": "reflectors",
    "Steering": "the steering", "Exhaust": "the exhaust", "Brake lever or pedal": "the brake lever or pedal",
    "Wheel bearing": "wheel bearings", "Brake pads": "brake pads", "Brake light": "the brake light", "Wheel": "the wheels",
    "Handlebar": "the handlebars", "Rear shock": "the rear shock", "Front suspension (forks)": "the front forks",
    "Chain or belt": "the chain or belt", "Brake disc": "brake discs", "Throttle": "the throttle", "Footrests": "footrests",
    "Seat": "the seat", "Brake caliper": "brake calipers", "Frame": "the frame", "Brake hose or line": "brake hoses",
    "Number plate light": "the number plate light", "Brake master cylinder": "the brake master cylinder",
    "Brake cable or linkage": "the brake cable or linkage", "Lights": "the lights", "Final drive": "the final drive",
    "Suspension": "the suspension", "Swingarm": "the swingarm", "Fuel tank": "the fuel tank", "Fuel cap": "the fuel cap",
    "Clutch lever": "the clutch lever", "Engine mounts": "the engine mounts", "Fuel hose or line": "fuel hoses",
    "Wheel spokes": "wheel spokes", "Suspension springs": "suspension springs", "Mirror": "the mirrors",
}
PART_NOTE = {
    "Reflectors": "Usually it's a missing rear reflector, which often goes when a tail tidy is fitted.",
    "Number plate light": "It's often lost along with the reflector when a tail tidy is fitted.",
    "Exhaust": "Testers fail an exhaust for leaks, for a loose mount or for being too loud, which often means an aftermarket can.",
    "Headlight": "Most headlight fails are about aim or a dead bulb, not a broken unit.",
    "Horn": "A horn fail is almost always a dead horn or a bad connection to it.",
    "Wheel bearing": "Testers find worn bearings by rocking the wheel, so play you can feel counts as a fail.",
    "Steering": "Steering fails are mostly worn head bearings, which make the bars feel notchy.",
    "Brake performance": "This is the roller test of how hard the bike actually stops, so it catches seized calipers and glazed pads.",
}
CHECK = {
    "Reflectors": "Check the rear reflector is fitted and the number plate light works. Tail tidies often remove both.",
    "Number plate light": "Switch the lights on and check the number plate light works.",
    "Headlight": "Check the headlight on high and low beam. It should point down at the road.",
    "Tyre": "Check the tread depth and the sidewalls. Look for cracks and an old date code.",
    "Brake pads": "Look at the pad thickness through the caliper. Thin pads mean a bill straight away.",
    "Brakes": "Push the bike with the front brake on, then the rear. Both should grip hard, with no grinding.",
    "Brake performance": "Push the bike with each brake on in turn. A brake that drags or barely grips points to a sticking caliper.",
    "Wheel bearing": "Lift each wheel and rock it top to bottom. Any play or clunk means worn wheel bearings.",
    "Chain or belt": "Check the chain slack and the sprockets. Look for tight spots and hooked teeth.",
    "Steering": "Turn the bars from lock to lock with the front wheel off the ground. They should move smoothly, with no notches.",
    "Front suspension (forks)": "Look for oil on the fork legs. It's the sign of a leaking seal.",
    "Rear shock": "Push down on the seat. The rear should rise once and settle, not bounce.",
    "Exhaust": "Listen for blowing at the exhaust joints. Ask whether the silencer is the original one.",
    "Horn": "Press the horn. It's a quick fail that's easy to miss on a test ride.",
    "Turn signal": "Check all four indicators flash. They should flash at a steady speed.",
    "Brake disc": "Run a finger over the disc edge. A deep lip or grooves mean new discs soon.",
    "Brake light": "Check the brake light comes on with both the lever and the pedal.",
    "Tail light": "Check the tail light works with the lights on.",
    "Throttle": "Twist the throttle and let go. It should snap shut on its own at any bar position.",
    "Brake hose or line": "Look over the brake hoses. Cracks, swelling or weeping fluid mean new hoses.",
    "Handlebar": "Check the bars are straight and the clamps are tight. Bent bars often mean a past drop.",
    "Wheel": "Spin each wheel and watch the rim. Look for wobble or dents.",
    "Footrests": "Check the footrests are tight and fold back properly.",
    "Frame": "Look along the frame for cracks or kinks. Fresh paint around welds is a warning sign.",
    "Swingarm": "Push the rear wheel sideways. Any play points to worn swingarm bearings.",
    "Brake lever or pedal": "Check the brake lever and pedal move freely. Both should return on their own.",
    "Brake caliper": "Check the calipers for weeping fluid. Sticky pistons make a brake drag.",
    "Brake master cylinder": "Look at the brake fluid in the reservoir. Dark fluid means it's overdue a change.",
    "Fuel tank": "Look under the tank and around the tap. Fuel leaks and rust are both fails.",
    "Fuel cap": "Check the fuel cap locks and seals properly.",
    "Seat": "Check the seat is secure and the lock works.",
    "Lights": "Check every light works, front and rear.",
    "Engine mounts": "Look for cracked or loose engine mounts. Heavy vibration at idle is a clue.",
}
COMPLAINT_CHECK = {
    "transmission and drive": "Ride through every gear, up and down. Listen for clunks and check it doesn't jump out of gear.",
    "electrics": "Check every switch on the bars. Watch the dash for warning lights at start-up.",
    "engine": "Start it from cold. Listen for knocking or ticking and look for smoke.",
    "fuel system": "Smell for fuel near the tank. Check it idles steadily once warm.",
    "brakes": "Test both brakes hard at low speed. The ABS light should go out once you ride off.",
    "suspension": "Bounce the front and rear. Look for oil on the fork legs.",
    "frame and body": "Look over the frame and subframe. Cracks and fresh welds are warning signs.",
    "steering": "Turn the bars lock to lock with the front wheel lifted. Feel for notches.",
    "throttle and cruise control": "Check the throttle snaps shut on its own. Test the cruise control if it has one.",
    "lights": "Check every light works, front and rear.",
    "wheels": "Spin each wheel and check it runs true. Look for loose spokes or dents.",
    "tyres": "Check the tyres' age and condition. Look for cracks.",
}
TOC_LABEL = {"common-problems": "Common problems", "recalls": "Recalls by year", "high-mileage": "High mileage",
             "years": "Years to avoid", "owners": "What owners report", "checklist": "Before you buy", "verdict": "Verdict"}


def h(s, n=1):
    return int(hashlib.md5(s.encode()).hexdigest(), 16) % n


def pick(key, options):
    return options[h(key, len(options))]


def record_count(m, comp=None):
    """Every record behind a model page: inspections, recall notices, owner complaints, owner repairs."""
    n = m.get("allTests") or ((m.get("mot") or {}).get("tests") or 0)
    n += sum(len(r.get("notices") or [1]) for r in m.get("recalls", []))
    c = m.get("complaints")
    n += (c.get("n") or 0) if isinstance(c, dict) else len(c or [])
    n += (m.get("owners") or {}).get("repairs") or 0
    return n


def model_title(m, name, comp=None):
    """Title and H1 (kept identical). Half the pages get each template, by a stable hash of the URL.
    "Is the ..." pushes the name back, so it's used only when brand and model still end within
    the first 40 characters; otherwise the page takes the first template."""
    n = record_count(m, comp)
    t1 = f"{name} Common Problems by Mileage" + (f" ({fmt(n)} Record{'s' if n != 1 else ''})" if n else "") + " & Recalls"
    t2 = f"Is the {name} Reliable? Common Problems by Mileage & Recalls"
    if h(m["url"] + "title", 2) == 1 and len("Is the " + name) <= 40:
        return t2
    return t1


def fmt(n):
    return f"{int(round(n)):,}"


def r1(x):
    if x is None:
        return ""
    s = f"{x:.1f}"
    return s[:-2] if s.endswith(".0") else s


def an(word):
    w = word.strip()
    acr = len(w) > 1 and (w[1].isupper() or w[1].isdigit() or w[1] in "-/ ")
    if (acr and w[0] in "AEFHILMNORSX") or (not acr and w[0].lower() in "aeiou"):
        return "an " + w
    return "a " + w


def signed(d):
    return f"{r1(abs(d))} points {'better' if d < 0 else 'worse'} than expected" if abs(d) >= 0.05 else "right on expected"


def places(cs):
    n = len(set(cs))
    return "one market" if n == 1 else f"{n} markets"


def isare(g):
    return "are" if g.endswith("s") else "is"


def plural(short):
    return short if short.endswith(("s", "x")) else short + "s"


def ratio_words(m, g):
    if not g:
        return "more often than"
    r = m / g
    if r >= 2.5:
        return f"{r:.0f} times as often as"
    if r >= 1.85:
        return "about twice as often as"
    if r >= 1.15:
        return f"{max(1, int(round((r - 1) * 10))) * 10}% more often than"
    if r > 0.87:
        return "about as often as"
    if r >= 0.6:
        return f"{max(1, int(round((1 - r) * 10))) * 10}% less often than"
    if r >= 0.45:
        return "about half as often as"
    return "less than half as often as"


BAND_PHRASE = {"Much better than average": "far better than average", "Better than average": "better than average",
               "Average": "about average", "Worse than average": "worse than average", "Much worse than average": "far worse than average"}


def per100(x):
    return f"{r1(x)} in every 100"


def years_txt(y):
    if not y:
        return ""
    return str(y[0]) if y[0] == y[1] else f"{y[0]} to {y[1]}"


def join_and(items):
    items = [i for i in items if i]
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + " and " + items[-1]


def low(label):
    return label[0].lower() + label[1:] if label else label


def cap1(s):
    return s[0].upper() + s[1:] if s else s


def words(s):
    return len(re.findall(r"\w+", re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)))


def tname_lower(name):
    return name if name.startswith("Caf") else name.lower()


# ======================= siblings, brands, types =======================

def link_siblings(models):
    by_brand = defaultdict(list)
    for m in models:
        by_brand[m["brandSlug"]].append(m)
    camp_urls = defaultdict(set)
    for m in models:
        for c in m["recalls"]:
            for n in c["notices"]:
                camp_urls[n["label"]].add(m["url"])
    for m in models:
        cands = []
        for o in by_brand[m["brandSlug"]]:
            if o is m:
                continue
            score = 0
            if set(o["types"]) & set(m["types"]):
                score += 3
            if m["cc"] and o["cc"]:
                d = abs(m["cc"] - o["cc"]) / max(m["cc"], o["cc"])
                score += 3 if d < .05 else 2 if d < .15 else 1 if d < .3 else 0
            if o["mot"]:
                score += 1
            shared = sum(1 for c in m["recalls"] for n in c["notices"] if o["url"] in camp_urls[n["label"]])
            score += 2 * min(shared, 2)
            cands.append((score, (o["mot"] or {}).get("tests", 0), o))
        cands.sort(key=lambda x: (-x[0], -x[1]))
        m["siblings"] = [{"url": o["url"], "name": o["name"], "short": o["short"], "delta": (o["mot"] or {}).get("delta"),
                          "fail": (o["mot"] or {}).get("fail"), "tests": (o["mot"] or {}).get("tests")} for s, t, o in cands[:4] if s >= 2]
        shared = set()
        for c in m["recalls"]:
            for n in c["notices"]:
                for u in camp_urls[n["label"]]:
                    if u != m["url"] and u.split("/")[1] == m["brandSlug"]:
                        shared.add(u)
        m["sharedRecalls"] = sorted(shared)[:8]
        m["noindex"] = not (m["mot"] or (m["complaints"] and m["complaints"]["n"] >= MIN_C) or len(m["recalls"]) >= 2 or m["owners"])


def agg_cats(ms):
    tot = sum(m["mot"]["tests"] for m in ms)
    cats = defaultdict(lambda: [0.0, 0.0])
    for m in ms:
        for c in m["mot"]["cats"]:
            cats[c["label"]][0] += c["m"] * m["mot"]["tests"]
            cats[c["label"]][1] += c["g"] * m["mot"]["tests"]
    out = [{"label": k, "m": round(v[0] / tot, 1), "g": round(v[1] / tot, 1)} for k, v in cats.items()]
    out.sort(key=lambda x: -x["m"])
    return out


def agg_miles(ms):
    bands = defaultdict(lambda: [0, 0.0, 0.0])
    for m in ms:
        for b in m["mot"]["miles"]:
            if b["m"] is None or not b["tests"]:
                continue
            bands[b["band"]][0] += b["tests"]
            bands[b["band"]][1] += b["m"] * b["tests"]
            bands[b["band"]][2] += (b["g"] or 0) * b["tests"]
    order = ["Under 5,000", "5,000 to 10,000", "10,000 to 20,000", "20,000 to 40,000", "Over 40,000"]
    return [{"band": k, "tests": bands[k][0], "m": round(bands[k][1] / bands[k][0], 1) if bands[k][0] else None,
             "g": round(bands[k][2] / bands[k][0], 1) if bands[k][0] else None} for k in order]


def recall_index(ms):
    seen = {}
    for m in ms:
        for c in m["recalls"]:
            key = tuple(sorted(n["label"] for n in c["notices"]))
            if key in seen:
                seen[key]["models"].append({"url": m["url"], "name": m["name"], "short": m["short"]})
                continue
            seen[key] = dict(c, models=[{"url": m["url"], "name": m["name"], "short": m["short"]}])
    out = list(seen.values())
    out.sort(key=lambda c: c["date"] or "", reverse=True)
    return out


def build_brands(models, arch_rows):
    by = defaultdict(list)
    for m in models:
        by[m["brandSlug"]].append(m)
    arch = {r["URL Slug"]: r for r in arch_rows if (r["Page Type"] or "").startswith("Brand")}
    brands = []
    for slug, ms in by.items():
        make = ms[0]["make"]
        rated = [m for m in ms if m["mot"] and m["mot"]["tests"] >= 1000]
        tot = sum(m["mot"]["tests"] for m in rated)
        a = sum(m["mot"]["fail"] * m["mot"]["tests"] for m in rated) / tot if tot else None
        e = sum(m["mot"]["expected"] * m["mot"]["tests"] for m in rated) / tot if tot else None
        recs = recall_index(ms)
        years = Counter((c["date"] or "")[:4] for c in recs if c["date"])
        comp = Counter()
        ncomp = 0
        for m in ms:
            if m["complaints"]:
                ncomp += m["complaints"]["n"]
                for g, k in m["complaints"]["groups"]:
                    comp[g] += k
        types = Counter(t for m in ms for t in m["types"])
        a_ = arch.get(f"/{slug}/", {})
        b = {
            "slug": slug, "make": make, "url": f"/{slug}/", "count": len(ms),
            "models": [{"url": m["url"], "name": m["name"], "short": m["short"], "cc": m["cc"], "types": m["types"],
                        "tests": (m["mot"] or {}).get("tests", 0), "fail": (m["mot"] or {}).get("fail"),
                        "delta": (m["mot"] or {}).get("delta") if m["mot"] and m["mot"]["tests"] >= 1000 else None,
                        "recalls": len(m["recalls"]), "complaints": (m["complaints"] or {}).get("n", 0),
                        "years": [m["firstYear"], m["lastYear"]], "noindex": m["noindex"]} for m in ms],
            "rated": len(rated), "tests": tot, "fail": round(a, 1) if a else None, "expected": round(e, 1) if e else None,
            "allTests": sum(m["allTests"] for m in ms),
            "cats": agg_cats(rated) if rated else [], "miles": agg_miles(rated) if rated else [],
            "recalls": recs[:60], "recallCount": len(recs), "recallYears": sorted(years.items()),
            "complaints": ncomp, "complaintGroups": comp.most_common(5), "types": types.most_common(),
            "quotes": [dict(q, model=m["name"], url=m["url"]) for m in ms for q in m["quotes"]][:4],
            "arch": {k: a_.get(k, "") for k in ("Target Keyword", "H1", "Meta Title", "Meta Description")},
        }
        b["noindex"] = len(ms) <= 2 or (sum(1 for m in ms if not m["noindex"]) < 2 and not rated)
        brands.append(b)
    brands.sort(key=lambda b: -b["count"])
    return brands


TYPE_RELATED = {
    "dual-sport": ["adventure", "dirt-bike", "supermoto"], "adventure": ["dual-sport", "sport-touring", "touring"],
    "cruiser": ["bagger", "muscle", "touring"], "touring": ["bagger", "sport-touring", "cruiser"],
    "sport-touring": ["touring", "adventure", "superbike"], "supersport": ["superbike", "naked", "sport-touring"],
    "superbike": ["supersport", "naked", "sport-touring"], "naked": ["supersport", "modern-classic", "superbike"],
    "muscle": ["cruiser", "naked", "superbike"], "scrambler": ["modern-classic", "flat-tracker", "cafe-racer"],
    "cafe-racer": ["modern-classic", "scrambler", "classic"], "modern-classic": ["classic", "scrambler", "cafe-racer"],
    "classic": ["modern-classic", "cafe-racer", "cruiser"], "flat-tracker": ["scrambler", "naked", "supermoto"],
    "bagger": ["touring", "cruiser", "muscle"], "dirt-bike": ["dual-sport", "trials", "supermoto"],
    "trials": ["dirt-bike", "dual-sport"], "supermoto": ["dual-sport", "dirt-bike", "naked"],
    "minibike": ["underbone", "scooter", "moped"], "scooter": ["moped", "underbone", "minibike"],
    "moped": ["scooter", "underbone", "minibike"], "underbone": ["scooter", "moped", "minibike"],
    "tricycle": ["sidecar", "touring", "cruiser"], "electric": ["scooter", "naked", "dirt-bike"],
    "sidecar": ["tricycle", "classic", "touring"],
}


def build_types(models, arch_rows):
    rows = [r for r in arch_rows if r["Page Type"] == "Bike type page"]
    out = []
    for r in rows:
        slug = r["URL Slug"].strip("/").split("/")[-1]
        ms = [m for m in models if slug in m["types"]]
        if slug == "touring":  # baggers have their own page; keep the two lists apart
            ms = [m for m in ms if "bagger" not in m["types"]]
        rated = [m for m in ms if m["mot"] and m["mot"]["tests"] >= 1000]
        tot = sum(m["mot"]["tests"] for m in rated)
        notes = r.get("Notes", "")
        also = re.search(r"Also called: ([^.]+)\.", notes)
        ex = re.search(r"Examples: (.+?)\.?$", notes)
        brands = Counter(m["make"] for m in ms)
        recs = recall_index(ms)
        comp = Counter()
        for m in ms:
            if m["complaints"]:
                for g, k in m["complaints"]["groups"]:
                    comp[g] += k
        out.append({
            "slug": slug, "url": f"/types/{slug}/", "name": r["Page Name"], "also": also.group(1) if also else "",
            "examples": ex.group(1) if ex else "", "count": len(ms), "rated": len(rated), "tests": tot,
            "fail": round(sum(m["mot"]["fail"] * m["mot"]["tests"] for m in rated) / tot, 1) if tot else None,
            "expected": round(sum(m["mot"]["expected"] * m["mot"]["tests"] for m in rated) / tot, 1) if tot else None,
            "cats": agg_cats(rated) if rated else [], "miles": agg_miles(rated) if rated else [],
            "models": sorted([{"url": m["url"], "name": m["name"], "make": m["make"], "short": m["short"], "cc": m["cc"],
                               "tests": (m["mot"] or {}).get("tests", 0), "fail": (m["mot"] or {}).get("fail"),
                               "delta": (m["mot"] or {}).get("delta") if m["mot"] and m["mot"]["tests"] >= 1000 else None,
                               "recalls": len(m["recalls"]), "noindex": m["noindex"]} for m in ms],
                             key=lambda x: (x["delta"] is None, x["delta"] if x["delta"] is not None else 0, -x["tests"])),
            "brands": brands.most_common(), "recallCount": len(recs), "recalls": recs[:8],
            "complaintGroups": comp.most_common(4), "related": TYPE_RELATED.get(slug, []),
            "arch": {k: r.get(k, "") for k in ("Target Keyword", "H1", "Meta Title", "Meta Description")},
            "noindex": len(ms) < 3,
        })
    return out


def build_site(models, brands, types, nh, cat):
    import export_site_data as E
    by_camp = defaultdict(list)
    for m in models:
        for c in m["recalls"]:
            for n in c["notices"]:
                if n["src"] == "NHTSA":
                    by_camp[n["label"]].append(m)
    latest = []
    rows = nh.execute("select campaign,make,model_family,min(year),max(year),component,consequence,report_date from recalls group by campaign order by report_date desc limit 400").fetchall()
    for camp, make, fam, y0, y1, comp, cons, rd in rows:
        lab = E.us_campaign(camp)
        ms = by_camp.get(lab, [])
        latest.append({"campaign": E.us_campaign(camp), "date": rd, "make": make.title() if make.isupper() else make, "model": fam,
                       "years": [y0, y1], "part": E.part_of((comp or "") + " " + (cons or "")), "what": E.first_sentence(cons),
                       "url": E.DOCS.get(camp) or f"https://www.nhtsa.gov/recalls?nhtsaId={camp}",
                       "page": ms[0]["url"] if ms else None, "pageName": ms[0]["name"] if ms else None})
    search = [[m["make"], m["short"], m["url"], m["cc"] or 0, (m["mot"] or {}).get("tests", 0), len(m["recalls"]),
               m["firstYear"] or 0, m["lastYear"] or 0, (m["complaints"] or {}).get("n", 0),
               (m.get("score") or {}).get("v", 0)] for m in models]
    return {"latestRecalls": latest, "search": search, "pageCount": len(models), "brandCount": len(brands), "typeCount": len(types)}


# ======================= model page copy =======================

def worse_better(cats):
    worse = [c for c in cats if c["m"] >= 0.8 and c["g"] and c["m"] / c["g"] >= 1.2]
    better = [c for c in cats if c["g"] >= 0.8 and c["m"] / c["g"] <= 0.8]
    worse.sort(key=lambda c: -(c["m"] - c["g"]))
    better.sort(key=lambda c: (c["m"] - c["g"]))
    return worse, better


def short_cat(label):
    return {"Lights and electrics": "lights", "Tyres, wheels and bearings": "tyres and wheels", "Brakes": "brakes",
            "Suspension and steering": "suspension", "Chain and final drive": "the chain", "Engine and exhaust": "the engine and exhaust",
            "Frame and bodywork": "the frame", "Fuel system": "the fuel system", "Clutch and gearbox": "the clutch and gearbox"}.get(label, low(label))


def fig1_title(m):
    worse, better = worse_better(m["mot"]["cats"])
    p = plural(m["short"])
    w = [short_cat(c["label"]) for c in worse[:2]]
    b = [short_cat(c["label"]) for c in better[:2]]
    if w and b:
        return f"{p} fail more on {join_and(w)}, and less on {join_and(b)}"
    if w:
        return f"{p} fail more often on {join_and(w)} than other {m['sizeShort']}"
    if b:
        return f"{p} fail less often on {join_and(b)} than other {m['sizeShort']}"
    return f"{p} fail on each part about as often as other {m['sizeShort']}"


def fig2_title(m):
    bands = [b for b in m["mot"]["miles"] if b["m"] is not None and b["g"] is not None]
    if len(bands) < 3:
        return None
    p = plural(m["short"])
    d0 = bands[0]["m"] - bands[0]["g"]
    d1 = bands[-1]["m"] - bands[-1]["g"]

    def rel(d):
        return "less" if d < -1 else "more" if d > 1 else "level"
    a, b = rel(d0), rel(d1)
    if a == b:
        if a == "level":
            return f"{p} fail about as often as other {m['sizeShort']} at every mileage"
        return f"{p} fail {a} often than other {m['sizeShort']} at every mileage"
    pa = {"less": "fail less when new", "more": "fail more when new", "level": "start out level with other " + m["sizeShort"]}[a]
    pb = {"less": "then pull ahead as the miles build", "more": "then fall behind as the miles build", "level": "then end up level"}[b]
    return f"{p} {pa}, {pb}"


# ---------------------------------------------------------------- answer capsules (TL;DR)
# Rules (owner, 2026-11-29): 30 to 60 words, self-contained, answers "Is the X reliable?" and the hidden
# "what should I look out for?"; the first sentence echoes the question's subject and verb ("The X is ...
# reliable"); no reliability score, since searchers don't know it.

TYPE_PLURAL = {"moped": "mopeds", "tricycle": "trikes", "sidecar": "sidecar outfits"}
CMP = [(80, "much more reliable than"), (60, "more reliable than"), (41, "about as reliable as"),
       (21, "less reliable than"), (0, "much less reliable than")]
_PEERS = {}


def _peer_rank(m, by_url, key, members):
    """1-99 on the score's scale: this model's record against the average of well-measured peers
    (same type or size), from the size of the gap, not the rank."""
    from reliability_score import to_score
    if key not in _PEERS:
        xs = [x["score"]["L"] for x in members if x.get("score") and x["score"]["tests"] >= 1000 and x["score"].get("L") is not None]
        _PEERS[key] = (sum(xs) / len(xs), len(xs)) if xs else (0.0, 0)
    mean, n = _PEERS[key]
    if n < 8 or m["score"].get("L") is None:
        return None
    return to_score(m["score"]["L"] - mean)


def _words(s):
    return len(re.findall(r"[\w'.,%-]+", s))


def peer_cmp(m, by_url, types):
    """(comparison words, group): this model against well-measured bikes of the same type (or size)."""
    sc = m.get("score")
    if not sc:
        return None, None
    tnames = {t["slug"]: t["name"] for t in types}
    group, p = None, None
    for t in m["types"]:
        if t in tnames:
            p = _peer_rank(m, by_url, "t:" + t, [x for x in by_url.values() if t in x.get("types", [])])
            if p is not None:
                group = TYPE_PLURAL.get(t, tname_lower(tnames[t]).replace("motorcycles", "bikes"))
                break
    if p is None:
        p = _peer_rank(m, by_url, "b:" + str(m.get("band")), [x for x in by_url.values() if x.get("band") == m.get("band")])
        group = m["sizeShort"] or "bikes its size"
    if p is None:
        p, group = sc["v"], "motorcycles"
    return next(w for lo, w in CMP if p >= lo), group


def model_tldr(m, by_url, types, worse):
    name, mo, sc, recs, comp = m["name"], m["mot"], m.get("score"), m["recalls"], m["complaints"]
    out = []
    # 1. the direct answer, against bikes of the same type (or size)
    if sc:
        cmpw, group = peer_cmp(m, by_url, types)
        if sc["tests"] == 0:
            out.append(pick(m["url"] + "c0", [
                f"The {name} is probably {cmpw} other {group}, judging by similar bikes and its recall record, but it has no inspection records of its own yet.",
                f"The {name} is likely {cmpw} other {group}. That's an estimate: there are no inspections of it on record, so it rests on comparable bikes and its recalls."]))
        elif sc["conf"] == "low":
            out.append(f"The {name} is {cmpw} other {group} on average, going by a small record of {fmt(sc['tests'])} inspections.")
        else:
            out.append(pick(m["url"] + "c1", [f"The {name} is {cmpw} other {group} on average.", f"The {name} is {cmpw} most {group}.",
                                              f"On the records, the {name} is {cmpw} other {group}."]))
    # 2. how often it fails (the like-for-like figures the verdict rests on), and where: the look-out list
    #    leaves out the tyres category, which the comparison itself sets aside as wear
    s2_full = s2_short = s2_min = None
    if mo and mo["tests"] >= 100:
        cats = [c for c in mo["cats"] if c["m"] > 0][:2]
        cw = lambda c: "tyres" if c["label"].startswith("Tyres") else short_cat(c["label"])
        on = f", mostly on {join_and([cw(c) for c in cats])}" if cats else ""
        lk = mo.get("like")
        if mo["tests"] >= 1000 and lk and lk.get("exp"):
            nu = nuance(m)
            if nu and nu["deg"].endswith("more often") and nu["worse"]:
                most = f" It fails more often than similar bikes on {join_and([pw(x[0]) for x in nu['worse'][:2]])}" + (f", {HI_TXT[nu['hi']]}." if nu["hi"] in ("grows", "narrows") else ".")
            elif nu and nu["deg"].endswith("less often") and nu["better"]:
                most = f" It does especially well on {join_and([pw(x[0]) for x in nu['better'][:2]])}."
            elif nu and nu["worse"]:
                most = f" Watch {join_and([pw(x[0]) for x in nu['worse'][:2]])}, where it fails more often than similar bikes."
            else:
                most = f" Most of its fails are on {join_and([cw(c) for c in cats])}." if cats else ""
            s2_full = pick(m["url"] + "c2", [
                f"Leaving out wear items and bulbs, it fails {per100(lk['fail'])} inspections, against {r1(lk['exp'])} for bikes of the same size, age and mileage.",
                f"Setting aside wear items and bulbs, {per100(lk['fail'])} of its inspections end in a fail, against {r1(lk['exp'])} for bikes matched on size, age and mileage.",
                f"Not counting worn parts and bulbs, it fails {r1(lk['fail'])} of every 100 inspections, where bikes of its size, age and mileage fail {r1(lk['exp'])}."]) + most
            s2_short = f"Leaving out wear items and bulbs, it fails {per100(lk['fail'])} inspections, against {r1(lk['exp'])} for comparable bikes." + most
            s2_min = most.strip() or None
        elif mo["tests"] >= 1000:
            s2_full = f"It fails {per100(mo['fail'])} inspections, against {r1(mo['expected'])} for bikes of its size, age and mileage{on}."
        else:
            s2_full = f"It fails {per100(mo['fail'])} inspections{on}."
    elif not sc:
        s2_full = f"There are too few inspections of the {name} to say how reliable it is."
    # 3. recalls, with optional parts dropped if the capsule runs long
    dated = [r for r in recs if r.get("date")]
    s3 = ["It has no recalls on record."]
    if recs:
        n = len(recs)
        many = (sc or {}).get("parts", {}).get("recalls") is not None and sc["parts"]["recalls"] <= 25 and n >= 3
        since = f" since {min(r['date'][:4] for r in dated)}" if len(dated) > 1 else ""
        latest = ""
        if dated:
            part = dated[0]["part"] if dated[0]["part"] not in ("safety", "other") else ""
            latest = f", the latest {'for the ' + part + ' ' if part else ''}in {dated[0]['date'][:4]}"
        rw = f"recall{'s' if n != 1 else ''}"
        v = h(m["url"] + "c3", 2)
        mm = ", more than most similar bikes" if many else ""
        if v == 0:
            s3 = [f"It has had {n} {rw}{since}{mm}{latest}.", f"It has had {n} {rw}{since}{mm}.", f"It has had {n} {rw}{mm}.", f"It has had {n} {rw}."]
        else:
            s3 = [f"Its record shows {n} {rw}{since}{mm}{latest}.", f"Its record shows {n} {rw}{since}{mm}.", f"Its record shows {n} {rw}{mm}.", f"Its record shows {n} {rw}."]
    for s2 in [x for x in (s2_full, s2_short, s2_min) if x] or [""]:
        for r in s3:
            text = " ".join([x for x in out + [s2, r] if x])
            if _words(text) <= 60:
                break
        if _words(text) <= 60:
            break
    extras = []
    if comp and comp["n"] >= MIN_C:
        extras.append(f"Owners most often report {comp['groups'][0][0]} problems.")
    extras.append("Before you buy one, check the VIN for open recalls." if recs else "Before you buy one, ask for the service history.")
    for e in extras:
        if _words(text + " " + e) <= 60 and (_words(text) < 30 or e.startswith("Owners")):
            text += " " + e
    return text


# ---------------------------------------------------------------- what exactly: part-by-part, like for like
WEAR_PARTS = {"Tyre", "Brake pads", "Chain or belt"}
BULB_PARTS = {"Headlight", "Turn signal", "Tail light", "Brake light", "Number plate light", "Lights", "Reflectors"}


def part_gaps(mo):
    """Parts that fail clearly more or less often than on bikes of the same size, age and mileage, tested in
    the same years. 'Clearly': at least a quarter more (or less), at least 3 in every 1,000 inspections, and
    over three times the random variation for that sample. Returns (worse, better), biggest gap first, as
    (part, model rate, expected rate) per 100; wear and bulb parts included, flagged by the caller."""
    T = mo["tests"]
    worse, better = [], []
    for part, mr, er in mo.get("allParts") or []:
        if part in ("Other", "Sidecar") or er <= 0:
            continue
        O, E = mr * T / 100, er * T / 100
        gap = O - E
        if abs(gap) < 0.003 * T or abs(gap) <= 3 * math.sqrt(E):
            continue
        if mr >= 1.25 * er:
            worse.append((part, mr, er, gap))
        elif mr <= 0.8 * er:
            better.append((part, mr, er, gap))
    worse.sort(key=lambda x: -x[3]); better.sort(key=lambda x: x[3])
    return worse, better


def pw(p):
    return PART_WORD.get(p, low(p))


def nuance(m):
    """The 'on what exactly' for a model: degree words, the parts behind the gap, high mileage, wear items."""
    mo = m.get("mot")
    if not mo or mo["tests"] < 1000 or not mo.get("like") or not mo["like"].get("exp"):
        return None
    lk = mo["like"]
    r = lk["fail"] / lk["exp"]
    deg = ("far more often" if r >= 1.6 else "more often" if r >= 1.15 else "slightly more often" if r >= 1.05 else
           "about as often" if r > 0.95 else "slightly less often" if r > 0.87 else "less often" if r > 0.6 else "far less often")
    worse, better = part_gaps(mo)
    core_w = [x for x in worse if x[0] not in WEAR_PARTS | BULB_PARTS]
    core_b = [x for x in better if x[0] not in WEAR_PARTS | BULB_PARTS]
    wear_w = [x for x in worse if x[0] in WEAR_PARTS]
    wear_b = [x for x in better if x[0] in WEAR_PARTS]
    bulb_w = [x for x in worse if x[0] in BULB_PARTS]
    hi = None
    if lk.get("hiTests", 0) >= 300 and lk.get("hiExp"):
        rh = lk["hiFail"] / lk["hiExp"]
        if r >= 1.05 and rh >= r + 0.1:
            hi = "grows"
        elif r >= 1.05 and rh <= r - 0.1:
            hi = "narrows"
        elif r <= 0.95 and rh >= r + 0.1:
            hi = "fades" if rh >= 0.95 else "smaller"
        elif r <= 0.95 and rh <= r - 0.1:
            hi = "widens"
    return {"r": r, "deg": deg, "worse": core_w, "better": core_b, "wearW": wear_w, "wearB": wear_b, "bulbW": bulb_w, "hi": hi,
            "rh": (lk["hiFail"] / lk["hiExp"]) if lk.get("hiExp") else None}


HI_TXT = {"grows": "and the gap grows past 20,000 miles", "narrows": "though the gap narrows past 20,000 miles",
          "fades": "though that lead fades past 20,000 miles", "smaller": "though the lead is smaller past 20,000 miles",
          "widens": "and the lead widens past 20,000 miles"}


def nuance_line(nu, name):
    """One sentence: how often, on what, and what happens past 20,000 miles."""
    s = f"the {name} fails {nu['deg']} than comparable bikes"
    more = nu["deg"].endswith("more often")
    less = nu["deg"].endswith("less often")
    if more and nu["worse"]:
        s += f", mostly on {join_and([pw(x[0]) for x in nu['worse'][:2]])}"
    elif less and nu["better"]:
        s += f", with {join_and([pw(x[0]) for x in nu['better'][:2]])} standing out"
    elif nu["worse"]:
        s += f", though more often on {join_and([pw(x[0]) for x in nu['worse'][:2]])}"
    elif nu["better"]:
        s += f", and less often on {join_and([pw(x[0]) for x in nu['better'][:2]])}"
    if nu["hi"]:
        s += ", " + HI_TXT[nu["hi"]]
    return s


def nuance_extra(nu, short):
    """Follow-up sentences: the other side, wear items, bulbs."""
    out = []
    more = nu["deg"].endswith("more often")
    if more and nu["better"]:
        out.append(f"It does better than similar bikes on {join_and([pw(x[0]) for x in nu['better'][:2]])}.")
    elif not more and nu["worse"] and nu["deg"].endswith("less often"):
        out.append(f"Its one weak area is {join_and([pw(x[0]) for x in nu['worse'][:2]])}, where it fails more often than similar bikes.")
    if nu["wearW"]:
        out.append(f"Among wear items, it fails on {join_and([pw(x[0]) for x in nu['wearW'][:2]])} more often than most, so budget for them.")
    elif nu["wearB"]:
        out.append(f"It's easier than most on {join_and([pw(x[0]) for x in nu['wearB'][:2]])}.")
    if nu["bulbW"]:
        out.append(f"Lights and reflectors fail more often than usual too, mostly {join_and([pw(x[0]) for x in nu['bulbW'][:2]])}: cheap to fix, "
                   "and often changed for aftermarket parts like tail tidies and indicators.")
    if any(x[0] == "Exhaust" for x in nu["worse"]):
        out.append("Ask whether the exhaust is original: an aftermarket system that's too loud or badly fitted fails the test.")
    return out


def model_copy(m, by_url, brands, types):
    name, short, make = m["name"], m["short"], m["make"]
    mo, comp, recs, own = m["mot"], m["complaints"], m["recalls"], m["owners"]
    key = m["url"]
    brand_url = f"/{m['brandSlug']}/"
    tnames = {t["slug"]: t["name"] for t in types}
    type_links = [f"[{tname_lower(tnames[t])}](/types/{t}/)" for t in m["types"] if t in tnames]
    size = m["sizeShort"] or "bikes of its size"
    secs = []
    worse, better = [], []

    # ---------- 1. most common problems
    if mo:
        worse, better = worse_better(mo["cats"])
        top = mo["cats"][0]
        cap = pick(key + "c1", [
            f"The {name}'s most common problem is {low(top['label'])}: {per100(top['m'])} inspections fail on it, against {r1(top['g'])} for other {size}. ",
            f"{cap1(low(top['label']))} top the list of {name} problems, failing {r1(top['m'])} of every 100 inspections ({r1(top['g'])} on other {size}). ",
            f"Most {name} inspection fails come down to {low(top['label'])}, at {r1(top['m'])} per 100 tests, where other {size} manage {r1(top['g'])}. ",
        ])
        if worse and worse[0]["label"] != top["label"]:
            cap += f"It also fails on {low(worse[0]['label'])} {ratio_words(worse[0]['m'], worse[0]['g'])} similar bikes."
        elif better:
            cap += f"It fails on {low(better[0]['label'])} {ratio_words(better[0]['m'], better[0]['g'])} similar bikes."
        else:
            cap += "On every other part it fails about as often as similar bikes."
        paras = []
        sp = [p for p in mo["parts"] if p["g"] and p["m"] >= 0.4 and p["m"] / p["g"] >= 1.3]
        sp.sort(key=lambda p: -(p["m"] / p["g"]))
        for p in sp[:2]:
            word = PART_WORD.get(p["part"], low(p["part"]))
            lead = pick(key + p["part"], [f"**Watch {word}.**", f"**{cap1(word)}: a known weak spot.**", f"**Check {word} first.**"])
            note = PART_NOTE.get(p["part"], "")
            paras.append(f"{lead} {per100(p['m'])} {short} inspections fail on {word}, {ratio_words(p['m'], p['g'])} other {size} ({r1(p['g'])}). {note}".strip())
        if better:
            bl = [f"{low(c['label'])} ({r1(c['m'])} against {r1(c['g'])})" for c in better[:3]]
            paras.append(pick(key + "b", [
                f"**Where the {short} does better:** {join_and(bl)}, counted per 100 inspections against other {size}.",
                f"**It beats bikes its size on {join_and([short_cat(c['label']) for c in better[:3]])}.** Per 100 inspections: {join_and(bl)}.",
            ]))
        d = mo["delta"]
        overall = pick(key + "o1", [
            f"Overall, {per100(mo['fail'])} {short} inspections end in a fail. Bikes of its size, age and mileage fail {r1(mo['expected'])} in every 100, so the {short} is ",
            f"All parts together, {r1(mo['fail'])} of every 100 {short} tests fail. Matched for size and mileage, you'd expect {r1(mo['expected'])}, which puts the {short} ",
            f"Its overall fail rate is {r1(mo['fail'])} per 100 inspections, against {r1(mo['expected'])} for same-size bikes of the same age and mileage. The {short} is ",
        ])
        if d <= -1.5:
            overall += f"**{r1(-d)} points better than expected**."
        elif d >= 1.5:
            overall += f"**{r1(d)} points worse than expected**."
        else:
            overall += "**about where you'd expect**."
        overall += " " + pick(key + "ov", [f"That's from {fmt(mo['tests'])} roadworthiness inspections of {fmt(mo['vehicles'])} bikes ([how I compare bikes]({METHOD}#same-mileage)).", f"The figures come from {fmt(mo['tests'])} roadworthiness tests on {fmt(mo['vehicles'])} different bikes ([how the comparison works]({METHOD}#same-mileage)).", f"Based on {fmt(mo['tests'])} inspections of {fmt(mo['vehicles'])} {plural(short)} ([method]({METHOD}#same-mileage))."])
        paras.append(overall)
        quote = m["quotes"][0] if m["quotes"] and re.search(r"MOT|inspection", m["quotes"][0].get("fits") or "") else None
        if quote:
            paras.append(f"**Owners say the same.** {cap1(quote['fits'].rstrip('.'))}. One owner put it like this:")
        secs.append({"id": "common-problems", "h2": f"What are the most common {name} problems?", "capsule": cap,
                     "paras": paras, "kind": "parts", "figTitle": fig1_title(m),
                     "figSub": "Out of every 100 roadworthiness inspections, how many failed on each part", "quote": quote})
    else:
        bits = []
        if comp and comp["n"] >= MIN_C:
            g = comp["groups"][0]
            bits.append(f"the most reported problem among owners is the {g[0]} ({g[1]} of {comp['n']} complaints)")
        if recs:
            bits.append(f"{len(recs)} defect{'s have' if len(recs) != 1 else ' has'} been recalled, most recently the {recs[0]['part']}")
        cap = (f"The {name} has too few inspections to show failure rates (under 100). " +
               (f"From the other records, {join_and(bits)}." if bits else "There are no recalls or owner complaints on record for it either, which is common for rare models."))
        paras = [f"I only show failure rates once a model has 100 inspections. Below that, one or two bad bikes would swing the numbers. The rules are on the [methodology page]({METHOD}#sample-size)."]
        if m["allTests"]:
            paras.append(f"So far the {short} has {fmt(m['allTests'])} inspection{'s' if m['allTests'] != 1 else ''} on record.")
        secs.append({"id": "common-problems", "h2": f"What are the most common {name} problems?", "capsule": cap, "paras": paras, "kind": "norates"})

    # ---------- 2. recalls
    if recs:
        nus = sum(1 for c in recs if c["us"])
        countries = sorted({c for r in recs for c in r["countries"]})
        paras = [f"**{len(recs)} defect{'s have' if len(recs) != 1 else ' has'} been recalled on the {short}, "
                 f"with notices filed in {places(countries)}.** " + pick(key + "rl", [f"Recall repairs are free at {make} dealers, so the only cost is the visit.", f"Each fix is free at a {make} dealer, whoever owns the bike now.", f"{make} dealers do recall work for free, even on an old or second-hand bike."])]
        abroad = [c for c in recs if not c["us"]]
        if abroad and nus:
            paras.append(f"{len(abroad)} of these {'was' if len(abroad) == 1 else 'were'} filed in some markets only. " + pick(key + "ab", ["Bikes sold elsewhere often share the parts, so ask a dealer to check the VIN against them too.", f"A {short} sold in another country may still use the same part, so it's worth asking about.", "Bikes sold in other countries can share those parts, so the VIN check matters everywhere."]))
        elif abroad:
            paras.append(f"Not every recall was filed in every market. Wherever you are, a {make} dealer can tell you whether a recall covers your VIN.")
        newest = recs[0]
        if newest["date"] and newest["date"] >= "2024":
            paras.append(f"**The newest is from {newest['date'][:4]}: the {newest['part']}.** " + pick(key + "nw", ["Newer bikes may still be waiting for the fix, so check before you buy.", "A recent recall is the one most likely to be still open on a bike for sale.", "Recalls this fresh are often still outstanding, so ask about it."]))
        shared = [{"url": u, "name": by_url[u]["name"]} for u in m.get("sharedRecalls", []) if u in by_url]
        if shared:
            paras.append(pick(key + "sh", [f"These {make} models share at least one of the same recalls:", f"The same recall notices also cover these {make} models:", f"Sister models under the same recalls:"]))
        secs.append({"id": "recalls", "h2": f"{name} recalls by year", "paras": paras, "kind": "recalls", "shared": shared})
    else:
        secs.append({"id": "recalls", "h2": f"{name} recalls by year", "kind": "none",
                     "paras": [f"**There are no recalls on record for the {name}** with any of the national safety regulators I track, as of {AS_OF}. " + pick(key + "nr", ["Some makers fix known faults with service bulletins instead, and those aren't public.", "Known faults are sometimes fixed under service bulletins, which aren't published.", f"That doesn't rule out a service bulletin, which {make} wouldn't publish."])]})

    # ---------- 3. high mileage
    if mo:
        bands = [b for b in mo["miles"] if b["m"] is not None]
        hi = next((b for b in mo["miles"] if b["band"] == "20,000 to 40,000" and b["m"] is not None), None)
        top_b = next((b for b in mo["miles"] if b["band"] == "Over 40,000" and b["m"] is not None), None)
        if hi and len(bands) >= 3:
            d = hi["m"] - hi["g"]
            verdict = ("Yes, better than most" if d <= -2 else "Yes, about as well as similar bikes" if d < 2 else "Less well than most bikes its size")
            cap = f"{verdict}. At 20,000 to 40,000 miles, {per100(hi['m'])} {short} inspections fail, against {r1(hi['g'])} for other {size} " + pick(key + "hm", ["of the same age, tested in the same years. ", "matched for age and test year. ", "of the same age and test period. "])
            cap += f"Past 40,000 miles it's {r1(top_b['m'])} against {r1(top_b['g'])}." if top_b else "Too few reach 40,000 miles in the records to say more."
            paras = []
            if mo["medianMiles"]:
                paras.append(pick(key + "md", [f"Half the {plural(short)} in the inspection records were tested with fewer than {fmt(mo['medianMiles'])} miles on the clock.", f"The middle {short} in the records had {fmt(mo['medianMiles'])} miles on it at the test.", f"A {short} at its inspection usually shows around {fmt(mo['medianMiles'])} miles."]).replace("A " + short, cap1(an(short))))
            if top_b and top_b["tests"] < 300:
                paras.append(pick(key + "fw", [f"Only {fmt(top_b['tests'])} inspections were past 40,000 miles, so treat that last point as a rough guide.", f"Just {fmt(top_b['tests'])} tests come from bikes past 40,000 miles. That last point is a rough guide.", f"Few {plural(short)} reach 40,000 miles ({fmt(top_b['tests'])} tests), so read the last point loosely."]))
            if abs((mo["fail"] - mo["expected"]) - (mo["fail"] - mo["groupFail"])) >= 1.5:
                if mo["expected"] < mo["groupFail"]:
                    paras.append(f"**The headline rate flatters the {short} a little.** " + pick(key + "fl", [f"Most were tested at low mileage, when any bike fails less. That's why I compare it with bikes at the same mileage, not with all {size}.", f"Its bikes were mostly young and low-mileage at the test. Matched for mileage, the gap to other {size} shrinks.", f"Low-mileage bikes pass more often, and {plural(short)} were mostly tested early. The same-mileage comparison corrects for that."]))
                else:
                    paras.append(f"**The headline rate is harsher than it looks.** " + pick(key + "hr", [f"Many {plural(short)} were tested at high mileage, when any bike fails more. Compared at the same mileage, the picture is fairer.", f"Lots of {plural(short)} came to the test with big miles on them. Matched for mileage, it looks better.", f"High-mileage bikes fail more, and plenty of {plural(short)} are high-mileage. The same-mileage comparison takes that out."]))
            secs.append({"id": "high-mileage", "h2": f"Is the {name} reliable at high mileage?", "capsule": cap, "paras": paras,
                         "kind": "miles", "figTitle": fig2_title(m), "figSub": "Out of every 100 roadworthiness inspections, how many failed, by miles on the clock"})

    # ---------- 4. years
    rec_years = sorted({y for c in recs if c["years"] for y in range(c["years"][0], c["years"][1] + 1)})
    if mo and mo["years"]:
        ys = mo["years"]
        if rec_years:
            yr = join_and([str(y) for y in rec_years]) if len(rec_years) <= 6 else f"{len(rec_years)} model years from {rec_years[0]} to {rec_years[-1]}"
            cap = (pick(key + "y0", [f"There are no {short} model years to avoid on the records. ", f"No {short} model year stands out as one to avoid. ", f"On the records, you don't need to avoid any {short} year. "])
                   + f"Recalls cover {yr} bikes, so check those had the free fix. "
                   + pick(key + "yc", ["Otherwise the fail rate follows age and mileage, not one bad year.", "Beyond that, no single year fails far more than its age would suggest.", "Apart from recalls, the years differ mainly by age and miles."]))
        else:
            cap = f"There are no {short} model years to avoid. No year has a recall, " + pick(key + "yn", ["and the fail rate follows age and mileage, not one bad year.", "and no year fails far more than its age would suggest.", "so the years differ mainly by age and miles."])
        paras = []
        if ys[-1]["tests"] < 500:
            paras.append(pick(key + "ny", [f"Bikes first on the road in {ys[-1]['year']} have only {fmt(ys[-1]['tests'])} inspections so far, so it's early to judge them.", f"It's early days for {ys[-1]['year']} bikes: {fmt(ys[-1]['tests'])} inspections so far.", f"The {ys[-1]['year']} bikes have had just {fmt(ys[-1]['tests'])} tests, too few to judge yet."]))
        if m["family"]:
            paras.append(f"This page covers {join_and(m['family'][:6])}, which the records list separately.")
        secs.append({"id": "years", "h2": f"Which {name} years should you avoid?", "capsule": cap, "paras": paras, "kind": "years", "recYears": rec_years})
    elif recs:
        yr = (join_and([str(y) for y in rec_years]) if len(rec_years) <= 6 else f"{len(rec_years)} model years from {rec_years[0]} to {rec_years[-1]}") if rec_years else "some"
        cap = f"There are no {short} years to avoid on the records I hold, but {yr} bikes are covered by recalls. Check those had the free fix before you buy."
        secs.append({"id": "years", "h2": f"Which {name} years should you avoid?", "capsule": cap, "paras": [], "kind": "none"})

    # ---------- 5. owners
    paras = []
    if own:
        if own["bikes"] >= 5:
            paras.append(f"When I asked {short} owners what had actually broken, {own['owners']} owners logged {own['repairs']} repairs on {own['bikes']} bikes"
                         + (f", at a median of {fmt(own['medianMiles'])} miles" if own["medianMiles"] else "") + ".")
        else:
            paras.append(f"{own['owners']} {short} owner{'s' if own['owners'] != 1 else ''} logged repairs with me so far, too few to show a pattern on their own.")
    if comp and comp["n"] >= MIN_C:
        gl = [f"the {g} ({k})" for g, k in comp["groups"][:3]]
        s = (f"**Owners have filed {comp['n']} complaints about the {short} with safety regulators.** "
             + pick(key + "rc", ["These are reported, not checked. ", "Nobody checks these reports, so read them as warnings, not proof. ", "They're owners' own reports, not test results. "])
             + f"The most common are about {join_and(gl)}.")
        if comp["medianMiles"]:
            s += f" Half were filed before {fmt(comp['medianMiles'])} miles."
        paras.append(s)
        if comp["fires"] >= 3 or comp["crashes"] >= 5:
            paras.append(f"{comp['crashes']} of the complaints mention a crash and {comp['fires']} a fire. That's what owners reported, not a finding.")
    if paras:
        used_quote = bool(mo and m["quotes"] and re.search(r"MOT|inspection", m["quotes"][0].get("fits") or ""))
        secs.append({"id": "owners", "h2": f"What {short} owners report", "paras": paras, "kind": "owners",
                     "quote": None if used_quote else (m["quotes"][0] if m["quotes"] else None),
                     "ownerParts": own["parts"] if own and own["bikes"] >= 5 else []})

    # ---------- 6. checklist
    items = []
    if recs:
        items.append({"t": pick(key + "vt", ["Run the VIN through a recall check.", "Check the VIN for open recalls.", "Ask for proof the recall work was done."]), "d": f"{len(recs)} recall{'s' if len(recs) != 1 else ''} on record. " + pick(key + "vd", [f"A {make} dealer can confirm the work in any country.", "The dealer receipt is the easiest proof.", f"Any {make} dealer can look it up from the VIN."])})
    if mo:
        cand = [p for p in mo["parts"] if p["part"] in CHECK and p["g"]]
        if any(p["part"] == "Reflectors" for p in cand):
            cand = [p for p in cand if p["part"] != "Number plate light"]
        cand.sort(key=lambda p: -(p["m"] / p["g"] + p["m"] / 3))
        for p in cand[:4]:
            first, _, rest = CHECK[p["part"]].partition(". ")
            items.append({"t": first.rstrip(".") + ".", "part": PART_WORD.get(p["part"], low(p["part"])),
                          "d": (rest + " " if rest else "") + f"{per100(p['m'])} {short} inspections fail on {PART_WORD.get(p['part'], low(p['part']))} ({r1(p['g'])} for other {size})."})
    if comp and comp["n"] >= MIN_C and comp["groups"][0][0] in COMPLAINT_CHECK:
        g, k = comp["groups"][0]
        first, _, rest = COMPLAINT_CHECK[g].partition(". ")
        items.append({"t": first.rstrip(".") + ".", "part": f"the {g}", "d": (rest + " " if rest else "") + f"The {g} {isare(g)} the top owner complaint ({k} of {comp['n']})."})
    if items:
        focus = [i["part"] for i in items if i.get("part")][:3]
        cap = f"On a used {name}, " + ("start with a recall check" + (", then " if focus else ".") if recs else "")
        cap += (pick(key + "cf", [f"look hardest at what fails most on it: {join_and(focus)}.", f"check {join_and(focus)}, where its records show the most fails.", f"go straight to {join_and(focus)}."]) if focus else "")
        cap += " " + pick(key + "ck", [f"Each item below comes from the {short}'s own inspections, recalls or owner reports.", f"The list is built from this model's records, not a generic checklist.", f"These come from where {plural(short)} actually fail, so they're worth the ten minutes."])
        secs.append({"id": "checklist", "h2": f"What to check on a used {name} before you buy?", "capsule": cap, "kind": "checklist", "items": items[:6],
                     "paras": [pick(key + "gl", ["The general checks every used bike needs are in the [used motorcycle checklist](/blog/used-motorcycle-checklist/).",
                                                 "For the checks that apply to any bike, see the [used motorcycle checklist](/blog/used-motorcycle-checklist/).",
                                                 "Add the basics from the [used motorcycle checklist](/blog/used-motorcycle-checklist/) and you've covered it."])]})

    # ---------- 7. verdict (led by the reliability score)
    sc = m.get("score")
    if sc:
        v = sc["v"]
        if sc["tests"] == 0:
            first = f"**The {name} scores {v} out of 100, but that's an estimate.**"
        elif sc["conf"] == "low":
            first = f"**The {name} scores {v} out of 100, but that's a low-confidence score.**"
        elif nuance(m):
            nu = nuance(m)
            cmpw, grp = peer_cmp(m, by_url, types)
            lead = pick(key + "ld", {
                "much more reliable than": [f"Yes, it's one of the most reliable {grp}", f"Yes, among the most reliable {grp}"],
                "more reliable than": [f"Yes, more reliable than most {grp}", f"Yes, better than most {grp}"],
                "about as reliable as": [f"About average for {grp}", f"Roughly average for {grp}"],
                "less reliable than": [f"Less reliable than most {grp}", f"Below average for {grp}"],
                "much less reliable than": [f"No, it's one of the least reliable {grp}", f"No, among the least reliable {grp}"]}[cmpw])
            line = nuance_line(nu, name)
            first = f"**{lead}: {line}.**"
        else:
            first = pick(key + "vs", {
                "Much better than average": [f"**Yes, the {name} is one of the most reliable {size}: it scores {v} out of 100.**",
                                             f"**Yes. With a score of {v} out of 100, the {name} is among the most reliable {size}.**"],
                "Better than average": [f"**Yes, the {name} is more reliable than most {size}: it scores {v} out of 100.**",
                                        f"**Yes. The {name} scores {v} out of 100, ahead of most {size}.**"],
                "Average": [f"**Yes, mostly: the {name} is about as reliable as other {size}, with a score of {v} out of 100.**",
                            f"**Mostly, yes. The {name} scores {v} out of 100, about level with other {size}.**"],
                "Worse than average": [f"**The {name} is less reliable than most {size}: it scores {v} out of 100.**",
                                       f"**Less than most. The {name} scores {v} out of 100, behind most {size}.**"],
                "Much worse than average": [f"**No, the {name} is one of the least reliable {size}: it scores {v} out of 100.**",
                                            f"**No. At {v} out of 100, the {name} is among the least reliable {size}.**"]}[sc["band"]])
        bits = []
        nu = nuance(m) if sc["tests"] and sc["conf"] != "low" else None
        if nu:
            bits.append(pick(key + "sv", [f"It scores {v} out of 100.", f"Its reliability score is {v} out of 100.", f"That puts its score at {v} out of 100."]))
            bits += nuance_extra(nu, short)
        elif mo:
            d = mo["delta"]
            if d <= -1.5:
                bits.append(f"It fails {r1(-d)} fewer inspections in every 100 than bikes of its size, age and mileage.")
            elif d < 1.5:
                bits.append(f"Its fail rate is within {r1(max(abs(d), 0.1))} points of bikes of its size, age and mileage.")
            else:
                bits.append(f"It fails {r1(d)} more inspections in every 100 than bikes of its size, age and mileage.")
            if sc["conf"] != "high":
                bits.append(f"With {fmt(mo['tests'])} inspections, the score leans partly on the {make} average.")
        else:
            bits.append(f"It comes from the {make} average and its recalls.")
        pr = sc["parts"].get("recalls")
        if pr is not None and pr <= 20 and sc["recalls"]:
            bits.append(f"Its recall record pulls the score down: {sc['recalls']} recalled defect{'s' if sc['recalls'] != 1 else ''} in {sc['years']} year{'s' if sc['years'] != 1 else ''} on sale.")
        if mo and mo["tests"] >= 1000 and not nu:
            sp = [p for p in mo["parts"] if p["g"] and p["m"] >= 0.4 and p["m"] / p["g"] >= 1.3]
            if worse:
                bits.append(f"Its weak spot is {short_cat(worse[0]['label'])}, so that's where to look first.")
            elif sp:
                bits.append(f"Its one weak spot is {PART_WORD.get(sp[0]['part'], low(sp[0]['part']))}, usually a cheap fix.")
        cap = first + " " + " ".join(bits)
    else:
        cap = (f"**There isn't enough data to score the {name}.** It has too few inspections for failure rates, and so does {make}. "
               + (f"It has {len(recs)} recall{'s' if len(recs) != 1 else ''} on record, so check those were done." if recs else "It has no recalls on record."))
    paras = [pick(key + "v1", [f"Before you buy, check the VIN for open recalls with your country's official recall checker. Any {make} dealer can also look it up.",
                               f"One step to take before paying: run the VIN through your national recall checker for open recalls.",
                               f"The next step is a recall check on the VIN. Use your country's official recall search, or ask a {make} dealer."]),
             pick(key + "v2", [f"Want to compare the {short} with other bikes? See {join_and((type_links or ['[every bike type](/types/)']) + [f'[{make} reliability]({brand_url})'])}.",
                               f"Weighing it against rivals? Start with {join_and((type_links or ['[every bike type](/types/)']) + [f'[{make} reliability]({brand_url})'])}.",
                               f"To see how it stacks up, compare it on {join_and((type_links or ['[the bike type pages](/types/)']) + [f'[{make} reliability]({brand_url})'])}."])]
    secs.append({"id": "verdict", "h2": f"Final verdict: is the {name} reliable?", "capsule": cap, "paras": paras, "kind": "verdict",
                 "siblings": m.get("siblings", [])[:4]})

    # ---------- TL;DR: an answer capsule for "Is the X reliable? What should I look out for?"
    tldr = model_tldr(m, by_url, types, worse)

    faqs = model_faqs(m, worse, better)
    toc = [{"id": s["id"], "label": TOC_LABEL[s["id"]]} for s in secs] + [{"id": "faq", "label": "Questions"}]
    title = model_title(m, name, comp)
    bits = []
    if mo:
        bits.append(f"{fmt(mo['tests'])} inspections")
    if recs:
        bits.append(f"{len(recs)} recall{'s' if len(recs) != 1 else ''}")
    if comp and comp["n"] >= MIN_C:
        bits.append(f"{comp['n']} owner complaints")
    desc = (f"What breaks on the {name}, at what mileage, and which years to check. See the facts from {join_and(bits)}." if bits
            else f"What's on record for the {name}: recalls, inspections and owner reports. See what to check before you buy.")
    if len(desc) > 158:
        desc = f"What breaks on the {name} and when. See the facts from {join_and(bits)}."
    if len(desc) > 158:
        desc = f"What breaks on the {name}, at what mileage, and what to check before you buy."
    return {"h1": title, "title": title, "description": desc, "tldr": tldr,
            "sections": secs, "faqs": faqs, "toc": toc}


def model_faqs(m, worse, better):
    name, short, make = m["name"], m["short"], m["make"]
    mo, comp, recs, own = m["mot"], m["complaints"], m["recalls"], m["owners"]
    size = m["sizeShort"] or "bikes of its size"
    out = []
    if mo:
        hi = next((b for b in mo["miles"] if b["band"] == "20,000 to 40,000" and b["m"] is not None), None)
        top_b = next((b for b in mo["miles"] if b["band"] == "Over 40,000" and b["m"] is not None), None)
        if hi:
            mq = pick(m["url"] + "mq", ["25,000", "30,000", "35,000"])
            d = hi["m"] - hi["g"]
            a = (f"{cap1(an(short))} with {mq} miles is " + ("no riskier than most bikes its size" if d < 2 else "a bit riskier than most bikes its size") +
                 f". At 20,000 to 40,000 miles, {per100(hi['m'])} {short} inspections fail, against {r1(hi['g'])} for other {size}. ")
            if top_b:
                a += f"Past 40,000 the rate is {r1(top_b['m'])}, against {r1(top_b['g'])}. "
            a += pick(m["url"] + "f1", ["How it was kept matters more than the number, so check the parts its records flag before you pay.", "Service history tells you more than the odometer, so ask for it.", "A well-kept high-mileage bike beats a neglected low-mileage one, so check its history."])
            out.append((5, f"Is a {name} with {mq} miles a risky buy?", a))
        if worse:
            c = worse[0]
            sp = [p for p in mo["parts"] if p["g"] and p["m"] / p["g"] >= 1.3 and p["m"] >= 0.3 and p.get("cat") == c["key"]]
            detail = ""
            if sp:
                w = PART_WORD.get(sp[0]["part"], low(sp[0]["part"]))
                detail = f" The single part that stands out is {w}: {r1(sp[0]['m'])} against {r1(sp[0]['g'])}. {PART_NOTE.get(sp[0]['part'], '')}"
            a = (f"{plural(short)} fail on {low(c['label'])} {ratio_words(c['m'], c['g'])} other {size}: {per100(c['m'])} inspections against {r1(c['g'])}.{detail} "
                 + pick(m["url"] + "f2", ["It's often a cheap fix, so check it before the test and save a retest.", "Most of these are quick to fix before a test.", "Spot it before the test and it costs little to put right."]))
            if not detail:
                a = a.replace(f"against {r1(c['g'])}.", f"against {r1(c['g'])}. Overall, {r1(mo['fail'])} in every 100 {short} tests fail on something.", 1)
            out.append((6, f"Why do {make} {plural(short)} fail inspection on {short_cat(c['label'])} so often?", a))
        if better:
            c = better[0]
            a = (f"Yes, the {short}'s {short_cat(c['label'])} hold up better than most. {cap1(per100(c['m']))} inspections fail on {low(c['label'])}, "
                 f"against {r1(c['g'])} for other {size}. "
                 + pick(m["url"] + "f3", [f"That doesn't mean you can skip the checks, but it's not where {an(short)} usually lets owners down.", "Still check them on a test ride, but they're not the weak spot.", f"It's one of the {short}'s stronger points on the records."]))
            out.append((4, f"Are the {short_cat(c['label'])} on the {name} reliable?", a))
        old = next((b for b in mo["ages"] if b["band"] == "11 to 15 years" and b["m"] is not None and b["tests"] >= 200), None)
        new = next((b for b in mo["ages"] if b["band"] == "0 to 3 years" and b["m"] is not None and b["tests"] >= 200), None)
        if old and new:
            d = old["m"] - old["g"]
            a = (f"An 11 to 15 year old {short} fails {per100(old['m'])} inspections, against {r1(new['m'])} for one up to 3 years old. "
                 f"Other {size} that old fail {r1(old['g'])}, so an old {short} ages "
                 + ("better than most." if d < -1 else "worse than most." if d > 1 else "about like any other bike its size.")
                 + " " + pick(m["url"] + "f4", ["Mileage and care matter more than age, so judge the bike in front of you.", "A tidy old one can still beat a neglected newer one.", "So don't rule out an older one on age alone."]))
            out.append((3, f"Is an old {name} much less reliable than a newer one?", a))
        sibs = [s for s in m.get("siblings", []) if s.get("delta") is not None and (s.get("tests") or 0) >= 1000]
        if sibs and mo["tests"] >= 1000:
            s = sibs[0]
            d1, d2 = mo["delta"], s["delta"]
            if abs(d1 - d2) < 1:
                v = "They're about as reliable as each other"
            elif d1 < d2:
                v = f"The {short} has the better inspection record"
            else:
                v = f"The {s['short']} has the better inspection record"
            sg = lambda x: ("+" if x > 0 else "") + r1(x)
            a = (f"{v}, compared with bikes of their size, age and mileage. The {short} fails {r1(mo['fail'])} in every 100 inspections, "
                 f"{signed(d1)}. The {s['short']} fails {r1(s['fail'])}, {signed(d2)}. "
                 f"See the [{s['name']} page]({s['url']}) for its weak spots and recalls.")
            out.append((4, f"Is the {short} more reliable than the {s['short']}?", a))
    else:
        a = (f"The {name} has fewer than 100 inspections on record, and I don't show rates below that. With so few tests, one or two neglected bikes "
             f"would make it look far worse than it is. You can still check its recalls" + (" and owner complaints" if comp and comp["n"] >= MIN_C else "")
             + f" on this page. The sample rules are on the [methodology page]({METHOD}#sample-size).")
        out.append((6, f"Why doesn't the {name} have failure rates?", a))

    if recs:
        r = recs[0]
        yrs = years_txt(r["years"])
        a = (f"The {r['part']} recall{' for ' + yrs + ' bikes' if yrs else ''} was filed in {r['date'][:4] if r['date'] else 'the records'}"
             f"{' in ' + places(r['countries']) if r['countries'] else ''}. "
             + pick(m["url"] + "f5", [f"There's no public list of which bikes had the work done, so the only way to know is the VIN. Any {make} dealer can check it and do the repair free. Ask the seller for the dealer receipt, too.",
                                     f"A {make} dealer can tell you from the VIN whether it's been done, and do it free if not. A dealer receipt from the seller settles it.",
                                     f"Only the VIN can tell you. Give it to a {make} dealer: they'll check the work and do it free if it's still open."]))
        out.append((6, f"How do I know if the {r['part']} recall was done on {an(name)}?", a))
        abroad = [c for c in recs if not c["us"] and c["countries"]]
        if abroad and any(c["us"] for c in recs):
            c = abroad[0]
            a = (f"Not always. The {c['part']} recall was filed in {places(c['countries'])}, not everywhere. "
                 + pick(m["url"] + "f6", [f"Makers file recalls market by market, and bikes sold in other countries sometimes use a different part or supplier. A {make} dealer can tell you from the VIN whether your {short} is affected.",
                                         f"Recalls are filed country by country, so a bike sold elsewhere may or may not share the part. The VIN answers it.",
                                         f"{cap1(plural(short))} sold in different countries can differ in parts and suppliers. Ask a {make} dealer to check the VIN."]))
            out.append((4, f"Does the {c['part']} recall on the {name} cover every country?", a))
        if len(recs) >= 3:
            worst = Counter((c["date"] or "")[:4] for c in recs if c["date"]).most_common(1)
            a = (f"The {short} has {len(recs)} separate defects recalled. "
                 + (f"The busiest year was {worst[0][0]}, with {worst[0][1]} recall{'s' if worst[0][1] > 1 else ''}. " if worst else "")
                 + pick(m["url"] + "f7", ["A long recall list doesn't make a bike unreliable: it means the maker found defects and fixes them for free. What matters is that the bike you buy had the work done.",
                                         "Recalls are defects the maker owned up to and fixes free, so they're no reason to avoid the bike. Just make sure the work is done.",
                                         "That sounds worse than it is, because every recall is fixed free. The real question is whether your bike had them all done."]))
            out.append((3, f"Does the {name} have a lot of recalls?", a))
    else:
        a = (f"No, the {name} has no recalls on record with any of the national safety regulators I track, as of {AS_OF}. "
             f"That covers every recall database I check. Makers do sometimes fix known faults with service bulletins instead, and those aren't public. "
             f"A {make} dealer can tell you if any bulletin applies to a VIN.")
        out.append((3, f"Has the {name} ever been recalled?", a))

    if comp and comp["n"] >= MIN_C:
        g, k = comp["groups"][0]
        a = (f"The {g} {isare(g)} the top complaint, in {k} of the {comp['n']} complaints {short} owners filed with safety regulators. "
             + (f"Next come {join_and(['the ' + x for x, _ in comp['groups'][1:3]])}. " if len(comp["groups"]) > 1 else "")
             + pick(m["url"] + "f8", ["These are reports owners filed, not checked by anyone, so use them as early warnings rather than proof. ", "Nobody verifies these reports, so treat them as a warning, not a finding. ", "They're unchecked owner reports, useful as an early sign. "])
             + (f"Half came in before {fmt(comp['medianMiles'])} miles." if comp["medianMiles"] else f"The table on this page shows whether a recall covers any of them."))
        out.append((5, f"What do owners complain about most on the {name}?", a))
    if own and own["bikes"] >= 5 and own["medianMiles"]:
        a = (f"{short} owners who logged repairs with me reported them at a median of {fmt(own['medianMiles'])} miles, across {own['bikes']} bikes. "
             f"The parts they mention most: {low(own['top'].replace(';', ','))}. "
             + pick(m["url"] + "f9", ["It's a small sample next to the official records, so I use it to check them rather than as a rate.", "That's a handful of bikes, so read it next to the inspection records, not instead of them.", "A small log like this backs up the official data; it doesn't replace it."]))
        out.append((4, f"At what mileage do {name} owners report their first repairs?", a))
    if comp and comp["n"] >= MIN_C and (comp["fires"] >= 3 or comp["crashes"] >= 5):
        a = (f"{comp['crashes']} of the {comp['n']} owner complaints about the {short} mention a crash, and {comp['fires']} a fire. "
             f"These are owner reports, not findings, and some crashes have nothing to do with a defect. "
             f"If a recall covers the part involved, it's in the recall table on this page.")
        out.append((3, f"Have {name} owners reported crashes or fires?", a))
    if len(out) < 4 and m.get("siblings"):
        s = m["siblings"][0]
        a = (f"The closest {make} to the {short} on this site is the {s['name']}, picked by type and engine size. "
             f"Its page lists its own recalls and records, so you can compare them side by side. "
             f"Recalls are often shared between sister models, so check both. See the [{s['name']} page]({s['url']}).")
        out.append((2, f"Which {make} is most like the {short}?", a))
    if len(out) < 4 and comp and comp["medianMiles"]:
        a = (f"Half the owner complaints about the {name} came in before {fmt(comp['medianMiles'])} miles, from {comp['withMiles']} reports that gave a mileage. "
             f"That's when owners noticed a problem, not when a part was replaced. Low figures often point to faults that show up early, which recalls tend to cover. "
             f"Check the recall table on this page for any that match.")
        out.append((1, f"At what mileage do {name} problems usually show up?", a))
    if len(out) < 4:
        a = (f"Recall repairs on the {name} are free at {make} dealers, even on a used bike that's changed hands. "
             f"The recall follows the bike, not the first owner. Bring the VIN and the dealer will check which recalls apply and book the work. "
             f"Keep the receipt: it's the proof a future buyer will ask for.")
        out.append((1, f"Do I pay for recall work on a used {name}?", a))
    if len(out) < 4:
        a = (f"Yes, if the {short} is on this site, every record I hold for it is on this page. "
             f"For a rare model that may be only a recall or two. I add inspections and owner repairs as new records arrive, "
             f"so check back before you buy. Updates are dated on the [methodology page]({METHOD}).")
        out.append((1, f"Is every {name} record on this page?", a))

    out.sort(key=lambda x: -x[0])
    seen, res = set(), []
    for _, q_, a in out:
        if q_ not in seen:
            seen.add(q_)
            res.append({"q": q_, "a": re.sub(r"\s+", " ", a).strip()})
    return res[:6]


# ======================= brand page copy =======================

def brand_copy(b, by_url, types):
    make = b["make"]
    tnames = {t["slug"]: t["name"] for t in types}
    rated = [x for x in b["models"] if x["delta"] is not None]
    better = [x for x in rated if x["delta"] <= -0.5]
    worse = [x for x in rated if x["delta"] >= 0.5]
    paras, faqs = [], []
    sc = b.get("score")
    # answer capsule for "Are [brand] motorcycles reliable?" (no score: searchers don't know it)
    cmpw = next(w for lo, w in CMP if sc["v"] >= lo) if sc else None
    than = "other bikes of their age" if sc and sc.get("classic") else "the average motorcycle"
    if b["fail"] is not None and sc:
        cats = [c for c in (b.get("cats") or []) if c.get("m") and not c["label"].startswith("Tyres")][:2]
        on = f", mostly on {join_and([short_cat(c['label']) for c in cats])}" if cats else ""
        cap = (f"{make} motorcycles are {cmpw} {than}"
               + (", judging by the models built since 1990." if sc.get("classicsLeftOut") else ".")
               + f" Across {fmt(b['tests'])} inspections of {b['rated']} {make} model{'s' if b['rated'] != 1 else ''}, "
               f"{per100(b['fail'])} fail, against {r1(b['expected'])} for bikes of the same size, age and mileage{on}."
               + (f" {len(better)} of those models do better than expected and {len(worse)} do worse." if len(rated) > 1 else ""))
        if _words(cap) > 60:
            cap = cap.replace(on + ".", ".")
    else:
        cap = ((f"{make} motorcycles are probably {cmpw} {than}, judging by similar bikes, but there are no inspection records for the brand yet. " if sc
                else f"There are too few inspections of {make} motorcycles to say how reliable they are. ")
               + f"I hold {b['count']} {make} model page{'s' if b['count'] != 1 else ''}, with {b['recallCount']} recalled defect{'s' if b['recallCount'] != 1 else ''} on record."
               + (" " + "The pages cover the " + join_and([x["short"] for x in b["models"][:6]] + ([f"{len(b['models']) - 6} more"] if len(b["models"]) > 6 else [])) + "."))
        if any(x.get('complaints') for x in b['models']):
            extra = f" Between them they've drawn {fmt(sum(x.get('complaints') or 0 for x in b['models']))} owner complaints."
            if _words(cap + extra) <= 60:
                cap += extra
    sure = [x for x in b["models"] if x.get("score") is not None and x.get("conf") in ("high", "medium")] or [x for x in b["models"] if x.get("score") is not None and x.get("own")]
    if sure:
        best = [x for x in sorted(sure, key=lambda x: -x["score"])[:3] if x["score"] >= 60]
        wst = [x for x in sorted(sure, key=lambda x: x["score"])[:3] if x["score"] <= 40]
        if best:
            paras.append(f"**The most reliable {make}s on the records:** " + join_and([f"[{x['short']}]({x['url']}) (score {x['score']})" for x in best]) + ".")
        if wst:
            paras.append(f"**The least reliable:** " + join_and([f"[{x['short']}]({x['url']}) (score {x['score']})" for x in wst]) + ".")
    if b["cats"]:
        c = sorted(b["cats"], key=lambda c: -(c["m"] - c["g"]))[0]
        top = b["cats"][0]
        if c["m"] - c["g"] > 0.3:
            paras.append(f"Across the brand, {make}s fail most often on {low(top['label'])} ({r1(top['m'])} in every 100 inspections). Where they fall furthest behind similar bikes is {low(c['label'])}: {r1(c['m'])} against {r1(c['g'])}.")
        else:
            paras.append(f"Across the brand, {make}s fail most often on {low(top['label'])}, {r1(top['m'])} in every 100 inspections. That's no worse than similar bikes.")
    paras.append(f"Each comparison is with bikes of the same engine size, age and mileage, so a brand of big tourers isn't judged against scooters ([how I compare]({METHOD}#same-mileage)).")

    if sure and rated:
        best = max(sure, key=lambda x: x["score"])
        faqs.append({"q": f"What is the most reliable {make} motorcycle?", "a":
                     f"On the records, the most reliable {make} with plenty of data is the {best['short']}, with a reliability score of {best['score']} out of 100. "
                     + (f"It fails {r1(best['fail'])} in every 100 inspections, {r1(abs(best['delta']))} points {'better' if best['delta'] < 0 else 'worse'} than bikes of its size, age and mileage. " if best.get("delta") is not None else "")
                     + f"That's from {fmt(best['tests'])} inspections. See the [{best['name']} page]({best['url']}) for its recalls and weak spots."})
    if b["recallCount"]:
        mr = sorted(b["models"], key=lambda x: -x["recalls"])[0]
        yrs = sorted(b["recallYears"], key=lambda x: -x[1])
        faqs.append({"q": f"Which {make} models have the most recalls?", "a":
                     f"I count {b['recallCount']} separate recalled defects across {make} models, filed with national safety regulators worldwide. "
                     f"The model with the most is the {mr['short']}, with {mr['recalls']}. "
                     + (f"The busiest year was {yrs[0][0]}, with {yrs[0][1]}. " if yrs else "")
                     + f"Recall repairs are free at {make} dealers, so check the VIN of any bike you're looking at."})
    if b["miles"]:
        hi = next((x for x in b["miles"] if x["band"] == "Over 40,000" and x["m"] is not None), None)
        lo = b["miles"][0]
        if hi and lo["m"] is not None:
            d = hi["m"] - hi["g"]
            faqs.append({"q": f"Do {make} motorcycles last at high mileage?", "a":
                         f"{make}s past 40,000 miles fail {per100(hi['m'])} inspections, against {r1(hi['g'])} for other bikes their size at that mileage. "
                         f"Under 5,000 miles it's {r1(lo['m'])} against {r1(lo['g'])}. "
                         + ("So they hold up better than most as the miles build." if d < -1 else "So they wear out a little faster than most." if d > 1 else "So they age about like any other brand.")
                         + " Individual models vary a lot, so check the model page."})
    if b["cats"]:
        c = b["cats"][0]
        faqs.append({"q": f"What fails most often on {make} motorcycles?", "a":
                     f"{cap1(low(c['label']))} is the most common reason a {make} fails an inspection, at {per100(c['m'])} inspections. "
                     f"Bikes of the same sizes fail on it {r1(c['g'])} times in every 100. "
                     + (f"Next comes {low(b['cats'][1]['label'])}, at {r1(b['cats'][1]['m'])}. " if len(b["cats"]) > 1 else "")
                     + "Most of these are cheap fixes, so they're worth checking before a test."})
    if b["complaintGroups"]:
        g, k = b["complaintGroups"][0]
        faqs.append({"q": f"What do owners complain about most on {make}s?", "a":
                     f"Owners have filed {b['complaints']} complaints about {make} motorcycles with safety regulators. "
                     f"The most common topic is the {g}, in {k} of them. These are reports, not checked findings. "
                     f"Each model page shows its own complaints next to its inspection record."})
    if len(faqs) < 4 and b["types"]:
        tl = join_and([tname_lower(tnames[t]) for t, _ in b["types"][:3] if t in tnames])
        faqs.append({"q": f"What kinds of motorcycle does {make} make?", "a":
                     f"Most of the {make} pages here are {tl}. I hold {b['count']} {make} model page{'s' if b['count'] != 1 else ''}, each with its own recalls and records. "
                     f"The bike type pages rank models from every brand side by side. That's the quickest way to see how a {make} compares with its rivals."})
    if len(faqs) < 4:
        faqs.append({"q": f"Why is there so little data on {make}?", "a":
                     f"The records on {make} are thin: few of its bikes have been through enough inspections for failure rates. "
                     f"That's common for small or newer brands. I still show every recall on record, and I add rates once a model passes 100 inspections. "
                     f"The [methodology page]({METHOD}#sample-size) explains why."})
    if len(faqs) < 4:
        faqs.append({"q": f"Where can I check a {make} for open recalls?", "a":
                     f"Use your country's official recall checker with the bike's VIN. "
                     f"A {make} dealer can check any country's recalls for you. Recall repairs are free. "
                     f"Each {make} model page lists its own recalls by year."})
    if len(faqs) < 4:
        faqs.append({"q": f"How do I compare a {make} with other brands?", "a":
                     f"Use the [bike type pages](/types/): each ranks every model of that type, from every brand, against bikes of its size, age and mileage. "
                     f"That's fairer than comparing brand averages, which mix big and small bikes. "
                     f"Each {make} model page also links to its closest rivals."})
    title = b["arch"].get("Meta Title") or f"{make} Reliability: Problems and Recalls by Model"
    if len(title) > 60:
        title = f"{make} Reliability by Model"
    desc = f"Is {make} reliable? See what breaks on {b['count']} {make} model{'s' if b['count'] != 1 else ''}, at what mileage, and which years were recalled."
    if len(desc) > 158:
        desc = f"Is {make} reliable? See what breaks on each model and which years were recalled."
    return {"h1": f"{make} Reliability: Problems and Recalls by Model", "title": title, "description": desc,
            "capsule": cap, "paras": paras, "faqs": faqs[:6]}


# ======================= bike type copy =======================

def singular(nl):
    if nl.endswith("ies"):
        return nl[:-3] + "y"
    if nl.endswith(" motorcycles"):
        return nl[:-1]
    return nl[:-1] if nl.endswith("s") else nl


# What each type is called in headings and sentences: (plural, singular). "{YEAR}" in the copy is
# filled in by the page template and kept current by functions/types/[[path]].js.
TYPE_LABEL = {
    "dual-sport": ("dual sport motorcycles", "dual sport motorcycle"), "adventure": ("adventure motorcycles", "adventure motorcycle"),
    "cruiser": ("cruiser motorcycles", "cruiser motorcycle"), "touring": ("touring motorcycles", "touring motorcycle"),
    "sport-touring": ("sport touring motorcycles", "sport touring motorcycle"), "supersport": ("supersport motorcycles", "supersport motorcycle"),
    "superbike": ("superbikes", "superbike"), "naked": ("naked motorcycles", "naked motorcycle"), "muscle": ("muscle motorcycles", "muscle motorcycle"),
    "scrambler": ("scrambler motorcycles", "scrambler motorcycle"), "cafe-racer": ("café racer motorcycles", "café racer motorcycle"),
    "modern-classic": ("modern classic motorcycles", "modern classic motorcycle"), "classic": ("classic motorcycles", "classic motorcycle"),
    "flat-tracker": ("flat tracker motorcycles", "flat tracker motorcycle"), "bagger": ("bagger motorcycles", "bagger motorcycle"),
    "dirt-bike": ("dirt bikes", "dirt bike"), "trials": ("trials motorcycles", "trials motorcycle"), "supermoto": ("supermoto motorcycles", "supermoto motorcycle"),
    "minibike": ("minibikes", "minibike"), "scooter": ("scooters", "scooter"), "moped": ("mopeds", "moped"),
    "underbone": ("underbone motorcycles", "underbone motorcycle"), "tricycle": ("three-wheel motorcycles", "three-wheel motorcycle"),
    "electric": ("electric motorcycles", "electric motorcycle"), "sidecar": ("sidecar motorcycles", "sidecar motorcycle"),
}
HI_MIN = 300        # inspections past 20,000 miles a bike needs before it's named for high mileage
HI_PRIOR = 20       # pulls small samples back toward "same as similar bikes"
HI_RATIO = 0.9      # at least 10% fewer failures than similar bikes after that


def title_case(s):
    """Every Word Starts With A Capital, Including Short Ones And Hyphenated Parts."""
    return re.sub(r"(^|[\s(-])([^\W\d_])", lambda m: m.group(1) + m.group(2).upper(), s)


def high_mileage(x, by_url):
    """(shrunk ratio of failures to expected past 20,000 miles, record) or None."""
    lk = ((by_url.get(x["url"]) or {}).get("mot") or {}).get("like") or {}
    n = lk.get("hiTests") or 0
    if n < HI_MIN or lk.get("hiFail") is None or not lk.get("hiExp"):
        return None
    got, exp = lk["hiFail"] * n / 100, lk["hiExp"] * n / 100
    return (got + HI_PRIOR) / (exp + HI_PRIOR), lk


def type_copy(t, by_url, types):
    pl, sg = TYPE_LABEL[t["slug"]]
    by_slug = {x["slug"]: x for x in types}
    link = lambda x: f"[{x['name']}]({x['url']})"
    Pl = pl[0].upper() + pl[1:]
    paras, faqs = [], []
    sc = t.get("score")

    # ---------- the most reliable: own score, 500+ inspections, above average
    sure = sorted([x for x in t["models"] if x.get("score") is not None and x.get("own") and x.get("conf") in ("high", "medium")],
                  key=lambda x: (-x["score"], -x["tests"], x["url"]))
    modern = sure if t["slug"] == "classic" else [x for x in sure if not x.get("classic")]
    # newer bikes first; classics only count when fewer than three newer ones score above average
    pool = modern if sum(x["score"] > 50 for x in modern) >= 3 else sure
    best = [x for x in pool if x["score"] > 50][:3]
    skipped = bool(best) and any(x.get("classic") and x["score"] >= best[-1]["score"] for x in sure if x not in pool)
    if best:
        cap = f"**The most reliable {sg} in {{YEAR}} is the {link(best[0])}**, with a reliability score of {best[0]['score']} out of 100"
        if len(best) == 3:
            cap += f", followed by the {link(best[1])} ({best[1]['score']}) and the {link(best[2])} ({best[2]['score']})."
        elif len(best) == 2:
            cap += f", followed by the {link(best[1])} ({best[1]['score']}). They're the only two with 500 or more inspections that score above the average of 50."
        elif len(sure) == 1:
            cap += f". It's the only {sg} with 500 or more inspections, so there's nothing else to rank it against yet."
        else:
            cap += ". It's the only one with 500 or more inspections that scores above the average of 50."
        if skipped:
            cap += " That leaves out classics built mostly before 1990, which are in the ranking below."
    elif sure:
        top = sure[0]
        cap = (f"**No {sg} with 500 or more inspections scores above average for reliability in {{YEAR}}.** "
               f"Among those, the {link(top)} comes closest, with {top['score']} out of 100, where 50 is average.")
    else:
        cap = (f"**There isn't enough data to name the most reliable {sg} in {{YEAR}}.** "
               f"No model has the 500 inspections I need to compare them fairly. Their recalls are still worth checking before you buy.")

    if best and any(x.get("own") and x.get("conf") == "low" and x.get("score") is not None and x["score"] > best[-1]["score"]
                    and (pool is sure or not x.get("classic")) for x in t["models"]):
        cap += " Bikes with fewer than 500 inspections aren't counted here, even if they score higher in the ranking below."

    # ---------- brands: inspection-weighted average of their models of this type
    by_brand = defaultdict(list)
    for x in pool:
        by_brand[x["make"]].append(x)
    brands = []
    for mk, xs in by_brand.items():
        tests = sum(x["tests"] for x in xs)
        if len(xs) >= 3 and tests >= 5000:
            brands.append((round(sum(x["score"] * x["tests"] for x in xs) / tests), tests, mk, len(xs)))
    brands.sort(key=lambda b: (-b[0], -b[1], b[2]))
    good = [b for b in brands if b[0] > 50][:3]
    if len(good) >= 2 and best:
        cap += f" By brand, {join_and([b[2] for b in good])} score highest on average."

    if t["fail"] is not None and sc:
        paras.append(f"As a group, {pl} score {sc['v']} out of 100, {BAND_PHRASE[sc['band']]}. "
                     f"They fail {per100(t['fail'])} inspections, against {r1(t['expected'])} for bikes of the same engine sizes, ages and mileage. "
                     f"That's across {fmt(t['tests'])} inspections of {t['rated']} model{'s' if t['rated'] != 1 else ''}.")
    named = {x["url"] for x in best}
    wst = [x for x in sorted(pool, key=lambda x: (x["score"], x["url"])) if x["score"] <= 40 and x["url"] not in named][:3] if len(pool) >= 5 else []
    if wst:
        paras.append("**The lowest scores:** " + join_and([f"{link(x)} ({x['score']})" for x in wst]) + ".")
    if t["slug"] == "touring" and "bagger" in by_slug:
        paras.append("Baggers, the touring bikes with fixed hard bags and a fork-mounted fairing, are ranked separately on the [baggers page](/types/bagger/).")
    rel = [by_slug[r] for r in t["related"] if r in by_slug]
    if rel:
        paras.append("Close relatives: " + join_and([f"[{TYPE_LABEL[x['slug']][0]}]({x['url']})" for x in rel]) + ".")

    # ---------- what breaks
    parts_cap, parts_para = "", ""
    if t["cats"]:
        c = t["cats"][0]
        rest = [x for x in t["cats"][1:3] if x["m"] > 0]
        parts_cap = (f"**{c['label']} {'are' if c['label'].endswith('s') else 'is'} the most common problem on {pl}**, "
                     f"failing {per100(c['m'])} inspections, against {r1(c['g'])} for bikes of the same sizes.")
        if rest:
            parts_cap += f" Next come {join_and([low(x['label']) + ' (' + r1(x['m']) + ')' for x in rest])}."
        gap = sorted(t["cats"], key=lambda c: -(c["m"] - c["g"]))[0]
        if gap["m"] - gap["g"] > 0.3:
            parts_para = f"Compared with other bikes their size, {pl} fall furthest behind on {low(gap['label'])} ({r1(gap['m'])} against {r1(gap['g'])})."

    # ---------- high mileage
    hm = []
    for x in pool:
        if x["score"] > 50:
            h_ = high_mileage(x, by_url)
            if h_ and h_[0] <= HI_RATIO:
                hm.append((h_[0], x, h_[1]))
    hm.sort(key=lambda v: (v[0], v[1]["url"]))
    hm = hm[:4]
    miles_list = []
    if hm:
        names = join_and(["the " + link(x) for _, x, _ in hm])
        names = names[0].upper() + names[1:]
        miles_cap = (f"**{names} {'are the best ' + pl if len(hm) > 1 else 'is the best ' + sg} for high mileage, durability and reliability.** "
                     f"{'They each score' if len(hm) > 1 else 'It scores'} above average overall and {'have' if len(hm) > 1 else 'has'} fewer failures than similar bikes past 20,000 miles.")
        miles_list = [f"**{link(x)}:** {r1(lk['hiFail'])} in every 100 inspections past 20,000 miles failed, against {r1(lk['hiExp'])} for similar bikes "
                      f"({fmt(lk['hiTests'])} inspections)." for _, x, lk in hm]
    else:
        miles_cap = (f"**No {sg} has a strong enough record past 20,000 miles to recommend for high mileage.** "
                     f"To be named here, a bike needs an above-average score, {HI_MIN} or more inspections past 20,000 miles and clearly fewer failures than similar bikes.")

    # ---------- questions
    if good:
        b = good[0]
        faqs.append({"q": f"Which brand makes the most reliable {pl}?", "a":
                     f"{b[2]} has the highest average score for {pl}, at {b[0]} out of 100 across {b[3]} models. "
                     + (f"Next {'come' if len(good) > 2 else 'comes'} {join_and([f'{g[2]} ({g[0]})' for g in good[1:]])}. " if len(good) > 1 else "No other brand with enough data scores above average. ")
                     + "Models with more inspections count for more. A brand needs at least three scored models of this type and 5,000 inspections to be compared."})
    if t["miles"]:
        hi = next((x for x in t["miles"] if x["band"] == "Over 40,000" and x["m"] is not None), None)
        if hi:
            d = hi["m"] - hi["g"]
            faqs.append({"q": f"Do {pl} last past 40,000 miles?", "a":
                         f"{Pl} past 40,000 miles fail {per100(hi['m'])} inspections, against {r1(hi['g'])} for other bikes their size at that mileage. "
                         + ("They hold up better than most as the miles build." if d < -1 else "They wear a little faster than most." if d > 1 else "They age about like any other bike.")
                         + f" That's from {fmt(hi['tests'])} inspections past 40,000 miles. Individual models vary, so check the model's own page."})
    if t["recallCount"]:
        faqs.append({"q": f"How many {pl} have been recalled?", "a":
                     f"I count {t['recallCount']} separate recalled defect{'s' if t['recallCount'] != 1 else ''} across the {t['count']} {pl} on this site. "
                     f"They come from national safety regulators worldwide. A recall repair is free at the brand's dealers, "
                     f"so a recall is mostly a reason to check the VIN, not to avoid a bike."})
    if t["complaintGroups"]:
        g, k = t["complaintGroups"][0]
        faqs.append({"q": f"What do owners of {pl} complain about?", "a":
                     f"The {g} come{'' if g.endswith('s') else 's'} up most in owner complaints about {pl}, in {k} report{'s' if k != 1 else ''} to safety regulators. These are reports owners filed, not checked findings. "
                     f"Each model page shows its own complaints next to its inspection record. That makes it easier to tell a pattern from one bad bike."})
    if sure:
        faqs.append({"q": f"How are {pl} ranked?", "a":
                     f"Each {sg} gets a score out of 100, where 50 is average. It's based on inspection failures and recalls, compared with similar bikes, so big and small bikes are judged fairly. "
                     f"Owner complaints don't change the score. The [methodology page]({METHOD}#score) shows how it's worked out."})
    if len(faqs) < 4:
        faqs.append({"q": f"Why are there so few {pl} with failure rates?", "a":
                     f"Most {pl} are rare in the inspection records, so few have the 100 inspections I need before showing a rate. "
                     f"Below that, one neglected bike can swing the numbers. Their recalls are still listed on each model page. "
                     f"The [methodology page]({METHOD}#sample-size) explains the cut-off."})
    if len(faqs) < 4 and t["brands"]:
        faqs.append({"q": f"Which brands make the most {pl}?", "a":
                     f"On this site, {join_and([f'{b} ({n})' for b, n in t['brands'][:4]])} {'have' if len(t['brands']) > 1 else 'has'} the most {pl}. "
                     f"Each brand page compares its models with bikes their size. That shows whether a brand's {pl} stand out or follow the crowd. "
                     f"Every model of this type is linked from this page."})
    if len(faqs) < 4:
        faqs.append({"q": f"What should I check before buying {an(sg)}?", "a":
                     f"Start with the VIN and make sure every recall repair has been done. Then open the model's page for its recall history and any inspection or owner records. "
                     f"The [used bike checklist](/blog/used-motorcycle-checklist/) covers the rest, part by part."})

    h1 = title_case(f"most reliable {pl} in {{YEAR}}")
    desc = f"See the most reliable {pl} in {{YEAR}}, what breaks most, and the best for high mileage, based on inspections and recalls."
    return {"h1": h1, "title": h1, "description": desc, "plural": pl, "singular": sg, "capsule": cap, "paras": paras,
            "h2": {"reliable": title_case(f"what is the most reliable {sg} in {{YEAR}}?"),
                   "parts": title_case(f"the most common problems on {pl}"),
                   "miles": title_case(f"best {pl} for high mileage, durability and reliability"),
                   "recalls": title_case(f"{sg} recalls"), "faq": "Frequently Asked Questions"},
            "partsCapsule": parts_cap, "partsPara": parts_para, "milesCapsule": miles_cap, "milesList": miles_list, "faqs": faqs[:6]}
