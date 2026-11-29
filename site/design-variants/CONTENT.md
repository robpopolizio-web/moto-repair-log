# Shared content for the design variants (real, owner-approved)

Use this text word for word on the model page. Do not invent facts, numbers, testimonials or user counts. No em dashes anywhere.

## Site facts (home page)

- Domain/name: motorcycleproblems.com
- Fixed description: "motorcycleproblems.com is a motorcycle reliability database of 21M+ records from official recall, complaint and inspection databases worldwide (including NHTSA and UK MOT), plus an owner-submitted repair log that records what was fixed or replaced and the mileage at the time."
- Candidate homepage line: "Know what breaks before you buy. Repair, recall and inspection records for [N] motorcycles, by model, year and mileage."
- Record counts (as of 2026-11-26): UK MOT inspections (DVSA, 2005 to 2025): 21,412,730 tests on 3,240,208 individual motorcycles. NHTSA owner complaints (US): 15,995. NHTSA recall campaigns (US): 1,273 with the makers' recall documents. Transport Canada recalls: 1,060. UK DVSA recalls: 895. EU Safety Gate alerts: 898. Japan MLIT recalls: 443. Models in the catalogue: 1,737 model pages (from 316 brands).
- Record types: Recall (manufacturer-confirmed safety defects), Inspection (UK MOT roadworthiness tests), Complaint (owner-reported, unverified, US NHTSA), Owner repair log (what was fixed or replaced + mileage). Each figure is always labelled with its type and source. "A recall is a recall. A complaint is a complaint."
- USPs: "What breaks, and at what mileage." "Repairs, not opinions." "Every figure tells you where it came from." "Model by model, updated as new records arrive." Models kept apart (never merged to make numbers bigger).
- Owner repair log: riders log what was fixed or replaced and the mileage. About 195 bikes logged so far, mostly from Reddit threads. The form lives at / (current live page). Link text: "Log a repair on your bike".
- 24 bike types (for browse): Naked, Sport, Sport touring, Touring, Adventure, Dual sport, Cruiser, Bagger, Scrambler, Cafe racer, Retro/Modern classic, Scooter, Maxi scooter, Commuter 125, Supermoto, Enduro, Motocross, Trials, Electric, Trike, Custom, Sidecar, Moped, Classic (pre-1991). (Use a handful, not all.)
- Search: real model list in ../landing-variants/models.js: `window.MODELS=[[name, ukMotTests, usComplaints, recallCount], ...]`. ../landing-variants/search.js has a typeahead you may reuse or rewrite. Popular examples: Yamaha MT-07, Suzuki SV650, Kawasaki Z900, Triumph Street Triple, Honda CBR600RR, BMW R 1200 GS. Model pages are not live, so a search result may link to the MT-07 sample page or say "page coming soon".
- No ads on the home page. Model pages carry display ads: mark ad slots as neutral labelled placeholders ("Advertisement").
- Nothing on the site is a call to action or sales language. No testimonials.

## Model page: Yamaha MT-07 (reference text, owner-edited)

Breadcrumb: Home > Yamaha > MT-07. Date: 26 November 2026. Byline: Marc.

# Yamaha MT-07 Common Problems: What Breaks and When

**TL;DR:** Yamaha MT-07 problems are mostly small electrical faults: lights, reflectors and handlebar switches. In 34,959 UK inspections, the MT-07 failed 13.5% of the time, about the same as other mid-size bikes at the same mileage. Three defects led to recalls: a battery cable (2014 to 2015 bikes), chain guard bolts (2016 to 2018) and a dragging clutch (built December 2022 to October 2024). All are free to fix.

## What are the most common Yamaha MT-07 problems?

**The most common Yamaha MT-07 problems are electrical**: failed lights, missing reflectors, worn handlebar switches and faulty gear or neutral sensors. Lights and electrics caused 8.8% of the MT-07's UK inspections to fail, its top fail area. Owners also report rear axle nuts that seize on the thread. The engine and frame rarely come up.

VISUAL 1 (dot-and-line, one row per part, sorted by MT-07 rate, MT-07 blue, comparison grey, values next to dots, axis 0 to 10%):
Title: "MT-07s fail less on brakes and suspension, and a bit more on lights"
Subtitle: "Out of every 100 UK MOT tests, how many failed on each part"
Legend top left: blue dot "MT-07", grey dot "Other mid-size bikes (500 to 900 cc)"
Data (MT-07 / other mid-size): Lights and electrics 8.8 / 7.9; Reflectors 3.8 / 1.9; Wheels and bearings 2.6 / 3.9; Brakes 2.1 / 5.3; Suspension and steering 1.2 / 2.5.
Info pop-up (source, not a caption): "UK DVSA MOT tests, 2005 to 2025. 34,959 MT-07 tests against all 501 to 900 cc motorcycles."

**That said, lights and electrics are the MT-07's weak spot, but not a massive one.** In [UK MOT tests from 2005 to 2025](https://www.data.gov.uk/dataset/e3939ef8-30c7-4ca8-9c7c-ad9475cc9b2f/anonymised-mot-tests-and-results), only 8.8% of MT-07 tests failed on lights or electrics. For other mid-size bikes (500 to 900 cc), it's 7.9%. So it's just a little worse than other mid-size bikes, not a lot.

**Reflectors fail twice as often as on similar bikes.** Precisely, 3.8% of MT-07 tests failed on a missing or broken reflector, against 1.9% for other mid-size bikes. A likely reason: many owners fit a "tail tidy" (a shorter rear number plate bracket) that drops the stock reflector. That's a cheap fix, not a fault in the bike.

**Brakes and suspension hold up better than average.** Only 2.1% of MT-07 tests failed on brakes, against 5.3% for other mid-size bikes. Suspension and steering fails were 1.2%, half the usual rate of 2.5%. Our [methodology page](/about/methodology/) explains how we pick the bikes we compare against.

## Yamaha MT-07 recalls by year

**The MT-07 has had three defects serious enough for a recall, and each one can be fixed for free at any Yamaha dealer.** Each recall was filed in several countries. That's why you'll see 11 recall notices across 5 regulators for only 3 real problems. Each one can be fixed for free at any Yamaha dealer.

Table: Bikes affected | What can go wrong | Risk | Recall notices
1. Built December 2022 to October 2024 (2023 and 2024 models) | Rust-preventive oil mixes with clutch dust and turns sticky, so the clutch may not disengage when you pull the lever | The bike can creep or jump forward in gear | [Transport Canada 2024-690](https://wwwapps.tc.gc.ca/Saf-Sec-Sur/7/VRDB-BDRV/search-recherche/detail.aspx?lang=eng&rn=2024690), [Japan MLIT](https://www.mlit.go.jp/en/jidosha/content/241105_R5568.pdf), [EU Safety Gate SR/01191/25](https://ec.europa.eu/safety-gate-alerts/screen/webReport/alertDetail/10093749)
2. 2016 to 2018 models | Bolts holding the chain guard to the swingarm can shake loose, and the guard can hit the chain and break | Parts falling on the road | [NHTSA 18V-483](https://static.nhtsa.gov/odi/rcl/2018/RCLRPT-18V483-4357.PDF), [Transport Canada 2018-378](https://wwwapps.tc.gc.ca/Saf-Sec-Sur/7/VRDB-BDRV/search-recherche/detail.aspx?lang=eng&rn=2018378), [UK DVSA RM/2018/028](https://www.check-vehicle-recalls.service.gov.uk/), [EU Safety Gate A12/1957/18](https://ec.europa.eu/safety-gate-alerts/screen/webReport/alertDetail/345263)
3. 2014 and 2015 models | The positive battery cable can get pinched between the seat and its bracket, wear through and short out | Fire | [NHTSA 14V-657](https://static.nhtsa.gov/odi/rcl/2014/RCDNN-14V657-9208.pdf), [UK DVSA RM/2014/028](https://www.check-vehicle-recalls.service.gov.uk/), [Japan MLIT](https://www.mlit.go.jp/common/001059705.pdf), [EU Safety Gate A12/2097/14](https://ec.europa.eu/safety-gate-alerts/screen/webReport/alertDetail/142907)

**The clutch recall is the one to check on a newer MT-07.** We found no US campaign for it in the [NHTSA recall data](https://www.nhtsa.gov/recalls), only Canadian, Japanese and EU notices. If you're in the US, ask a Yamaha dealer to run the VIN anyway.

> "I had changed the clutch plates kit 7 times... And yes, I have changed the clutch kit based on the recall for this model and the issue was not fixed then."
> Owner of a 2023 MT-07, [on r/MT07](https://www.reddit.com/r/MT07/comments/1xylfvo/mt07_owners_what_has_actually_broken_on_yours_so/19st85346kh8l/)

**The same three recalls cover the MT-07's sister bikes:**
- [Yamaha XSR700](/yamaha/xsr700/)
- [Yamaha Tracer 700](/yamaha/tracer-700/)
- [Yamaha Tenere 700](/yamaha/tenere-700/)

share its 689 cc twin, and some of the notices name them too.

## Is the Yamaha MT-07 reliable at high mileage?

The Yamaha MT-07 is about as reliable at high mileage as other mid-size bikes. In UK MOT tests, MT-07s past 40,000 miles failed 24.0% of the time, against 22.7% for other mid-size bikes. At every mileage band, the gap is under 2 points. Owners in our repair log have passed 80,000 miles.

VISUAL 2 (two lines over miles on the clock, MT-07 blue, comparison grey, values on points, y axis 0 to 30%):
Title: "At every mileage, MT-07s fail as often as other mid-size bikes"
Subtitle: "Out of every 100 UK MOT tests, how many failed, by miles on the clock"
X axis label: "Miles on the clock at the test"
Data (band: MT-07 rate (tests) / other mid-size rate (tests)):
Under 5,000: 7.6 (8,623) / 9.5 (748,750)
5,000 to 10,000: 11.3 (9,384) / 11.7 (1,028,080)
10,000 to 20,000: 15.8 (10,261) / 15.6 (1,739,549)
20,000 to 40,000: 21.3 (5,365) / 20.5 (1,793,160)
Over 40,000: 24.0 (825) / 22.7 (658,711)
Info pop-up: "UK DVSA MOT tests, 2005 to 2025. 34,959 MT-07 tests and 6.0 million tests of all 501 to 900 cc motorcycles."

**The low headline fail rate is mostly about age.** Across all [UK MOT tests](https://www.data.gov.uk/dataset/e3939ef8-30c7-4ca8-9c7c-ad9475cc9b2f/anonymised-mot-tests-and-results), MT-07s fail 13.5% of the time and other mid-size bikes fail 16.4%. But MT-07s are younger and have done fewer miles. Compare like with like, as the chart does, and the gap almost closes.

**High-mileage owners say the engine keeps going.** The highest bike in our log is past 80,000 miles (130,000 km). Its owner reported only worn switches and a tired rear shock, with no valve adjustment ever done.

## Which Yamaha MT-07 years should you avoid?

**There are no Yamaha MT-07 model years to avoid.** The parallel-twin engine on all model years is considered reliable, so the model year itself is not a problem. Maintenance and overall conditions are the crucial reliability factors on all MT-07s.

**What separates the years is recalls**: 2014 to 2015 (battery cable), 2016 to 2018 (chain guard bolts) and bikes built December 2022 to October 2024 (clutch). Buy any of them once the recall work is done.

Table: Year first on the road | Inspections | Failed | Usual miles on the clock
2014 | 7,415 | 13.8% | 10,900
2015 | 8,042 | 15.1% | 10,600
2016 | 5,987 | 15.5% | 10,100
2017 | 3,795 | 12.0% | 10,200
2018 | 3,528 | 12.8% | 8,200
2019 | 2,853 | 11.0% | 7,000
2020 | 1,351 | 10.4% | 7,500
2021 | 1,269 | 9.9% | 6,500
2022 | 684 | 10.1% | 5,400
Caption: "[UK inspection results](https://www.data.gov.uk/dataset/e3939ef8-30c7-4ca8-9c7c-ad9475cc9b2f/anonymised-mot-tests-and-results) by the year the bike first hit the road."

**US buyers will see two names for the same bike.** In fact, the MT-07 was sold as the FZ-07 up to 2017, and as the MT-07 after. US recalls use both names: the [2015 battery cable recall](https://static.nhtsa.gov/odi/rcl/2014/RCDNN-14V657-9208.pdf) says FZ-07, the [2018 chain guard recall](https://static.nhtsa.gov/odi/rcl/2018/RCLRPT-18V483-4357.PDF) says MT-07. Search both names when you check a VIN.

**Too few 2023 and newer bikes have reached their first MOT to judge.** UK bikes take their first MOT at 3 years old. We have 12 tests for 2023 bikes so far, too few to show a pattern. We'll update this table as new inspection records arrive.

## What MT-07 owners report

**When I asked MT-07 owners what had actually broken, switches and electrics came up most.** I logged 21 bikes from a [thread on r/MT07](https://www.reddit.com/r/MT07/comments/1xylfvo/mt07_owners_what_has_actually_broken_on_yours_so/) and from owners who posted in other Reddit riding communities. Between them, they reported 23 repairs. I count only unplanned repairs, so tyres, chains, pads and crash damage are left out.

Table: What was fixed or replaced | Repairs | Bikes
Switches, sensors and lights (handlebar switches, high beam, turn signal, clutch and neutral switches, gear sensor, bulbs, indicators) | 10 | 6
Battery | 4 | 4
Rear axle nut seized on the thread | 3 | 3
Engine failure, cause not given | 2 | 2
Other (clutch basket, rear shock, cracked headlight surround, radiator holed by debris) | 4 | 4

**The owner log agrees with the MOT data.** Lights and electrics are the MT-07's top fail area in UK tests, and they top owners' repair lists too.

> "High/low beam switch needed cleaning around 50k or otherwise switching to high beam turned off my lights. Turn signal switch no longer works properly (plastic piece inside is worn) after around 55k."
> Owner of a 2017 FZ-07, [on r/MT07](https://www.reddit.com/r/MT07/comments/1xylfvo/mt07_owners_what_has_actually_broken_on_yours_so/19ss6m9g0pc91/)

**Seized rear axle nuts are a known nuisance, often caused by over-tightening.** Three owners hit one. It turns a tyre change into a fight, so ask how the last one went when you buy a second-hand MT-07 or pick it up from the mechanic.

> "Then the rear axle nut got stuck (common on MT07s), leading me to removing it with bruteforce and replacing it with a new one. Overtightening by the shop during my tire change is the most likely culprit for that."
> MT-07 owner at 28,000 km, [on r/MT07](https://www.reddit.com/r/MT07/comments/1xylfvo/mt07_owners_what_has_actually_broken_on_yours_so/19ss0mz72i5hh/)

## What to check on a used Yamaha MT-07 before you buy?

When buying a used Yamaha MT-07, check the VIN first: confirm every recall has been done. Then test every switch and light, check the battery, charging, and ask if the rear axle nut has ever given troubles. On 2023 and 2024 bikes, pull the clutch in gear and make sure the bike doesn't creep.

1. **Run the VIN through a recall check.** Use [NHTSA's recall lookup](https://www.nhtsa.gov/recalls) in the US or the [DVSA recall checker](https://www.check-vehicle-recalls.service.gov.uk/) in the UK. A Yamaha dealer can confirm the work for any country.
2. **Test every switch on the bars.** Try high and low beam, indicators, horn and the kill switch. Worn switches are the MT-07's most common owner-reported repair.
3. **Check the gear and neutral lights.** Click through every gear with the engine running. A dash that skips a gear points to a failing gear position sensor.
4. **Look for the reflector and the number plate light.** Missing rear reflectors are the MT-07's most over-represented MOT fail, often after a tail tidy is fitted.
5. **Test the battery.** A slow crank on a cold start means a tired battery, which owners report more than any single part.
6. **Ask when the rear tyre was last changed, and by whom.** A seized axle nut is a known MT-07 headache. If the seller can't say, budget for a new nut.
7. **On 2023 and 2024 models, test the clutch.** Start in neutral, pull the lever, select first and hold the brakes. If the bike pushes forward, the clutch recall may not be done.

## Final verdict: is the Yamaha MT-07 reliable?

**Yes, the Yamaha MT-07 is reliable.** At the same mileage, it fails UK inspections as often as other mid-size bikes, and less often on brakes and suspension. Its weak spots are small and cheap to fix: switches, lights and reflectors. Its three recalls cover specific build years, and a Yamaha dealer fixes each one for free.

Before you hand over cash, run the VIN through [NHTSA's recall lookup](https://www.nhtsa.gov/recalls) or the [DVSA recall checker](https://www.check-vehicle-recalls.service.gov.uk/). Then spend five minutes working every switch on the bars. If both check out, you're likely buying one of the steadier bikes in its class.

Want to compare the Yamaha MT-07 with other bikes? See every model in our [naked bikes reliability guide](/types/naked/) or browse [all Yamaha models](/yamaha/).

---

## Frequently Asked Questions

### Does the Yamaha XSR700 have the same problems as the MT-07?
The Yamaha XSR700 shares the MT-07's 689 cc engine and much of its hardware, so it shares its recalls too. The [2018 chain guard bolt recall](https://wwwapps.tc.gc.ca/Saf-Sec-Sur/7/VRDB-BDRV/search-recherche/detail.aspx?lang=eng&rn=2018378) and the [2023 to 2024 clutch recall](https://wwwapps.tc.gc.ca/Saf-Sec-Sur/7/VRDB-BDRV/search-recherche/detail.aspx?lang=eng&rn=2024690) both name it. See our [XSR700 problems page](/yamaha/xsr700/) for its own inspection results.

### How many miles can a Yamaha MT-07 engine last?
A Yamaha MT-07 engine can pass 80,000 miles: the highest bike in our owner log reached 80,778 miles with no engine work beyond servicing. UK inspectors have also tested [825 MT-07s with over 40,000 miles](https://www.data.gov.uk/dataset/e3939ef8-30c7-4ca8-9c7c-ad9475cc9b2f/anonymised-mot-tests-and-results), and they failed about as often as other mid-size bikes at that mileage.

### Do I have to pay for MT-07 recall repairs if I bought the bike used?
You don't have to pay for MT-07 recall repairs, even on a used bike. A recall follows the bike, not the first owner. Yamaha's [US recall notice for the battery cable](https://static.nhtsa.gov/odi/rcl/2014/RCDNN-14V657-9208.pdf) promises dealers will do the work free of charge. Bring the VIN to any Yamaha dealer and ask.

### Can a tail tidy make an MT-07 fail its MOT?
A tail tidy can make an MT-07 fail its MOT if it drops the rear reflector. Reflector fails hit [3.8% of MT-07 tests](https://www.data.gov.uk/dataset/e3939ef8-30c7-4ca8-9c7c-ad9475cc9b2f/anonymised-mot-tests-and-results), double the rate for similar bikes. A stick-on red reflector on the plate bracket fixes it for a few pounds.

### Is a 2014 or 2015 MT-07 a fire risk?
A 2014 or 2015 MT-07 is only a fire risk if its battery cable recall was never done. The [positive cable could get pinched](https://static.nhtsa.gov/odi/rcl/2014/RCDNN-14V657-9208.pdf) under the seat and short out. Dealers replaced the cable and seat bracket for free, so check the VIN before you buy.

### Is the 2023 MT-07 clutch recall open in the US?
The 2023 MT-07 clutch recall appears in [Canadian](https://wwwapps.tc.gc.ca/Saf-Sec-Sur/7/VRDB-BDRV/search-recherche/detail.aspx?lang=eng&rn=2024690), [Japanese](https://www.mlit.go.jp/en/jidosha/content/241105_R5568.pdf) and [EU](https://ec.europa.eu/safety-gate-alerts/screen/webReport/alertDetail/10093749) records, but we found no matching US campaign in NHTSA data. If your bike was built between December 2022 and October 2024, ask a Yamaha dealer to check the VIN anyway.
