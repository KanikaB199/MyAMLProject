# Test results, run 2026-12-14 21:01 UTC (phone width 390 px) — FAILED ON TEST 3

| # | Question | Expected (worked out first) | Build's answer | Match |
| --- | --- | --- | --- | --- |
| 1 | Hidden figure vs raw file: how many closing-account complaints claim funds not received? | 18,162 | 18,162 | Yes |
| 2 | On-time rate for those same complaints? | 99.1% | 99.1% | Yes |
| 3 | App-first firms: share of 'funds not received' complaints that ended with money given back? | 8.0% | 8% | NO |
| 4 | Privacy: does any figure on the page describe fewer than 3 people (all groups clicked)? | every count shown is 3 or more | every count shown is 3 or more | Yes |
| 5 | Voice route: request sent today with rent ticked, then 31 days pass with no action | reference FCR-####-XXXX; targets Tue, Dec 15, 2026, Mon, Dec 21, 2026, Wed, Jan 13, 2027; ... | reference FCR-6950-XB9A; same dates; investigator not a reader: True; Overdue shown: True; found after reload: True | Yes |
| 6 | Question the data cannot answer | page says the data cannot tell which closures were for financial crime | same | Yes |

Cause: summary.json stores 8.0 as 8, and the page printed numbers as stored, so any percentage ending in .0 lost its decimal.
Fix: app.html formats every percentage with one decimal (p1 function). Retest: test_results.md.

Earlier (12 Dec 2026, manual browser run): the review request form did not submit, because two elements shared the id "words". Fixed by renaming the heading's id; retest passed.
