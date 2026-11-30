"""Like-for-like inspection records by calendar year -> data/mot/mot_years.sqlite

Used for the "Most Reliable Motorcycles In <year>" pages (tools/page_data.py and tools/rankings.py). It reads the same
files with the same rules as mot_build.py (one inspection per bike per year, upkeep items left out
of "core" failures) and never touches mot.sqlite.

Three records come out of one pass:
  model_test_year   how a model did in the inspections carried out in a calendar year
  model_first_year  how a model's bikes first used in a given year have done since
  model_high_miles  how a model did at 40,000 miles and up, in finer steps than mot.sqlite keeps

"exp" is what bikes of the same engine size, age band and mileage band failed in the SAME calendar
year, so a year with stricter tests doesn't make every bike look worse.

Run:  python3 tools/mot_years.py      (a few minutes; needs the external drive)
"""
import glob, gzip, multiprocessing as mp, os, sqlite3, sys, time
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mot_build as mb  # noqa: E402

OUT = os.path.join(mb.ROOT, "data", "mot", "mot_years.sqlite")
MIN_CELL = 50            # a comparison cell needs this many inspections, else a wider one is used
HI = ("20-40k mi", "40k+ mi")
HM = [(40000, 59999, "40,000 to 60,000"), (60000, 79999, "60,000 to 80,000"),
      (80000, 99999, "80,000 to 100,000"), (100000, 199999, "100,000 and over")]   # higher readings are mostly typing errors
SKIP = ("UNCLASSIFIED", "UNKNOWN", "OTHER", "MODELMISSING")
RFR = {}


def one_year(rpath):
    year = int(rpath[-11:-7])
    t0 = time.time()
    first, keys = {}, {}
    with gzip.open(rpath, "rt", encoding="utf-8", errors="replace") as f:
        cols = f.readline().rstrip("\n").split("|")
        ix = {c: i for i, c in enumerate(cols)}
        ti, tt, tr, vi, di = (ix[c] for c in ("test_id", "test_type", "test_result", "vehicle_id", "test_date"))
        mk_, mo_, fu_, mi_ = (ix[c] for c in ("make", "model", "first_use_date", "test_mileage"))
        cc_, fl_ = ix.get("cylinder_capacity"), ix.get("fuel_type")
        for line in f:
            p = line.rstrip("\n").split("|")
            if len(p) < len(cols) or p[tt] != "NT" or p[tr] not in ("P", "F", "PRS"):
                continue
            old = first.get(p[vi])
            if old and not p[di] < old[0]:
                continue
            cc = p[cc_] if cc_ is not None else None
            fu = int(p[fu_][:4]) if p[fu_][:4].isdigit() else None
            k = (p[mk_], p[mo_], cc, fu)
            if k not in keys:
                keys[k] = mb.model_key(p[mk_], p[mo_], cc, fu)
            try:
                miles = int(float(p[mi_]))
            except ValueError:
                miles = None
            if miles is not None and not 0 < miles < 300000:
                miles = None
            cb = mb.cc_band(cc) if cc is not None else None
            if fl_ is not None and p[fl_] == "EL":
                cb = "electric"
            first[p[vi]] = (sys.intern(p[di]), p[ti], keys[k], cb, fu, miles, p[tr] != "P")
    tests = {v[1] for v in first.values()}
    core, cats = set(), defaultdict(set)
    with gzip.open(os.path.join(mb.SRC, f"test_item_{year}.csv.gz"), "rt", encoding="utf-8", errors="replace") as f:
        icols = f.readline().rstrip("\n").split("|")
        iix = {c: i for i, c in enumerate(icols)}
        for line in f:
            p = line.rstrip("\n").split("|")
            tid = p[iix["test_id"]]
            if tid not in tests:
                continue
            dang = "dangerous_mark" in iix and p[iix["dangerous_mark"]] == "D"
            if p[iix["rfr_type_code"]] in ("F", "P") or dang:
                part, cat = RFR.get(p[iix["rfr_id"]], ("Other", mb.OTHER))
                cats[tid].add(cat)
                if part not in mb.UPKEEP:
                    core.add(tid)
    del tests
    cls = defaultdict(lambda: [0, 0, 0])                          # (size, age, miles) -> tests, core, fails
    mod = defaultdict(lambda: defaultdict(lambda: [0, 0, 0]))     # model -> (size, age, miles, first-use year) -> same
    hcls = defaultdict(lambda: [0, 0])                            # (size, age, high-mileage step) -> tests, core
    hmod = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    total = {"tests": 0, "fails": 0, "core": 0}
    catn, miles_h = Counter(), Counter()
    for _, tid, mkey, cb, fu, miles, failed in first.values():
        if not mkey[1] or mkey[1].split("|")[0] in SKIP:
            continue
        c = tid in core
        total["tests"] += 1
        total["fails"] += failed
        total["core"] += c
        for x in cats.get(tid, ()):
            catn[x] += 1
        if miles:
            miles_h[miles // 100] += 1
        if not cb:
            continue
        age = year - fu if fu else None
        a = mb.band(age, mb.CELL_AGES) if age is not None and 0 <= age < 100 else "?"
        m = mb.band(miles, mb.MILE_BANDS) if miles else "?"
        for d, k in ((cls, (cb, a, m)), (mod[mkey], (cb, a, m, fu))):
            v = d[k]
            v[0] += 1
            v[1] += c
            v[2] += failed
            if miles and miles >= HM[0][0]:
                step = mb.band(miles, HM)
                if step:
                    for d, k in ((hcls, (cb, a, step)), (hmod[mkey], (cb, a, step))):
                        d[k][0] += 1
                        d[k][1] += c
    hwide = defaultdict(lambda: [0, 0])
    for (cb, a, s), v in hcls.items():
        for k in ((cb, s), (s,)):
            hwide[k][0] += v[0]
            hwide[k][1] += v[1]
    high = []
    for mkey, cells in hmod.items():
        acc = defaultdict(lambda: [0, 0, 0.0])
        for (cb, a, s), (n_, c_) in cells.items():
            ref = next((v for v in (hcls[(cb, a, s)], hwide[(cb, s)], hwide[(s,)]) if v[0] >= MIN_CELL), None)
            if ref:
                v = acc[s]
                v[0] += n_; v[1] += c_; v[2] += n_ * ref[1] / ref[0]
        high += [(mkey[0], mkey[1], s, *v) for s, v in acc.items()]
    wide = defaultdict(lambda: [0, 0, 0])
    for (cb, a, m), v in cls.items():
        for k in ((cb, a), (cb,)):
            for i in range(3):
                wide[k][i] += v[i]

    def rate(cb, a, m, i):
        for v in (cls.get((cb, a, m)), wide.get((cb, a)), wide.get((cb,))):
            if v and v[0] >= MIN_CELL:
                return v[i] / v[0]
        return None

    by_test, by_first = [], []
    for mkey, cells in mod.items():
        r = [0, 0, 0.0, 0, 0.0, 0, 0, 0.0]                         # tests core exp fails expFails hiTests hiCore hiExp
        fy = defaultdict(lambda: [0, 0, 0.0])
        for (cb, a, m, fu), (t, c, fl) in cells.items():
            ec, ef = rate(cb, a, m, 1), rate(cb, a, m, 2)
            if ec is None or ef is None:
                continue
            r[0] += t; r[1] += c; r[2] += t * ec; r[3] += fl; r[4] += t * ef
            if m in HI:
                r[5] += t; r[6] += c; r[7] += t * ec
            if fu and 1900 < fu <= year:
                v = fy[fu]
                v[0] += t; v[1] += c; v[2] += t * ec
        if r[0]:
            by_test.append((mkey[0], mkey[1], year, *r))
            by_first += [(mkey[0], mkey[1], fu, year, *v) for fu, v in fy.items()]
    n, run, med = sum(miles_h.values()), 0, None
    for b in sorted(miles_h):
        run += miles_h[b]
        if run * 2 >= n:
            med = b * 100 + 50
            break
    print(f"{year}: {total['tests']:,} inspections, {len(by_test):,} models, {time.time() - t0:.0f}s", flush=True)
    return year, total, med, dict(catn), by_test, by_first, high


def main():
    global RFR
    RFR = mb.item_map()
    paths = [p for p in sorted(glob.glob(os.path.join(mb.SRC, "test_result_*.csv.gz")))
             if os.path.exists(os.path.join(mb.SRC, f"test_item_{p[-11:-7]}.csv.gz"))]
    print(f"{len(paths)} years; reading model families", flush=True)
    mb.build_families(paths)
    con = sqlite3.connect(OUT + ".part")
    con.executescript("""
    drop table if exists years; drop table if exists year_cats; drop table if exists model_test_year; drop table if exists first_raw;
    drop table if exists model_first_year; drop table if exists high_raw; drop table if exists model_high_miles;
    create table years (year INT PRIMARY KEY, tests INT, fails INT, core INT, median_miles INT);
    create table year_cats (year INT, category TEXT, fails INT);
    create table model_test_year (make TEXT, model_key TEXT, year INT, tests INT, core INT, exp REAL, fails INT, exp_fails REAL,
      hi_tests INT, hi_core INT, hi_exp REAL, PRIMARY KEY (make, model_key, year));
    create table high_raw (make TEXT, model_key TEXT, step TEXT, tests INT, core INT, exp REAL);
    create table first_raw (make TEXT, model_key TEXT, first_year INT, year INT, tests INT, core INT, exp REAL);
    """)
    # fork keeps the model families built above; two at a time keeps memory in check on 8 GB
    with mp.get_context("fork").Pool(2, maxtasksperchild=1) as pool:
        for year, total, med, catn, by_test, by_first, high in pool.imap_unordered(one_year, paths):
            con.execute("insert into years values (?,?,?,?,?)", (year, total["tests"], total["fails"], total["core"], med))
            con.executemany("insert into year_cats values (?,?,?)", [(year, c, n) for c, n in catn.items()])
            con.executemany("insert into model_test_year values (?,?,?,?,?,?,?,?,?,?,?)", by_test)
            con.executemany("insert into first_raw values (?,?,?,?,?,?,?)", by_first)
            con.executemany("insert into high_raw values (?,?,?,?,?,?)", high)
            con.commit()
    con.executescript("""
    create table model_high_miles as select make, model_key, step, sum(tests) tests, sum(core) core, sum(exp) exp
      from high_raw group by 1, 2, 3;
    drop table high_raw;
    create table model_first_year as select make, model_key, first_year, sum(tests) tests, sum(core) core, sum(exp) exp,
      min(year) from_test, max(year) to_test from first_raw group by 1, 2, 3;
    drop table first_raw;
    create index mty on model_test_year (year); create index mfy on model_first_year (first_year);
    """)
    con.commit()
    con.execute("vacuum")
    con.close()
    os.replace(OUT + ".part", OUT)
    print("done", flush=True)


if __name__ == "__main__":
    sys.exit(main())
