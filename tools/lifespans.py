"""How long motorcycles stay on the road, in years and miles -> data/mot/lifespans.sqlite

Every inspection file uses the same anonymous ID for the same bike, so each bike can be followed from its
first inspection on record to its last. A bike has "left the road" when it stops being inspected. That
covers scrapped, written off, stolen, exported and laid-up bikes, so it isn't the same as a worn-out engine.

Method (a life table, the usual way to measure survival when many subjects are still alive):
  * A bike counts from its first inspection in the files (2005 on), not from new, so older bikes that were
    already gone by 2005 don't distort the result (left truncation).
  * LAST_SEEN is the last year in which leaving can be judged, because a bike needs GAP years without an
    inspection before it counts as gone. Bikes inspected after that are "still on the road" at LAST_SEEN.
  * At each age: chance of leaving = bikes that left / bikes followed at that age. Multiplying the chances
    of staying gives the share still on the road.
  * Mileage is each bike's last reading before it left, by the age it left at. Those are weighted by the
    age results, because the files hold more bikes of some ages than others. Don't measure survival directly
    by mileage: bikes that are hardly ridden spend years at low mileage, which makes the result far too low.
  * GAP is 6 because many bikes are laid up and come back. From the "returns" table (2026-11-30): 27% came back
    after 3 years without an inspection, 15% after 5 and 12% after 6. Some still come back after that, so the
    results slightly understate how long bikes last.
  * Bikes need their first inspection at 3 years old, so the age results start there.
  * Ages stop at MAX_AGE, because bikes can be exempt from inspections from 40 years old.

Run:  python3 tools/lifespans.py      (several minutes; needs the external drive). Rerun after mot_build.py.
"""
import glob, gzip, os, sqlite3, sys, time
from array import array
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mot_build as mb  # noqa: E402

OUT = os.path.join(mb.ROOT, "data", "mot", "lifespans.sqlite")
FIRST, LAST = 2005, 2025
GAP = 6                     # years without an inspection before a bike counts as gone
LAST_SEEN = LAST - GAP
MIN_AGE, MAX_AGE = 3, 38
STEP, MAX_MILES = 2500, 200000
SKIP = ("UNCLASSIFIED", "UNKNOWN", "OTHER", "MODELMISSING")


def read(paths):
    """One record per bike: years inspected (as bits), first use, model, and its first and last odometer reading."""
    ids, keys, key_of = {}, {}, []
    bits, fu_, key_, m0, m1 = array("l"), array("h"), array("i"), array("i"), array("i")
    for rpath in paths:
        year = int(rpath[-11:-7])
        bit, t0, n = 1 << (year - FIRST), time.time(), 0
        with gzip.open(rpath, "rt", encoding="utf-8", errors="replace") as f:
            cols = f.readline().rstrip("\n").split("|")
            ix = {c: i for i, c in enumerate(cols)}
            vi, tt, tr, mk, mo, fu, mi = (ix[c] for c in ("vehicle_id", "test_type", "test_result", "make", "model", "first_use_date", "test_mileage"))
            cc_ = ix.get("cylinder_capacity")
            for line in f:
                p = line.rstrip("\n").split("|")
                if len(p) < len(cols) or p[tt] != "NT" or p[tr] not in ("P", "F", "PRS"):
                    continue
                first = int(p[fu][:4]) if p[fu][:4].isdigit() else 0
                cc = p[cc_] if cc_ is not None else None
                k = (p[mk], p[mo], cc, first or None)
                j = keys.get(k)
                if j is None:
                    mkey = mb.model_key(*k)
                    band = mb.cc_band(cc) if cc is not None else None
                    key_of.append((mkey[0], mkey[1], band or ""))
                    j = keys[k] = len(key_of) - 1
                try:
                    miles = int(float(p[mi]))
                except ValueError:
                    miles = 0
                if not 0 < miles < 200000:
                    miles = 0
                v = int(p[vi])
                i = ids.get(v)
                if i is None:
                    ids[v] = len(bits)
                    bits.append(bit); fu_.append(first); key_.append(j); m0.append(miles)
                    m1.append(miles if year <= LAST_SEEN else 0)
                else:
                    bits[i] |= bit
                    key_[i] = j
                    if first and not fu_[i]:
                        fu_[i] = first
                    if miles:
                        if not m0[i]:
                            m0[i] = miles
                        if year <= LAST_SEEN:
                            m1[i] = miles
                n += 1
        print(f"{year}: {n:,} inspections, {len(bits):,} bikes so far, {time.time() - t0:.0f}s", flush=True)
    return bits, fu_, key_, m0, m1, key_of


def returns(bits):
    """How often a bike comes back after g years without an inspection (to choose GAP)."""
    out = {}
    for g in range(1, 7):
        away = back = 0
        for b in bits:
            for y in range(FIRST + 1, 2016):                 # leaves ten years to come back
                s = y - FIRST
                if b >> s & 1 and not (b >> (s + 1)) & ((1 << g) - 1):
                    away += 1
                    back += bool(b >> (s + 1 + g))
        out[g] = (away, back)
        print(f"no inspection for {g} year(s): {away:,} cases, {100 * back / away:.1f}% came back later", flush=True)
    return out


def main():
    paths = sorted(glob.glob(os.path.join(mb.SRC, "test_result_*.csv.gz")))
    print(f"{len(paths)} years; reading model families", flush=True)
    mb.build_families([p for p in paths if os.path.exists(os.path.join(mb.SRC, f"test_item_{p[-11:-7]}.csv.gz"))])
    bits, fu_, key_, m0, m1, key_of = read(paths)
    back = returns(bits)
    ages = defaultdict(lambda: defaultdict(lambda: [0, 0]))        # (make, model key, size) -> age -> followed, left
    miles = defaultdict(lambda: defaultdict(int))                  # same -> (age, mileage step when it left) -> bikes
    used = dropped = 0
    for b, fu, j, a0, a1 in zip(bits, fu_, key_, m0, m1):
        k = key_of[j]
        if not k[1] or k[1].split("|")[0] in SKIP:
            continue
        first = FIRST + (b & -b).bit_length() - 1
        last = FIRST + b.bit_length() - 1
        if first > LAST_SEEN:
            continue
        left = last <= LAST_SEEN
        end = last if left else LAST_SEEN
        if 1900 < fu <= first:
            lo, hi = max(MIN_AGE, first - fu), end - fu
            left_by_age = left and hi <= MAX_AGE
            for a in range(lo, min(hi, MAX_AGE) + 1):
                ages[k][a][0] += 1
            if left_by_age and hi >= lo:
                ages[k][hi][1] += 1
            # mileage when it left: only where the reading never went backwards
            if left_by_age and hi >= lo and a1:
                if a0 and a1 < a0:
                    dropped += 1
                else:
                    used += 1
                    miles[k][(hi, a1 // STEP)] += 1
    print(f"mileage: {used:,} bikes used, {dropped:,} left out because the reading went down", flush=True)
    con = sqlite3.connect(OUT + ".part")
    con.executescript("""
    drop table if exists ages; drop table if exists miles; drop table if exists returns; drop table if exists meta;
    create table ages (make TEXT, model_key TEXT, size TEXT, age INT, followed INT, left_road INT);
    create table miles (make TEXT, model_key TEXT, size TEXT, age INT, step INT, left_road INT);
    create table returns (gap INT, away INT, back INT);
    create table meta (key TEXT PRIMARY KEY, value TEXT);
    """)
    con.executemany("insert into ages values (?,?,?,?,?,?)", [(*k, a, *v) for k, d in ages.items() for a, v in d.items()])
    con.executemany("insert into miles values (?,?,?,?,?,?)", [(*k, a, s, n) for k, d in miles.items() for (a, s), n in d.items()])
    con.executemany("insert into returns values (?,?,?)", [(g, *v) for g, v in back.items()])
    con.executemany("insert into meta values (?,?)", [("gap", str(GAP)), ("last_seen", str(LAST_SEEN)), ("step", str(STEP)), ("bikes", str(len(bits))),
                                                      ("mileage_bikes", str(used)), ("mileage_dropped", str(dropped))])
    con.execute("create index ia on ages (make, model_key)")
    con.execute("create index im on miles (make, model_key)")
    con.commit()
    con.close()
    os.replace(OUT + ".part", OUT)
    print("done", flush=True)


if __name__ == "__main__":
    main()
