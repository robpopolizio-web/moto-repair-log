"""Exports the data behind every page of the Astro site (web/) to web/src/data/*.json.

Reads data/catalog.sqlite, data/mot/mot.sqlite, data/nhtsa/motorcycles.sqlite, the site
architecture sheet (Desktop/Motorcycle index/site-architecture) and tools/*.csv.
Writes facts only; the page copy is written from these facts by tools/site_copy.py.
Run: python3 tools/export_site_data.py
"""
import csv, json, os, re, sqlite3, statistics, sys
from collections import defaultdict, Counter
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "web", "src", "data")
ARCH = os.path.expanduser("~/Desktop/Motorcycle index/site-architecture/site-architecture-structure.csv")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import site_copy  # noqa: E402

cat = sqlite3.connect(os.path.join(DATA, "catalog.sqlite"))
mot = sqlite3.connect(os.path.join(DATA, "mot", "mot.sqlite"))
nh = sqlite3.connect(os.path.join(DATA, "nhtsa", "motorcycles.sqlite"))

MIN_TESTS = 100          # below this a model's rates are hidden
MIN_COMPLAINTS = 10      # below this US complaints are too few to show a pattern
MIN_OWNER_BIKES = 5      # owner medians only from 5 bikes up

CAT_LABEL = {
    "Electrical & lights": "Lights and electrics",
    "Brakes & ABS": "Brakes",
    "Wheels & bearings": "Tyres, wheels and bearings",
    "Suspension & steering": "Suspension and steering",
    "Final drive": "Chain and final drive",
    "Engine": "Engine and exhaust",
    "Frame & bodywork": "Frame and bodywork",
    "Fuel system": "Fuel system",
    "Clutch & gearbox": "Clutch and gearbox",
}
BAND_ORDER = ["under 5k mi", "5-10k mi", "10-20k mi", "20-40k mi", "40k+ mi"]
BAND_LABEL = {"under 5k mi": "Under 5,000", "5-10k mi": "5,000 to 10,000", "10-20k mi": "10,000 to 20,000",
              "20-40k mi": "20,000 to 40,000", "40k+ mi": "Over 40,000"}
AGE_ORDER = ["0-3 years", "4-6 years", "7-10 years", "11-15 years", "16+ years"]
SIZE = {
    "up to 125 cc": ("small bikes (up to 125 cc)", "small bikes"),
    "126-500 cc": ("126 to 500 cc bikes", "126 to 500 cc bikes"),
    "501-900 cc": ("mid-size bikes (501 to 900 cc)", "mid-size bikes"),
    "over 900 cc": ("big bikes (over 900 cc)", "big bikes"),
    "electric": ("electric motorcycles", "electric bikes"),
}
COMPLAINT_GROUP = {
    "Power Train": "transmission and drive", "Electrical System": "electrics", "Engine And Engine Cooling": "engine",
    "Engine": "engine", "Fuel System, Gasoline": "fuel system", "Fuel/Propulsion System": "fuel system",
    "Fuel System, Other": "fuel system", "Service Brakes": "brakes", "Service Brakes, Hydraulic": "brakes",
    "Service Brakes, Air": "brakes", "Service Brakes, Electric": "brakes", "Parking Brake": "brakes",
    "Suspension": "suspension", "Structure": "frame and body", "Steering": "steering",
    "Vehicle Speed Control": "throttle and cruise control", "Exterior Lighting": "lights", "Wheels": "wheels",
    "Tires": "tyres", "Seats": "seat", "Electronic Stability Control (Esc)": "stability control",
    "Electronic Stability Control": "stability control", "Traction Control System": "traction control",
    "Latches/Locks/Linkages": "locks and latches", "Visibility": "mirrors and visibility",
    "Visibility/Wiper": "mirrors and visibility", "Equipment": "accessories",
}
RECALL_PARTS = [
    (r"brake (lamp|light)", "brake light"), (r"oil cooler|radiator|water pump|coolant", "cooling system"), (r"\bclutch", "clutch"), (r"\bbattery|positive (lead|cable|wire)", "battery cable"),
    (r"drive.?chain|chain guard|\bchain\b", "drive chain"), (r"brake (hose|line)", "brake hose"),
    (r"\babs\b|anti-?lock", "ABS"), (r"master cylinder", "brake master cylinder"), (r"\bcalipers?\b", "brake calipers"),
    (r"\bbrak", "brakes"), (r"fuel pump", "fuel pump"), (r"\bfuel\b", "fuel system"),
    (r"\bthrottle", "throttle"), (r"rectifier|voltage regulator", "regulator rectifier"),
    (r"\bstator|alternator|generator|charging", "charging system"), (r"\bwiring|harness|\bwires?\b|connector", "wiring"),
    (r"\breflector", "reflectors"), (r"headl|tail ?light|\blamps?\b|\blights?\b|lighting", "lights"), (r"\btires?\b|\btyres?\b", "tyres"),
    (r"\bspokes?\b|\brims?\b|\bwheels?\b", "wheels"), (r"\baxle", "axle"), (r"swing ?arm", "swingarm"), (r"\bforks?\b", "front forks"),
    (r"\bshock|suspension", "suspension"), (r"\bsteering|handlebar", "steering"), (r"side ?stand|kickstand|\bstand\b", "side stand"),
    (r"\bframe\b", "frame"), (r"\becu\b|\becm\b|engine control|software|reprogram", "engine software"),
    (r"\bcool|radiator|water pump", "cooling system"), (r"\boil\b", "engine oil system"),
    (r"\bgear|transmission|\bshift", "gearbox"), (r"exhaust|muffler|silencer", "exhaust"), (r"\bseats?\b", "seat"),
    (r"\bmirror", "mirrors"), (r"\blabels?\b|owner'?s manual|\bplates?\b", "labels and manuals"), (r"\bswitch", "switches"),
    (r"\bhorn\b", "horn"), (r"speedo|instrument|\bmeter\b|display|\bdash", "instruments"), (r"crank|piston|valve|camshaft|\bengine\b", "engine"),
    (r"saddlebag|luggage|pannier", "luggage mounts"), (r"\bbolts?\b|\bnuts?\b|fastener", "bolts and fasteners"),
]
SRC_LABEL = {"NHTSA": "US", "Transport Canada": "Canada", "DVSA": "UK", "MLIT": "Japan", "EU Safety Gate": "EU"}


def q(db, sql, args=()):
    return db.execute(sql, args).fetchall()


def size_band(cc, keys_bands):
    if cc is None:
        return Counter(keys_bands).most_common(1)[0][0] if keys_bands else None
    if cc <= 125:
        return "up to 125 cc"
    if cc <= 500:
        return "126-500 cc"
    if cc <= 900:
        return "501-900 cc"
    return "over 900 cc"


def part_of(text):
    t = (text or "").lower()
    for pat, label in RECALL_PARTS:
        if re.search(pat, t):
            return label
    return "other"


def first_sentence(text, limit=230):
    t = re.sub(r"\s+", " ", (text or "")).strip()
    t = re.sub(r"^This recall (?:was|has been) replaced by .*?recall no\.? ?[\w-]+\.?\s*", "", t, flags=re.I)
    t = re.sub(r"^(Issue|Problem|Defect)\s*:\s*", "", t, flags=re.I)
    t = re.sub(r"\s+in the (?:US|USA|UK|United States|United Kingdom)\b", "", t)
    t = re.sub(r"^.{0,120}? is recalling certain .*?\. ", "", t)
    if t and sum(ch.isupper() for ch in t) > 0.6 * sum(ch.isalpha() for ch in t):
        t = t.lower().capitalize()
    m = re.match(r"(.+?[.!?])(\s|$)", t)
    s = m.group(1) if m else t
    if len(s) > limit:
        s = s[:limit].rsplit(" ", 1)[0].rstrip(",;:") + "..."
    return s


def us_campaign(c):
    m = re.match(r"(\d\d)([A-Z])(\d{3})", c or "")
    return f"{m.group(1)}{m.group(2)}-{m.group(3)}" if m else c


def parse_date(s):
    if not s:
        return None
    m = re.match(r"(\d{4})(?:-(\d\d))?(?:-(\d\d))?", str(s))
    if not m:
        return None
    return date(int(m.group(1)), int(m.group(2) or 6), int(m.group(3) or 15))


PART_CAT = {}
# ---------------- class (size group) baselines ----------------
CLASS = {}
for band, tests, veh, fr, mm in q(mot, "select cc_band,tests,vehicles,fail_rate,median_miles from classes"):
    CLASS[band] = {"tests": tests, "fail": fr, "miles": mm, "cats": {}, "parts": {}, "bands": {}, "ages": {}, "cells": {}, "core": {},
                   "cellT": {}, "cellPart": defaultdict(dict), "cellCat": defaultdict(dict)}
for band, kind, part, catg, tests, rate in q(mot, "select cc_band,kind,part,category,tests,rate from class_parts"):
    if kind == "fail_category":
        CLASS[band]["cats"][catg] = rate
    elif kind == "fail":
        CLASS[band]["parts"][part] = rate
        PART_CAT[part] = catg
for band, bt, b, tests, fr in q(mot, "select cc_band,band_type,band,tests,fail_rate from class_bands"):
    CLASS[band]["core" if bt == "core" else "cells" if bt == "cell" else "bands" if bt == "mileage" else "ages"][b] = fr
    if bt == "cell":
        CLASS[band]["cellT"][b] = tests
# failures per part and per area in each cell (age | mileage | test period), for like-for-like comparisons
if q(mot, "select count(*) from sqlite_master where name='class_cell_parts'")[0][0]:
    for band, cell, kind, part, n in q(mot, "select cc_band,cell,kind,part,fails from class_cell_parts"):
        if band in CLASS:
            CLASS[band]["cellPart" if kind == "part" else "cellCat"][cell][part] = n

# ---------------- architecture rows ----------------
ARCH_ROWS = [r for r in csv.DictReader(open(ARCH)) if r.get("Page Type")]
ARCH_BY_URL = {r["URL Slug"]: r for r in ARCH_ROWS}
TYPES_CSV = {r["url"]: r for r in csv.DictReader(open(os.path.join(ROOT, "tools", "bike_types.csv")))}
QUOTES = defaultdict(list)
for r in csv.DictReader(open(os.path.join(ROOT, "tools", "owner_quotes.csv"))):
    QUOTES[r["url"]].append(r)
PAGES = list(csv.DictReader(open(os.path.join(ROOT, "tools", "model_pages.csv"))))

TYPE_ROWS = [r for r in ARCH_ROWS if r["Page Type"] == "Bike type page"]
TYPE_SLUG = {}
for r in TYPE_ROWS:
    slug = r["URL Slug"].strip("/").split("/")[-1]
    TYPE_SLUG[r["Page Name"]] = slug
TYPE_NAME_TO_SLUG = {  # bike_types.csv names -> type page slug
    "Naked": "naked", "Cruiser": "cruiser", "Scooter": "scooter", "Moped (50 cc)": "moped", "Supersport": "supersport",
    "Dual sport": "dual-sport", "Sport touring": "sport-touring", "Adventure": "adventure", "Classic": "classic",
    "Dirt bike": "dirt-bike", "Superbike": "superbike", "Touring": "touring", "Modern classic": "modern-classic",
    "Bagger": "bagger", "Supermoto": "supermoto", "Muscle": "muscle", "Tricycle": "tricycle", "Café racer": "cafe-racer",
    "Underbone": "underbone", "Scrambler": "scrambler", "Flat tracker": "flat-tracker", "Minibike": "minibike",
    "Sidecar": "sidecar", "Trials": "trials", "Electric": "electric",
}

# recall documents (Part 573 PDFs)
DOCS = {}
for camp, url, kind, title in q(nh, "select campaign,url,kind,title from recall_documents"):
    if camp not in DOCS and url and ("573" in (title or "") or (kind or "").lower().startswith("rcl")):
        DOCS[camp] = url

# ---------------- preload (keeps the export to a few minutes) ----------------
MOT_MODELS = {(r[0], r[1]): r[2:] for r in q(mot, "select make,model_key,tests,vehicles,fail_rate,median_miles,year_from,year_to,cc_band from models")}
MOT_PARTS = defaultdict(list)
for r in q(mot, "select make,model_key,kind,part,category,rate from model_parts where kind in ('fail','fail_category')"):
    MOT_PARTS[(r[0], r[1])].append(r[2:])
MOT_BANDS = defaultdict(list)
for r in q(mot, "select make,model_key,band_type,band,tests,fail_rate from model_bands"):
    MOT_BANDS[(r[0], r[1])].append(r[2:])
MOT_YEARS = defaultdict(list)
for r in q(mot, "select make,model_key,first_use_year,tests,fail_rate,median_miles from model_years"):
    MOT_YEARS[(r[0], r[1])].append(r[2:])
US_RECALLS = defaultdict(list)
for r in q(nh, "select lower(make),model_family,campaign,year,component,defect,consequence,remedy,report_date,units_affected from recalls"):
    US_RECALLS[(r[0], r[1])].append(r[2:])
COMPLAINTS = defaultdict(list)
for r in q(nh, "select lower(make),model_family,id,year,miles,crash,fire,injured from complaints"):
    COMPLAINTS[(r[0], r[1])].append(r[2:])
CGROUPS = defaultdict(set)
for cid, g in q(nh, "select complaint_id,component_group from complaint_components"):
    if COMPLAINT_GROUP.get(g):
        CGROUPS[cid].add(COMPLAINT_GROUP[g])
WORLD = defaultdict(list)
for r in q(nh, "select source,campaign,date,year,description,url,units from world_recalls"):
    WORLD[(r[0], r[1])].append(r[2:])


import page_fixes

KEYS_OF, CIDS_OF = {}, {}        # for page_data: inspection keys and complaint ids behind each page


def model_record(row):
    url = row["url"]
    ids = [int(x) for x in row["bike_ids"].split()]
    bikes = q(cat, f"select bike_id,make,model,cc,us_complaints,us_recalls,world_recalls,mot_tests,uk_licensed,first_year,last_year from bikes where bike_id in ({','.join(map(str, ids))})")
    make = row["make"]
    name = row["model"]
    arch = ARCH_BY_URL.get(url, {})
    cc = page_fixes.ENGINE.get(url) or (max([b[3] for b in bikes if b[3]] or [None]) if bikes else None)

    # ---- MOT
    keys = {}
    for bid, mk, key, tests, rule in q(cat, f"select bike_id,make,model_key,tests,rule from bike_mot where bike_id in ({','.join(map(str, ids))})"):
        if page_fixes.MOVE_KEYS.get((mk, key), url) == url:
            keys[(mk, key)] = tests
    for (mk, key), to in page_fixes.MOVE_KEYS.items():
        if to == url and (mk, key) in MOT_MODELS:
            keys[(mk, key)] = MOT_MODELS[(mk, key)][0]
    KEYS_OF[url] = list(keys)
    mrows = []
    for (mk, key) in keys:
        r = MOT_MODELS.get((mk, key))
        if r:
            mrows.append(((mk, key),) + tuple(r))
    tests = sum(r[1] for r in mrows)
    band = size_band(cc, [r[7] for r in mrows for _ in range(1)])
    if name.lower().startswith(("zero", "energica")) or (cc is None and band is None):
        band = band or "electric"
    motd = None
    if tests >= MIN_TESTS and band in CLASS:
        cls = CLASS[band]
        w = lambda: None
        fail = sum(r[1] * r[3] for r in mrows) / tests
        vehicles = sum(r[2] for r in mrows)
        miles = sorted([(r[4], r[1]) for r in mrows if r[4]])
        med = None
        if miles:
            half, acc = tests / 2, 0
            for m_, t_ in miles:
                acc += t_
                if acc >= half:
                    med = m_
                    break
        cats = defaultdict(float)
        parts = defaultdict(float)
        for (mk, key), t, *_ in mrows:
            for kind, part, catg, rate in MOT_PARTS[(mk, key)]:
                if kind == "fail_category":
                    cats[catg] += rate * t
                else:
                    parts[part] += rate * t
        catl = []
        for k, lab in CAT_LABEL.items():
            catl.append({"key": k, "label": lab, "m": round(100 * cats.get(k, 0) / tests, 1), "g": round(100 * cls["cats"].get(k, 0), 1)})
        catl.sort(key=lambda x: -x["m"])
        partl = []
        for p, v in parts.items():
            if p in ("Other", "Number plate and ID", "Sidecar"):
                continue
            g = cls["parts"].get(p, 0)
            partl.append({"part": p, "cat": PART_CAT.get(p), "m": round(100 * v / tests, 2), "g": round(100 * g, 2)})
        partl.sort(key=lambda x: -x["m"])
        bands = defaultdict(lambda: [0, 0.0])
        ages = defaultdict(lambda: [0, 0.0])
        cells = defaultdict(lambda: [0, 0.0])
        cores = defaultdict(lambda: [0, 0.0])
        for (mk, key), *_ in mrows:
            for bt, b, t, fr in MOT_BANDS[(mk, key)]:
                d = cores if bt == "core" else cells if bt == "cell" else bands if bt == "mileage" else ages
                d[b][0] += t
                d[b][1] += t * fr
        bl, exp_num, exp_den = [], 0.0, 0
        for b in BAND_ORDER:
            t, s = bands.get(b, [0, 0])
            g = cls["bands"].get(b)
            if t:
                exp_num += t * (g or 0)
                exp_den += t
            bl.append({"band": BAND_LABEL[b], "tests": t, "m": round(100 * s / t, 1) if t >= 30 else None, "g": round(100 * g, 1) if g is not None else None})
        al = []
        for b in AGE_ORDER:
            t, s = ages.get(b, [0, 0])
            g = cls["ages"].get(b)
            al.append({"band": b.replace("-", " to ").replace("16+", "16 or more"), "tests": t, "m": round(100 * s / t, 1) if t >= 30 else None, "g": round(100 * g, 1) if g is not None else None})
        fy0 = min([b[9] for b in bikes if b[9]] or [None])
        years = defaultdict(lambda: [0, 0.0, []])
        for (mk, key), *_ in mrows:
            for y, t, fr, mm in MOT_YEARS[(mk, key)]:
                if not y or (fy0 and y < fy0 - 2):
                    continue
                years[y][0] += t
                years[y][1] += t * fr
                if mm:
                    years[y][2].append((mm, t))
        yl = []
        for y in sorted(years):
            t, s, mm = years[y]
            if t < 50:
                continue
            um = None
            if mm:
                um = int(sum(a * b for a, b in mm) / sum(b for a, b in mm) / 100) * 100
            yl.append({"year": y, "tests": t, "fail": round(100 * s / t, 1), "miles": um})
        expected = exp_num / exp_den if exp_den else cls["fail"]
        # like-for-like: each test compared with tests of bikes the same size, age and mileage, in the same
        # test period (rules changed in 2012 and 2018). Used by the reliability score.
        # "core" = failed on something other than routine upkeep (tyres, pads, chain, headlight, reflectors, plate)
        like = {"t": 0, "f": 0.0, "e": 0.0, "ht": 0, "hf": 0.0, "he": 0.0, "old": 0}
        for c, (t, s_) in cores.items():
            g = cls["core"].get(c)
            if g is None:
                continue
            a, mi, _ = c.split("|")
            like["t"] += t; like["f"] += s_; like["e"] += t * g
            if mi in ("20-40k mi", "40k+ mi"):
                like["ht"] += t; like["hf"] += s_; like["he"] += t * g
            if a in ("26-40 years", "41+ years"):
                like["old"] += t
        likeout = None
        if like["t"] >= 0.5 * tests:
            likeout = {"tests": like["t"], "fail": round(100 * like["f"] / like["t"], 2), "exp": round(100 * like["e"] / like["t"], 2),
                       "hiTests": like["ht"], "hiFail": round(100 * like["hf"] / like["ht"], 2) if like["ht"] else None,
                       "hiExp": round(100 * like["he"] / like["ht"], 2) if like["ht"] else None,
                       "oldShare": round(like["old"] / like["t"], 3)}
        # every "vs similar bikes" figure: bikes of the same size, age, mileage and test period. The overall
        # expected rate, each area and each part are worked out from the cells this model's tests fall in.
        expected_miles = expected
        allparts = []
        cov = {c: t for c, (t, _) in cells.items() if cls["cellT"].get(c)}
        T = sum(cov.values())
        if T >= 0.5 * tests and cls["cellPart"]:
            expected = sum(t * cls["cells"].get(c, 0) for c, t in cov.items()) / T
            ecat = {k: sum(t * cls["cellCat"][c].get(k, 0) / cls["cellT"][c] for c, t in cov.items()) / T for k in CAT_LABEL}
            for x in catl:
                x["g"] = round(100 * ecat[x["key"]], 1)
            for x in partl:
                x["g"] = round(100 * sum(t * cls["cellPart"][c].get(x["part"], 0) / cls["cellT"][c] for c, t in cov.items()) / T, 2)
            allparts = [[x["part"], x["m"], x["g"]] for x in partl if x["m"] > 0 or x["g"] >= 0.05]
            # mileage and age bands: the same matching within each band
            def band_exp(pos, match):
                tt = sum(t for c, t in cov.items() if match(c.split("|")[pos]))
                return (sum(t * cls["cells"].get(c, 0) for c, t in cov.items() if match(c.split("|")[pos])) / tt) if tt else None
            for x, b in zip(bl, BAND_ORDER):
                e = band_exp(1, lambda v, b=b: v == b)
                if e is not None:
                    x["g"] = round(100 * e, 1)
            for x, b in zip(al, AGE_ORDER):
                e = band_exp(0, (lambda v: v in ("16-25 years", "26-40 years", "41+ years")) if b == "16+ years" else (lambda v, b=b: v == b))
                if e is not None:
                    x["g"] = round(100 * e, 1)
            partl.sort(key=lambda x: -x["m"])
        motd = {
            "tests": tests, "vehicles": vehicles, "fail": round(100 * fail, 1), "medianMiles": med,
            "expected": round(100 * expected, 1), "groupFail": round(100 * cls["fail"], 1),
            "delta": round(100 * (fail - expected), 1), "cats": catl, "parts": partl[:12],
            "miles": bl, "ages": al, "years": yl, "like": likeout, "allParts": allparts,
            "expectedMiles": round(100 * expected_miles, 1),
        }

    # ---- recalls: US via model family, world via bike_recalls
    raw = []
    fy_all = min([b[9] for b in bikes if b[9]] or [0]) or None
    ly_all = max([b[10] for b in bikes if b[10]] or [0]) or None
    usm = q(cat, f"select make,model_family,year_from,year_to from bike_us_models where bike_id in ({','.join(map(str, ids))})")
    seen_us = set()
    for mk, fam, y0, y1 in usm:
        for camp, year, comp, defect, cons, remedy, rdate, units in US_RECALLS[(mk.lower(), fam)]:
            if y0 and year and not (y0 <= year <= (y1 or 9999)):
                continue
            if not y0 and year and fy_all and ly_all and not (fy_all - 2 <= year <= ly_all + 6):
                continue
            raw.append({"src": "NHTSA", "campaign": camp, "year": year, "date": rdate, "text": cons or defect,
                        "part_text": (defect or ""), "comp_text": comp or "", "units": units})
            seen_us.add(camp)
    world = q(cat, f"select distinct source,country,campaign from bike_recalls where bike_id in ({','.join(map(str, ids))})")
    world = [w for w in world if (w[0], w[2], url) not in page_fixes.MOVE_RECALLS]
    for (src, camp, _), to in page_fixes.MOVE_RECALLS.items():
        if to == url:
            world += q(cat, f"select distinct source,country,campaign from bike_recalls where source='{src}' and campaign='{camp}'")
    for src, country, camp in world:
        for d, yr, desc, url_, units in WORLD[(src, camp)]:
            raw.append({"src": src, "country": country, "campaign": camp, "year": yr, "date": d, "text": desc,
                        "part_text": desc, "url": url_, "units": units})
    recalls = cluster_recalls(raw)

    # ---- complaints
    comp = None
    cids = []
    for mk, fam, y0, y1 in usm:
        for cid, yr, miles, crash, fire, inj in COMPLAINTS[(mk.lower(), fam)]:
            if y0 and yr and not (y0 <= yr <= (y1 or 9999)):
                continue
            if not y0 and yr and fy_all and ly_all and not (fy_all - 2 <= yr <= ly_all + 6):
                continue
            cids.append((cid, yr, miles, crash, fire, inj))
    # a page can cover several catalogue bikes that point at the same complaints: count each one once
    cids = list({c[0]: c for c in cids}.values())
    CIDS_OF[url] = {c[0] for c in cids}
    if cids:
        groups = Counter()
        for (cid, *_rest) in cids:
            for g in CGROUPS[cid]:
                groups[g] += 1
        miles = sorted(m for (_, _, m, *_r) in cids if m and 0 < m < 300000)
        byyear = Counter(y for (_, y, *_r) in cids if y)
        comp = {"n": len(cids), "groups": sorted(groups.items(), key=lambda x: (-x[1], x[0]))[:6], "medianMiles": int(statistics.median(miles)) if len(miles) >= 5 else None,
                "withMiles": len(miles), "crashes": sum(1 for c in cids if c[3]), "fires": sum(1 for c in cids if c[4]),
                "injuries": sum(1 for c in cids if c[5]), "years": sorted(byyear.items()),
                "family": usm[0][1] if usm else None, "make": usm[0][0] if usm else None}

    # ---- owner log
    own = None
    s = q(cat, "select owners,bikes,repairs,checkins,top_parts,median_repair_miles,max_miles from owner_summary where url=?", (url,))
    if s:
        o = s[0]
        reps = q(cat, "select part,miles,mileage_type,year from owner_entries where url=? and type='repair'", (url,))
        own = {"owners": o[0], "bikes": o[1], "repairs": o[2], "top": o[4], "medianMiles": o[5] if o[1] >= MIN_OWNER_BIKES else None,
               "maxMiles": o[6], "parts": Counter((p or "").strip().capitalize() for p, *_ in reps if p).most_common(8)}
    quotes = []
    for qr in QUOTES.get(url, []):
        quotes.append({"text": trim_quote(qr["quote"]), "source": qr["source"], "fits": qr["fits"]})
    if not quotes and arch.get("Owner quote"):
        quotes.append({"text": trim_quote(arch["Owner quote"]), "source": arch.get("Quote source"), "fits": arch.get("Quote fits")})

    inv = []
    for (action,) in q(cat, f"select distinct action from bike_investigations where bike_id in ({','.join(map(str, ids))})"):
        r = q(nh, "select action,component,opened,closed,subject,summary,kind,campaign from investigations where action=?", (action,))
        if r:
            a = r[0]
            inv.append({"action": a[0], "component": a[1], "opened": a[2], "closed": a[3], "subject": a[4],
                        "summary": first_sentence(a[5], 260), "kind": a[6], "campaign": a[7]})

    tr = TYPES_CSV.get(url, {})
    types = [TYPE_NAME_TO_SLUG[t] for t in (tr.get("type_1"), tr.get("type_2")) if t in TYPE_NAME_TO_SLUG]
    fy = min([b[9] for b in bikes if b[9]] or [None]) if bikes else None
    ly = max([b[10] for b in bikes if b[10]] or [None]) if bikes else None
    brand_slug = url.strip("/").split("/")[0]
    return {
        "url": url, "brandSlug": brand_slug, "slug": url.strip("/").split("/")[-1],
        "make": make, "short": name, "name": f"{make} {name}", "cc": cc, "band": band,
        "sizeLabel": SIZE.get(band, ("bikes of its size", "bikes of its size"))[0] if band else None,
        "sizeShort": SIZE.get(band, ("", "bikes of its size"))[1] if band else None,
        "types": types, "mixed": url in page_fixes.MIXED, "coverNote": page_fixes.cover_note(url), "firstYear": fy, "lastYear": ly, "ukLicensed": sum(b[8] or 0 for b in bikes),
        "allTests": sum(r[1] for r in mrows), "mot": motd, "recalls": recalls, "complaints": comp,
        "owners": own, "quotes": quotes, "investigations": inv,
        "arch": {k: arch.get(k, "") for k in ("Target Keyword", "H1", "Meta Title", "Meta Description")},
        "family": [m for (m,) in q(cat, f"select b.make||' '||b.model from bike_family_members f join bikes b on b.bike_id=f.member_bike_id where f.family_bike_id in ({','.join(map(str, ids))})")],
    }


def trim_quote(t, limit=260):
    t = re.sub(r"\s+", " ", t or "").strip().strip('"')
    if len(t) <= limit:
        return t
    cut = t[:limit]
    m = re.match(r"(.+[.!?])\s", cut)
    return (m.group(1) if m else cut.rsplit(" ", 1)[0]) + (" ..." if not m else "")


def cluster_recalls(raw):
    items = []
    for r in raw:
        r["d"] = parse_date(r["date"])
        r["part"] = part_of(re.sub(r"^.{0,160}? is recalling certain .*?\. ", "", r["part_text"] or ""))
        if r["part"] == "other" and r.get("comp_text"):
            r["part"] = part_of(r["comp_text"])
        items.append(r)
    items.sort(key=lambda r: r["d"] or date(1900, 1, 1))
    clusters = []
    for r in items:
        hit = None
        for c in clusters:
            if c["part"] == (r["part"] if r["part"] != "other" else "safety") and r["d"] and c["d"] and abs((r["d"] - c["d"]).days) <= 400:
                hit = c
                break
        if not hit:
            hit = {"part": r["part"] if r["part"] != "other" else "safety", "d": r["d"], "rows": []}
            clusters.append(hit)
        hit["rows"].append(r)
    out = []
    pref = ["Transport Canada", "DVSA", "NHTSA", "EU Safety Gate", "MLIT"]
    for c in clusters:
        rows = c["rows"]
        years = sorted({r["year"] for r in rows if r.get("year") and r["src"] in ("NHTSA", "Transport Canada")})
        text = ""
        for p in pref:
            for r in rows:
                if r["src"] == p and r.get("text") and len(r["text"]) > 25:
                    text = first_sentence(r["text"])
                    break
            if text:
                break
        notices, seen = [], set()
        for r in rows:
            key = (r["src"], r["campaign"])
            if key in seen:
                continue
            seen.add(key)
            if r["src"] == "NHTSA":
                notices.append({"label": us_campaign(r["campaign"]), "url": DOCS.get(r["campaign"]) or f"https://www.nhtsa.gov/recalls?nhtsaId={r['campaign']}", "src": "NHTSA", "country": "US"})
            else:
                lab = SRC_LABEL.get(r["src"], r["src"])
                if r["src"] == "EU Safety Gate":
                    lab = r.get("country") or "EU"
                notices.append({"label": r['campaign'].replace('.pdf', '') if r["src"] != "MLIT" else "Notice", "url": r.get("url") or "", "src": r["src"], "country": r.get("country") or lab})
        out.append({"date": c["d"].isoformat() if c["d"] else None, "part": c["part"], "years": [years[0], years[-1]] if years else None,
                    "what": text, "notices": notices, "us": any(n["src"] == "NHTSA" for n in notices),
                    "countries": sorted({n["country"] for n in notices})})
    out.sort(key=lambda c: c["date"] or "", reverse=True)
    return out


def data_version(models, brands, types):
    """Record the day the figures last changed (copy edits don't count)."""
    import datetime, hashlib
    facts = [[{k: v for k, v in x.items() if k != "copy"} for x in rows] for rows in (models, brands, types)]
    facts = json.loads(json.dumps(facts))  # same shape as the saved files, so the hash is stable
    digest = hashlib.sha256(json.dumps(facts, sort_keys=True).encode()).hexdigest()
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_version.json")
    old = json.load(open(p)) if os.path.exists(p) else {}
    if old.get("hash") != digest:
        json.dump({"updated": datetime.date.today().isoformat(), "hash": digest}, open(p, "w"), indent=1)


def main():
    os.makedirs(OUT, exist_ok=True)
    models = []
    for i, row in enumerate(PAGES):
        models.append(model_record(row))
        if i % 200 == 0:
            print(i, row["url"], flush=True)
    by_url = {m["url"]: m for m in models}
    site_copy.link_siblings(models)
    dp = os.path.join(OUT, "dupes.json")
    dupes = set(json.load(open(dp))) if os.path.exists(dp) else set()
    for m in models:
        if m["url"] in dupes:
            m["noindex"] = True
            m["nearTwin"] = True
    brands = site_copy.build_brands(models, ARCH_ROWS)
    for b in brands:
        if b["url"] in dupes:
            b["noindex"] = True
    types = site_copy.build_types(models, ARCH_ROWS)
    import reliability_score
    reliability_score.attach(models, brands, types)
    # brands, types and the blog: count each complaint once, even when it's on several model pages
    import brand_pages, compare_pages, page_data, problem_pages, rankings
    ctx = page_data.Ctx(models, brands, types, KEYS_OF, CIDS_OF, nh, cat, CGROUPS)
    for b in brands:
        ids = ctx.ids(ctx.of_brand[b["make"]])
        b["complaints"], b["complaintGroups"] = len(ids), [list(g) for g in ctx.groups(ids)[:5]]
    for t in types:
        t["complaintGroups"] = [list(g) for g in ctx.groups(ctx.ids([m for m in models if page_data.in_type(m, t["slug"]) and not m["mixed"]]))[:4]]
    site = site_copy.build_site(models, brands, types, nh, cat)
    compare = compare_pages.build(ctx)
    problems = problem_pages.build(ctx)
    ranks = rankings.build(ctx, compare)
    test = brand_pages.title_test(ctx)
    for m in models:
        m["copy"] = site_copy.model_copy(m, by_url, brands, types)
    for b in brands:
        b["copy"] = brand_pages.brand_copy(b, ctx, compare, test)
    for t in types:
        t["copy"] = site_copy.type_copy(t, by_url, types)
    import blog_data
    json.dump(blog_data.build(models, brands, types, mot, nh, cat, ctx.groups(set(ctx.info))), open(os.path.join(OUT, "blog.json"), "w"), separators=(",", ":"))
    noindex = [m["url"] for m in models if m["noindex"]] + [b["url"] for b in brands if b["noindex"]] + [t["url"] for t in types if t["noindex"]]
    json.dump(noindex, open(os.path.join(OUT, "noindex.json"), "w"))
    json.dump(models, open(os.path.join(OUT, "models.json"), "w"), separators=(",", ":"))
    json.dump(brands, open(os.path.join(OUT, "brands.json"), "w"), separators=(",", ":"))
    json.dump(types, open(os.path.join(OUT, "types.json"), "w"), separators=(",", ":"))
    json.dump(site, open(os.path.join(OUT, "site.json"), "w"), separators=(",", ":"))
    for name, data in (("compare", compare), ("problems", problems), ("rankings", ranks)):
        json.dump(data, open(os.path.join(OUT, f"{name}.json"), "w"), separators=(",", ":"))
    data_version(models, brands, types)
    print("models", len(models), "brands", len(brands), "types", len(types))


if __name__ == "__main__":
    main()
