# Closed-account review route (LOCHF Final Project)

**Typical firm:** a typical, unnamed US digital bank. Not a real bank. All figures describe complaints across all US firms in the CFPB Consumer Complaint Database, not this bank's own record.

- `index.html` — landing page for customers (three sourced claims).
- `app.html` — decision view for the Head of Financial Crime and the Board Risk Committee. Reads `data/summary.js` (same content as `data/summary.json`). The review request form is a **simulation** stored only in the visitor's browser.
- `analysis/analysis.py` — reads the **full** CFPB file (every row) and the FOIA narratives archive, writes `data/summary.json`, `data/summary.js` and the tables in `analysis/outputs/`.
- `analysis/check_independent.py` — recounts key numbers from the raw CSV with Python's csv module (second method).
- `analysis/outputs/check_cfpb_api.txt` — the same counts from the CFPB's own API (independent check).
- `tests/test_build.py` — the six build tests (opens app.html in Chrome); results in `tests/test_results.md`.
- `assets/background.jpg` — background photo (supplied by the author, decorative).
- `screenshots/` — the pages at desktop and phone width (14 Dec 2026).
- `ai-log/` — AI sessions: https://claude.ai/code/project/chan_01BdZDuKLf13ZDWUBM7rk9LL (private link) and a summary of every build request.
- `dead-ends/` — approaches abandoned.

## Get the data (too large for this repository)

1. Full file (19,836,189 rows on 12 Dec 2026): https://files.consumerfinance.gov/ccdb/complaints.csv.zip — unzip to `complaints.csv`.
2. Narratives (the CFPB stopped publishing them on 14 Aug 2026; earlier ones are archived): download every `CCDB_Export_*.zip` from https://www.consumerfinance.gov/foia-requests/foia-electronic-reading-room/cfpb-consumer-complaint-database-narratives-archive/ into a folder `narratives/`.
3. Run: `python analysis/analysis.py complaints.csv narratives` (about 2 minutes; Python 3.13, pandas 3.0.5, numpy 2.5.3).

Licence (CFPB): "All complaint data we publish is freely available for anyone to use, analyze, and build on."

Main table filter: Product = "Checking or savings account" AND Issue = "Closing an account" (54,359 rows on 12 Dec 2026). The CFPB adds complaints daily, so later downloads give slightly higher counts.
