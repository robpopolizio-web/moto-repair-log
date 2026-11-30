"""Part problem pages: /problems/clutch/ and the rest, plus the /problems/ hub.

People searching for these want symptoms, causes and what to check first, so that comes first. The
records come after it: what owners report, which bikes stand out, inspections (brakes only), recalls.

Rules:
- Symptom advice with a source names the guide it came from (SOURCES, all read on 2026-11-30). Everything
  else is general safety advice, kept cautious, and never credited to a guide.
- Complaints are unchecked reports. Bikes are ranked by the share of their OWN complaints that are about
  the part, pulled toward the average when there are few. Never by raw count, and never as a failure rate.
- The mileage in a complaint isn't how long a part lasts: people report early faults more than normal wear.
"""
from collections import Counter
from statistics import quantiles

import complaint_topics as ct
import costs
import page_data as pd
from site_copy import METHOD, agg_miles, fmt, join_and, low, r1, recall_index, title_case

MIN_ALL, MIN_TOPIC, PULL = 10, 4, 20       # complaints a bike needs, how many on the part, and how hard small numbers are pulled in
MIN_LIFT = 2                               # named only when the part's share is at least twice the average

SOURCES = {
    "clutch": ("Haynes: motorcycle clutch problems", "https://us.haynes.com/blogs/tips-tutorials/top-6-motorcycle-clutch-problems-that-affect-riding-performance"),
    "pump": ("Haynes: signs of fuel pump failure", "https://us.haynes.com/blogs/tips-tutorials/8-symptoms-of-motorcycle-fuel-pump-failure-that-occur-before-a-breakdown"),
    "charging": ("ElectroSport: how a charging system works", "https://www.electrosport.com/pages/technical-resources-how-motorcycle-charging-system-works"),
    "rectifier": ("Rick's Motorsport Electrics: testing a rectifier", "https://ricksmotorsportelectrics.com/blog/how-to-test-a-motorcycle-rectifier"),
    "stator": ("Rick's Motorsport Electrics: stators", "https://ricksmotorsportelectrics.com/blog/stators-a-complete-guide"),
    "checks": ("Haynes: motorcycle safety checks", "https://uk.haynes.com/blogs/tips-tutorials/motorcycle-safety-checks-to-make-before-riding"),
}


# Recalled parts that belong together, so a system split into several parts isn't ranked too low
RECALL_GROUP = {
    "brakes": {"brakes", "brake hose", "brake master cylinder", "brake calipers", "ABS"},
    "fuel system": {"fuel system", "fuel pump"},
    "wheels and tyres": {"wheels", "tyres", "axle"},
    "engine": {"engine", "engine software", "engine oil system", "cooling system", "exhaust"},
    "lights": {"lights", "brake light", "reflectors"},
    "suspension and steering": {"suspension", "steering", "front forks", "swingarm"},
    "wiring and switches": {"wiring", "switches", "instruments", "horn"},
    "gearbox and chain": {"gearbox", "drive chain"},
    "clutch": {"clutch"},
    "battery and charging": {"battery cable", "charging system", "regulator rectifier"},
}


def lab(s):
    """Lower-case a label for use in a sentence, but leave ABS alone."""
    return s if s.startswith("ABS") else low(s)


def src(k):
    return f"[{SOURCES[k][0].split(':')[0]}]({SOURCES[k][1]})"


# Each row: what you notice, what usually causes it, what to check first, source (or None for general advice)
TOPIC = {
    "clutch": {
        "slug": "clutch", "name": "Clutch", "the": "the clutch", "about": "the clutch",
        "title": "Motorcycle Clutch Problems: Symptoms, Causes & Recalls", "h1": "Motorcycle Clutch Problems: Symptoms, Causes And Recalls",
        "parts": {"clutch"},
        "h_signs": "What Are The Signs Of A Bad Motorcycle Clutch?",
        "signs_cap": ("**A motorcycle clutch usually fails in one of two ways: it slips or it drags.** If it slips, the revs rise but the bike doesn't speed up to match. "
                      "If it drags, it won't fully release, so it's hard to find neutral or the bike creeps forward with the lever pulled in. "
                      "Start with the cheap checks: the cable's free play, if it has a cable, and the oil."),
        "rows": [
            ("The revs rise but the bike doesn't speed up to match, mostly in high gears", "Slipping: worn plates, weak springs, the wrong oil, or a cable set too tight", "Cable free play, then whether the oil is the type in the manual", "clutch"),
            ("It's hard to find neutral, or the bike creeps forward with the lever pulled in", "Dragging: too much free play, a stretched or kinked cable, warped plates or worn springs", "Free play and the full length of the cable", "clutch"),
            ("The lever feels stiff or heavy", "A dry, worn or badly routed cable, a damaged actuator arm, or low transmission oil", "Lubricate and check the cable, then check the oil level", "clutch"),
            ("The lever on a hydraulic clutch goes soft, or stops working", "Possibly a fluid leak, or a worn master or slave cylinder", "The fluid level, and leaks at both ends of the hose", None),
            ("The lever of a cable clutch suddenly goes slack", "Possibly a snapped or slipped cable", "Both ends of the cable", None),
        ],
        "warn": "**Don't ride if the clutch won't fully release.** The bike can move off with the lever pulled in. If you can't find the cause, ask a mechanic.",
        "used": ["**Warm the engine, then ride in a high gear and open the throttle.** If the revs jump but the bike doesn't speed up to match, the clutch is slipping.",
                 "**Stop, hold the lever in and find neutral.** It should go in easily, and the bike shouldn't creep.",
                 "**Feel the lever's whole travel.** It should move smoothly, with a little free play on a cable clutch.",
                 "**Look at the cable or the hydraulic fluid.** Check for frayed strands, leaks or a low fluid level.",
                 "**Ask which oil it uses and when the clutch was last replaced.** Check that the oil matches the manual."],
        "inspect": "Inspections check the clutch lever, but not how the clutch works. So this page relies on owner reports and recalls.",
    },
    "fuel": {
        "slug": "fuel-system", "name": "Fuel System", "the": "the fuel system", "about": "the fuel system",
        "title": "Motorcycle Fuel System Problems: Leaks, Pumps & Recalls", "h1": "Motorcycle Fuel System Problems: Leaks, Pumps And Recalls",
        "parts": {"fuel system", "fuel pump"},
        "h_signs": "What Are The Signs Of A Fuel System Problem?",
        "signs_cap": ("**The main signs are a fuel smell or leak, slow starting, misfiring when you open the throttle, and stalling.** "
                      "On a bike with an electric pump, listen for a short hum when you switch the ignition on. No hum can mean the pump isn't building pressure. "
                      "Check the filter before you replace the pump, because a blocked filter can cause the same symptoms."),
        "rows": [
            ("You smell fuel, or see a wet patch under the bike", "A leak from the tank, a hose, a connector or the pump's seal", "Don't start it. Check for a recall, then have the leak repaired", None),
            ("It idles well, but sputters or misfires at high revs or under load", "The pump can't keep up, or the filter is blocked", "The fuel filter", "pump"),
            ("It's slow to start, with no hum when you switch the ignition on", "The pump may not be building pressure", "That the battery is healthy, then the fuel system", "pump"),
            ("It stalls when hot, then restarts once it has cooled down", "A worn pump that gets weaker as it heats up", "The filter, then have the pump tested", "pump"),
            ("The pump whines, buzzes or howls", "A worn pump, or one working harder because of a blocked filter", "The filter, and don't keep riding on a nearly empty tank", "pump"),
        ],
        "warn": "**If you smell fuel or see a leak, don't start or ride the bike.** Keep it outside, away from flames and sparks, until it's repaired.",
        "used": ["**Smell around the tank, the pump and the hoses**, both before and after the test ride.",
                 "**Look for stains, cracks, bulges or rust** around the tank's seams, pump and fuel connectors.",
                 "**Switch the ignition on and listen for the pump** if the bike has an electric one. You should hear a short hum.",
                 "**Open the throttle fully in a safe place.** The bike shouldn't sputter or hold back.",
                 "**Check that the fuel gauge or warning light works.** Then check the bike's recalls."],
        "inspect": "Inspections can pick up fuel leaks, but they don't test the pump or the injectors. So this page relies on owner reports and recalls.",
    },
    "battery": {
        "slug": "battery", "name": "Battery And Charging", "the": "the battery and charging system", "about": "the battery or charging system",
        "title": "Motorcycle Battery Problems: Why Your Battery Keeps Dying", "h1": "Motorcycle Battery Problems: Why Your Battery Keeps Dying",
        "parts": {"battery cable", "charging system", "regulator rectifier"},
        "h_signs": "Why Does A Motorcycle Battery Keep Dying?",
        "signs_cap": ("**Usually, the battery is worn out, the bike isn't charging it properly, or something drains it while the bike is parked.** "
                      "To find out which, measure the battery's voltage with a multimeter. A charged battery at rest shows about 12.5 to 12.9 volts. "
                      "With the engine at about 5,000 rpm, 13.5 to 14.5 volts is normal. Check your manual for the exact figures."),
        "rows": [
            ("The battery keeps going flat, and shows less than about 13.5 volts at 5,000 rpm", "The bike isn't charging it properly. The regulator/rectifier is one possible cause", "The charging voltage against the manual, then the stator", "rectifier"),
            ("More than about 14.8 volts at 5,000 rpm", "The regulator may be letting the voltage get too high, which can damage the battery and electronics", "Stop using the bike and have the charging system tested", "rectifier"),
            ("Dim or flickering lights, poor ignition, and then it won't start", "Possibly a failing stator", "The stator's AC output between each pair of wires, using the figures in the manual", "stator"),
            ("The voltage at the battery is low", "Possibly a bad connection between the regulator/rectifier and the battery", "The cables and connectors, for loose, burnt or dirty contacts", "charging"),
            ("It charges normally, but the battery is flat after a few days parked", "Possibly an old battery, or something using power with the ignition off", "Have the battery tested, then unplug any added accessories", None),
        ],
        "warn": "**If the battery is swollen, leaking or hot, don't charge it or ride the bike.** Battery acid burns skin and eats into metal. Replace the battery, and find out what caused it.",
        "used": ["**Start the bike from cold.** A slow start can mean a weak battery or a charging problem.",
                 "**Bring a multimeter.** Check the voltage at rest, then at about 5,000 rpm, against the manual's figures.",
                 "**Look at the battery and the parts around it** for swelling, leaks, white residue or melted plastic.",
                 "**Check the charging connectors** for brown, melted or loose plugs.",
                 "**Ask how old the battery is** and whether the stator or regulator/rectifier has been replaced."],
        "inspect": "Inspections don't test how well a bike charges its battery. So this page relies on owner reports, repairs and recalls.",
    },
    "brakes": {
        "slug": "brakes", "name": "Brake", "label": "Brakes", "the": "the brakes", "about": "the brakes",
        "title": "Motorcycle Brake Problems: Symptoms, Causes & Worst Bikes", "h1": "Motorcycle Brake Problems: Symptoms, Causes And Worst Bikes",
        "parts": {"brakes", "brake hose", "brake master cylinder", "brake calipers", "ABS"},
        "h_signs": "What Are The Signs Of Motorcycle Brake Problems?",
        "signs_cap": ("**The main signs are a soft lever or pedal, weaker braking, a pulse when you brake, grinding, or a brake that drags.** "
                      "A pulse probably means a warped or grooved disc. Before a ride, check the pads, discs, hoses, lever, pedal and brake fluid level."),
        "rows": [
            ("You feel a pulse when you brake", "Probably a warped or grooved disc", "The discs", "checks"),
            ("A brake hose has a cut, a bulge or a pinched section", "It could fail soon", "Both hoses along their whole length, and replace any damaged one before you ride", "checks"),
            ("The lever or pedal feels soft, or travels further than usual", "Possibly air in the fluid, a leak or a worn master cylinder", "Don't ride it. Check the fluid level and look for leaks", None),
            ("A brake drags, gets very hot or won't let go", "Possibly a sticking caliper or master cylinder", "Don't ride it. Have the caliper and master cylinder checked", None),
            ("You hear grinding when you brake", "Often worn-out pads", "The pad thickness and the discs, before you ride again", None),
            ("The ABS light stays on once you're moving", "Often an ABS fault. ABS may not work", "The manual, then have the fault code read", None),
        ],
        "warn": "**Don't ride if a brake feels weak, soft or stuck.** Have it checked first, even if the other brake works.",
        "used": ["**Push the bike and use each brake in turn.** Both should grip hard and then let go completely.",
                 "**Squeeze the lever and hold it.** It should feel firm, and shouldn't slowly sink toward the bar.",
                 "**Look at the pads, discs and hoses.** Check for thin pads, deep grooves, cuts and leaks.",
                 "**Check that the ABS light goes out** soon after you ride off, if the bike has ABS.",
                 "**Ask when the brake fluid was last changed**, then check the bike's recalls."],
        "inspect": "",
    },
}


def span(years):
    """The shortest run of model years that covers at least 70% of the complaints."""
    ys = sorted(y for y in years if y)
    if len(ys) < MIN_TOPIC:
        return ""
    need, best = -(-len(ys) * 7 // 10), None
    for i in range(len(ys) - need + 1):
        a, b = ys[i], ys[i + need - 1]
        if best is None or b - a < best[1] - best[0]:
            best = (a, b)
    a, b = best
    return "" if b - a > 8 else str(a) if a == b else f"{a} to {b}"


def bikes_for(k, ctx, limit=12):
    avg = ctx.topic_n[k] / ctx.complaints_total
    rows = []
    for m in ctx.models:
        ids = ctx.cids.get(m["url"], set())
        if len(ids) < MIN_ALL or pd.GENERIC.search(m["name"]):
            continue
        on = {i for i in ids if k in ctx.topic.get(i, ())}
        share = (len(on) + PULL * avg) / (len(ids) + PULL)
        if len(on) >= MIN_TOPIC and share >= MIN_LIFT * avg:
            rows.append((share, len(on), m, ids, on))
    rows.sort(key=lambda x: (-x[0], -x[1], x[2]["url"]))
    out, used = [], set()
    for share, n, m, ids, on in rows:
        if len(on & used) * 2 >= len(on):       # the same complaints as a bike already listed
            continue
        used |= on
        s = Counter(x for i in sorted(on) for x in ctx.csigns[k].get(i, ()))
        top = sorted(s.items(), key=lambda x: (-x[1], x[0]))[:1]
        rec = sum(1 for r in m["recalls"] if r["part"] in TOPIC[k]["parts"])
        out.append({"name": m["name"], "url": m["url"], "n": n, "of": len(ids), "pct": round(100 * n / len(ids)),
                    "years": span([ctx.myear.get(i) for i in on]), "recalls": rec,
                    "sign": top[0][0] if top and top[0][1] >= 3 and top[0][1] * 2 >= n else ""})
    return out[:limit], len(rows)


def brake_tests(ctx):
    rows, tests, got, exp = [], 0, 0.0, 0.0
    for m in ctx.models:
        if not (m["mot"] and m["mot"]["tests"] >= 1000):
            continue
        c = next((c for c in m["mot"]["cats"] if c["label"] == "Brakes"), None)
        if not c:
            continue
        n = m["mot"]["tests"]
        tests += n; got += c["m"] * n; exp += c["g"] * n
        if pd.rankable(m) and n >= 2000 and c["g"]:
            rows.append({"name": m["name"], "url": m["url"], "tests": n, "m": c["m"], "g": c["g"], "gap": round(c["m"] - c["g"], 1)})
    rows.sort(key=lambda x: (-x["gap"], -x["tests"], x["url"]))
    names = {p["part"] for m in ctx.models if m["mot"] for p in m["mot"]["parts"] if p["cat"] == "Brakes & ABS"}
    parts = Counter()
    for m in ctx.models:
        if m["mot"] and m["mot"]["tests"] >= 1000:
            for part, rate, _ in m["mot"]["allParts"]:
                if part in names:
                    parts[part] += rate * m["mot"]["tests"]
    return {"worst": [r for r in rows if r["gap"] > 0][:8], "best": [r for r in rows[::-1] if r["gap"] < 0][:5], "models": len(rows),
            "tests": tests, "rate": round(got / tests, 1), "parts": [{"part": p, "m": round(v / tests, 2)} for p, v in parts.most_common(6)]}


def page(k, ctx, recalls):
    T = TOPIC[k]
    link = lambda x: f"[{x['name']}]({x['url']})"
    ids = {i for i, t in ctx.topic.items() if k in t}
    n = len(ids)
    miles = sorted(ctx.info[i][0] for i in ids if ctx.info[i][0])
    q1, q2, q3 = (int(round(x, -2)) for x in quantiles(miles, n=4))
    crash, fire = sum(ctx.info[i][1] for i in ids), sum(ctx.info[i][2] for i in ids)
    signs = [{"label": s, "n": c, "pct": round(100 * c / n)} for s, c in sorted(ctx.sign[k].items(), key=lambda x: (-x[1], x[0])) if c >= 10]
    share = round(100 * n / ctx.complaints_total, 1)
    ocap = (f"**Of the {fmt(ctx.complaints_total)} owner complaints in my records, {fmt(n)} ({r1(share)}%) are about {T['about']}.** "
            f"The most common issue owners describe is \"{lab(signs[0]['label'])}\" (about {signs[0]['pct']}%), "
            f"followed by {join_and([chr(34) + lab(s['label']) + chr(34) + ' (about ' + str(s['pct']) + '%)' for s in signs[1:3]])}. "
            "One complaint can describe more than one issue.")
    onotes = [f"**Mileage isn't lifespan:** of the {fmt(len(miles))} complaints with a mileage, half were between {fmt(q1)} and {fmt(q3)} miles. "
              "That doesn't show how long the part lasts. Owners are more likely to complain about a part that fails early than one that wears out normally."]
    if crash + fire:
        say = lambda c, w: f"{fmt(c)} {'says' if c == 1 else 'say'} there was a {w}"
        bits = ([say(crash, "crash")] if crash else []) + ([say(fire, "fire")] if fire else [])
        onotes.append(f"**Crashes and fires:** {join_and(bits)}. A complaint can be about several things, so {T['the']} may not have been the cause.")
    bikes, bn = bikes_for(k, ctx)
    b0 = bikes[0]
    bcap = (f"**The {link(b0)} stands out most: {b0['n']} of its {b0['of']} owner complaints ({b0['pct']}%) are about {T['about']}**"
            + (f", mostly on {b0['years']} models" if b0["years"] else "") + f". The average for all bikes is {r1(share)}%. "
            "That's a share of its complaints, not of its bikes.")

    rec = [r for r in recalls if r["part"] in T["parts"]]
    years = sorted(Counter((r["date"] or "")[:4] for r in rec if r["date"]).items())
    pc = Counter(r["part"] for r in rec).most_common()
    peak = max(years, key=lambda y: (y[1], y[0]))
    rcap = (f"**I count {fmt(len(rec))} separate recalled defects involving {T['the']}**, filed with national safety regulators worldwide. "
            + (f"By part: {join_and([lab(p).replace('regulator rectifier', 'regulator/rectifier') + ' (' + fmt(c) + ')' for p, c in pc])}. " if len(pc) > 1 else "")
            + f"The busiest year was {peak[0]}, with {peak[1]}. Recall repairs are free, including on used bikes, so check the VIN with the dealer or your country's official recall checker.")
    out = {
        "slug": T["slug"], "url": f"/problems/{T['slug']}/", "key": k, "name": T.get("label", T["name"]), "adj": T["name"], "title": T["title"], "h1": T["h1"],
        "signsTitle": T["h_signs"], "signsCapsule": T["signs_cap"],
        "rows": [{"see": a, "cause": b, "check": c, "source": {"name": SOURCES[s][0].split(":")[0], "url": SOURCES[s][1]} if s else None} for a, b, c, s in T["rows"]],
        "warn": T["warn"], "used": T["used"], "inspect": T["inspect"],
        "complaints": n, "share": share, "signs": signs, "ownersCapsule": ocap, "ownersNotes": onotes,
        "bikes": bikes, "bikesCapsule": bcap, "bikesTotal": bn,
        "recalls": rec[:8], "recallCount": len(rec), "recallYears": years, "recallsCapsule": rcap,
        "sources": [{"name": SOURCES[s][0], "url": SOURCES[s][1]} for s in dict.fromkeys(r[3] for r in T["rows"] if r[3])],
        "miles": {"n": len(miles), "q1": q1, "median": q2, "q3": q3},
        "h2": {"owners": f"What Owners Report About {T['name']} Problems", "bikes": f"Which Bikes Have The Most {T['name']} Complaints?",
               "recalls": f"Motorcycle {T['name']} Recalls", "used": f"How To Check {title_case(T['the'])} On A Used Motorcycle",
               "faq": "Frequently Asked Questions"},
    }
    if k == "brakes":
        bt = brake_tests(ctx)
        w, b = bt["worst"], bt["best"]
        bt["capsule"] = (f"**Brakes fail {r1(bt['rate'])} in every 100 inspections, and the {link(w[0])} is furthest behind similar bikes**: "
                         f"its brakes fail {r1(w[0]['m'])} in every 100 inspections, against {r1(w[0]['g'])} for bikes of the same size, age and mileage. "
                         f"The {link(b[0])} is furthest ahead, with {r1(b[0]['m'])} against {r1(b[0]['g'])}. "
                         f"That's out of {fmt(bt['models'])} motorcycles over 125 cc with at least 2,000 inspections. Worn brake pads count as failures here.")
        out["tests"] = bt
        out["h2"]["tests"] = "Which Motorcycles Have The Worst Brakes In Inspections?"
    if k == "battery":
        reps = [(p, m) for v in ctx.repairs.values() for p, m in v
                if p in ("battery", "stator", "alternator", "voltage regulator", "regulator/rectifier", "regulator")]
        pn = Counter(p for p, _ in reps)
        sm = sorted(m for p, m in reps if p == "stator" and m)
        if len(reps) >= 20 and len(sm) >= 8:
            out["ownersNotes"].insert(1, f"**Logged repairs:** owners have logged {len(reps)} battery and charging repairs, including {pn['stator']} stators. "
                                         f"The stators with a recorded mileage were replaced between {fmt(sm[0])} and {fmt(sm[-1])} miles, so there's no set lifespan.")
    out["plain"] = [
        "**Nobody has checked these complaints.** Owners sent them to a safety regulator. An owner can blame the wrong part, and some problems may have another cause.",
        f"**A computer program sorted them.** It counts a complaint here only if the owner says {T['the']} failed. I read 40 of them myself, and at least 37 were about the right part. "
        "It's less accurate at working out what went wrong, so treat those percentages as rough. "
        f"The numbers can differ from the model and brand pages, which use the wider categories owners chose ([more on how it works]({METHOD}#complaint-topics)).",
        f"**They don't tell you how often {T['the']} {'fail' if T['the'].endswith('brakes') else 'fails'}.** For example, {b0['n']} of the {b0['of']} complaints about the {link(b0)} ({b0['pct']}%) are about {T['about']}. "
        f"That doesn't mean {b0['pct']}% of these bikes have the problem, because owners without problems don't complain.",
    ]
    out["costCapsule"], out["costNotes"] = costs.part_section(k)
    out["h2"]["cost"] = {"brakes": "How Much Do Motorcycle Brake Repairs Cost?", "fuel": "How Much Does A Motorcycle Fuel Pump Cost To Replace?",
                         "battery": "How Much Does A Motorcycle Stator Cost To Replace?", "clutch": "How Much Does A Motorcycle Clutch Cost To Replace?"}[k]
    out["faqs"] = faqs(k, out, ctx)
    desc = {"clutch": f"Find out why a motorcycle clutch slips or drags and what to check first. Plus {fmt(n)} owner complaints and {len(rec)} recalls.",
            "fuel": f"Find out what causes fuel leaks, pump faults and stalling, and what to check first. Plus {fmt(n)} owner complaints and {len(rec)} recalls.",
            "battery": f"Find out why a motorcycle battery keeps dying and how to test it. Plus {fmt(n)} owner complaints and {len(rec)} recalls.",
            "brakes": f"Brake symptoms, causes and what to check, the bikes with the worst brake results, {fmt(n)} owner complaints and {len(rec)} recalls."}
    out["description"] = desc[k]
    return out


def faqs(k, o, ctx):
    S = {s["label"]: s for s in o["signs"]}
    if k == "clutch":
        return [
            {"q": "How do I know if my motorcycle clutch is worn out?", "a":
             "The clearest sign is slipping: the revs rise but the bike doesn't speed up to match, mostly in high gears. "
             f"Worn plates are one cause, but weak springs or the wrong oil can do the same, according to {src('clutch')}. "
             "Check the cable adjustment and the oil before you pay for new plates."},
            {"q": "How many miles does a motorcycle clutch last?", "a":
             "There's no reliable figure, because it depends on the bike and how it's ridden. "
             "Hard launches, heavy loads and riding with the lever partly pulled in all wear it out faster. "
             f"Half the complaints here that give a mileage were between {fmt(o['miles']['q1'])} and {fmt(o['miles']['q3'])} miles, but those are reported faults, not normal wear."},
            {"q": "What burns out a motorcycle clutch?", "a":
             "Mostly heat from slipping. "
             f"{src('clutch')} lists hard launches, heavy loads, riding with the lever partly pulled in, poor adjustment, weak springs and the wrong oil. "
             "A cable set too tight is easy to miss, because it stops the clutch from gripping fully."},
            {"q": "Can the wrong oil make a motorcycle clutch slip?", "a":
             "Yes, if it's a wet clutch, which runs in oil. "
             f"Some car oils have friction modifiers that can make it slip, according to {src('clutch')}. "
             "Use motorcycle oil that matches the specification in the bike's manual."},
            {"q": "Why won't my motorcycle go into neutral?", "a":
             "A common cause is a dragging clutch, which doesn't fully release when you pull the lever in. "
             "Check the cable's free play first, then look for a stretched or kinked cable. On a hydraulic clutch, check the fluid level and look for leaks. "
             "If it releases properly, the problem may be in the gearbox, so ask a mechanic."},
        ]
    if k == "fuel":
        p = S.get("Fuel pump fails", {"n": 0, "pct": 0})
        pr = sum(1 for r in recall_index(ctx.models) if r["part"] == "fuel pump")
        return [
            {"q": "What are the first signs of a bad fuel pump on a motorcycle?", "a":
             "Early signs include sputtering under load or at high revs, and needing longer to start. "
             "You may also hear a whine from the tank, or no short hum when you switch the ignition on. "
             f"A blocked filter can cause similar signs, so check it before you replace the pump, according to {src('pump')}."},
            {"q": "Can a motorcycle run without a fuel pump?", "a":
             "Some can. Many bikes with carburettors don't need a pump, because the tank sits above the engine and gravity feeds the fuel. "
             "A fuel-injected bike needs its pump to build pressure, so it won't run properly, or at all, without one."},
            {"q": "Why isn't my motorcycle fuel pump priming?", "a":
             "The pump may have failed, or it may not be getting power. "
             "Check the kill switch, side stand, battery and the pump's fuse first, because any of these can stop some pumps from running. "
             "If they're fine, have the relay, wiring and pump tested using the bike's manual."},
            {"q": "Is it bad to run a motorcycle low on fuel?", "a":
             "Doing it often can be, if the pump sits inside the tank. "
             f"The fuel helps to cool the pump, so running very low lets it get hotter and wear faster, according to {src('pump')}. "
             "Try to fill up before the tank is nearly empty."},
            {"q": "How common is motorcycle fuel pump failure?", "a":
             "I can't give a failure rate, because complaints don't show how many bikes had no problem. "
             f"About {fmt(p['n'])} of the {fmt(o['complaints'])} fuel system complaints ({p['pct']}%) mention a failed pump. "
             f"I also have {pr} separate recalled fuel pump defects on record, so check your bike for an open recall."},
            {"q": "What should I do if my motorcycle leaks fuel?", "a":
             "Don't start it. Switch it off, keep flames and sparks away, and leave it outside if you can. "
             f"Then check for a recall, because leaks are the most common fuel complaint (about {S['Fuel leaks']['pct']}% of them). "
             "Don't ride it until the leak has been repaired."},
        ]
    if k == "battery":
        return [
            {"q": "Why does my new motorcycle battery keep dying?", "a":
             "A new battery won't fix a charging fault or something that drains it while the bike is parked. "
             f"With the engine at about 5,000 rpm, the battery should show 13.5 to 14.5 volts, according to {src('rectifier')}. "
             "If it does, check what's using power with the ignition off, starting with any added accessories."},
            {"q": "Why does my motorcycle battery drain when parked?", "a":
             "An alarm, a tracker, a clock or an added accessory may be using power with the ignition off. "
             "An old battery also loses its charge more quickly. "
             "Have the battery tested first, then unplug accessories one at a time. If you're parking it for weeks, use a charger made to maintain that type of battery."},
            {"q": "What voltage should a motorcycle battery have?", "a":
             "At rest, a charged battery shows about 12.5 to 12.9 volts. At about 5,000 rpm, 13.5 to 14.5 volts is normal. "
             f"Both figures come from {src('rectifier')}, which also gives a wider range of 13.2 to 14.8 volts. "
             "Your manual has the right figures for your bike, and lithium batteries can be different."},
            {"q": "How do I know if my motorcycle stator is bad?", "a":
             f"Signs include dim or flickering lights, poor ignition, charging problems and then a bike that won't start, according to {src('stator')}. "
             "To test it, measure the AC voltage between each pair of stator wires at the engine speed in the manual. "
             "Compare the readings with the manual's figures, because they vary by model."},
            {"q": "Is it the stator or the regulator/rectifier?", "a":
             "You can't tell from a flat battery alone, because either can stop it from charging. "
             "Start with the battery's voltage while the engine is running. If it's too low, test the stator's output using the manual. "
             "If the stator passes, check the wiring and the regulator/rectifier. If the voltage is too high, start with the regulator."},
            {"q": "How long does a motorcycle stator last?", "a":
             f"There's no set lifespan, and age alone won't tell you, according to {src('stator')}. "
             "Constant heat wears a stator's thin copper wire. "
             "So it's better to test the stator than to replace it just in case."},
        ]
    bt = o["tests"]
    top, sec = [p for p in bt["parts"] if p["part"] != "Brakes"][:2]      # "Brakes" is a mix of smaller faults
    name = lambda p: {"Brake performance": "weak braking", "Brake pads": "worn brake pads",
                      "Brake lever or pedal": "the lever or pedal", "Brake disc": "brake discs"}.get(p, low(p))
    return [
        {"q": "What is the most common motorcycle brake problem?", "a":
         f"In inspections, the most common single brake fault is {name(top['part'])} ({r1(top['m'])} in every 100 inspections), followed by {name(sec['part'])} ({r1(sec['m'])}). "
         f"Owners' complaints are different. About {S['Brakes fail or barely slow the bike']['pct']}% say the brakes failed or barely slowed the bike, and about {S['ABS unit or warning light fault']['pct']}% mention ABS. "
         "Inspections pick up normal wear, while owners usually report sudden or serious faults."},
        {"q": "Why does my motorcycle pulse when I brake?", "a":
         f"You probably have a warped or grooved disc, according to {src('checks')}. "
         "Look at each disc for grooves, cracks or damage, and have it measured if you can't see the cause. "
         "Don't ignore it. If the pulse is strong or getting worse, have it checked before you ride."},
        {"q": "Why is my motorcycle brake lever soft?", "a":
         "Common causes are air in the brake fluid, a leak and a worn master cylinder. "
         "Look for leaks, and check the fluid level. "
         "Don't ride until it feels firm again. If you haven't bled brakes before, let a mechanic do it."},
        {"q": "Why isn't my motorcycle's rear brake working?", "a":
         "Check the pedal, fluid level, pads and hose first, because low fluid, worn pads, air or a leak can make the rear brake weak. "
         "If it has drum brakes, check the linkage adjustment too. "
         "Don't ride until it works properly. If you can't find the cause, have a mechanic check it."},
        {"q": "Can I ride a motorcycle with the ABS light on?", "a":
         "Some bikes keep normal braking when the ABS fails, but check your manual, because it depends on the bike. "
         "Without ABS, the wheels can lock if you brake hard. Have the fault code read, and check for an open ABS recall. "
         "If the brakes feel different in any way, don't ride."},
    ]


def hub(ctx, pages, recalls):
    n = sum(ctx.year_info[y]["tests"] for y in ctx.year_info)
    cats = Counter()
    for y in ctx.year_cats:
        for c, v in ctx.year_cats[y].items():
            cats[c] += v
    from rankings import CATS
    tests = [{"label": CATS[c], "rate": round(100 * v / n, 1)} for c, v in cats.most_common() if c in CATS][:7]
    groups = ctx.groups(set(ctx.info))[:7]
    owners = [{"label": g, "n": c, "pct": round(100 * c / ctx.complaints_total)} for g, c in groups]
    part_group = {p: g for g, ps in RECALL_GROUP.items() for p in ps}
    pc = Counter(part_group.get(r["part"], "other") for r in recalls)
    pc.pop("other", None)
    pc = sorted(pc.items(), key=lambda x: (-x[1], x[0]))[:7]
    rated = [m for m in ctx.models if m["mot"] and m["mot"]["tests"] >= 1000]
    miles = [b for b in agg_miles(rated) if b["m"] is not None]
    lo, hi = miles[0], max(miles, key=lambda b: b["m"])
    cap = (f"**The most common motorcycle problems in inspections are {low(tests[0]['label'])} ({r1(tests[0]['rate'])} in every 100), "
           f"{low(tests[1]['label'])} ({r1(tests[1]['rate'])}) and {low(tests[2]['label'])} ({r1(tests[2]['rate'])}).** "
           f"Owners most often complain about the {owners[0]['label']} ({owners[0]['pct']}% of {fmt(ctx.complaints_total)} complaints). "
           f"The {pc[0][0]} {'have' if pc[0][0].endswith('s') else 'has'} the most recalled defects ({fmt(pc[0][1])}).")
    mcap = (f"**Inspection failures rise from {r1(lo['m'])} in every 100 under 5,000 miles to a peak of {r1(hi['m'])} "
            f"{'past 40,000 miles' if hi['band'].startswith('Over') else 'at ' + hi['band'] + ' miles'}.** "
            "That includes wear items such as tyres and brake pads. Bikes that are past 40,000 miles have often been well looked after, "
            "so the figures don't mean every bike will follow the same pattern.")
    return {
        "title": "Common Motorcycle Problems: What Fails Most Often", "h1": "Common Motorcycle Problems: What Fails Most Often",
        "description": f"The most common motorcycle problems, from {fmt(n)} inspections and {fmt(ctx.complaints_total)} owner complaints, plus recalls and what to check.",
        "capsule": cap, "tests": tests, "testsN": n, "owners": owners, "recallParts": [{"label": p[0].upper() + p[1:], "n": c} for p, c in pc],
        "ownersNote": ("Owners choose a category when they report a problem, and some are broad. For example, \"fuel system\" also covers stalling and hesitation. "
                       "The part pages below only count complaints that say the part itself failed, so their totals are lower."),
        "miles": miles, "milesCapsule": mcap, "total": ctx.complaints_total, "recallCount": len(recalls),
        "cards": [{"url": p["url"], "name": p["name"], "adj": p["adj"], "n": p["complaints"], "recalls": p["recallCount"], "sign": p["signs"][0]["label"],
                   "pct": p["signs"][0]["pct"]} for p in pages],
        "costCapsule": "**A routine motorcycle repair often costs tens or hundreds, but some parts cost thousands.** " + costs.SURVEY,
        "shop": [{"job": j, "prices": [{"text": t, "name": costs.SRC[s][0], "url": costs.SRC[s][1]} for t, s in ps]} for j, ps in costs.SHOP],
        "bills": [{"job": lab, **x} for lab, x in (("BMW ABS unit", costs.bills("abs", "BMW")), ("Harley-Davidson ABS unit", costs.bills("abs", "Harley-Davidson")),
                                                    ("Fuel pump", costs.bills("pump")), ("Stator", costs.bills("stator"))) if x],
        "h2": {"cost": "How Much Do Motorcycle Repairs Cost?", "top": "What Are The Most Common Motorcycle Problems?", "parts": "Motorcycle Problems By Part",
               "miles": "At What Mileage Do Motorcycles Start To Have Problems?", "faq": "Frequently Asked Questions"},
        "faqs": [
            {"q": "What fails most often on a motorcycle?", "a":
             f"In inspections, {low(tests[0]['label'])} fail most often, in {r1(tests[0]['rate'])} of every 100. "
             f"{tests[1]['label']} come next, with {r1(tests[1]['rate'])}. "
             "Many of these are small faults, such as a dead bulb or a badly aimed headlight, so one failure doesn't make a bike unreliable."},
            {"q": "Which part of a motorcycle is recalled most often?", "a":
             f"The {pc[0][0]}, with {fmt(pc[0][1])} separate recalled defects, including those on related parts such as hoses, calipers and ABS. Next come the {pc[1][0]} ({fmt(pc[1][1])}) and the {pc[2][0]} ({fmt(pc[2][1])}). "
             "If several countries recall the same defect, it only counts once. A recall repair is free, even on a used bike."},
            {"q": "Why don't owner complaints match inspection failures?", "a":
             "They cover different things. Inspections check the same safety items on every bike, so they often find wear and broken lights. "
             "Owners usually report faults that are sudden or serious, including engine and gearbox faults that inspections don't look for. "
             "Complaints are unchecked, so I keep them separate from the reliability score."},
            {"q": "How do I check a specific bike for common problems?", "a":
             "Search for it on the [home page](/#find), or find it on its brand's page. "
             "Its page shows how it compares with similar bikes, what owners report, and any recalls. "
             "Before you buy a used one, follow the [used motorcycle checklist](/blog/used-motorcycle-checklist/) too."},
        ],
    }


def build(ctx):
    recalls = recall_index(ctx.models)
    pages = [page(k, ctx, recalls) for k in ("brakes", "fuel", "battery", "clutch")]
    for p in pages:
        p["more"] = [{"url": q["url"], "name": q["name"]} for q in pages if q is not p]
    return {"hub": hub(ctx, pages, recalls), "pages": pages}
