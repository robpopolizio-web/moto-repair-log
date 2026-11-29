"""Figures behind the blog posts (web/src/pages/blog/*). Everything comes from the same databases as the model pages."""
from collections import Counter, defaultdict
import statistics

BANDS = ["under 5k mi", "5-10k mi", "10-20k mi", "20-40k mi", "40k+ mi"]
BAND_LABEL = {"under 5k mi": "Under 5,000", "5-10k mi": "5,000 to 10,000", "10-20k mi": "10,000 to 20,000", "20-40k mi": "20,000 to 40,000", "40k+ mi": "Over 40,000"}
SIZE = {"up to 125 cc": "Up to 125 cc", "126-500 cc": "126 to 500 cc", "501-900 cc": "501 to 900 cc", "over 900 cc": "Over 900 cc", "electric": "Electric"}
CAT = {"Electrical & lights": "Lights and electrics", "Brakes & ABS": "Brakes", "Wheels & bearings": "Tyres, wheels and bearings",
       "Suspension & steering": "Suspension and steering", "Final drive": "Chain and final drive", "Engine": "Engine and exhaust",
       "Frame & bodywork": "Frame and bodywork", "Fuel system": "Fuel system", "Clutch & gearbox": "Clutch and gearbox"}


def build(models, brands, types, mot, nh, cat):
    import export_site_data as E
    out = {}
    # ---------- statistics
    classes = []
    for band, tests, veh, fr, mm in mot.execute("select cc_band,tests,vehicles,fail_rate,median_miles from classes"):
        cats = {c: r for c, r in mot.execute("select category,rate from class_parts where cc_band=? and kind='fail_category'", (band,))}
        bands = {b: r for b, r in mot.execute("select band,fail_rate from class_bands where cc_band=? and band_type='mileage'", (band,))}
        ages = {b: r for b, r in mot.execute("select band,fail_rate from class_bands where cc_band=? and band_type='age'", (band,))}
        parts = [(p, r) for p, r in mot.execute("select part,rate from class_parts where cc_band=? and kind='fail' order by rate desc limit 10", (band,))]
        classes.append({"band": band, "label": SIZE.get(band, band), "tests": tests, "vehicles": veh, "fail": round(100 * fr, 1), "medianMiles": mm,
                        "cats": sorted([{"label": CAT[k], "rate": round(100 * v, 1)} for k, v in cats.items() if k in CAT], key=lambda x: -x["rate"]),
                        "miles": [{"band": BAND_LABEL[b], "fail": round(100 * bands[b], 1) if b in bands else None} for b in BANDS],
                        "ages": [{"band": b, "fail": round(100 * r, 1)} for b, r in sorted(ages.items(), key=lambda x: int(x[0].split("-")[0].split("+")[0].split(" ")[0]))],
                        "parts": [{"part": p, "rate": round(100 * r, 2)} for p, r in parts if p not in ("Other", "Number plate and ID")]})
    order = ["up to 125 cc", "126-500 cc", "501-900 cc", "over 900 cc", "electric"]
    classes.sort(key=lambda c: order.index(c["band"]) if c["band"] in order else 9)
    rated = [m for m in models if m["mot"] and m["mot"]["tests"] >= 10000]
    best = sorted(rated, key=lambda m: m["mot"]["delta"])[:10]
    worst = sorted(rated, key=lambda m: -m["mot"]["delta"])[:10]
    pick = lambda m: {"url": m["url"], "name": m["name"], "fail": m["mot"]["fail"], "expected": m["mot"]["expected"], "delta": m["mot"]["delta"], "tests": m["mot"]["tests"]}
    brated = [b for b in brands if b["fail"] is not None and b["tests"] >= 50000]
    bsort = sorted(brated, key=lambda b: b["fail"] - b["expected"])
    src = dict(nh.execute("select source,count(distinct campaign) from world_recalls group by 1").fetchall())
    src["NHTSA"] = nh.execute("select count(distinct campaign) from recalls").fetchone()[0]
    comp_groups = Counter()
    for m in models:
        if m["complaints"]:
            for g, k in m["complaints"]["groups"]:
                comp_groups[g] += k
    out["stats"] = {
        "classes": classes, "best": [pick(m) for m in best], "worst": [pick(m) for m in worst],
        "brandsBest": [{"url": b["url"], "make": b["make"], "fail": b["fail"], "expected": b["expected"], "tests": b["tests"]} for b in bsort[:6]],
        "brandsWorst": [{"url": b["url"], "make": b["make"], "fail": b["fail"], "expected": b["expected"], "tests": b["tests"]} for b in bsort[-6:][::-1]],
        "recallSources": src, "complaints": nh.execute("select count(*) from complaints").fetchone()[0],
        "complaintGroups": comp_groups.most_common(8),
        "allTests": sum(c["tests"] for c in classes), "allVehicles": sum(c["vehicles"] for c in classes),
        "ownerBikes": cat.execute("select count(distinct url||owner) from owner_entries").fetchone()[0],
        "ownerRepairs": cat.execute("select count(*) from owner_entries where type='repair'").fetchone()[0],
    }

    # ---------- winter: complaints by month the fault happened, for groups that suffer when bikes sit
    months = defaultdict(Counter)
    for cid, fd in nh.execute("select id, fail_date from complaints where fail_date is not null and length(fail_date)>=6"):
        try:
            mth = int(str(fd)[4:6]) if str(fd)[:4].isdigit() and "-" not in str(fd) else int(str(fd)[5:7])
        except ValueError:
            continue
        if not 1 <= mth <= 12:
            continue
        months["all"][mth] += 1
        for g in E.CGROUPS.get(cid, ()):
            months[g][mth] += 1
    owner_parts = Counter()
    for (p,) in cat.execute("select lower(part) from owner_entries where type='repair' and part is not null"):
        for k, lab in (("batter", "Battery"), ("stator", "Stator or charging"), ("regulator", "Regulator rectifier"), ("rectifier", "Regulator rectifier"),
                       ("fuel", "Fuel system"), ("carb", "Carburettor"), ("starter", "Starter"), ("tyre", "Tyres"), ("tire", "Tyres")):
            if k in p:
                owner_parts[lab] += 1
                break
    out["winter"] = {"months": {g: [months[g][i] for i in range(1, 13)] for g in ("all", "electrics", "fuel system", "engine", "brakes")},
                     "ownerParts": owner_parts.most_common(8)}

    # ---------- recalls this month
    def month_rows(prefix):
        rows = []
        for r in nh.execute("select campaign,make,model_family,min(year),max(year),component,consequence,report_date,units_affected from recalls where report_date like ? group by campaign order by report_date desc", (prefix + "%",)):
            camp, make, fam, y0, y1, comp, cons, rd, units = r
            page = next((m for m in models if any(n["label"] == E.us_campaign(camp) for c in m["recalls"] for n in c["notices"])), None)
            rows.append({"src": "US", "campaign": E.us_campaign(camp), "date": rd, "make": make.title() if make.isupper() else make, "model": fam,
                         "years": [y0, y1], "part": E.part_of((comp or "") + " " + (cons or "")), "what": E.first_sentence(cons), "units": units,
                         "url": E.DOCS.get(camp) or f"https://www.nhtsa.gov/recalls?nhtsaId={camp}", "page": page["url"] if page else None, "pageName": page["name"] if page else None})
        for src_, camp, d, make, model, desc, url in nh.execute("select source,campaign,date,make,model,description,url from world_recalls where date like ? and source!='NHTSA' group by source,campaign order by date desc", (prefix + "%",)):
            rows.append({"src": E.SRC_LABEL.get(src_, src_), "campaign": camp.replace(".pdf", ""), "date": d, "make": make, "model": model, "years": None,
                         "part": E.part_of(desc), "what": E.first_sentence(desc), "units": None, "url": url, "page": None, "pageName": None})
        return rows
    latest = nh.execute("select max(report_date) from recalls").fetchone()[0] or "2026-11"
    ym = latest[:7]
    prev = f"{int(ym[:4]) - (1 if ym[5:] == '01' else 0)}-{12 if ym[5:] == '01' else int(ym[5:]) - 1:02d}"
    out["recalls"] = {"month": ym, "rows": month_rows(ym), "prevMonth": prev, "prevRows": month_rows(prev)}

    # ---------- touring pre-trip: parts that fail more on touring-type bikes than on bikes their size
    tour = [m for m in models if set(m["types"]) & {"touring", "bagger", "sport-touring", "adventure"} and m["mot"] and m["mot"]["tests"] >= 1000]
    agg = defaultdict(lambda: [0.0, 0.0])
    tot = sum(m["mot"]["tests"] for m in tour)
    for m in tour:
        for p in m["mot"]["parts"]:
            agg[p["part"]][0] += p["m"] * m["mot"]["tests"]
            agg[p["part"]][1] += p["g"] * m["mot"]["tests"]
    tparts = sorted([{"part": k, "m": round(v[0] / tot, 2), "g": round(v[1] / tot, 2)} for k, v in agg.items()], key=lambda x: -x["m"])[:10]
    hi = sorted(tour, key=lambda m: -(next((b["m"] for b in m["mot"]["miles"] if b["band"] == "Over 40,000" and b["m"] is not None and b["tests"] >= 300), -1)))
    out["touring"] = {"models": len(tour), "tests": tot, "parts": tparts,
                      "steady": [{"url": m["url"], "name": m["name"], "m": b["m"], "g": b["g"], "tests": b["tests"]}
                                 for m in tour if (m["firstYear"] or 0) >= 1985 for b in m["mot"]["miles"] if b["band"] == "Over 40,000" and b["m"] is not None and b["tests"] >= 300 and b["m"] < b["g"] - 3][:12],
                      "recalls": sum(len(m["recalls"]) for m in tour)}

    # ---------- first-year models: how often a recall covers a model's first year on sale
    fy_rows, hits = [], 0
    for m in models:
        us_years = sorted({y for c in m["recalls"] if c["years"] for y in range(c["years"][0], c["years"][1] + 1)})
        fy = m["firstYear"]
        if not fy or fy < 2005 or not m["recalls"]:
            continue
        first = [c for c in m["recalls"] if c["years"] and c["years"][0] <= fy <= c["years"][1]]
        if first:
            hits += 1
            fy_rows.append({"url": m["url"], "name": m["name"], "year": fy, "parts": sorted({c["part"] for c in first}), "n": len(first)})
    with_recalls = sum(1 for m in models if m["firstYear"] and m["firstYear"] >= 2005 and m["recalls"])
    fy_rows.sort(key=lambda r: (-r["year"], -r["n"]))
    newer = [m for m in models if m["firstYear"] and m["firstYear"] >= 2021]
    out["firstYear"] = {"rows": fy_rows[:24], "hits": hits, "withRecalls": with_recalls, "newModels": len(newer),
                        "newWithRecall": sum(1 for m in newer if m["recalls"])}

    # ---------- high mileage
    out["mileage"] = {"classes": [{"label": c["label"], "miles": c["miles"], "medianMiles": c["medianMiles"]} for c in classes],
                      "steady": sorted([{"url": m["url"], "name": m["name"], "m": b["m"], "g": b["g"], "tests": b["tests"]}
                                        for m in models if m["mot"] and (m["firstYear"] or 0) >= 1985 for b in m["mot"]["miles"] if b["band"] == "Over 40,000" and b["m"] is not None and b["tests"] >= 500],
                                       key=lambda x: x["m"] - x["g"])[:12],
                      "highMiles": sorted([{"url": m["url"], "name": m["name"], "share": round(100 * b["tests"] / m["mot"]["tests"], 1), "tests": b["tests"]}
                                           for m in models if m["mot"] and m["mot"]["tests"] >= 5000 and (m["firstYear"] or 0) >= 1985 for b in m["mot"]["miles"] if b["band"] == "Over 40,000"],
                                          key=lambda x: -x["share"])[:10]}

    # ---------- used checklist: most failed parts by size, and models with the most recalled defects
    out["checklist"] = {"classes": [{"label": c["label"], "parts": c["parts"][:6]} for c in classes if c["band"] != "electric"],
                        "mostRecalled": sorted([{"url": m["url"], "name": m["name"], "n": len(m["recalls"])} for m in models if not m["noindex"]], key=lambda x: -x["n"])[:10]}
    return out
