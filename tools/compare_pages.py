"""Brand against brand pages: /compare/honda-vs-yamaha/ and the rest.

Only popular brands, only pairs people compare, and only where the records can compare like with like:
at least two bike types where both brands have two scored motorcycles, or 40 pairs of same-type,
similar-size models. Left out on 2026-11-30 for lack of comparable bikes: every Royal Enfield pair
(two comparable models), Ducati vs Harley-Davidson and Indian vs Triumph.

Brands differ in what they build, so a page never rests on the brand scores alone. It compares
motorcycles over 125 cc built since 1990, then matches bike types, sizes and rival models.
"""
from collections import Counter

import page_data as pd
from site_copy import METHOD, TYPE_LABEL, an, agg_cats, cap1, fmt, join_and, low, r1

# (first, second, how often Google's suggestions pair them, 2026-11-30). Order = the order in the title.
PAIRS = [
    ("Honda", "Harley-Davidson", 3),      # also the biggest comparison in the keyword research
    ("Harley-Davidson", "Indian", 22), ("Honda", "Yamaha", 8), ("BMW", "Honda", 2), ("Kawasaki", "Yamaha", 9),
    ("Suzuki", "Yamaha", 9), ("Harley-Davidson", "Triumph", 9), ("Honda", "Kawasaki", 5), ("Honda", "Suzuki", 2),
    ("Kawasaki", "Suzuki", 5), ("Ducati", "Triumph", 7), ("BMW", "Ducati", 4), ("BMW", "Kawasaki", 1),
    ("Ducati", "Kawasaki", 3), ("BMW", "Triumph", 0),   # the last two BMW pairs: Google's related questions and the keyword research
]
CLOSE = 3               # score points that count as "about the same"

# Consumer Reports, April 2015: estimated share with a failure by the fourth year (percent)
CR = {"Yamaha": 11, "Suzuki": 12, "Honda": 12, "Kawasaki": 15, "Victory": 17, "Harley-Davidson": 26,
      "Triumph": 29, "Ducati": 33, "BMW": 40, "Can-Am": 42}
CR_WHAT = ("Those are estimated failure rates by a bike's fourth year, for motorcycles bought new between 2008 and 2014. "
           "It didn't define a failure.")
CR_LINK = "[what that survey measured](/blog/consumer-reports-motorcycle-reliability/)"


def slug_of(a, b):
    f = lambda s: s.lower().replace(" ", "-")
    return f"{f(a)}-vs-{f(b)}"


def big_bikes(make, ctx):
    """Every motorcycle over 125 cc built mostly since 1990, including the mixed "unspecified" records."""
    return [m for m in ctx.of_brand[make] if m.get("score") and m["score"]["tests"] and pd.modern(m)
            and pd.full_size(m) and not set(m["types"]) & pd.NOT_MOTORCYCLE and (m["types"] or not pd.UNTYPED_SCOOTER.search(m["name"]))]


def mid_year(m):
    ys = (m.get("mot") or {}).get("years") or []
    t = sum(y["tests"] for y in ys)
    return sum(y["year"] * y["tests"] for y in ys) / t if t else None


def shared(x, y):
    return [s for s in x["types"] if pd.in_type(x, s) and pd.in_type(y, s)]


def rivals(pa, pb, limit=6):
    """The most-inspected pairs of the same type and similar size, sold at around the same time; each bike once."""
    c = []
    for x in pa:
        for y in pb:
            if not shared(x, y) or abs(x["cc"] - y["cc"]) / max(x["cc"], y["cc"]) > 0.15:
                continue
            a, b = mid_year(x), mid_year(y)
            if a and b and abs(a - b) <= 6:
                c.append((min(x["score"]["tests"], y["score"]["tests"]), x, y))
    c.sort(key=lambda v: (-v[0], v[1]["url"], v[2]["url"]))
    used, out = set(), []
    for _, x, y in c:
        if x["url"] in used or y["url"] in used:
            continue
        used |= {x["url"], y["url"]}
        t = shared(x, y)[0]
        out.append({"a": pd.row(x), "b": pd.row(y), "type": TYPE_LABEL[t][1]})
        if len(out) == limit:
            break
    return out


def lead(x, y):
    return "a" if x - y >= CLOSE else "b" if y - x >= CLOSE else ""


def against(row):
    d = row["ratio"] - 1
    if abs(d) < 0.05:
        return "about the same as similar bikes"
    return f"{abs(round(100 * d))}% {'fewer' if d < 0 else 'more'} failures than similar bikes"


def build_pair(a, b, weight, ctx):
    A, B = ctx.brand[a], ctx.brand[b]
    ga, gb = big_bikes(a, ctx), big_bikes(b, ctx)
    pa = sorted([m for m in ctx.of_brand[a] if pd.rankable(m)], key=lambda m: (-m["score"]["v"], -m["score"]["tests"]))
    pb = sorted([m for m in ctx.of_brand[b] if pd.rankable(m)], key=lambda m: (-m["score"]["v"], -m["score"]["tests"]))
    sa, sb = pd.group_score(ga), pd.group_score(gb)
    link = lambda x: f"[{x['short']}]({x['url']})"

    types = []
    for t in ctx.types:
        if t["slug"] in pd.NOT_MOTORCYCLE or t["slug"] == "classic":
            continue
        xa, xb = ([m for m in p if pd.in_type(m, t["slug"])] for p in (pa, pb))
        if len(xa) >= 2 and len(xb) >= 2:
            va, vb = pd.group_score(xa), pd.group_score(xb)
            types.append({"slug": t["slug"], "label": cap1(TYPE_LABEL[t["slug"]][0]), "a": va, "b": vb, "na": len(xa), "nb": len(xb),
                          "lead": lead(va, vb), "n": min(sum(m["score"]["tests"] for m in x) for x in (xa, xb))})
    types.sort(key=lambda t: (-t["n"], t["slug"]))
    sizes = []
    for lab, lo, hi in pd.SIZES[1:]:
        xa, xb = ([m for m in p if lo <= m["cc"] <= hi] for p in (pa, pb))
        if len(xa) >= 3 and len(xb) >= 3:
            va, vb = pd.group_score(xa), pd.group_score(xb)
            sizes.append({"label": lab, "a": va, "b": vb, "na": len(xa), "nb": len(xb), "lead": lead(va, vb)})
    wa, wb = sum(t["lead"] == "a" for t in types), sum(t["lead"] == "b" for t in types)

    # ---------- verdict: the same types of bike first, then every motorcycle over 125 cc
    overall, mixed = lead(sa, sb), False
    many = len(types) >= 2
    ma = sum(t["a"] for t in types) / len(types) if many else sa
    mb = sum(t["b"] for t in types) / len(types) if many else sb
    top = lead(ma, mb)
    one = types[0] if len(types) == 1 else None
    nm = {"a": a, "b": b}
    avg = f"{a} averages {round(ma)} out of 100 and {b} {round(mb)}" if round(ma) != round(mb) else f"both average {round(ma)} out of 100"
    if many:
        k = len(types)
        bits = [f"{n} scores higher in {'all ' + str(c) if c == k else c}" for n, c in ((a, wa), (b, wb)) if c]
        close = k - wa - wb
        if bits and close:
            bits.append(f"{close} {'is' if close == 1 else 'are'} close")
        split = join_and(bits) if bits else "none has a clear leader"
        tail = f"Across the {k} bike types with enough models from both brands, {avg}, where 50 is average: {split}."
        if top and (overall == top or not overall):
            cap = f"**For the same types of bike, {nm[top]} is more reliable than {nm['b' if top == 'a' else 'a']}, going by the records.** {tail}"
            cap += (f" Across all motorcycles over 125 cc, {a} scores {sa} and {b} {sb}." if overall
                    else f" Across all motorcycles over 125 cc, they're close: {a} scores {sa} and {b} {sb}.")
        elif top:
            o, mixed = nm[overall], True
            cap = (f"**It depends how you compare them: {nm[top]} scores higher for the same types of bike, but {o} scores higher overall.** {tail} "
                   f"Across all motorcycles over 125 cc, {o} scores {sa if overall == 'a' else sb} and {nm[top]} {sb if overall == 'a' else sa}, "
                   "because the two brands build and sell a different mix of bikes."
                   + (" With so few types to compare, look at the models you're considering too." if k <= 3 else ""))
        elif overall:
            cap = (f"**{a} and {b} are close for the same types of bike, but {nm[overall]} scores higher overall.** {tail} "
                   f"Across all motorcycles over 125 cc, {a} scores {sa} and {b} {sb}.")
        else:
            cap = f"**{a} and {b} are about equally reliable, going by the records.** {tail} Across all motorcycles over 125 cc, {a} scores {sa} and {b} {sb}."
    else:
        w, l_ = (a, b) if top == "a" else (b, a)
        cap = (f"**{w} scores higher than {l_} for reliability overall.** " if top else f"**{a} and {b} are about equally reliable overall.** ")
        cap += f"Across motorcycles over 125 cc, {a} scores {sa} out of 100 and {b} {sb}, where 50 is average."
        if one:
            cap += (f" {one['label']} are the only type where both have enough bikes to compare: "
                    + (f"{a} scores {one['a']} and {b} {one['b']}." if one["a"] != one["b"] else f"both score {one['a']}."))

    paras = []
    by = lambda who: [t for t in types if t["lead"] == who]
    for who, name, oth in (("a", a, b), ("b", b, a)):
        ts = sorted(by(who), key=lambda t: -abs(t["a"] - t["b"]))[:3]
        if ts and len(types) >= 2:
            x, y = ("a", "b") if who == "a" else ("b", "a")
            rest = [t for t in by(who) if t not in ts]
            paras.append(f"**{name} scores higher for** " + join_and([f"[{low(t['label'])}](/types/{t['slug']}/) ({t[x]} against {t[y]})" for t in ts])
                         + (f", and for {join_and([low(t['label']) for t in rest])} too." if rest else "."))
    near = [t for t in types if not t["lead"]]
    if near and len(types) >= 2:
        paras.append("**Too close to call:** " + join_and([f"{low(t['label'])} ({t['a']} and {t['b']})" for t in near]) + ".")
    if sizes:
        say = lambda t: (f"{'over' if t['label'].startswith('Over') else 'from'} {low(t['label']).replace('over ', '')}, "
                         + (f"{a} leads {t['a']} to {t['b']}" if t["lead"] == "a" else f"{b} leads {t['b']} to {t['a']}" if t["lead"] == "b"
                            else f"they're close ({a} {t['a']}, {b} {t['b']})"))
        paras.append("**By engine size:** " + "; ".join(say(t) for t in sizes) + ".")
    for n, g in ((a, A), (b, B)):
        if (g.get("score") or {}).get("conf") != "high":
            paras.append(f"**{n} has far fewer records.** Its score rests on {fmt(g['score']['tests'])} inspections, so treat the gap with more care.")

    # ---------- high mileage
    ha, hb = ctx.high(ga), ctx.high(gb)
    ia, ib = ({r["label"]: r for r in h} for h in (ha, hb))
    labels = [l for l in ["20,000 and over"] + pd.STEPS if l in ia or l in ib]
    both = [l for l in labels if l in ia and l in ib]
    miles_cap = ""          # every claim is against similar bikes, because the two brands' bikes differ
    if both:
        x, y = ia[both[0]], ib[both[0]]
        d = x["ratio"] - y["ratio"]
        if abs(d) < 0.05:
            s = f"**{a} and {b} hold up about equally well at high mileage.**"
        else:
            w, l_ = (a, b) if d < 0 else (b, a)
            s = f"**{w} holds up better than {l_} at high mileage, compared with similar bikes.**"
        miles_cap = (f"{s} Past 20,000 miles, {a} motorcycles have {against(x)}, and {b} motorcycles have {against(y)}."
                     if against(x) != against(y) else f"{s} Past 20,000 miles, both have {against(x)}.").replace("have about the same as", "have about the same number of failures as")
        miles_cap += " These bikes have often been well looked after, so this isn't an average lifespan."
        if len(both) > 1:
            l2 = both[-1]
            x2, y2 = ia[l2], ib[l2]
            where = "At 100,000 miles and over" if l2.startswith("100") else f"At {l2} miles"
            note = " These bikes have often"
            head, rest_ = miles_cap.split(note, 1)
            miles_cap = (head + f" {where}, {r1(x2['fail'])} in every 100 {a} inspections fail (similar bikes: {r1(x2['exp'])}), "
                          f"against {r1(y2['fail'])} for {b} (similar bikes: {r1(y2['exp'])})." + note + rest_)

    # ---------- what breaks
    ra, rb = ([m for m in g if m["mot"] and m["mot"]["tests"] >= 1000] for g in (ga, gb))
    ca, cb = agg_cats(ra), agg_cats(rb)
    cbm = {c["label"]: c for c in cb}
    cats = [{"label": c["label"], "a": c["m"], "ag": c["g"], "b": cbm[c["label"]]["m"], "bg": cbm[c["label"]]["g"]}
            for c in ca if c["label"] in cbm and max(c["m"], cbm[c["label"]]["m"]) >= 0.3][:5]

    def weakest(cs):
        g = max(cs, key=lambda c: c["m"] - c["g"])
        return g if g["m"] - g["g"] > 0.2 else None
    ka, kb = weakest(ca), weakest(cb)
    vs_ = lambda c: f"{r1(c['m'])} against {r1(c['g'])}"
    ta, tb = ca[0], cb[0]
    if ta["label"] == tb["label"]:
        prob_cap = (f"**{ta['label']} {'are' if ta['label'].endswith('s') else 'is'} the most common inspection failure for both brands**: "
                    f"{r1(ta['m'])} in every 100 inspections for {a} and {r1(tb['m'])} for {b}. ")
    else:
        prob_cap = (f"**{a} motorcycles fail inspections most on {low(ta['label'])} ({r1(ta['m'])} in every 100), "
                    f"and {b} motorcycles on {low(tb['label'])} ({r1(tb['m'])}).** ")
    if ka and kb and ka["label"] == kb["label"]:
        prob_cap += f"Both fall furthest behind similar bikes on {low(ka['label'])}: {vs_(ka)} for {a}, and {vs_(kb)} for {b}."
    elif ka and kb:
        prob_cap += f"Compared with similar bikes, {a} is furthest behind on {low(ka['label'])} ({vs_(ka)}), and {b} on {low(kb['label'])} ({vs_(kb)})."
    elif ka or kb:
        n1, k1, n2 = (a, ka, b) if ka else (b, kb, a)
        prob_cap += f"Compared with similar bikes, {n1} is furthest behind on {low(k1['label'])} ({vs_(k1)}). {n2} isn't clearly behind on anything."
    else:
        prob_cap += "Neither is clearly behind similar bikes on anything."
    dif = max(cats, key=lambda c: abs((c["a"] - c["ag"]) - (c["b"] - c["bg"])))
    da, db = round(dif["a"] - dif["ag"], 1), round(dif["b"] - dif["bg"], 1)
    if abs(da - db) >= 0.4:
        side = lambda d: "level with them" if abs(d) < 0.05 else f"{r1(abs(d))} {'fewer' if d < 0 else 'more'}"
        prob_cap += (f" The biggest difference between the brands is on {low(dif['label'])}. Compared with similar bikes, "
                     f"{a}'s failures per 100 inspections are {side(da)}, and {b}'s are {side(db)}.")
    ida, idb = ctx.ids(ga), ctx.ids(gb)
    owners = []
    for n, ids in ((a, ida), (b, idb)):
        gs = ctx.groups(ids)[:3]
        if len(ids) >= 50 and gs:
            owners.append(f"**{n} owners** most often report problems with " + join_and([f"the {g} ({round(100 * k / len(ids))}%)" for g, k in gs])
                          + f", out of {fmt(len(ids))} complaints.")
    if len(owners) == 2:
        owners.append("Don't compare the totals, because some brands have far more bikes on the road. A complaint can cover several problems.")

    # ---------- recalls
    qa, qb = ctx.part_score(ga, "recalls"), ctx.part_score(gb, "recalls")
    rec = lambda v: "less often than" if v >= 56 else "more often than" if v <= 44 else "about as often as"
    rec_cap = (f"**{a} has {fmt(A['recallCount'])} recalled defects on record, and {b} has {fmt(B['recallCount'])}.** "
               "Brands with more models usually have more. ")
    if qa is not None and qb is not None:
        rec_cap += ("Allowing for size, time on sale and market, "
                    + (f"both brands' motorcycles are recalled {rec(qa)} similar bikes." if rec(qa) == rec(qb)
                       else f"{a} motorcycles are recalled {rec(qa)} similar bikes, and {b} motorcycles {rec(qb).replace(' than', '').replace(' as often as', ' as often').strip()}."))

    best = {"a": [pd.row(m) for m in pa[:3]], "b": [pd.row(m) for m in pb[:3]]}
    worst = {"a": [pd.row(m) for m in pa[::-1][:3] if m["score"]["v"] <= 45], "b": [pd.row(m) for m in pb[::-1][:3] if m["score"]["v"] <= 45]}
    riv = rivals(pa, pb)
    rw = Counter(lead(x["a"]["score"], x["b"]["score"]) for x in riv)
    riv_cap = ""
    if riv:
        riv_cap = (f"**Across {len(riv)} pairs of rival models, {a} scores higher in {rw['a']} and {b} in {rw['b']}"
                   + (f", and {rw['']} {'is' if rw[''] == 1 else 'are'} too close to call" if rw[""] else "") + ".**")
        g = max(riv, key=lambda x: abs(x["a"]["score"] - x["b"]["score"]))
        hi_, lo_ = (g["a"], g["b"]) if g["a"]["score"] > g["b"]["score"] else (g["b"], g["a"])
        riv_cap += f" The biggest gap is between the {link(hi_)} ({hi_['score']}) and the {link(lo_)} ({lo_['score']}), in the {g['type']} class."
        cl = min(riv, key=lambda x: abs(x["a"]["score"] - x["b"]["score"]))
        if cl is not g:
            riv_cap += f" The closest match is the {link(cl['a'])} ({cl['a']['score']}) and the {link(cl['b'])} ({cl['b']['score']})."

    # ---------- questions
    faqs = []
    fa, fb = ctx.brand_life(a), ctx.brand_life(b)
    if both:
        l2 = both[-1]
        n2 = (ia[l2]["tests"], ib[l2]["tests"])
        x, y = ia[both[0]], ib[both[0]]
        better = None if abs(x["ratio"] - y["ratio"]) < 0.05 else (a if x["ratio"] < y["ratio"] else b)
        far = "100,000 miles or more" if l2.startswith("100") else f"{l2} miles" if l2 != "20,000 and over" else "more than 20,000 miles"
        faqs.append({"q": f"Which lasts longer, {a} or {b}?", "a":
                     (("They last about as long as each other. " if abs(fa["half"] - fb["half"]) < 1 else f"{a if fa['half'] > fb['half'] else b} bikes stay on the road longer. ")
                      + f"Half of {a} motorcycles over 125 cc are off the road by {fa['half']:g} years old, against {fb['half']:g} for {b}, for any reason, including crashes and theft. "
                      if fa and fb else "There aren't enough records to say how long each brand's bikes last. ")
                     + (f"The records also show that {better} motorcycles hold up better past 20,000 miles, compared with similar bikes. " if better
                        else "The records also show that both brands hold up about equally well past 20,000 miles, compared with similar bikes. ")
                     + f"Both get a long way: I have {fmt(n2[0])} {a} inspections and {fmt(n2[1])} {b} inspections at {far}. "
                     "Check a bike's service history, whatever the badge."})
    names = lambda ts: join_and([low(t["label"]) for t in ts[:4]])
    la, lb = (sorted(by(k), key=lambda t: -abs(t["a"] - t["b"])) for k in ("a", "b"))
    if la and lb:
        ans = f"On reliability, it depends on the bike: {a} scores higher for {names(la)}, and {b} for {names(lb)}. "
    elif la or lb:
        w_, ts = (a, la) if la else (b, lb)
        ans = f"On reliability, {w_} scores higher for {names(ts)}. " + (f"The other types are close. " if len(types) > len(ts) else "")
    else:
        ans = f"On reliability, the types you can compare are too close to call: {a} and {b} score {join_and([str(t['a']) + ' and ' + str(t['b']) + ' for ' + low(t['label']) for t in types])}. "
    faqs.append({"q": f"Is it better to buy {an(a)} or {an(b)}?", "a":
                 ans + f"The highest scores are {best['a'][0]['score']} for the {link(best['a'][0])} and {best['b'][0]['score']} for the {link(best['b'][0])}. "
                 "Ride both, and compare servicing prices near you."})
    if len(riv) >= 3:
        more = sorted(riv, key=lambda x: abs(x["a"]["score"] - x["b"]["score"]))
        faqs.append({"q": f"Which {a} and {b} models are closest rivals?", "a":
                     "Going by type, size and age, they include " + join_and([f"the {link(x['a'])} and {link(x['b'])}" for x in riv[:3]]) + ". "
                     f"The biggest difference in score is {abs(more[-1]['a']['score'] - more[-1]['b']['score'])} points, between the {link(more[-1]['a'])} and {link(more[-1]['b'])}. "
                     "The rival models table has their scores."})
    gap = max(types, key=lambda t: abs(t["a"] - t["b"])) if types else None
    if gap:
        g_ = lead(gap["a"], gap["b"])
        nm, hi, lo_ = (a, gap["a"], gap["b"]) if gap["a"] >= gap["b"] else (b, gap["b"], gap["a"])
        faqs.append({"q": f"Is {a} or {b} more reliable for {low(gap['label'])}?", "a":
                     (f"{nm} is, with an average score of {hi} out of 100 against {lo_}. " if g_
                      else f"They're too close to call: {a} averages {gap['a']} out of 100 and {b} {gap['b']}. ")
                     + f"That covers {gap['na']} {a} and {gap['nb']} {b} models. The [{low(gap['label'])} ranking](/types/{gap['slug']}/) covers every brand."})
    if a in CR and b in CR:
        faqs.append({"q": f"What did Consumer Reports find about {a} and {b}?", "a":
                     f"In its 2015 survey, the figure was {CR[a]}% for {a} and {CR[b]}% for {b}. {CR_WHAT} "
                     f"My scores use inspections and recalls. Read {CR_LINK}."})
    h1 = f"{a} vs {b} Reliability: What The Records Say"
    tests = (sum(m["score"]["tests"] for m in ga), sum(m["score"]["tests"] for m in gb))
    return {
        "slug": slug_of(a, b), "url": f"/compare/{slug_of(a, b)}/", "a": a, "b": b, "aUrl": A["url"], "bUrl": B["url"],
        "aSlug": A["slug"], "bSlug": B["slug"], "weight": weight,
        "title": h1, "h1": h1,
        "description": f"{a} vs {b} reliability compared by bike type, size and high mileage, with common problems, recalls and rival models.",
        "scores": {"a": sa, "b": sb, "brandA": A["score"]["v"], "brandB": B["score"]["v"], "lead": "" if mixed else top, "mixed": mixed, "ma": round(ma), "mb": round(mb), "matched": many, "testsA": tests[0], "testsB": tests[1],
                   "inspA": ctx.part_score(ga, "insp"), "inspB": ctx.part_score(gb, "insp"),
                   "milesA": ctx.part_score(ga, "miles"), "milesB": ctx.part_score(gb, "miles"), "recA": qa, "recB": qb,
                   "modelsA": len(ga), "modelsB": len(gb)},
        "capsule": cap, "paras": paras, "types": types, "sizes": sizes, "wins": [wa, wb],
        "miles": [{"label": l, "a": ia.get(l), "b": ib.get(l)} for l in labels], "milesCapsule": miles_cap,
        "cats": cats, "problemsCapsule": prob_cap, "owners": owners, "recallsCapsule": rec_cap,
        "rivals": riv, "rivalsCapsule": riv_cap, "best": best, "worst": worst, "faqs": faqs[:6],
    }


def build(ctx):
    pages = [build_pair(a, b, w, ctx) for a, b, w in PAIRS]
    for p in pages:            # other comparisons that share a brand, most-searched first
        p["more"] = [{"url": q["url"], "name": f"{q['a']} vs {q['b']}"} for q in pages
                     if q is not p and {q["a"], q["b"]} & {p["a"], p["b"]}][:8]
    sure = [p for p in pages if p["scores"]["lead"]]
    top = max([p for p in sure if p["scores"]["matched"]], key=lambda p: abs(p["scores"]["ma"] - p["scores"]["mb"]))
    k, kx = sum(not p["scores"]["lead"] and not p["scores"]["mixed"] for p in pages), sum(p["scores"]["mixed"] for p in pages)
    note = ([f"{k} {'is' if k == 1 else 'are'} too close to call"] if k else []) + ([f"{kx} {'depends' if kx == 1 else 'depend'} on how you compare them"] if kx else [])
    w = top["a"] if top["scores"]["lead"] == "a" else top["b"]
    hub = {
        "title": "Motorcycle Brand Comparisons: Which Is More Reliable?", "h1": "Motorcycle Brand Comparisons: Which Is More Reliable?",
        "description": f"{len(pages)} motorcycle brand comparisons by reliability, high mileage, problems and recalls, matched by bike type and size.",
        "capsule": (f"**Choose two brands to compare their reliability, common problems, recalls and how they hold up at high mileage.** "
                    + (f"Of these {len(pages)} pairs, {join_and(note)}. " if note else "") +
                    f"The biggest gap for the same types of bike is between {top['a']} and {top['b']}, where {w} scores higher."),
        "faqs": [
            {"q": "Which motorcycle brands can I compare?", "a":
             f"There are {len(pages)} comparisons of the brands people compare most: {join_and(sorted({x for p in pages for x in (p['a'], p['b'])}))}. "
             "Both brands need enough similar bikes in the records for a fair comparison. "
             "For any other brand, use its own page or the [full brand ranking](/most-reliable-motorcycle-brands/)."},
            {"q": "Why not just compare brand scores?", "a":
             "Brands build different kinds of bikes. Honda makes scooters and small commuters, for example, while Harley-Davidson mostly makes big cruisers. "
             "So each comparison covers motorcycles over 125 cc, then matches bike types, engine sizes and rival models. "
             "A brand can score higher overall and still be behind for the type of bike you want."},
            {"q": "When are two brands too close to call?", "a":
             f"When their scores are less than {CLOSE} points apart. A gap that small is too close to matter when you choose a bike. "
             "In that case, compare the models you're considering and check each bike's service history."},
            {"q": "Do the brand comparisons include running costs?", "a":
             "No. I have some [repair prices](/problems/#costs), but not enough to compare every pair fairly. "
             "A brand can be reliable and still cost more to service. "
             "Before you buy, ask a local dealer or mechanic for prices for the model's main services."},
        ]}
    return {"hub": hub, "pages": pages}
