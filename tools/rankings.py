"""The ranking pages.

/most-reliable-motorcycles/            every year's records together; the year in the title updates itself
/most-reliable-motorcycles/2015/       that year's inspections only, plus how bikes first registered that year
                                       have held up since (people searching for a year can mean either)
/most-reliable-motorcycle-brands/      brands

Rules, the same on every page: motorcycles over 125 cc (smaller ones have their own list), no scooters,
step-throughs, three-wheelers or mixed "unspecified" records, 500+ inspections, and no bikes built
mostly before 1990.

"{YEAR}" is filled in when the site is built. The functions in functions/most-reliable-* keep it current,
changing only years that come after "most reliable ... in". Never use that wording for a past year on the
main page or the brand page: link to a past year as "2015 ranking" instead.
"""
from collections import defaultdict

import page_data as pd
import reliability_score as rs
from site_copy import HI_PRIOR, METHOD, TYPE_LABEL, cap1, fmt, high_mileage, join_and, low, per100, r1, title_case

HUB = "/most-reliable-motorcycles/"
BRANDS = "/most-reliable-motorcycle-brands/"
NEW_FROM = 2016
FIRST_MIN = 300         # inspections since, for bikes first registered in a given year
BRAND_YEAR_MIN = 3000   # inspections a brand needs in one year, across at least three models
CATS = {"Electrical & lights": "Lights and electrics", "Brakes & ABS": "Brakes", "Wheels & bearings": "Tyres, wheels and bearings",
        "Suspension & steering": "Suspension and steering", "Final drive": "Chain and final drive", "Engine": "Engine and exhaust",
        "Frame & bodywork": "Frame and bodywork", "Fuel system": "Fuel system", "Clutch & gearbox": "Clutch and gearbox"}
RULES_CHANGED = {2012, 2018}      # fail rates aren't comparable with the year before


def link(x, name="name"):
    return f"[{x[name]}]({x['url']})"


def sc(xs, name="name"):
    return join_and([f"the {link(x, name)} ({x['score']})" for x in xs])


def small(m):
    return pd.scored(m) and pd.is_motorcycle(m) and 0 < (m["cc"] or 0) <= 125 and pd.modern(m)


def by_score(ms):
    return sorted(ms, key=lambda m: (-m["score"]["v"], -m["score"]["tests"], m["url"]))


# ======================= one year =======================

def year_page(y, ctx, scores):
    allr = sorted(scores[y], key=lambda x: (-x["score"], -x["tests"], x["m"]["url"]))
    ok = [x for x in allr if x["tests"] >= pd.MIN_RANK and pd.modern(x["m"]) and x["m"]["cc"]]
    big = [x for x in ok if pd.full_size(x["m"])]
    out = lambda x: {"name": x["m"]["name"], "short": x["m"]["short"], "url": x["m"]["url"], "score": x["score"], "own": True, "classic": False,
                     "conf": "high" if x["tests"] >= 2000 else "medium", "tests": x["tests"], "fail": x["fail"], "exp": x["exp"]}
    rows = [out(x) for x in big]
    top = rows[:3]
    info = ctx.year_info[y]
    frate = lambda yy: 100 * ctx.year_info[yy]["fails"] / ctx.year_info[yy]["tests"]
    prev = y - 1 if y - 1 in scores else None

    cap = (f"**The most reliable motorcycle in {y} was the {link(top[0])}**, which scored {top[0]['score']} out of 100 on that year's inspections, "
           f"followed by {sc(top[1:])}. That's out of {len(rows)} motorcycles over 125 cc with at least {pd.MIN_RANK} inspections that year. "
           f"A score of 50 is average.")
    paras = [f"Leaving out wear items, {r1(top[0]['fail'])} in every 100 {top[0]['name']} inspections failed in {y}, "
             f"against {r1(top[0]['exp'])} for bikes of the same size, age and mileage."]
    t10 = [r["url"] for r in rows[:10]]
    if prev:
        before = [x["m"]["url"] for x in sorted(scores[prev], key=lambda x: (-x["score"], -x["tests"], x["m"]["url"]))
                  if x["tests"] >= pd.MIN_RANK and pd.modern(x["m"]) and pd.full_size(x["m"])][:10]
        new = [r for r in rows[:10] if r["url"] not in before]
        gone = [ctx.by_url[u] for u in before if u not in t10]
        if new:
            paras.append(f"**New to the top 10 since {prev}:** " + join_and([link(r) for r in new]) + "."
                         + (" **Dropped out:** " + join_and([f"[{m['name']}]({m['url']})" for m in gone]) + "." if gone else ""))
        else:
            paras.append(f"The top 10 were the same bikes as in {prev}, though not necessarily in the same order.")

    sizes = []
    for lab, lo, hi in pd.SIZES:
        xs = [out(x) for x in ok if lo <= x["m"]["cc"] <= hi][:3]
        if len(xs) >= 3:
            sizes.append({"label": lab, "rows": xs})

    # brands: the same average as the main brand score, from this year only
    acc = defaultdict(lambda: [0, 0.0, 0])
    for x in allr:
        if pd.full_size(x["m"]) and pd.modern(x["m"]):
            a = acc[x["m"]["make"]]
            a[0] += x["tests"]; a[1] += x["L"] * x["tests"]; a[2] += 1
    brands = [{"name": mk, "url": ctx.brand[mk]["url"], "score": rs.to_score(s / n), "tests": n, "models": k, "own": True, "classic": False,
               "conf": "high" if n >= 10000 else "medium"}
              for mk, (n, s, k) in acc.items() if n >= BRAND_YEAR_MIN and k >= 3 and mk in ctx.brand]
    brands.sort(key=lambda b: (-b["score"], -b["tests"]))
    bcap = (f"**{brands[0]['name']} was the most reliable brand in {y}**, with an average score of {brands[0]['score']} for its motorcycles over 125 cc, "
            f"followed by {join_and([b['name'] + ' (' + str(b['score']) + ')' for b in brands[1:3]])}. "
            f"To be ranked, a brand needs at least three models and {fmt(BRAND_YEAR_MIN)} inspections that year.")

    # what failed
    n = info["tests"]
    cats = sorted([{"label": CATS[k], "rate": round(100 * v / n, 1)} for k, v in ctx.year_cats[y].items() if k in CATS], key=lambda c: -c["rate"])[:7]
    fcap = f"**{r1(frate(y))} in every 100 motorcycle and scooter inspections failed in {y}**, out of {fmt(n)}"
    if prev and y in RULES_CHANGED:
        fcap += f". Don't compare that with {prev}, because the inspection rules changed in {y}."
    elif prev:
        d = frate(y) - frate(prev)
        fcap += (f", about the same as in {prev}." if abs(d) < 0.15 else f", {'up' if d > 0 else 'down'} from {r1(frate(prev))} in {prev}.")
    else:
        fcap += "."
    fcap += (f" The most common failure was {low(cats[0]['label'])} ({r1(cats[0]['rate'])} in every 100), "
             f"followed by {join_and([low(c['label']) + ' (' + r1(c['rate']) + ')' for c in cats[1:3]])}.")

    low_rows = rows[::-1][:5]
    # bikes first registered that year, in every inspection since
    first = []
    for m in ctx.models:
        if pd.is_motorcycle(m) and pd.full_size(m):
            v = ctx.fy.get(m["url"], {}).get(y)
            if v and v[0] >= FIRST_MIN and v[2] > 0:
                first.append({"name": m["name"], "url": m["url"], "tests": v[0], "fail": round(100 * v[1] / v[0], 1),
                              "exp": round(100 * v[2] / v[0], 1), "r": (v[1] + HI_PRIOR) / (v[2] + HI_PRIOR)})
    first.sort(key=lambda x: (x["r"], x["url"]))
    held, held_low, hcap = [], [], ""
    if len(first) >= 15:
        held = [x for x in first if x["r"] <= 0.9][:8]
        held_low = [x for x in first[::-1] if x["r"] >= 1.15][:4]
        if len(held) >= 3:
            hcap = (f"**Of the bikes first registered in {y}, the {join_and([link(x) for x in held[:3]])} have held up best.** "
                    f"These figures cover every inspection of those bikes up to {ctx.years[-1]}, compared with similar bikes each year. "
                    f"That makes this the list to use if you're buying a {y} bike. {len(first)} models have at least {FIRST_MIN} inspections.")
        else:
            held = []

    faqs = []
    lo = low_rows[0]
    faqs.append({"q": f"What was the least reliable motorcycle in {y}?", "a":
                 f"The {link(lo)} had the lowest score in {y}, with {lo['score']} out of 100. "
                 f"Leaving out wear items, {r1(lo['fail'])} in every 100 inspections failed, against {r1(lo['exp'])} for similar bikes. "
                 f"Next lowest were {sc(low_rows[1:3])}. Only motorcycles over 125 cc with at least {pd.MIN_RANK} inspections that year are ranked."})
    bl = brands[-1]
    faqs.append({"q": f"Which motorcycle brand was the most reliable in {y}?", "a":
                 f"{brands[0]['name']}, with an average score of {brands[0]['score']} from {fmt(brands[0]['tests'])} inspections of its motorcycles over 125 cc. "
                 f"Of the {len(brands)} brands with enough inspections that year, {bl['name']} scored lowest, with {bl['score']}. "
                 f"For all years together, see the [brand ranking]({BRANDS})."})
    s125 = next((s for s in sizes if s["label"].startswith("125")), None)
    if s125:
        faqs.append({"q": f"What was the most reliable 125 in {y}?", "a":
                     f"The {link(s125['rows'][0])}, with {s125['rows'][0]['score']} out of 100. "
                     f"It's followed by {sc(s125['rows'][1:])}. "
                     "This group covers motorcycles of 125 cc and under, and leaves out scooters and step-throughs. They're compared with other small bikes, not with bigger ones."})
    if held:
        h0 = held[0]
        extra = ""
        if held_low:
            extra = f" The {join_and([link(x) for x in held_low[:2]])} {'have' if len(held_low) > 1 else 'has'} done worst against similar bikes."
        faqs.append({"q": f"Which {y} motorcycle is the best to buy used?", "a":
                     f"On reliability alone, the {link(h0)} first registered in {y} has the best record. Leaving out wear items, "
                     f"{r1(h0['fail'])} in every 100 inspections failed, against {r1(h0['exp'])} for similar bikes.{extra} "
                     "Whichever bike you choose, check its service history and make sure every recall repair has been done."})
    faqs.append({"q": f"How are the {y} scores worked out?", "a":
                 f"They only use inspections carried out in {y}. Each bike is compared with others of the same engine size, age and mileage that year, and failures of wear items are left out. "
                 "Bikes with fewer inspections are scored closer to their brand's average, so one lucky result can't put them at the top. "
                 f"The main score also counts recalls and high mileage, so the two can differ. See [how the yearly scores work]({METHOD}#yearly)."})
    if len(faqs) < 4:
        faqs.append({"q": f"Why isn't every motorcycle ranked for {y}?", "a":
                     f"A bike needs at least {pd.MIN_RANK} inspections in {y} to be ranked. With fewer, a few unlucky results could change its place. "
                     "Very new bikes usually aren't inspected until they're three years old, so they join later."})
    h1 = f"Most Reliable Motorcycles In {y}"
    return {
        "year": y, "url": f"{HUB}{y}/", "title": f"{h1}: Scores And Rankings", "h1": h1,
        "description": f"See the most reliable motorcycles in {y}, ranked by that year's {fmt(n)} inspections, with scores by engine size and brand.",
        "capsule": cap, "paras": paras, "rows": rows, "sizes": sizes, "brands": brands, "brandsCapsule": bcap,
        "cats": cats, "failCapsule": fcap, "low": low_rows, "held": held, "heldLow": held_low, "heldCapsule": hcap,
        "tests": n, "failRate": round(frate(y), 1), "miles": info["miles"], "faqs": faqs[:6],
        "h2": {"top": title_case(f"what was the most reliable motorcycle in {y}?"),
               "held": title_case(f"which {y} motorcycles have held up best?"),
               "sizes": title_case(f"the most reliable motorcycles of {y} by engine size"),
               "brands": title_case(f"the most reliable motorcycle brands of {y}"),
               "fails": title_case(f"what failed most often in {y}"),
               "low": title_case(f"the lowest scores in {y}"), "faq": "Frequently Asked Questions"},
    }


# ======================= the main ranking =======================

def hub(ctx, years):
    big = by_score([m for m in ctx.models if pd.rankable(m)])
    rows = [pd.row(m) for m in big]
    top = rows[:3]
    new = [m for m in big if ctx.recent_share(m) >= 0.5 and m["score"]["v"] > 50]
    newr = [pd.row(m) for m in new[:12]]
    tiny = [pd.row(m) for m in by_score([m for m in ctx.models if small(m)])[:5]]
    sizes = [{"label": pd.SIZES[0][0], "rows": tiny}]
    for lab, lo_, hi_ in pd.SIZES[1:]:
        sizes.append({"label": lab, "rows": [pd.row(m) for m in big if lo_ <= m["cc"] <= hi_][:5]})
    types = []
    for t in ctx.types:
        if t["slug"] in pd.NOT_MOTORCYCLE or t["slug"] in ("classic", "minibike"):
            continue
        xs = [m for m in big if pd.in_type(m, t["slug"]) and m["score"]["v"] > 50]
        if xs:
            types.append({"label": cap1(TYPE_LABEL[t["slug"]][0]), "url": t["url"], "best": pd.row(xs[0])})
    types.sort(key=lambda t: t["label"])

    hm = []
    for m in big:
        if m["score"]["v"] > 50:
            h = high_mileage({"url": m["url"]}, ctx.by_url)
            if h and h[0] <= 0.9 and h[1]["hiTests"] >= 1000:
                steps = ctx.hm.get(m["url"], {})
                hm.append((h[0], m, h[1], sum(v[0] for s, v in steps.items() if pd.STEP_FROM[s] >= 60000)))
    hm.sort(key=lambda v: (v[0], v[1]["url"]))
    high = [pd.row(m, fail=r1(lk["hiFail"]), exp=r1(lk["hiExp"]), hiTests=lk["hiTests"], over60=far) for _, m, lk, far in hm[:8]]

    often = defaultdict(int)
    for p in years:
        for r in p["rows"][:10]:
            often[r["url"]] += 1
    steady = sorted(often.items(), key=lambda x: (-x[1], x[0]))[:3]
    steady = [{"name": ctx.by_url[u]["name"], "url": u, "n": k} for u, k in steady]
    lows = [pd.row(m) for m in big[::-1][:8]]
    classics = sum(1 for m in ctx.models if pd.scored(m) and pd.is_motorcycle(m) and pd.full_size(m) and not pd.modern(m))

    cap = (f"**The most reliable motorcycle in {{YEAR}} is the {link(top[0])}**, with a reliability score of {top[0]['score']} out of 100, "
           f"followed by {sc(top[1:])}. They rank highest out of {len(rows)} motorcycles over 125 cc with at least {pd.MIN_RANK} inspections. "
           f"The scores use inspections from {ctx.years[0] - 1} to {ctx.years[-1]}, and recalls.")
    paras = [f"**The most consistent bikes:** {join_and(['the ' + link(s) + ' (' + str(s['n']) + ' years)' for s in steady])} "
             f"made the yearly top 10 most often between {years[0]['year']} and {years[-1]['year']}.",
             f"The ranking leaves out scooters, {classics} motorcycles built mostly before 1990, and records that mix several models. "
             f"The [classics](/types/classic/) and [scooters](/types/scooter/) have their own rankings."]
    ncap = (f"**The highest-scoring newer motorcycles are {sc(newr[:3])}.** At least half the inspections for each bike here "
            f"are of bikes first registered in {NEW_FROM} or later. Check which ones are still sold new where you live. "
            "Newer bikes have had less time to show how they age.")
    hcap = (f"**The motorcycles with the best high-mileage records are {join_and(['the ' + link(x) for x in high[:4]])}.** "
            "Past 20,000 miles, each has clearly fewer failures than similar bikes, plus an above-average score and at least 1,000 high-mileage inspections.")
    scap = (f"**The most reliable motorcycle of 125 cc or less is the {link(tiny[0])} ({tiny[0]['score']}).** "
            + " ".join(f"From {low(s['label']).replace('over 900 cc', 'above 900 cc')}, it's the {link(s['rows'][0])} ({s['rows'][0]['score']})." if not s["label"].startswith("Over")
                       else f"Over 900 cc, it's the {link(s['rows'][0])} ({s['rows'][0]['score']})." for s in sizes[1:]))
    mid = [m for m in big if m["cc"] <= 500][:1][0]
    # No lifespans for single models: some pages hold a few older bikes recorded under a similar name, which
    # made models launched around 2007 look as if they last 22 years. Sizes and brands are big enough to absorb that.
    B = ctx.life_big
    life_cap = (f"**Half of motorcycles over 125 cc are off the road by about {round(B['half'])} years old, and {B['at20']}% are still in use at 20.** "
                f"The typical last recorded mileage is {fmt(B['miles'])}, but 1 in 10 had passed {fmt(B['top'])}. "
                "That isn't how long the engine lasts, because bikes also leave the road after crashes, theft, export or storage.")
    faqs = [
        {"q": "What are the five most reliable motorcycles?", "a":
         f"The top five are {sc(rows[:5])}. The numbers are reliability scores out of 100, where 50 is average. "
         f"They only count motorcycles over 125 cc with at least {pd.MIN_RANK} inspections, so rare bikes can't reach the top by luck."},
        {"q": "What is the most reliable motorcycle to buy new?", "a":
         f"Among newer bikes, it's the {link(newr[0])}, with a score of {newr[0]['score']}. Next are {sc(newr[1:3])}. "
         "Brand-new models can't be scored yet, because bikes usually aren't inspected until they're three years old. For those, check the model's recalls and how earlier versions have done."},
        {"q": "Which motorcycle lasts the longest?", "a":
         f"Bigger bikes stay on the road longest: half of those over 900 cc are still in use at {ctx.life_sizes[-1][1]['half']:g} years old. I don't have reliable lifespans for single models. "
         f"The {link(high[0])} has the best record past 20,000 miles, compared with similar bikes: {high[0]['fail']} in every 100 inspections fail, against {high[0]['exp']}. "
         f"I also have {fmt(high[0]['over60'])} inspections of it at 60,000 miles or more. How well a bike has been looked after matters more as the miles build up."},
        {"q": "What is the most reliable motorcycle under 500 cc?", "a":
         f"From 126 to 500 cc, it's the [{mid['name']}]({mid['url']}), with a score of {mid['score']['v']}. "
         f"At 125 cc or less, it's the {link(tiny[0])} ({tiny[0]['score']}). "
         "Each bike is compared with others of a similar size, so small bikes aren't judged against big tourers."},
        {"q": "What are the least reliable motorcycles?", "a":
         f"The lowest scores belong to {sc(lows[:4])}. That means they fail inspections more often than similar bikes, or have more recalls. "
         "It doesn't mean every one is bad, so check the bike's own history and its model page before you rule it out."},
        {"q": "Is this ranking based on owner reviews?", "a":
         "No. It's based on official inspection results and recalls, so popularity and brand reputation don't affect it. "
         "Owner complaints appear on each model's page but don't change its score. "
         f"The [methodology page]({METHOD}#score) explains how the score works."},
    ]
    h1 = "Most Reliable Motorcycles In {YEAR}"
    return {
        "title": h1 + ": Ranked By Records", "h1": h1, "url": HUB,
        "description": f"See the most reliable motorcycles in {{YEAR}}, ranked from official inspections and recalls. Compare newer bikes, sizes, types and past years.",
        "capsule": cap, "paras": paras, "rows": rows, "newer": newr, "newerCapsule": ncap, "sizes": sizes, "sizesCapsule": scap, "types": types,
        "lifeCapsule": life_cap, "lifeBikes": ctx.life_bikes,
        "life": [dict(label=lab, **lf) for (lab, _, _), (_, lf) in zip(pd.SIZES, ctx.life_sizes)],
        "high": high, "highCapsule": hcap, "low": lows, "steady": steady, "faqs": faqs,
        "years": [{"year": p["year"], "url": p["url"], "top": p["rows"][:3], "brand": p["brands"][0], "n": len(p["rows"])} for p in years[::-1]],
        "h2": {"top": title_case("what is the most reliable motorcycle in {YEAR}?"),
               "newer": title_case("the most reliable newer motorcycles to buy in {YEAR}"),
               "sizes": "The Most Reliable Motorcycles By Engine Size", "types": "The Most Reliable Motorcycle Of Each Type",
               "high": "The Best Motorcycles For High Mileage", "life": "How Long Do Motorcycles Last?", "years": "Reliability Scores For Every Year",
               "low": "The Least Reliable Motorcycles", "faq": "Frequently Asked Questions"},
    }


# ======================= brands =======================

def mostly_scooters(b, ctx):
    """75% or more of the brand's inspections are of scooters, mopeds or step-throughs."""
    ms = [m for m in ctx.of_brand[b["make"]] if m.get("score")]
    n = sum(m["score"]["tests"] for m in ms)
    s = sum(m["score"]["tests"] for m in ms
            if set(m["types"]) & {"scooter", "moped", "underbone"} or (not m["types"] and pd.UNTYPED_SCOOTER.search(m["name"])))
    return bool(n) and s / n >= 0.75


def brand_page(ctx, compare):
    ranked = [b for b in ctx.brands if b.get("score") and not b["noindex"] and not b["score"].get("estimate") and not b["score"]["classic"]
              and b["score"]["conf"] in ("high", "medium")]
    ranked.sort(key=lambda b: (-b["score"]["v"], -b["score"]["tests"]))
    rows, scooters = [], []
    for b in ranked:
        ms = ctx.members(b)
        ok = by_score([m for m in ms if pd.scored(m)])
        hi = ctx.high(ms)
        (scooters if mostly_scooters(b, ctx) else rows).append({"name": b["make"], "url": b["url"], "score": b["score"]["v"], "conf": b["score"]["conf"], "own": True, "classic": False,
                     "tests": b["score"]["tests"], "models": b["score"]["models"],
                     "insp": ctx.part_score(ms, "insp"), "miles": ctx.part_score(ms, "miles"), "recalls": ctx.part_score(ms, "recalls"),
                     "best": pd.row(ok[0]) if ok else None, "worst": pd.row(ok[-1]) if len(ok) > 1 else None, "high": hi[0] if hi else None})
    hi_rows = [r for r in rows if r["conf"] == "high"]
    top, lows = rows[:3], rows[::-1][:5]
    b_ = lambda xs: join_and([f"[{x['name']}]({x['url']}) ({x['score']})" for x in xs])
    majors = ["Honda", "Yamaha", "Kawasaki", "Suzuki"]
    jp = [r for r in rows if r["name"] in majors]
    jn = sum(r["tests"] for r in jp)
    jall = [m for mk in majors for m in ctx.members(ctx.brand[mk])]
    rest = [m for r in rows if r["name"] not in majors for m in ctx.members(ctx.brand[r["name"]])]
    js, os_ = pd.group_score(jall), pd.group_score(rest)
    high = sorted([r for r in rows if r["high"] and r["high"]["tests"] >= 5000], key=lambda r: r["high"]["ratio"])[:8]
    bigm = [r for r in rows if r["tests"] >= 200000]
    life = []
    for r in rows:
        lf = ctx.brand_life(r["name"]) if r["tests"] >= 10000 else None
        if lf:
            life.append(dict(name=r["name"], url=r["url"], **lf))
    life.sort(key=lambda x: (-x["half"], x["name"]))
    life_cap = (f"**{life[0]['name']} motorcycles stay on the road longest: half of those over 125 cc are still in use at {life[0]['half']:g} years old.** "
                f"Next are {join_and([x['name'] + ' (' + format(x['half'], 'g') + ')' for x in life[1:4]])}. For all brands together, it's {ctx.life_big['half']:g}. "
                "This isn't engine life: crashes, theft, export, storage and the kinds of bike each brand sells all affect it.")
    cap = (f"**The most reliable motorcycle brand in {{YEAR}} is {top[0]['name']}**, with a score of {top[0]['score']} out of 100, followed by {b_(top[1:])}. "
           f"That's out of {len(rows)} motorcycle brands with enough inspections to compare, where 50 is average.")
    paras = []
    if bigm and bigm[0]["name"] != top[0]["name"]:
        paras.append(f"**Among the biggest brands** (at least 200,000 inspections), {bigm[0]['name']} scores highest, with {bigm[0]['score']}, "
                     f"followed by {b_(bigm[1:4])}.")
    paras.append("A brand's score is the average for its models, and models with more inspections count for more. "
                 "It includes any scooters and small bikes the brand makes, so two brands can be hard to compare directly. "
                 "The [brand comparisons](/compare/) match bike types and sizes.")
    paras.append(f"**Scooter brands are listed separately**, because at least three quarters of their inspections are of scooters or mopeds. "
                 f"{scooters[0]['name']} scores highest ({scooters[0]['score']}), followed by {b_(scooters[1:3])}.")
    gap = js - os_
    jcap = ((f"**Going by the records, the four big Japanese brands together aren't more reliable than the rest.** " if gap <= -pd_close()
             else f"**Going by the records, the four big Japanese brands together are more reliable than the rest.** " if gap >= pd_close()
             else "**Going by the records, the four big Japanese brands together are about as reliable as the rest.** ")
            + f"Honda, Yamaha, Kawasaki and Suzuki average {js} out of 100 across {fmt(jn)} inspections, against {os_} for the other ranked brands. "
            + f"They also differ from each other: {b_(jp)}.")
    hcap = (f"**{high[0]['name']} has the best high-mileage record of any brand**, with {abs(round(100 * (high[0]['high']['ratio'] - 1)))}% fewer failures "
            f"past 20,000 miles than similar bikes. Next are {join_and([r['name'] for r in high[1:4]])}. "
            "Each has at least 5,000 high-mileage inspections.")
    lcap = (f"**{lows[0]['name']} has the lowest score, with {lows[0]['score']} out of 100**, followed by {b_(lows[1:4])}. "
            "A low score is an average, so some of a brand's models can still be good. Check the model's page before you decide.")
    faqs = [
        {"q": "Which motorcycle brand has the fewest problems?", "a":
         f"{top[0]['name']} does, going by its score of {top[0]['score']} out of 100. "
         + (f"Among brands with the most data, it's {hi_rows[0]['name']} ({hi_rows[0]['score']}). " if hi_rows[0]["name"] != top[0]["name"] else f"Next are {b_(top[1:])}. ") +
         "That compares failed inspections with bikes of the same size, age and mileage, and also counts recalls. It doesn't count owner complaints, because popular brands get more of them."},
        {"q": "Why doesn't this match the Consumer Reports ranking?", "a":
         "They measure different things. Consumer Reports surveyed owners in 2015 about bikes bought new between 2008 and 2014, and Yamaha did best. "
         "My score uses official inspections and recalls, and covers far more bikes and a longer period. "
         "Read [what that survey measured](/blog/consumer-reports-motorcycle-reliability/)."},
        {"q": "Are Japanese motorcycles more reliable than European ones?", "a":
         f"Not as a rule. The four big Japanese brands average {js}, and the other ranked brands average {os_}, where 50 is average. "
         f"Among European brands, BMW scores {ctx.brand['BMW']['score']['v']}, Triumph {ctx.brand['Triumph']['score']['v']} and Ducati {ctx.brand['Ducati']['score']['v']}, so the brand and model matter more than the region."},
        {"q": "Which motorcycle brand lasts the longest?", "a":
         f"{life[0]['name']} motorcycles stay on the road longest: half of those over 125 cc are still in use at {life[0]['half']:g} years old. Past 20,000 miles, {high[0]['name']} has the fewest failures compared with similar bikes. "
         "Bikes with very high mileage have often been well looked after, so a bike's service history matters as much as its badge."},
        {"q": "What are the least reliable motorcycle brands?", "a":
         f"The lowest-scoring brands are {b_(lows[:4])}. Small brands need at least 5,000 inspections to be ranked. "
         "Even a low-scoring brand can make good models, so look up the exact bike you want."},
        {"q": "Why are some motorcycle brands missing?", "a":
         "Some brands have too few inspections, and others only have classics or estimated scores. "
         "Ranking them could be misleading, because a handful of bikes would decide the result. Brands that have their own page still show their models and recalls there."},
    ]
    h1 = "Most Reliable Motorcycle Brands In {YEAR}"
    return {
        "title": h1 + ": Ranked By Records", "h1": h1, "url": BRANDS,
        "description": f"See the most reliable motorcycle brands in {{YEAR}}: {len(rows)} brands ranked by inspections, recalls and high mileage, plus scooters.",
        "capsule": cap, "paras": paras, "rows": rows, "scooters": scooters, "japanCapsule": jcap, "highRows": high, "highCapsule": hcap, "life": life, "lifeCapsule": life_cap, "low": lows, "lowCapsule": lcap,
        "compare": [{"url": p["url"], "name": f"{p['a']} vs {p['b']}"} for p in compare["pages"]], "faqs": faqs,
        "h2": {"top": title_case("what is the most reliable motorcycle brand in {YEAR}?"), "table": "How The Brands Compare", "scooters": "The Most Reliable Scooter Brands",
               "japan": "Are Japanese Motorcycles The Most Reliable?", "high": "The Best Motorcycle Brands For High Mileage", "life": "How Long Each Brand Stays On The Road",
               "low": "The Least Reliable Motorcycle Brands", "compare": "Compare Two Motorcycle Brands", "faq": "Frequently Asked Questions"},
    }


def pd_close():
    return 3            # score points that count as a real difference, as on the comparison pages


def build(ctx, compare):
    scores = {y: ctx.year_scores(y) for y in ctx.years}
    years = [year_page(y, ctx, scores) for y in ctx.years]
    for i, p in enumerate(years):
        p["prev"] = years[i - 1]["year"] if i else None
        p["next"] = years[i + 1]["year"] if i + 1 < len(years) else None
    return {"hub": hub(ctx, years), "years": years, "brands": brand_page(ctx, compare)}
