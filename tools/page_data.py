"""Figures shared by the brand, ranking, problem and comparison pages.

Everything here is worked out from the same databases as the model pages. It's kept out of
models.json so the page data stays small. Nothing here changes a model's score.
"""
import math, os, re, sqlite3
from collections import Counter, defaultdict
from statistics import median

import complaint_topics as ct
import reliability_score as rs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIFE_DB = os.path.join(ROOT, "data", "mot", "lifespans.sqlite")
YEARS_DB = os.path.join(ROOT, "data", "mot", "mot_years.sqlite")

# ---------------------------------------------------------------- which models can be ranked
NOT_MOTORCYCLE = {"scooter", "moped", "underbone", "tricycle", "sidecar"}
# 258 models have no bike type. Most are motorcycles (Fireblade, ER-5, Monster); these are the scooters and step-throughs.
UNTYPED_SCOOTER = re.compile(
    r"^(Piaggio|Vespa|Scomadi|Niu|Vmoto|Lambretta|Peugeot) |^SYM (Jet|Mio)|^Aprilia SR|^BMW C (400|600)"
    r"|^Honda (C90 Cub|Lead|PCX|SH ?\d|MT50)|^Kawasaki J\d|^Yamaha (Majesty|XMAX)")
GENERIC = re.compile(r"unspecified|unknown|all versions", re.I)     # a mix of models under one name
MIN_RANK = 500          # inspections of its own a bike needs to be named or ranked
STEPS = ["40,000 to 60,000", "60,000 to 80,000", "80,000 to 100,000", "100,000 and over"]
STEP_FROM = {s: int(s.split()[0].replace(",", "")) for s in STEPS}
MIN_LEFT = 300          # bikes that left the road, before a lifespan is shown
MIN_STEP = 300          # inspections a high-mileage step needs before it's shown
SIZES = [("125 cc and under", 0, 125), ("126 to 500 cc", 126, 500), ("501 to 900 cc", 501, 900), ("Over 900 cc", 901, 99999)]


# One page for two different bikes, which the inspection records mostly list just as "Cota": kept out of the rankings
# The Tiger 110 page also holds the Daytona T595, Trident T150 and Trophy.
MISLABELLED = {"/montesa/cota-4rt-315r/", "/triumph/tiger-110-t110/"}


def is_motorcycle(m):
    if set(m["types"]) & NOT_MOTORCYCLE or GENERIC.search(m["name"]) or m["url"] in MISLABELLED:
        return False
    return bool(m["types"]) or not UNTYPED_SCOOTER.search(m["name"])


def in_type(m, slug):
    """The same lists as the bike type pages: baggers have their own page, so they don't count as touring bikes."""
    return slug in m["types"] and not (slug == "touring" and "bagger" in m["types"])


def scored(m):
    s = m.get("score")
    return bool(s and s["own"] and not s["similar"] and s["tests"] >= MIN_RANK and s["conf"] in ("high", "medium"))


def full_size(m):
    return (m["cc"] or 0) > 125


def modern(m):
    """Built mostly since 1990: under half its inspections are of older bikes. (The Classic tag needs 80%.)"""
    return not m["score"]["classic"] and (rs.classic_share(m) or 0) < 0.5


def rankable(m):
    """In the rankings and comparisons: a scored motorcycle over 125 cc, built mostly since 1990."""
    return scored(m) and is_motorcycle(m) and full_size(m) and modern(m)


def group_score(ms):
    """Inspection-weighted average, the same way brand scores are worked out."""
    n = sum(m["score"]["tests"] for m in ms)
    return rs.to_score(sum(m["score"]["L"] * m["score"]["tests"] for m in ms) / n) if n else None


def row(m, **kw):
    s = m["score"]
    return dict({"name": m["name"], "short": m["short"], "url": m["url"], "score": s["v"], "conf": s["conf"], "own": True,
                 "classic": s["classic"], "tests": s["tests"]}, **kw)


class Ctx:
    def __init__(self, models, brands, types, keys_of, cids_of, nh, cat, cgroups):
        self.models, self.brands, self.types = models, brands, types
        self.by_url = {m["url"]: m for m in models}
        self.brand = {b["make"]: b for b in brands}
        self.of_brand = defaultdict(list)
        for m in models:
            self.of_brand[m["make"]].append(m)
        self.cids = cids_of                  # url -> {complaint ids}
        self.cgroups = cgroups               # complaint id -> {topic groups}
        self._complaints(nh)
        self._owner_log(cat)
        self._years(keys_of)
        self._lifespans(keys_of)

    # ------------------------------------------------------------ complaints
    def _complaints(self, nh):
        self.topic, self.info, self.myear = {}, {}, {}
        self.csigns = defaultdict(dict)      # topic -> complaint id -> what went wrong
        self.sign = {k: Counter() for k in ct.TOPICS}
        self.topic_n = Counter()
        for cid, make, year, miles, crash, fire, text in nh.execute("select id,make,year,miles,crash,fire,description from complaints"):
            ts = ct.classify(text, make)
            self.myear[cid] = year if year and 1950 < year < 2030 else None
            self.info[cid] = (miles if miles and 0 < miles < 300000 else None, bool(crash), bool(fire))
            if ts:
                self.topic[cid] = ts
            for k in ts:
                self.topic_n[k] += 1
                self.csigns[k][cid] = ct.signs(k, text)
                for s in self.csigns[k][cid]:
                    self.sign[k][s] += 1
        self.complaints_total = len(self.info)

    def ids(self, models):
        """Each complaint once, even when it counts towards several model pages."""
        out = set()
        for m in models:
            out |= self.cids.get(m["url"], set())
        return out

    def groups(self, ids):
        c = Counter(g for i in ids for g in self.cgroups.get(i, ()))
        return sorted(c.items(), key=lambda x: (-x[1], x[0]))

    def topic_count(self, ids, k):
        return sum(1 for i in ids if k in self.topic.get(i, ()))

    # ------------------------------------------------------------ owner repair log
    def _owner_log(self, cat):
        self.repairs = defaultdict(list)     # url -> [(part, miles)]
        for url, part, miles in cat.execute("select url,part,miles from owner_entries where type='repair' and url<>''"):
            self.repairs[url].append(((part or "").lower(), miles))

    # ------------------------------------------------------------ year by year and high mileage
    def _years(self, keys_of):
        con = sqlite3.connect(f"file:{YEARS_DB}?mode=ro", uri=True)
        url_of = {}
        for u, ks in keys_of.items():
            for k in ks:
                url_of.setdefault(tuple(k), u)
        self.yr = defaultdict(dict)          # url -> year -> [tests, core, exp]
        self.fy = defaultdict(dict)          # url -> first-use year -> [tests, core, exp]
        self.hm = defaultdict(dict)          # url -> step -> [tests, core, exp]
        self.hi = defaultdict(lambda: [0, 0, 0.0])   # url -> 20,000 miles and over

        def add(d, k, vals):
            v = d.setdefault(k, [0, 0, 0.0])
            for i, x in enumerate(vals):
                v[i] += x
        for mk, key, y, t, c, e, ht, hc, he in con.execute(
                "select make,model_key,year,tests,core,exp,hi_tests,hi_core,hi_exp from model_test_year"):
            u = url_of.get((mk, key))
            if u:
                add(self.yr[u], y, (t, c, e))
                h = self.hi[u]
                h[0] += ht; h[1] += hc; h[2] += he
        for mk, key, y, t, c, e in con.execute("select make,model_key,first_year,tests,core,exp from model_first_year"):
            u = url_of.get((mk, key))
            if u:
                add(self.fy[u], y, (t, c, e))
        for mk, key, s, t, c, e in con.execute("select make,model_key,step,tests,core,exp from model_high_miles"):
            u = url_of.get((mk, key))
            if u:
                add(self.hm[u], s, (t, c, e))
        self.year_info = {y: {"tests": t, "fails": f, "core": c, "miles": mm}
                          for y, t, f, c, mm in con.execute("select year,tests,fails,core,median_miles from years")}
        self.year_cats = defaultdict(dict)
        for y, c, n in con.execute("select year,category,fails from year_cats"):
            self.year_cats[y][c] = n
        con.close()
        # 2005 only holds part of a year, so the year pages start in 2006
        self.years = sorted(y for y, v in self.year_info.items() if v["tests"] > 500000)

    # ------------------------------------------------------------ how long bikes stay on the road (lifespans.py)
    def _lifespans(self, keys_of):
        con = sqlite3.connect(f"file:{LIFE_DB}?mode=ro", uri=True)
        self.life_step = int(con.execute("select value from meta where key='step'").fetchone()[0])
        self.life_bikes = int(con.execute("select value from meta where key='bikes'").fetchone()[0])
        url_of = {}
        for u, ks in keys_of.items():
            for k in ks:
                url_of.setdefault(tuple(k), u)
        self.l_age = defaultdict(lambda: defaultdict(lambda: [0, 0]))     # url or size -> age -> followed, left
        self.l_miles = defaultdict(lambda: defaultdict(int))              # url or size -> (age, step) -> left
        for mk, key, size, a, f, l in con.execute("select make,model_key,size,age,followed,left_road from ages"):
            for k in (url_of.get((mk, key)), "size:" + size):
                if k:
                    v = self.l_age[k][a]
                    v[0] += f; v[1] += l
        for mk, key, size, a, s, n in con.execute("select make,model_key,size,age,step,left_road from miles"):
            for k in (url_of.get((mk, key)), "size:" + size):
                if k:
                    self.l_miles[k][(a, s)] += n
        con.close()
        self.life_sizes = [(s, self.life(["size:" + s])) for s in ("up to 125 cc", "126-500 cc", "501-900 cc", "over 900 cc")]
        self.life_big = self.life(["size:" + s for s, _ in self.life_sizes[1:]])

    def life(self, keys):
        """Life table from 3 years old: age when half have left, share left at 20, last mileage (half, and top 10%)."""
        ages, miles = defaultdict(lambda: [0, 0]), defaultdict(int)
        for k in keys:
            for a, (f, l) in self.l_age.get(k, {}).items():
                ages[a][0] += f; ages[a][1] += l
            for x, n in self.l_miles.get(k, {}).items():
                miles[x] += n
        s, half, at20, d = 1.0, None, None, {}
        for a in range(3, 39):
            f, l = ages[a]
            if f < 100:
                break
            d[a] = s * l / f
            nxt = s - d[a]
            if half is None and nxt <= 0.5:
                half = a + (s - 0.5) / (s - nxt)
            s = nxt
            if a == 19:
                at20 = s
        if half is None or sum(ages[a][1] for a in d) < MIN_LEFT:
            return None
        per = defaultdict(int)
        for (a, _), n in miles.items():
            per[a] += n
        w = defaultdict(float)
        for (a, st), n in miles.items():
            if a in d:
                w[st] += d[a] * n / per[a]
        total = sum(w.values())

        def q(p):
            run = 0.0
            for st in sorted(w):
                if run + w[st] >= p * total:
                    return int(round((st + (p * total - run) / w[st]) * self.life_step, -3))
                run += w[st]
        return {"half": round(half, 1), "at20": None if at20 is None else round(100 * at20), "miles": q(0.5), "top": q(0.9)}

    def brand_life(self, make, scooters=False):
        return self.life([m["url"] for m in self.of_brand[make]
                          if scooters or (full_size(m) and not set(m["types"]) & NOT_MOTORCYCLE and (m["types"] or not UNTYPED_SCOOTER.search(m["name"])))])

    @staticmethod
    def total(dicts, key):
        v = [0, 0, 0.0]
        for d in dicts:
            x = d.get(key)
            if x:
                for i in range(3):
                    v[i] += x[i]
        return v

    def members(self, brand):
        """The models that speak for a brand: the same ones its score uses."""
        ms = [m for m in self.of_brand[brand["make"]] if m.get("score") and m["score"]["tests"]]
        s = brand.get("score") or {}
        if s.get("classicsLeftOut"):
            ms = [m for m in ms if not m["score"]["classic"]]
        return ms

    def like(self, ms):
        """Failures other than wear items, against similar bikes: tests, per 100, expected per 100."""
        t = f = e = 0
        for m in ms:
            lk = (m.get("mot") or {}).get("like")
            if lk:
                t += lk["tests"]; f += lk["tests"] * lk["fail"]; e += lk["tests"] * lk["exp"]
        return (t, f / t, e / t) if t else None

    def high(self, ms):
        """20,000 miles and over, then each step from 40,000 that has enough inspections."""
        def out(label, v, start):
            return {"label": label, "from": start, "tests": v[0], "fail": round(100 * v[1] / v[0], 1), "exp": round(100 * v[2] / v[0], 1),
                    "ratio": round((v[1] + 10) / (v[2] + 10), 3)}
        rows = []
        v = [0, 0, 0.0]
        for m in ms:
            h = self.hi.get(m["url"])
            if h:
                for i in range(3):
                    v[i] += h[i]
        if v[0] >= MIN_STEP and v[2] > 0:
            rows.append(out("20,000 and over", v, 20000))
        for s in STEPS:
            v = self.total([self.hm.get(m["url"], {}) for m in ms], s)
            if v[0] >= MIN_STEP and v[2] > 0:
                rows.append(out(s, v, STEP_FROM[s]))
        return rows

    def first_used(self, ms, lo, hi):
        v = [0, 0, 0.0]
        for m in ms:
            for y, x in self.fy.get(m["url"], {}).items():
                if lo <= y <= hi:
                    for i in range(3):
                        v[i] += x[i]
        return v

    def part_score(self, ms, part):
        xs = [(m["score"]["parts"][part], m["score"]["tests"]) for m in ms if (m["score"].get("parts") or {}).get(part) is not None]
        n = sum(t for _, t in xs)
        return round(sum(v * t for v, t in xs) / n) if n else None

    def recent_share(self, m, since=2016):
        ys = (m.get("mot") or {}).get("years") or []
        t = sum(y["tests"] for y in ys)
        return sum(y["tests"] for y in ys if y["year"] and y["year"] >= since) / t if t else 0.0

    # ------------------------------------------------------------ scores for one calendar year
    def year_scores(self, year):
        """Same scale as the main score, but from that year's inspections only: each model against bikes of its
        size, age and mileage in the same year, with thin records pulled toward their brand."""
        rows = []
        for m in self.models:
            if not m.get("score") or not is_motorcycle(m):
                continue
            v = self.yr.get(m["url"], {}).get(year)
            if v and v[0] >= 100 and v[2] > 0:
                rows.append((m, v[0], v[1], v[2], math.log(max(v[1], 0.5) / v[2])))
        w = lambda n: 1 / (rs.TAU_W ** 2 + rs.C_NOISE / n)
        mu = sum(w(r[1]) * r[4] for r in rows) / sum(w(r[1]) for r in rows)
        acc = defaultdict(lambda: [0.0, 0.0])
        for m, n, c, e, y in rows:
            a = acc[m["brandSlug"]]
            a[0] += w(n) * (y - mu)
            a[1] += w(n)
        out = []
        for m, n, c, e, y in rows:
            a = acc[m["brandSlug"]]
            num, den = a[0] - w(n) * (y - mu), a[1] - w(n)
            vb = 1 / (den + 1 / rs.TAU_B ** 2)
            beta = mu + num * vb
            v, pv = rs.C_NOISE / n, rs.TAU_W ** 2 + vb
            out.append([m, n, c, e, beta + (1 / v) / (1 / v + 1 / pv) * (y - beta)])
        mid = median(x[4] for x in out if x[1] >= 1000)
        for x in out:
            x[4] -= mid
        return [{"m": m, "tests": n, "fail": round(100 * c / n, 1), "exp": round(100 * e / n, 1), "L": L, "score": rs.to_score(L)}
                for m, n, c, e, L in out]
