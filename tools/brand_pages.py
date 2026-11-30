"""Copy for the brand pages, from what people search for about each brand.

Order on the page (headings use Title Case):
  Are BMW Motorcycles Reliable?          overall, at high mileage, how high, and what to keep in mind
  Most Reliable BMW Motorcycles          search and filters, answer, one ranking, button at the bottom
  Common Problems With BMW Motorcycles
  BMW Recalls By Year
  What BMW Owners Report
  Frequently Asked Questions             from the keyword research

Title and H1 are the same on each page. The number in them is owner complaints (each counted once)
plus repairs owners have logged. Inspections are never called owner records. Brands with fewer than
MIN_OWNER use all their records instead and leave out the word "owner".

Title test: tools/brand_title_test.csv fixes each brand's wording, so a data update never moves a
brand to another group. Each page always shows one version. Delete the file only to start a new test.
"""
import csv
import os
import random
from collections import Counter

import compare_pages as cp
import costs
import page_data as pd
import problem_pages as pp
import rankings as rk
from site_copy import CMP, METHOD, TYPE_LABEL, an, cap1, fmt, join_and, low, r1, recall_index, title_case

MIN_OWNER = 100
TEST_CSV = os.path.join(pd.ROOT, "tools", "brand_title_test.csv")
TEST_SEED = 20261130
TEST_FIELDS = ["url", "brand", "group", "block", "owner_word", "ending"]

# The comparison people search for most, per brand. Every one has its own comparison page.
RIVAL = {"BMW": "Honda", "Honda": "Yamaha", "Yamaha": "Honda", "Kawasaki": "Yamaha", "Suzuki": "Honda", "Harley-Davidson": "Honda",
         "Indian": "Harley-Davidson", "Triumph": "BMW", "Ducati": "BMW"}
# Parts people search for with each brand's name (keyword research, 2026-11)
PART_Q = {"BMW": ["abs", "electrics"], "Harley-Davidson": ["electrics"], "Indian": ["electrics", "engine"], "Victory": ["clutch", "battery"],
          "Suzuki": ["clutch"], "Big Dog": ["electrics"], "Buell": ["battery"]}
PARTS = {
    "abs": ("ABS", "ABS", {"ABS"}, "brakes"),
    "clutch": ("clutch", "the clutch", {"clutch"}, "clutch"),
    "battery": ("charging", "the battery or charging system", pp.TOPIC["battery"]["parts"], "battery"),
    "electrics": ("electrical", "the electrics", {"wiring", "switches", "instruments"} | pp.TOPIC["battery"]["parts"], "battery"),
    "engine": ("engine", "the engine", {"engine", "engine software", "engine oil system", "cooling system"}, None),
}


# ======================= title test =======================

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def month(date):
    return f"{MONTHS[int(date[5:7]) - 1]} {date[:4]}" if date and len(date) >= 7 else (date or "an unknown date")


def owner_counts(b, ctx):
    ms = ctx.of_brand[b["make"]]
    return len(ctx.ids(ms)), sum(len(ctx.repairs.get(m["url"], ())) for m in ms)


def title_test(ctx):
    """{url: row}. Made once, then read back, so a brand never changes group."""
    if os.path.exists(TEST_CSV):
        with open(TEST_CSV, newline="") as f:
            return {r["url"]: r for r in csv.DictReader(f)}
    rnd = random.Random(TEST_SEED)
    live = sorted([b for b in ctx.brands if not b["noindex"]], key=lambda b: (-b["allTests"], b["url"]))
    owner = [b for b in live if sum(owner_counts(b, ctx)) >= MIN_OWNER]
    other = [b for b in live if b not in owner]
    rows, block = [], 0
    arms = [("Records", "Problems"), ("Records", "Issues"), ("Reports", "Problems"), ("Reports", "Issues")]
    for i in range(0, len(owner), 4):
        block += 1
        chunk = owner[i:i + 4]
        if len(chunk) == 4:
            a = rnd.sample(arms, 4)
        elif len(chunk) == 2:                  # two opposite versions keep both words evenly split
            a = rnd.choice([[arms[0], arms[3]], [arms[1], arms[2]]])
            rnd.shuffle(a)
        else:
            a = rnd.sample(arms, len(chunk))
        rows += [dict(zip(TEST_FIELDS, (b["url"], b["make"], "owner", block, w, e))) for b, (w, e) in zip(chunk, a)]
    for i in range(0, len(other), 2):
        block += 1
        a = rnd.sample(["Problems", "Issues"], 2)
        rows += [dict(zip(TEST_FIELDS, (b["url"], b["make"], "other", block, "", e))) for b, e in zip(other[i:i + 2], a)]
    with open(TEST_CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=TEST_FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return {r["url"]: r for r in rows}


def is_scooters(b, ctx):
    if rk.mostly_scooters(b, ctx):
        return True
    ms = ctx.of_brand[b["make"]]
    if any(m["score"]["tests"] for m in ms if m.get("score")):
        return False
    return sum(bool(set(m["types"]) & {"scooter", "moped"}) for m in ms) / len(ms) >= 0.75


# ======================= sentences =======================

def at(label):
    """'100,000 and over' -> '100,000 miles and over'; '40,000 to 60,000' -> '40,000 to 60,000 miles'."""
    return label.replace(" and over", " miles and over") if label.endswith("over") else f"{label} miles"


def versus(ratio):
    d = round(100 * (ratio - 1))
    return "about as many failures as similar bikes" if abs(d) < 5 else f"{abs(d)}% {'fewer' if d < 0 else 'more'} failures than similar bikes"


def brand_copy(b, ctx, compare, test):
    make, sc = b["make"], b["score"]
    ms = ctx.of_brand[make]
    scoot = is_scooters(b, ctx)
    pl = "scooters" if scoot else "motorcycles"
    members = ctx.members(b)
    link = lambda m: f"[{m['short']}]({m['url']})"
    lk = lambda m: f"{link(m)} ({m['score']['v']})"
    comp, reps = owner_counts(b, ctx)
    n_owner = comp + reps
    ids = ctx.ids(ms)
    recs = recall_index(ms)

    # ---------- title and H1
    t = test.get(b["url"]) or {"group": "", "owner_word": "", "ending": "Problems"}
    total = b["allTests"] + len(recs) + n_owner
    q = f"Are {make} {cap1(pl)} Reliable?"
    if t["group"] == "owner" and n_owner:
        what = f"What {fmt(n_owner)} Owner {t['owner_word']} Say"
    elif total >= 50:
        what = f"What {fmt(total)} Records Say"
    else:
        what = "What The Records Say"
    title = f"{q} {what} & Common {t['ending']}"
    word = (t["owner_word"] or "Reports").lower()

    # ---------- are they reliable? overall, high mileage, how high, what to keep in mind
    cmpw = next(w for lo, w in CMP if sc["v"] >= lo)
    peers = "other bikes of their age" if sc.get("classic") else "average"
    est, conf = sc.get("estimate"), sc["conf"]
    hi = ctx.high(members)
    like = ctx.like(members)
    sure = conf in ("high", "medium") and not est
    if est:
        lead = (f"**I can't say whether {make} {pl} are reliable, because there are no scored inspections of them.** "
                "The score shown is only an estimate from similar bikes.")
    elif not sure:
        lead = f"**There isn't enough data to be sure, but the records so far suggest {make} {pl} are {cmpw} {peers}.**"
    else:
        ans = "Yes, " if sc["v"] >= 60 else "No, " if sc["v"] <= 40 else ""
        lead = f"**{ans}{make} {pl} are {cmpw} {peers}, going by the records.**"
    cap = [lead]
    if like and like[0] >= 300 and not est:
        cap.append(f"Leaving out wear items, {r1(like[1])} in every 100 inspections fail, against {r1(like[2])} for bikes of the same size, age and mileage.")
    if hi and not est:
        s = f"Past 20,000 miles, they have {versus(hi[0]['ratio'])}."
        if len(hi) > 1:
            x = hi[-1]
            s += (f" {'Even at' if x['ratio'] < 0.95 else 'At'} {at(x['label'])}, the highest mileage with enough data, "
                  f"{r1(x['fail'])} in every 100 inspections fail, against {r1(x['exp'])}.")
        cap.append(s)
    elif not est:
        cap.append("There aren't enough inspections past 20,000 miles to say how they hold up at high mileage.")
    ranked = rk.by_score([m for m in ms if pd.scored(m)])
    pool = ranked if scoot or sc.get("classic") else ([m for m in ranked if pd.rankable(m)] or ranked)
    if len(pool) >= 4 and pool[0]["score"]["v"] - pool[-1]["score"]["v"] >= 15:
        cap.append(f"The model matters too: scores run from {pool[0]['score']['v']} out of 100 for the {link(pool[0])} to {pool[-1]['score']['v']} for the {link(pool[-1])}.")
    if est or not (like and like[0] >= 300):
        cap.append(f"I have {fmt(b['count'])} {make} model page{'s' if b['count'] != 1 else ''}"
                   + (f", with {fmt(len(recs))} recalled defect{'s' if len(recs) != 1 else ''} on record." if recs else " and no recalls on record."))

    notes = []
    if sc.get("classicsLeftOut"):
        k = sc["classicsLeftOut"]
        notes.append(f"**Classics aren't part of the overall answer.** It leaves out {k} {make} model{'s' if k != 1 else ''} with at least 80% of "
                     f"{'their' if k != 1 else 'its'} inspections on bikes built before 1990.")
    rq = ctx.part_score(members, "recalls") if not est else None
    if rq is not None and (rq <= 44 or rq >= 56):
        notes.append(f"**Recalls:** {make} {pl} are recalled {'more' if rq <= 44 else 'less'} often than similar bikes, "
                     "allowing for engine size, how long and when each model was sold, and where recalls are published.")
    old, new = ctx.first_used(members, 2000, 2009), ctx.first_used(members, 2016, 2030)
    ages = None
    if not est and min(old[0], new[0]) >= 1000:
        ages = tuple((v[1] + 10) / (v[2] + 10) for v in (old, new))
        notes.append(f"**Older or newer:** those first registered from 2000 to 2009 have {versus(ages[0])}, "
                     f"and those from 2016 or later have {versus(ages[1])}. Each group is compared with bikes of the same age, so the difference isn't down to age alone.")
    if not scoot and not sc.get("classic") and sure:
        big = cp.big_bikes(make, ctx)
        bs = pd.group_score(big)
        if big and len(big) < len(members) and abs(bs - sc["v"]) >= 3:
            notes.append(f"**Bigger bikes:** {make} motorcycles over 125 cc score {bs} out of 100. Across the whole range, including small bikes and any scooters, the score is {sc['v']}.")
    if conf == "medium" and sure:
        notes.append(f"**Less certain:** this brand has far fewer records than the biggest ones, with {fmt(sc['tests'])} scored inspections.")
    pairs = [p for p in compare["pages"] if make in (p["a"], p["b"])]
    if pairs:
        notes.append(f"**Compare {make} with:** " + join_and([f"[{p['b'] if p['a'] == make else p['a']}]({p['url']})" for p in pairs]) + ".")

    # ---------- most reliable models
    lows = [m for m in pool[:0:-1] if m["score"]["v"] <= 45][:3]      # never the top pick, even when every model scores low
    low_named = [m for m in lows if m not in pool[:3]]
    the = join_and
    if pool:
        size = " over 125 cc" if pool is not ranked and any(pd.is_motorcycle(m) and not pd.full_size(m) for m in ranked) else ""
        weak = pool[0]["score"]["v"] <= 45
        best = (f"**The {'highest-scoring' if weak else 'most reliable'} {make} {pl[:-1]}{size} is the {lk(pool[0])}{', which is still below average' if weak else ''}**"
                + (f", followed by {the(['the ' + lk(m) for m in pool[1:3]])}" if len(pool) > 1 else "")
                + (f". That's out of {fmt(len(pool))}{'' if size else ' models'}" if len(pool) > 1 else ". It's the only one")
                + f" with at least {pd.MIN_RANK} inspections. ")
        if ranked[0] not in pool:
            best += f"Counting every model, including small bikes, scooters and classics, the {lk(ranked[0])} scores highest. "
        if low_named:
            best += f"The lowest {'scores belong to' if len(low_named) > 1 else 'score belongs to'} {the(['the ' + lk(m) for m in low_named])}."
        else:
            best += "None of them scores clearly below average." if len(pool) > 1 and pool[-1]["score"]["v"] > 45 else ""
    else:
        best = (f"**There isn't enough data to name the most reliable {make} {pl[:-1]}.** A model needs at least {pd.MIN_RANK} inspections of its own. "
                "You can still open any model below to see its recalls and any records it has.")
    best = best.strip()

    types_best, by_type = "", []
    for slug, _ in b["types"]:
        if slug == "classic" or slug not in TYPE_LABEL:
            continue
        xs = [m for m in pool if pd.in_type(m, slug)]
        if len(xs) >= 2 and xs[0]["score"]["v"] >= 50:
            by_type.append(f"{low(TYPE_LABEL[slug][0])}, {'the ' + lk(xs[0])}")
    if len(by_type) >= 2:
        types_best = "**Best of each type:** " + "; ".join(by_type[:6]) + "."

    # ---------- common problems
    cats = b["cats"]
    groups = ctx.groups(ids)
    group_of = {p: g for g, ps in pp.RECALL_GROUP.items() for p in ps}
    pc = Counter(group_of[r["part"]] for r in recs if r["part"] in group_of)
    pc = sorted(pc.items(), key=lambda y: (-y[1], y[0]))
    nice = {"battery and charging": "the battery or charging system", "wiring and switches": "wiring and switches"}
    prob = []
    if cats:
        c0 = [c for c in cats if c["m"] > 0][:2]
        prob.append(f"**In inspections, {make} {pl} most often fail on {the([low(c['label']) + ' (' + r1(c['m']) + ' in every 100)' for c in c0])}.**")
        gap = max(cats, key=lambda c: c["m"] - c["g"])
        prob.append(f"Compared with similar bikes, they're furthest behind on {low(gap['label'])} ({r1(gap['m'])} against {r1(gap['g'])})." if gap["m"] - gap["g"] > 0.2
                    else "They aren't clearly behind similar bikes on anything.")
        up = min(cats, key=lambda c: c["m"] - c["g"])
        if up["g"] - up["m"] > 0.3:
            prob.append(f"They do best on {low(up['label'])} ({r1(up['m'])} against {r1(up['g'])}).")
    if comp >= 20 and groups:
        s = f"Owners most often complain about the {groups[0][0]} ({round(100 * groups[0][1] / comp)}% of {fmt(comp)} complaints)."
        prob.append(s if prob else f"**{s[:-1]}.**")
    if len(recs) >= 5 and pc and pc[0][1] >= 3 and (len(pc) == 1 or pc[0][1] > pc[1][1]):
        s = f"Recalls most often involve {nice.get(pc[0][0], 'the ' + pc[0][0])} ({pc[0][1]} of {fmt(len(recs))} recalled defects)."
        prob.append(s if prob else f"**{s}**")
    if not prob:
        prob.append(f"**There aren't enough records to say which problems are most common on {make} {pl}.** "
                    "Check the model's page for any recalls or inspections, and have a mechanic look at a bike before you buy it.")
    topics = []
    if comp >= 50:
        for p in pp.TOPIC:
            k = ctx.topic_count(ids, p)
            if k >= 5:
                topics.append({"name": pp.TOPIC[p].get("label", pp.TOPIC[p]["name"]), "url": f"/problems/{pp.TOPIC[p]['slug']}/", "n": k,
                               "pct": r1(round(100 * k / comp, 1)), "avg": r1(round(100 * ctx.topic_n[p] / ctx.complaints_total, 1))})
        topics.sort(key=lambda x: -x["n"])

    # ---------- what owners report
    owners = ""
    if n_owner:
        bits = ([f"{fmt(comp)} complaint{'s' if comp != 1 else ''} to safety regulators"] if comp else []) + \
               ([f"{fmt(reps)} repair{'s' if reps != 1 else ''} they've logged"] if reps else [])
        what_ = f"{fmt(n_owner)} {make} owner {word if n_owner != 1 else word[:-1]}"
        if comp and reps:
            owners = f"**I have {what_}**: {the(bits)}."
        else:
            owners = f"**I have {what_}**, " + ("from complaints to safety regulators." if comp else "from repairs owners have logged.")
        if comp >= 5 and groups:
            owners += " The most common complaint topics are " + the([f"the {g} ({fmt(k)})" for g, k in groups[:4]]) + "."
        if comp:
            owners += " One complaint can cover several topics, and nobody has checked them."

    out = {
        "h1": title, "title": title, "kind": pl,
        "capsule": " ".join(cap), "notes": notes, "high": hi if not est else [],
        "bestCapsule": best, "bestTypes": types_best, "problemsCapsule": " ".join(prob), "topics": topics, "owners": owners, "ownerCount": n_owner,
        "test": {"group": t["group"] or None, "owner": t["owner_word"] or None, "ending": t["ending"]},
        "h2": {"reliable": title_case(f"are {make} {pl} reliable?"), "best": title_case(f"most reliable {make} {pl}"),
               "problems": title_case(f"common problems with {make} {pl}"), "recalls": title_case(f"{make} recalls by year"),
               "owners": title_case(f"what {make} owners report"), "faq": "Frequently Asked Questions"},
    }
    d = f"Are {make} {pl} reliable? See how its models rank, how they hold up at high mileage, their common problems and recalls."
    out["description"] = d if len(d) <= 158 else f"Are {make} {pl} reliable? See model scores, high-mileage results, common problems and recalls."
    out["faqs"] = faqs(b, ctx, compare, dict(pl=pl, scoot=scoot, est=est, hi=hi, ages=ages, pool=pool, lows=lows, ids=ids, comp=comp,
                                              recs=recs, lk=lk, link=link, cats=cats, sure=sure, cmpw=cmpw, peers=peers))
    return out


# ======================= questions =======================

def part_answer(b, ctx, k, x):
    make = b["make"]
    name, about, parts, page = PARTS[k]
    if k == "abs":
        hit = lambda i: "ABS unit or warning light fault" in ctx.csigns["brakes"].get(i, ())
    elif k in ("electrics", "engine"):
        hit = lambda i: k in ctx.cgroups.get(i, ())
    else:
        hit = lambda i: k in ctx.topic.get(i, ())
    got = sum(map(hit, x["ids"]))
    avg = sum(map(hit, ctx.info)) / ctx.complaints_total
    rec = [r for r in x["recs"] if r["part"] in parts]
    if x["comp"] < 50 or (got < 5 and len(rec) < 3):
        return None
    share = got / x["comp"]
    v = share / avg
    start = ("Owners report them more often than average" if v >= 1.25 else
             "Owners report them less often than average" if v <= 0.8 else "Owners report them about as often as average")
    a = (f"{start}: {fmt(got)} of {fmt(x['comp'])} {make} complaints ({r1(round(100 * share, 1))}%) are about {about}, "
         f"against {r1(round(100 * avg, 1))}% for all brands. ")
    if k == "electrics":
        c = next((c for c in x["cats"] if c["label"] == "Lights and electrics"), None)
        if c:
            a += f"In inspections, lights and electrics fail {r1(c['m'])} in every 100, against {r1(c['g'])} for similar bikes. "
    if rec:
        a += f"I also have {len(rec)} recalled {name} defect{'s' if len(rec) != 1 else ''} on record, so check the VIN for an open recall. "
    else:
        a += "I have no recalls for that part on record. "
    a += ("These are unchecked reports, and they don't show how many bikes have the problem."
          + (f" See [how to check {'the brakes' if k == 'abs' else pp.TOPIC[page]['the']}](/problems/{pp.TOPIC[page]['slug']}/)." if page else ""))
    return {"q": f"Do {make} {x['pl']} have {name} problems?", "a": a}


def rival_answer(b, ctx, compare, rival):
    make = b["make"]
    p = next((p for p in compare["pages"] if {p["a"], p["b"]} == {make, rival}), None)
    if not p:
        return None
    s, first = p["scores"], p["a"] == make
    side = "a" if first else "b"
    mine, theirs = (s["a"], s["b"]) if first else (s["b"], s["a"])
    mm, mt = (s["ma"], s["mb"]) if first else (s["mb"], s["ma"])
    ans = "Yes" if s["lead"] == side else "No" if s["lead"] else "They're close"
    if s["mixed"]:
        a = f"It depends how you compare them. For the same types of bike, {make} averages {mm} out of 100 and {rival} {mt}. "
        a += f"Across all motorcycles over 125 cc, it's the other way round: {make} scores {mine} and {rival} {theirs}. "
    elif s["matched"]:
        a = f"{ans}, for the same types of bike: {make} averages {mm} out of 100 and {rival} {mt}. "
        a += f"Across all motorcycles over 125 cc, {make} scores {mine} and {rival} {theirs}, but the two brands sell a different mix of bikes. "
    else:
        a = f"{ans}, going by the records: across motorcycles over 125 cc, {make} scores {mine} out of 100 and {rival} {theirs}. "
        a += "They don't make enough similar types of bike to compare several types. "
    a += f"The [{p['a']} vs {p['b']} comparison]({p['url']}) also covers high mileage, problems, recalls and rival models."
    return {"q": f"Is {make} more reliable than {rival}?", "a": a}


def faqs(b, ctx, compare, x):
    make, pl, pool, lk, link = b["make"], x["pl"], x["pool"], x["lk"], x["link"]
    out = []
    add = lambda q, a: out.append({"q": q, "a": a})
    if x["lows"]:
        one = len(x["lows"]) == 1
        add(f"Which {make} {pl} should you avoid?",
            f"The lowest-scoring {'model with enough data is' if one else 'models with enough data are'} {join_and(['the ' + lk(m) for m in x['lows']])}. "
            "A low score means a model fails inspections more often than similar bikes, or is recalled more. It doesn't mean every one is bad. "
            "Check the model's page for its weak spots, then check the bike's service history and recalls.")
    elif len(pool) >= 2 and pool[-1]["score"]["v"] > 45:
        add(f"Which {make} {pl} should you avoid?",
            f"None of the {len(pool)} models with enough data scores clearly below average. The lowest is the {lk(pool[-1])}. "
            "Models with fewer inspections could still have problems, so check each model's page. "
            "A bike's own condition and service history also matter more than its score.")
    if x["hi"] and not x["est"]:
        h0, h1 = x["hi"][0], x["hi"][-1]
        lf = ctx.brand_life(make, x["scoot"])
        if lf:
            a = (f"Half of {make} {pl}{'' if x['scoot'] else ' over 125 cc'} are off the road by {lf['half']:g} years old"
                 + ("" if x["scoot"] else f", against {ctx.life_big['half']:g} for all brands") + ". "
                 + (f"At 20 years old, {lf['at20']}% are still in use. " if lf["at20"] is not None else "")
                 + f"The typical last recorded mileage is {fmt(lf['miles'])}, and 1 in 10 had passed {fmt(lf['top'])}. "
                 f"That isn't engine life, because it includes crashes, theft, export and storage ([how I work it out]({METHOD}#lifespan)).")
        else:
            a = ("There aren't enough records to say how long they last on average. "
                 f"Past 20,000 miles, {make} {pl} have {versus(h0['ratio'])}. Check the service history, because well-kept bikes last longer.")
        add(f"How long do {make} {pl} last?", a)
    if make in RIVAL:
        r = rival_answer(b, ctx, compare, RIVAL[make])
        if r:
            out.append(r)
    for k in PART_Q.get(make, ()):
        r = part_answer(b, ctx, k, x)
        if r:
            out.append(r)
    if x["ages"]:
        o, n = x["ages"]
        start = ("About the same, allowing for age" if abs(o - n) < 0.08 else
                 "Newer ones do better, compared with bikes of the same age" if n < o else "Older ones do better, compared with bikes of the same age")
        add(f"Are older or newer {make} {pl} more reliable?",
            f"{start}. Those first registered from 2000 to 2009 have {versus(o)}, and those from 2016 or later have {versus(n)}. "
            "Newer bikes usually have fewer faults simply because they're newer, so it's fairer to compare them with bikes of the same age. "
            "The result also depends on which models were sold in those years.")
    if make in cp.CR:
        add(f"What did Consumer Reports say about {make} reliability?",
            f"Its 2015 survey gave {make} an estimated failure rate of {cp.CR[make]}% by a bike's fourth year. "
            f"Across the ten brands listed, rates ran from {min(cp.CR.values())}% to {max(cp.CR.values())}%. "
            "It covered about 12,300 motorcycles bought new between 2008 and 2014, and didn't define a failure. "
            f"My score uses inspections and recalls instead, so the two can disagree. Read {cp.CR_LINK}.")
    cost = costs.brand_answer(make)
    if cost:
        add(f"Are {make} {pl} expensive to maintain?", cost)
    if len(x["recs"]) >= 3:
        mr = sorted(ctx.of_brand[make], key=lambda m: (-len(m["recalls"]), m["url"]))[0]
        yrs = sorted(b["recallYears"], key=lambda y: (-y[1], y[0]))
        add(f"Which {make} {pl} have the most recalls?",
            f"The {link(mr)} has the most, with {len(mr['recalls'])} recalled defects. "
            f"Across all {make} models, I count {fmt(len(x['recs']))} separate defects"
            + (f", and {yrs[0][0]} had the most, with {yrs[0][1]}. " if yrs else ". ")
            + "Models sold for longer, or in more countries, usually have more. "
            "Recall repairs are free, including on used bikes, so check the VIN before you buy.")

    if len(out) < 4 and pool:
        m = pool[0]
        lk_ = (m["mot"] or {}).get("like")
        add(f"What is the most reliable {make} {pl[:-1]}?",
            f"Of the models with enough data, it's the {lk(m)}. "
            + (f"Leaving out wear items, {r1(lk_['fail'])} in every 100 inspections fail, against {r1(lk_['exp'])} for similar bikes. " if lk_ else "")
            + f"That's from {fmt(m['score']['tests'])} inspections. Its page shows its recalls and the parts to check.")
    if len(out) < 4 and x["recs"]:
        rs_ = x["recs"][:3]
        on = lambda r: (f"{month(r['date'])} ({r['part'].replace('regulator rectifier', 'regulator/rectifier')}) on the "
                        + join_and([f"[{m['short']}]({m['url']})" for m in r["models"][:2]]))
        add(f"What are the latest {make} recalls?",
            (f"The latest on record is from {on(rs_[0])}. " if len(rs_) == 1 else f"The latest on record are from {'; '.join(on(r) for r in rs_)}. ")
            + f"In total, I count {fmt(len(x['recs']))} recalled {make} defect{'s' if len(x['recs']) != 1 else ''}. "
            "The VIN shows whether each repair was done on the bike you're looking at.")
    if len(out) < 4 and x["comp"] >= 5:
        gs = ctx.groups(x["ids"])[:3]
        mm = max(ctx.of_brand[make], key=lambda m: (len(ctx.cids.get(m["url"], ())), m["url"]))
        add(f"What do {make} owners complain about?",
            f"Their {fmt(x['comp'])} complaints are mostly about {join_and(['the ' + g + ' (' + fmt(k) + ')' for g, k in gs])}. "
            f"The {link(mm)} has the most, with {fmt(len(ctx.cids[mm['url']]))}. "
            "Nobody has checked these reports, and more popular models usually get more of them.")
    most = sorted([m for m in ctx.of_brand[make] if (m["mot"] or {}).get("tests")], key=lambda m: (-m["mot"]["tests"], m["url"]))[:3]
    if len(out) < 4 and len(most) >= 2:
        m = most[0]
        add(f"Which {make} model has been inspected the most?",
            f"The {link(m)}, with {fmt(m['mot']['tests'])} inspections, followed by {join_and(['the ' + link(y) + ' (' + fmt(y['mot']['tests']) + ')' for y in most[1:]])}. "
            f"Including wear items, {r1(m['mot']['fail'])} in every 100 {m['short']} inspections fail. "
            + (f"Bikes of its size, age and mileage fail {r1(m['mot']['expected'])}." if m["mot"].get("expected") is not None else "Its page shows the parts that fail most."))
    if len(out) < 4 and x["cats"]:
        c = x["cats"][0]
        add(f"What goes wrong most often on {make} {pl}?",
            f"In inspections, they fail most often on {low(c['label'])}, in {r1(c['m'])} of every 100. For similar bikes, it's {r1(c['g'])}. "
            "That includes wear items and small faults, so it doesn't always mean a big repair. The model pages list the parts that fail most on each one.")
    if len(out) < 4:
        tl = [TYPE_LABEL[t][0] for t, _ in b["types"] if t in TYPE_LABEL][:3]
        if tl:
            add(f"What types of bike does {make} make?",
                f"The {make} models I cover include {join_and(tl)}. I have {b['count']} model page{'s' if b['count'] != 1 else ''} for the brand. "
                "The [bike type pages](/types/) rank similar bikes from every brand, so you can see how they compare.")
    if len(out) < 4:
        add(f"Why is there so little data on {make}?",
            f"Few {make} {pl} appear in the inspection records I use, which is common for small, new and older brands. "
            f"With too few inspections, one or two bad results could make a model look unreliable. The [methodology page]({METHOD}#sample-size) explains the minimums. "
            "Recalls are still listed, even for models without a score.")
    if len(out) < 4:
        add(f"How do I check {an(make)} for recalls?",
            "Enter the bike's VIN in your country's official recall checker, or ask a dealer to check it. "
            f"Any recalls I've found are listed on each {make} model's page, but the VIN shows whether the repair was done on that bike. Recall repairs are free.")
    if len(out) < 4:
        add(f"What should I check on a used {make}?",
            "Check the service history first, then the lights, brakes, tyres, steering and suspension. "
            "Start the engine from cold, and take a test ride if you can. The [used motorcycle checklist](/blog/used-motorcycle-checklist/) covers each step. "
            "For older or rare models, ask an owners' club what usually goes wrong.")
    if len(out) < 4:
        add(f"How do I compare {an(make)} with other brands?",
            "Start with the [bike type pages](/types/), which rank similar bikes from every brand. "
            "Then check the model's own page, because a brand's average can hide big differences between its bikes. "
            f"If a {make} model isn't ranked, it doesn't have enough inspections yet.")
    return out[:10]
