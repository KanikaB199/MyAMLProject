# Dead end: keyword slice as the main table (abandoned 12 Dec 2026)

Plan in the proposal: filter complaint stories for words like "fraud" or "AML" and use those as the evidence of financial crime closures.

Why abandoned:
- Only 26,194 of 54,359 main-table complaints have a published story (customers chose to publish; the CFPB stopped publishing new stories on 14 Aug 2026).
- Customers closed for financial crime reasons are usually not told why, so many never write those words.
- A random sample (seed 42) of 30 stories WITHOUT fraud/AML words: 19 still described the bank closing or freezing the account with no reason or "under review". See analysis/outputs/hand_check_keyword_sample.csv.

Kept instead: the full filtered table (54,359) as the main table; the keyword slice as a segment with counts before and after.
