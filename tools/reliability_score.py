"""Reliability score: one 1-to-99 number per model, brand and bike type.

The methodology page explains the same in plain words (section "score").

Three parts, each compared with bikes of the same engine size:

1. Inspection record (75%). log(fail rate / expected rate) for failures on parts other than
   routine upkeep, where "expected" is bikes of the same engine size and age, at the same
   mileage, in the same test period (cells from mot_build.py). Small samples are noisy (about 39 / tests on
   the log scale, fitted from the data), so each model is pulled toward its brand's level,
   and the brand toward the overall level. A model with 10,000 inspections keeps about 90% of
   its own record; one with 300 keeps about 20%; one with none takes its brand's level.
2. High mileage (10%). The same comparison for tests at 20,000 miles and over, as a
   deviation from the model's own record, pulled toward zero when that sample is small.
3. Recalls (15%). Separate recalled defects per year on sale since 1990, against bikes of
   the same engine size, pulled toward the size average for short production runs. Bikes
   last sold before 1990 count as average here: recall records barely cover them.

Each part is scaled by its spread among well-measured models (5,000+ inspections) and the
parts are added with their weights. The total is centred on the typical well-measured model,
put back on the inspection log-ratio scale, and turned into a score by to_score(): 50 is
typical and the score moves with the size of the gap (not the rank), so small differences
stay near 50. Brands and bike types take the inspection-weighted average of their models'
totals, scored the same way.

The fitted settings come from fit() and fit_hi(); re-run
`python3 tools/reliability_score.py --fit` after a big data refresh and paste them in.
"""
import math
from bisect import bisect_left, bisect_right
from collections import defaultdict
from statistics import median, pstdev

# fitted on 2026-11-29 (like-for-like core failures, bulbs as upkeep)
TAU_W = 0.246   # spread of true model effects within a brand (log scale)
TAU_B = 0.292   # spread of brand effects
C_NOISE = 59.5  # noise variance of a model's log ratio is C_NOISE / tests
MU = 0.144      # overall level of the log ratio across brands
TAU_D = 0.075   # spread of the high-mileage deviation
C_HI = 27.4     # its noise variance is C_HI / high-mileage tests
RECALL_PRIOR_YEARS = 4.0
RECALL_FROM = 1990
WEIGHTS = {"insp": 0.75, "miles": 0.10, "recalls": 0.15}
WELL = 5000                 # well-measured models: at least this many inspections
HIGH, MEDIUM = 2000, 500    # confidence thresholds, in inspections of the model itself
HI_BANDS = ("20,000 to 40,000", "Over 40,000")

BANDS = [(80, "Much better than average"), (60, "Better than average"), (41, "Average"),
         (21, "Worse than average"), (0, "Much worse than average")]


def band(v):
    return next(lab for lo, lab in BANDS if v >= lo)


SPREAD = 0.7   # log-ratio scale of to_score


def to_score(L):
    """Score from the size of the gap, not the rank. L is a bike's record on the log-ratio scale of
    the inspection comparison, centred on the typical well-measured model (0 = average).
    About 1.15 times the typical failures scores 40 and 0.87 times 60 (the edges of Average);
    Much worse (20) needs about 1.6 times; Much better (80) about 0.6 times."""
    return max(1, min(99, round(50 - 50 * math.tanh(L / SPREAD))))


class Ranker:
    """Turns a value into the share (1 to 99) of reference values that are worse (higher)."""

    def __init__(self, ref):
        self.ref = sorted(ref)

    def __call__(self, x):
        lo, hi = bisect_left(self.ref, x), bisect_right(self.ref, x)
        worse = len(self.ref) - (lo + hi) / 2
        return max(1, min(99, round(100 * worse / len(self.ref))))


def _lr(fail, exp):
    return math.log(max(fail, 0.1) / max(exp, 0.1))


def _y(m):
    """A model's inspection record on the log scale: its failures on parts other than routine upkeep,
    against bikes of the same size and age, at the same mileage, in the same test period."""
    lk = m["mot"].get("like")
    if lk and lk["exp"]:
        return _lr(lk["fail"], lk["exp"])
    return _lr(m["mot"]["fail"], m["mot"]["expected"])


def _n(m):
    lk = m["mot"].get("like")
    return lk["tests"] if lk else m["mot"]["tests"]


def _years(m):
    """Years on sale since RECALL_FROM, from every source of years we have (None: unknown or all before)."""
    ys = [y for y in (m.get("firstYear"), m.get("lastYear")) if y]
    if m.get("mot"):
        ys += [y["year"] for y in m["mot"].get("years", []) if y.get("year")]
    for r in m.get("recalls", []):
        ys += [y for y in (r.get("years") or []) if y]
    ys = [y for y in ys if 1900 <= y <= 2027]
    if not ys or max(ys) < RECALL_FROM:
        return None
    return min(max(ys), 2026) - max(min(ys), RECALL_FROM) + 1


def _era(m):
    """Decade of the middle of its years on sale since RECALL_FROM."""
    ys = [y for y in (m.get("firstYear"), m.get("lastYear")) if y]
    if m.get("mot"):
        ys += [y["year"] for y in m["mot"].get("years", []) if y.get("year")]
    ys = [min(max(y, RECALL_FROM), 2026) for y in ys if 1900 <= y <= 2027]
    if not ys:
        return "?"
    mid = (min(ys) + max(ys)) // 2
    return "1990s" if mid < 2000 else "2000s" if mid < 2010 else "2010s" if mid < 2020 else "2020s"


def _na(m):
    """Sold in North America, as far as our records show (any US or Canadian recall, or US owner complaints)."""
    if m.get("complaints"):
        return True
    return any(n.get("src") in ("NHTSA", "Transport Canada") for r in m.get("recalls", []) for n in r.get("notices", []))


def _recall_count(m):
    return sum(1 for r in m.get("recalls", []) if not r.get("date") or r["date"][:4] >= str(RECALL_FROM))


def _hi(m):
    mo = m.get("mot")
    if not mo:
        return None
    lk = mo.get("like")
    if lk:
        if not lk.get("hiTests") or not lk.get("hiExp"):
            return None
        return _lr(lk["hiFail"], lk["hiExp"]), lk["hiTests"]
    rows = [b for b in mo.get("miles", []) if b["band"] in HI_BANDS and b.get("m") is not None and b.get("g")]
    t = sum(b["tests"] for b in rows)
    if not t:
        return None
    return _lr(sum(b["tests"] * b["m"] for b in rows) / t, sum(b["tests"] * b["g"] for b in rows) / t), t


def _rated(m):
    return bool(m.get("mot")) and m["mot"]["tests"] >= 100


def classic_share(m):
    """Share of a model's inspections on bikes built before 1990 (None when unknown)."""
    ys = (m.get("mot") or {}).get("years") or []
    t = sum(y["tests"] for y in ys)
    if t:
        return sum(y["tests"] for y in ys if y["year"] and y["year"] < 1990) / t
    if m.get("lastYear"):
        return 1.0 if m["lastYear"] < 1990 else 0.0
    return None


def _young(m):
    """Under 10% of its inspections on bikes 7 or more years old."""
    ages = (m.get("mot") or {}).get("ages") or []
    t = sum(a["tests"] for a in ages)
    old = sum(a["tests"] for a in ages if not a["band"].startswith(("0 ", "4 ")))
    return bool(t) and old < 0.1 * t


def score_models(models):
    """Adds m["score"] to every model (None when neither it nor its brand has inspections)."""
    rated = [m for m in models if _rated(m)]
    w = lambda n: 1 / (TAU_W ** 2 + C_NOISE / n)
    acc = defaultdict(lambda: [0.0, 0.0])
    for m in rated:
        n = m["mot"]["tests"]
        acc[m["brandSlug"]][0] += w(n) * (_y(m) - MU)
        acc[m["brandSlug"]][1] += w(n)

    # 1. inspection record, pulled toward its brand (the model itself left out of the brand)
    insp = {}
    for m in models:
        num, den = acc.get(m["brandSlug"], (0.0, 0.0))
        if _rated(m):
            n = m["mot"]["tests"]
            y = _y(m)
            num, den = num - w(n) * (y - MU), den - w(n)
        elif den <= 0:
            continue                         # no inspections for the model or its brand
        vb = 1 / (den + 1 / TAU_B ** 2)
        beta = MU + num * vb
        if _rated(m):
            v, pv = C_NOISE / n, TAU_W ** 2 + vb
            share = (1 / v) / (1 / v + 1 / pv)
            insp[m["url"]] = (beta + share * (y - beta), share, n)
        else:
            insp[m["url"]] = (beta, 0.0, 0)

    # 1b. brands with no inspections at all: the level of rated bikes of the same type and engine size
    def tkey(m):
        t = m.get("types") or []
        t0 = (t[0].get("slug") or t[0].get("name")) if t and isinstance(t[0], dict) else (t[0] if t else None)
        return t0, m.get("band")
    pool = defaultdict(list)
    for m in rated:
        if m["url"] in insp:
            pool[tkey(m)].append((insp[m["url"]][0], m["mot"]["tests"]))
            pool[(None, m.get("band"))].append((insp[m["url"]][0], m["mot"]["tests"]))
    similar = set()
    for m in models:
        if m["url"] in insp:
            continue
        xs = pool.get(tkey(m)) if len(pool.get(tkey(m), [])) >= 5 else pool.get((None, m.get("band")))
        if not xs or not (m.get("recalls") or m.get("complaints")):
            continue                         # nothing at all to go on
        insp[m["url"]] = (sum(a * min(n, 20000) for a, n in xs) / sum(min(n, 20000) for _, n in xs), 0.0, 0)
        similar.add(m["url"])

    # 2. high mileage: the model's own record plus its shrunk high-mileage deviation
    miles = {}
    for m in models:
        if m["url"] not in insp:
            continue
        h = _hi(m) if _rated(m) else None
        dev = 0.0
        if h:
            dev = (h[0] - _y(m)) * TAU_D ** 2 / (TAU_D ** 2 + C_HI / h[1])
        miles[m["url"]] = insp[m["url"]][0] + dev

    # 3. recalls per year on sale, against bikes of the same engine size, sold in the same era, in
    #    markets with the same recall coverage (North American regulators publish far more recalls)
    yrs = {m["url"]: _years(m) for m in models}
    keys = {m["url"]: (m.get("band") or "?", _era(m), _na(m)) for m in models}
    tot = defaultdict(lambda: [0, 0])
    for m in models:
        if yrs[m["url"]]:
            k = keys[m["url"]]
            for kk in (k, k[:2], k[:1], ()):
                tot[kk][0] += _recall_count(m)
                tot[kk][1] += yrs[m["url"]]

    def mu_of(k):
        for kk in (k, k[:2], k[:1], ()):
            v = tot.get(kk)
            if v and v[1] >= 200 and v[0]:
                return v[0] / v[1]
        return 0.05
    rec = {}
    for m in models:
        y = yrs[m["url"]]
        if not y:
            rec[m["url"]] = 0.0              # sold before recall records: no recall part
            continue
        mu = mu_of(keys[m["url"]])
        rec[m["url"]] = math.log((_recall_count(m) + RECALL_PRIOR_YEARS * mu) / (y + RECALL_PRIOR_YEARS) / mu)

    # scale each part by its spread among well-measured models, then add with weights
    well = [m["url"] for m in rated if m["mot"]["tests"] >= WELL]
    sd = {"insp": pstdev([insp[u][0] for u in well]), "miles": pstdev([miles[u] for u in well]),
          "recalls": pstdev([rec[u] for u in well if (yrs.get(u) or 0) >= 10])}
    parts = {u: {"insp": insp[u][0] / sd["insp"], "miles": miles[u] / sd["miles"],
                 "recalls": max(-2.5, min(2.5, rec[u] / sd["recalls"]))} for u in insp}
    def tot_of(u, p):
        ks = [k for k in WEIGHTS if k != "recalls" or yrs.get(u)]   # no recall part for bikes sold before 1990
        return sum(WEIGHTS[k] * p[k] for k in ks) / sum(WEIGHTS[k] for k in ks)
    total = {u: tot_of(u, p) for u, p in parts.items()}
    # centre on the typical well-measured model, back on the inspection log-ratio scale
    mid = median([total[u] for u in well])
    mid_k = {k: median([parts[u][k] for u in well]) for k in WEIGHTS}
    unit = sd["insp"]
    rank = lambda t: to_score((t - mid) * unit)
    rank_part = {k: (lambda k: lambda z: to_score((z - mid_k[k]) * unit))(k) for k in WEIGHTS}

    for m in models:
        u = m["url"]
        if u not in total:
            m["score"] = None
            continue
        share, n = insp[u][1], insp[u][2]
        v = rank(total[u])
        L = round((total[u] - mid) * unit, 4)
        young = bool(n) and _young(m)
        conf = "high" if n >= HIGH else "medium" if n >= MEDIUM else "low"
        if young and conf == "high":
            conf = "medium"                  # a short record: little evidence yet on how it ages
        m["score"] = {
            "v": v, "band": band(v), "conf": conf, "young": young, "L": L,
            "t": round(total[u], 4), "own": round(share, 2), "tests": n,
            "parts": {"insp": rank_part["insp"](parts[u]["insp"]),
                      "miles": rank_part["miles"](parts[u]["miles"]) if (_rated(m) and _hi(m)) else None,
                      "recalls": rank_part["recalls"](parts[u]["recalls"]) if yrs[u] else None},
            "recalls": _recall_count(m), "years": yrs[u], "classic": (classic_share(m) or 0) >= 0.8,
            "similar": u in similar,
        }
    return rank


def score_group(members, rank):
    """A brand or bike type: inspection-weighted average of its models' totals, ranked like a model.
    Bikes built since 1990 speak for the brand when they hold enough inspections; brands known mostly
    for their classics (or the Classic type itself) are scored on those and marked Classic."""
    xs = [m for m in members if m.get("score") and m["score"]["tests"]]
    if not xs:
        est = [m for m in members if m.get("score")]
        if not est:
            return None
        t = sum(m["score"]["t"] for m in est) / len(est)
        v = rank(t)
        return {"v": v, "band": band(v), "conf": "low", "t": round(t, 4), "tests": 0, "models": len(est),
                "classic": False, "classicsLeftOut": 0, "estimate": True}
    modern = [m for m in xs if not m["score"]["classic"]]
    nm = sum(m["score"]["tests"] for m in modern)
    left_out = 0
    if nm >= 1000 and len(modern) < len(xs):
        left_out = len(xs) - len(modern)
        xs = modern
    n = sum(m["score"]["tests"] for m in xs)
    t = sum(m["score"]["t"] * m["score"]["tests"] for m in xs) / n
    v = rank(t)
    conf = "high" if n >= 20000 and len(xs) >= 3 else "medium" if n >= 5000 else "low"
    cl = sum(m["score"]["tests"] for m in xs if m["score"]["classic"]) / n
    return {"v": v, "band": band(v), "conf": conf, "t": round(t, 4), "tests": n, "models": len(xs),
            "classic": cl >= 0.8, "classicsLeftOut": left_out}


def attach(models, brands, types):
    """Scores every model, brand and type, and copies model scores into the brand and type lists."""
    rank = score_models(models)
    by_url = {m["url"]: m for m in models}
    for g in list(brands) + list(types):
        g["score"] = score_group([by_url[x["url"]] for x in g["models"] if x["url"] in by_url], rank)
        for x in g["models"]:
            s = by_url[x["url"]]["score"] if x["url"] in by_url else None
            x["score"] = s["v"] if s else None
            x["conf"] = s["conf"] if s else None
            x["own"] = bool(s and s["tests"])
            x["classic"] = bool(s and s["classic"])
    for t in types:                          # bike type lists are ranked by score, unscored last
        t["models"].sort(key=lambda x: (x["score"] is None, -(x["score"] or 0), -(by_url[x["url"]]["allTests"] if x["url"] in by_url else 0)))
    for m in models:                         # sister models carry their score too
        for s in m.get("siblings", []):
            o = by_url.get(s["url"])
            s["score"] = o["score"]["v"] if o and o.get("score") else None


# ---------------------------------------------------------------- refitting

def fit(models):
    """Refit TAU_W, TAU_B, C_NOISE and MU by maximum likelihood (needs numpy and scipy)."""
    import numpy as np
    from scipy.optimize import minimize
    by = defaultdict(list)
    for m in models:
        if _rated(m) and m["mot"]["fail"] > 0:
            by[m["brandSlug"]].append((_y(m), m["mot"]["tests"]))
    G = [(np.array([a for a, _ in xs]), np.array([b for _, b in xs], float)) for xs in by.values()]

    def nll(p):
        tw2, tb2, c = np.exp(p[:3])
        s = 0.0
        for y, n in G:
            D = tw2 + c / n
            r = y - p[3]
            si, a = (1 / D).sum(), (r / D).sum()
            s += np.log(D).sum() + np.log(1 + tb2 * si) + (r * r / D).sum() - tb2 * a * a / (1 + tb2 * si)
        return 0.5 * s
    res = minimize(nll, [math.log(.06), math.log(.1), math.log(40), 0.0], method="Nelder-Mead", options={"maxiter": 4000})
    tw2, tb2, c = np.exp(res.x[:3])
    return {"TAU_W": math.sqrt(tw2), "TAU_B": math.sqrt(tb2), "C_NOISE": float(c), "MU": float(res.x[3])}


def fit_hi(models):
    """Refit TAU_D and C_HI for the high-mileage deviation."""
    import numpy as np
    from scipy.optimize import minimize
    xs = [(h[0] - _y(m), h[1]) for m in models if _rated(m) for h in [_hi(m)] if h]
    d = np.array([a for a, _ in xs])
    n = np.array([b for _, b in xs], float)
    res = minimize(lambda p: 0.5 * (np.log(np.exp(p[0]) + np.exp(p[1]) / n) + d * d / (np.exp(p[0]) + np.exp(p[1]) / n)).sum(),
                   [math.log(.01), math.log(40)], method="Nelder-Mead")
    return {"TAU_D": math.sqrt(math.exp(res.x[0])), "C_HI": math.exp(res.x[1])}


if __name__ == "__main__":
    import json, os, sys
    data = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "web", "src", "data")
    ms = json.load(open(os.path.join(data, "models.json")))
    if "--fit" in sys.argv:
        print(fit(ms))
        print(fit_hi(ms))
