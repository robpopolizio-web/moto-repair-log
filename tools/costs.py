"""Repair costs, from two kinds of source that are never mixed.

1. Owners' bills and quotes: repair_costs.csv. Each amount was read by hand in an owner complaint. Only full
   prices for one job count (parts and labour). Left out: parts-only prices, crash damage, towing, fines,
   bike prices and duplicate complaints. Dollars, at the time, so older prices are low by today's standards.
   Owners who complain may have paid more than usual. A job needs MIN bills before it's shown.
2. Workshops' own price lists and other published figures, read on 2026-11-30. Each links to its source.
"""
import csv
import os
from statistics import median

from site_copy import fmt, join_and

MIN = 5
HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = [(r["job"], r["brand"], float(r["amount"])) for r in csv.DictReader(open(os.path.join(HERE, "repair_costs.csv")))]

SRC = {
    "cr": ("webBikeWorld", "https://www.webbikeworld.com/what-are-most-reliable-motorcycles/"),
    "lloyds": ("Lloyd's", "https://lloydsmotorcycle.com/service-pricing/"),
    "main": ("Main Street Cycle", "https://www.mainstreetcycle.com/learn-more-atvs-utvs-motorcycles-dealership--labor-rates"),
    "parker": ("John Parker", "https://www.johnparkermotorcycles.co.uk/motorcycle-workshop-price-list"),
    "world": ("Motorcycle World", "https://motorcycle-world.co.uk/fixed-priced-servicing"),
    "race": ("Race HQ", "https://racehq.co.uk/servicing/"),
    "iron": ("Iron Custom Motors", "https://ironcustommotors.com/pricing/"),
    "two": ("Two Tyres", "https://twotyres.co.uk/?p=10658"),
    "vault": ("MotoVault", "https://motovault.app/blog/motorcycle-maintenance-cost-per-year"),
    "slash": ("SlashGear", "https://www.slashgear.com/2052265/harley-davidson-full-clutch-replacement-cost"),
}


def src(k):
    return f"[{SRC[k][0]}]({SRC[k][1]})"


# Real price lists: (job, what each workshop charges, source)
SHOP = [
    ("Yearly service", [("£149 to £269, by engine size and brand", "world"), ("from £90 to £120, plus tax and parts", "parker")]),
    ("Full service", [("£359 to £549, by engine size and brand", "world"), ("from £120 to £240, plus tax and parts (valve check extra over 125 cc)", "parker")]),
    ("Valve check", [("from £195, adjustment extra", "race"), ("from €100 to €550, by engine", "iron"), ("$300 per cylinder to adjust ($350 for Harley-Davidson)", "main")]),
    ("Brake pads, per caliper", [("from £10, pads extra", "two"), ("from £30, plus tax and parts", "parker"), ("$80 labour", "lloyds"), ("$99", "main")]),
    ("Brake fluid change", [("from £15 to £25 per end", "two"), ("$65 to $150 labour", "lloyds"), ("€100, or from €150 with ABS", "iron")]),
    ("Fork seals", [("from £195, oil included", "race"), ("from €150, oil change included", "iron"), ("$260 to $600 labour for both legs on the bike", "lloyds")]),
    ("Steering bearings", [("from £160", "race"), ("rarely under $250, up to $700", "lloyds")]),
    ("Battery fitting", [("from €20", "iron"), ("$65", "main")]),
]
GROUP_A = {"Yamaha", "Suzuki", "Kawasaki", "KTM", "Royal Enfield"}
GROUP_B = {"Aprilia", "Moto Guzzi", "Ducati", "BMW", "Triumph", "Harley-Davidson"}
EXTRA = {
    "BMW": f"At {src('iron')}, a valve check and adjustment on a boxer engine starts at €300.",
    "Harley-Davidson": f"Owners quoted by {src('slash')} paid about $600 to more than $1,100 for a full clutch replacement.",
    "Ducati": f"At {src('iron')}, a full Desmo service costs €750 to more than €1,500.",
}


def bills(job, brand=None):
    """{n, median, low, high}, or None when there are too few."""
    xs = sorted(a for j, b, a in ROWS if j == job and (brand is None or b == brand))
    if len(xs) < MIN:
        return None
    rnd = lambda v: int(round(v, -1))
    return {"n": len(xs), "median": rnd(median(xs)), "low": rnd(xs[0]), "high": rnd(xs[-1])}


def bill_text(x):
    return f"typically about ${fmt(x['median'])} (${fmt(x['low'])} to ${fmt(x['high'])}, from {x['n']} owners)"


SURVEY = (f"In Consumer Reports' 2015 survey, owners who paid for repairs spent $342 on average, as reported by {src('cr')}. "
          "The middle bill ranged from $269 for Kawasaki to $455 for BMW, and 45% of the bikes that needed repairs cost their owners nothing.")


def brand_answer(make):
    """Cost answer for a brand page: only published prices and bills for this brand."""
    if make not in GROUP_A | GROUP_B:
        return None
    a = []
    if make in ("BMW", "Kawasaki"):
        a.append({"BMW": "They can be. In Consumer Reports' 2015 survey, BMW had the highest middle repair bill of the brands with enough data, at $455.",
                  "Kawasaki": "Less than some. In Consumer Reports' 2015 survey, Kawasaki had the lowest middle repair bill of the brands with enough data, at $269."}[make]
                 + f" That's as reported by {src('cr')}.")
    g = ("£149 to £249", "£359 to £529", "less than") if make in GROUP_A else ("£169 to £269", "£359 to £549", "more than")
    other = "BMW, Ducati or Triumph" if make in GROUP_A else "Yamaha or Kawasaki"
    a.append(f"At {src('world')}, a workshop with fixed prices, a yearly service costs {g[0]} and a full service {g[1]}, depending on engine size. "
             f"Its yearly service costs {g[2]} the same service on a {other} of the same size.")
    if make in EXTRA:
        a.append(EXTRA[make])
    x = bills("abs", make)
    if x:
        a.append(f"In owner complaints, an ABS unit replacement was {bill_text(x)}, including labour.")
    a.append("Prices vary a lot by country, so ask a local workshop about the exact model.")
    return " ".join(a)


def part_section(k):
    """Cost text for a part guide: (capsule, notes)."""
    if k == "brakes":
        b, h = bills("abs", "BMW"), bills("abs", "Harley-Davidson")
        return (f"**Routine brake work is usually cheap, but a failed ABS unit isn't.** Owners' bills and quotes for replacing it, including labour, are {bill_text(b)} for BMW, "
                f"and {bill_text(h)} for Harley-Davidson.",
                [f"**New pads:** fitting costs from £10 ({src('two')}) or £30 ({src('parker')}) per caliper, plus the pads. Elsewhere it's $80 in labour ({src('lloyds')}) or $99 ({src('main')}).",
                 f"**Brake fluid:** a change costs from £15 to £25 per end ({src('two')}), $65 to $150 in labour ({src('lloyds')}), or from €100 ({src('iron')})."])
    if k == "fuel":
        p = bills("pump")
        return (f"**Replacing or repairing a fuel pump assembly is {bill_text(p)}, including labour.** Half of those bills are for BMWs, "
                "where a small cracked part can mean replacing the whole pump assembly.",
                ["**Before you pay:** check for a recall, and ask whether the filter or connector can be replaced on its own."])
    if k == "battery":
        s = bills("stator")
        return (f"**Replacing a stator is {bill_text(s)}, including labour.** That's a small sample, so use it only as a rough guide.",
                [f"**Another estimate:** {src('vault')} puts stator or rectifier work at $300 to $800, but doesn't say where the figure comes from.",
                 f"**Battery:** fitting costs from €20 ({src('iron')}) or $65 ({src('main')}). Check whether the battery itself is included."])
    return (f"**There's no reliable typical price for replacing a clutch.** {src('slash')} reports that Harley-Davidson owners paid about $600 to more than $1,100. "
            f"For motorcycles in general, {src('vault')} estimates $400 to $1,200, but doesn't say where that comes from.",
            ["**Why prices vary:** it depends on whether only the plates are worn, and how much of the bike has to come apart. Ask for parts and labour as separate prices.",
             "Adjusting the cable is much cheaper, so check it first."])
