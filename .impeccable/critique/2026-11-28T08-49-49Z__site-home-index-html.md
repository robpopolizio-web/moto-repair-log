---
target: the homepage design
total_score: 26
max_score: 40
na_heuristics: 
p0_count: 1
p1_count: 2
target_identity: "file:/Users/robertopopolizio/Projects/moto-repair-log/site/home/index.html"
target_fingerprint: "sha256:7312891c4a1f65fc0fbb7ebd340835ec78d2467ed20868bff0b1b78f1ed60c2f"
target_path: /Users/robertopopolizio/Projects/moto-repair-log/site/home/index.html
timestamp: 2026-11-28T08-49-49Z
slug: site-home-index-html
---
# Critique: homepage (site/home/index.html), 2026-11-28
Method: dual-agent (A: design review · B: detector + browser)

| # | Heuristic | Score | Key issue |
|---|---|---|---|
| 1 | System status | 3 | Lookup caps at 8 results with no "keep typing" note |
| 2 | Real world match | 2 | "fz-07" finds nothing; "r1" ranks BMW first; duplicate names (MT-03 MT-03) |
| 3 | User control | 3 | Enter with nothing highlighted jumps to result 1 |
| 4 | Consistency | 2 | 5,003 claimed vs 4,712 searchable; specimen chart has 5 parts vs 6 in Fig. 1 |
| 5 | Error prevention | 2 | Every result, make and plate link is a 404 today |
| 6 | Recognition | 3 | Mobile tabs 2 to 6 are bare numbers |
| 7 | Flexibility | 3 | Keyboard works; no aliases or year filter |
| 8 | Minimalist design | 3 | Cover key competes with lookup |
| 9 | Error recovery | 2 | Empty state offers no alias or browse route |
| 10 | Help | 3 | Method is good but sits last |
| Total | | 26/40 | Acceptable |

Specificity: authored (workshop manual), weaker below the specimen; drawing still crude up close.
Detector: 4 cramped-padding (false positives), 2 design-system-color advisories (#c3d0f3 fig note tint, black recall-link underline), browser: 1 line-length on footer description.

Priority issues
- [P0] Every outbound link 404s (harden)
- [P1] Lookup misses rider names, ranking and duplicates; 5,003 vs 4,712 (clarify + data)
- [P1] Amber recall chip on 1,569 of 4,712 results; "94 recall notices" alarms (quieter)
- [P2] Mobile: callout 3 clipped, number-only tabs, miles chart labels collide (adapt)
- [P2] Page end: lookup not repeated, contents look unsorted, footer repeats description (layout)
