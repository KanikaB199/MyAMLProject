"""
Analysis of the CFPB Consumer Complaint Database for the LOCHF final project.
Seat: Head of Financial Crime at a typical (unnamed) US digital bank.
Decision: route customers who ask about a closed or frozen account to a separate
financial crime review lead instead of the investigator who closed it.

Run:  python analysis/analysis.py <path to complaints.csv> <folder with CCDB_Export_*.zip narrative archives>
Reads the FULL file (every row), in chunks, and writes:
  data/summary.json            the stored summary the pages read
  analysis/outputs/*.csv|txt   tables behind every finding
"""
import sys, os, re, json, zipfile, glob, io
import pandas as pd

RAW = sys.argv[1] if len(sys.argv) > 1 else "complaints.csv"
NARR_DIR = sys.argv[2] if len(sys.argv) > 2 else "narratives"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "outputs")
DATA = os.path.join(HERE, "..", "data")
os.makedirs(OUT, exist_ok=True); os.makedirs(DATA, exist_ok=True)

PRODUCT = "Checking or savings account"
ISSUE = "Closing an account"
OLD_PRODUCT, OLD_ISSUE = "Bank account or service", "Account opening, closing, or management"
FUNDS = "Funds not received from closed account"
CLOSED = "Company closed your account"
MIN_CELL = 3  # privacy: never show a figure about fewer than 3 people

# Firms whose checking or savings product is app-first (my own classification, by name; see appendix)
DIGITAL_FIRST = [
    "Chime Financial Inc", "Block, Inc.", "SOFI TECHNOLOGIES, INC.", "Paypal Holdings, Inc",
    "ROBINHOOD MARKETS INC.", "TransferWise Ltd", "FinCo Services Inc DBA Current",
    "Mercury Technologies, Inc.", "MoneyLion Inc.", "Albert Corporation", "Dave Operating, LLC",
    "Revolut Technologies Inc.", "Acorns Grow Incorporated", "N26 Inc.", "Coinbase, Inc.",
    "Novo Platform Inc.", "Branch Messenger, Inc.",
]

# ---------- Step 1: read every row of the full file ----------
cols = ["Date received", "Product", "Sub-product", "Issue", "Sub-issue", "Company public response",
        "Company", "State", "Tags", "Submitted via", "Date sent to company",
        "Company response to consumer", "Timely response?", "Complaint ID"]
total_rows = 0; n_cols = None
main_parts = []; old_parts = []
checking_by_year = {}
checking_by_day = {}
for ch in pd.read_csv(RAW, dtype=str, chunksize=1_000_000, keep_default_na=False, na_values=[""]):
    if n_cols is None: n_cols = ch.shape[1]
    total_rows += len(ch)
    chk = ch[ch["Product"] == PRODUCT]
    for y, n in chk["Date received"].str[:4].value_counts().items():
        checking_by_year[y] = checking_by_year.get(y, 0) + int(n)
    for dd, n in chk["Date received"].value_counts().items():
        checking_by_day[dd] = checking_by_day.get(dd, 0) + int(n)
    main_parts.append(chk[chk["Issue"] == ISSUE][cols])
    old_parts.append(ch[(ch["Product"] == OLD_PRODUCT) & (ch["Issue"] == OLD_ISSUE)][cols])
m = pd.concat(main_parts, ignore_index=True)
old = pd.concat(old_parts, ignore_index=True)
m["year"] = m["Date received"].str[:4]
m["month"] = m["Date received"].str[:7]
m["digital_first"] = m["Company"].isin(DIGITAL_FIRST)
m["tags"] = m["Tags"].fillna("None")
m["older"] = m["tags"].str.contains("Older American")
m["service"] = m["tags"].str.contains("Servicemember")
m["relief_money"] = m["Company response to consumer"] == "Closed with monetary relief"
m["timely"] = m["Timely response?"] == "Yes"

prep = [
    {"step": "Full CFPB file, every row read", "rows": total_rows, "columns": n_cols},
    {"step": f"Product = '{PRODUCT}' (all issues)", "rows": int(sum(checking_by_year.values()))},
    {"step": f"... and Issue = '{ISSUE}'  (MAIN TABLE)", "rows": len(m)},
    {"step": f"Not included: Product = '{OLD_PRODUCT}', Issue = '{OLD_ISSUE}' (2011-2017 product name; mixes opening, closing and management)", "rows": len(old)},
]

# ---------- Step 2: join consumer narratives from the CFPB FOIA archive ----------
ids = set(m["Complaint ID"])
narr = {}
arch_rows = 0
for z in sorted(glob.glob(os.path.join(NARR_DIR, "CCDB_Export_*.zip"))):
    with zipfile.ZipFile(z) as zf:
        for name in zf.namelist():
            with zf.open(name) as fh:
                for ch in pd.read_csv(io.TextIOWrapper(fh, encoding="utf-8"), dtype=str, chunksize=500_000,
                                      usecols=["Complaint ID", "Consumer complaint narrative"]):
                    arch_rows += len(ch)
                    ch = ch[ch["Complaint ID"].isin(ids) & ch["Consumer complaint narrative"].notna()]
                    narr.update(dict(zip(ch["Complaint ID"], ch["Consumer complaint narrative"])))
m["narrative"] = m["Complaint ID"].map(narr)
m["has_narr"] = m["narrative"].notna()
prep.append({"step": "Main table rows with a published consumer narrative (FOIA archive, complaints to 14 Aug 2026)", "rows": int(m["has_narr"].sum())})

AML_RX = re.compile(r"\b(aml|anti[- ]money|money launder\w*|bsa|bank secrecy|suspicious activit\w*|kyc|know your customer|financial crimes?|compliance (review|team|department|reasons?)|risk (review|team|department|assessment))\b", re.I)
FRAUD_RX = re.compile(r"\bfraud\w*\b", re.I)
NOREASON_RX = re.compile(r"(no (reason|explanation)|without (any |an |a )?(reason|explanation|warning|notice)|"
                         r"(won'?t|wouldn'?t|will not|would not|refused? to|refuses to|can'?t|cannot|couldn'?t|could not|unable to|did not|didn'?t|never) "
                         r"(tell|give|explain|provide|say|disclose)[^.]{0,40}\b(why|reason))", re.I)
n = m["narrative"].fillna("")
m["kw_aml"] = n.str.contains(AML_RX)
m["kw_fraud"] = n.str.contains(FRAUD_RX)
m["kw_aml_or_fraud"] = m["kw_aml"] | m["kw_fraud"]
m["kw_noreason"] = n.str.contains(NOREASON_RX)

def pct(a, b): return round(100.0 * a / b, 1) if b else None
def safe(x): return int(x) if x >= MIN_CELL else None  # suppressed below 3

# ---------- Findings ----------
S = {}
N = len(m)
sub = m["Sub-issue"].value_counts()
S["main"] = {"rows": N, "first_date": m["Date received"].min(), "last_date": m["Date received"].max(),
             "timely_pct": pct(m["timely"].sum(), N), "money_relief_pct": pct(m["relief_money"].sum(), N),
             "sub_issue": {k: int(v) for k, v in sub.items()}}

# F1 hidden figure: customers who say their money was not returned, beside the on-time rate for the same rows
def seg(df):
    k = len(df)
    return {"n": int(k), "timely_n": int(df["timely"].sum()), "timely_pct": pct(df["timely"].sum(), k),
            "money_relief_n": int(df["relief_money"].sum()), "money_relief_pct": pct(df["relief_money"].sum(), k),
            "explanation_only_pct": pct((df["Company response to consumer"] == "Closed with explanation").sum(), k)}
S["by_sub_issue"] = {k: seg(m[m["Sub-issue"] == k]) for k in sub.index}
f = m[m["Sub-issue"] == FUNDS]
S["hidden"] = {"funds_not_received": seg(f), "share_of_main_pct": pct(len(f), N),
               "filter": f"Product = '{PRODUCT}' AND Issue = '{ISSUE}' AND Sub-issue = '{FUNDS}'",
               "label": "claimed (the customer chose this sub-issue)"}

# F2 over time (only scale shows this): counts per year, and closing complaints as a share of all checking complaints
yr = m.groupby("year").agg(n=("Complaint ID", "size"), funds=("Sub-issue", lambda s: (s == FUNDS).sum()),
                           closed=("Sub-issue", lambda s: (s == CLOSED).sum()), timely=("timely", "mean")).reset_index()
yr["checking_all"] = yr["year"].map(checking_by_year)
yr["closing_share_of_checking_pct"] = (100 * yr["n"] / yr["checking_all"]).round(1)
yr["timely_pct"] = (100 * yr["timely"]).round(1)
yr = yr.drop(columns="timely")
yr.to_csv(os.path.join(OUT, "by_year.csv"), index=False)
S["by_year"] = yr.to_dict(orient="records")
mo = m.groupby(["month", "Sub-issue"]).size().unstack(fill_value=0)
mo.to_csv(os.path.join(OUT, "by_month_sub_issue.csv"))

# F3 the misleading average: on-time rate is near 100% in every sub-issue, but money relief differs
S["note_misleading_avg"] = "Timely response is near 100% in every sub-issue, so it cannot show whether customers got their money."

# F4 segment that behaves differently: app-first firms
d1, d0 = m[m["digital_first"]], m[~m["digital_first"]]
def mix(df): 
    v = df["Sub-issue"].value_counts(); return {k: {"n": int(v.get(k, 0)), "pct": pct(v.get(k, 0), len(df))} for k in sub.index}
S["digital_first"] = {"firms": DIGITAL_FIRST, "n": len(d1), "share_of_main_pct": pct(len(d1), N),
                      "mix": mix(d1), "others_mix": mix(d0), "seg": seg(d1), "others_seg": seg(d0),
                      "by_year": {y: int(v) for y, v in d1["year"].value_counts().sort_index().items()},
                      "funds_seg": seg(d1[d1["Sub-issue"] == FUNDS]), "others_funds_seg": seg(d0[d0["Sub-issue"] == FUNDS])}

# F5 tagged customers (Older American, Servicemember)
S["tags"] = {}
for name, mask in [("Older American", m["older"]), ("Servicemember", m["service"]), ("No tag", m["tags"] == "None")]:
    t = m[mask]
    S["tags"][name] = {"n": safe(len(t)), "funds_n": safe((t["Sub-issue"] == FUNDS).sum()),
                       "funds_pct": pct((t["Sub-issue"] == FUNDS).sum(), len(t)), "seg": seg(t)}

# F6 keyword segment (narratives only): counts before and after
hn = m[m["has_narr"]]
S["keywords"] = {"main_rows": N, "with_narrative": len(hn), "with_narrative_pct": pct(len(hn), N),
                 "aml_terms": int(hn["kw_aml"].sum()), "fraud": int(hn["kw_fraud"].sum()),
                 "aml_or_fraud": int(hn["kw_aml_or_fraud"].sum()),
                 "aml_or_fraud_pct_of_narratives": pct(hn["kw_aml_or_fraud"].sum(), len(hn)),
                 "aml_or_fraud_pct_of_main": pct(hn["kw_aml_or_fraud"].sum(), N),
                 "no_reason": int(hn["kw_noreason"].sum()), "no_reason_pct_of_narratives": pct(hn["kw_noreason"].sum(), len(hn)),
                 "no_reason_without_aml_or_fraud": int((hn["kw_noreason"] & ~hn["kw_aml_or_fraud"]).sum()),
                 "by_sub_issue": {k: {"narratives": int((hn["Sub-issue"] == k).sum()),
                                      "aml_or_fraud": int((hn["kw_aml_or_fraud"] & (hn["Sub-issue"] == k)).sum()),
                                      "no_reason": int((hn["kw_noreason"] & (hn["Sub-issue"] == k)).sum())} for k in sub.index},
                 "regex_aml": AML_RX.pattern, "regex_fraud": FRAUD_RX.pattern, "regex_no_reason": NOREASON_RX.pattern}

# F7 event window: 12 months before and after the TD Bank AML guilty plea (10 Oct 2024)
def window(df, a, b): return int(((df["Date received"] >= a) & (df["Date received"] <= b)).sum())
ev = {}
for lab, df in [("main", m), ("company_closed", m[m["Sub-issue"] == CLOSED]), ("funds", f)]:
    ev[lab] = {"before_2023-10-10_to_2024-10-09": window(df, "2023-10-10", "2024-10-09"),
               "after_2024-10-10_to_2025-10-09": window(df, "2024-10-10", "2025-10-09"),
               "prior_year_2022-10-10_to_2023-10-09": window(df, "2022-10-10", "2023-10-09")}
cd = pd.Series(checking_by_day)
def cwin(a, b): return int(cd[(cd.index >= a) & (cd.index <= b)].sum())
for lab, (a, b) in {"prior_year_2022-10-10_to_2023-10-09": ("2022-10-10", "2023-10-09"),
                    "before_2023-10-10_to_2024-10-09": ("2023-10-10", "2024-10-09"),
                    "after_2024-10-10_to_2025-10-09": ("2024-10-10", "2025-10-09")}.items():
    allc = cwin(a, b)
    ev.setdefault("checking_all", {})[lab] = allc
    ev.setdefault("company_closed_per_1000_checking", {})[lab] = round(1000 * ev["company_closed"][lab] / allc, 1)
    ev.setdefault("main_per_1000_checking", {})[lab] = round(1000 * ev["main"][lab] / allc, 1)
    ev.setdefault("funds_per_1000_checking", {})[lab] = round(1000 * ev["funds"][lab] / allc, 1)
ev["event"] = "TD Bank guilty plea to Bank Secrecy Act and money laundering conspiracy charges, 10 Oct 2024 (US Department of Justice)"
S["event_td_bank"] = ev

# Responses the firms chose to publish
pr = m["Company public response"].fillna("(none)").value_counts()
S["public_response"] = {k: int(v) for k, v in pr.items()}
S["public_response_acted_appropriately_by_outcome"] = {
    k: int(v) for k, v in m[m["Company public response"] == "Company believes it acted appropriately as authorized by contract or law"]
    ["Company response to consumer"].value_counts().items()}

S["older_product_excluded"] = {"rows": len(old), "first": old["Date received"].min() if len(old) else None,
                               "last": old["Date received"].max() if len(old) else None,
                               "sub_issue": {k: int(v) for k, v in old["Sub-issue"].fillna("(none)").value_counts().items()}}
S["prep"] = prep
S["source"] = {"dataset": "Consumer Complaint Database", "publisher": "US Consumer Financial Protection Bureau",
               "file": "https://files.consumerfinance.gov/ccdb/complaints.csv.zip",
               "narratives": "https://www.consumerfinance.gov/foia-requests/foia-electronic-reading-room/cfpb-consumer-complaint-database-narratives-archive/",
               "narrative_archive_rows_read": arch_rows}

with open(os.path.join(DATA, "summary.json"), "w") as fh:
    json.dump(S, fh, indent=1, default=int)
# same summary as a script file, so the pages also open from a downloaded copy (file://)
with open(os.path.join(DATA, "summary.js"), "w") as fh:
    fh.write("window.SUMMARY = " + json.dumps(S, default=int) + ";\n")

# Sample for the hand check of the keyword segment (fixed seed so it can be redrawn)
cols_s = ["Complaint ID", "Date received", "Sub-issue", "Company response to consumer", "narrative"]
hn[hn["kw_aml_or_fraud"]].sample(30, random_state=42)[cols_s].to_csv(os.path.join(OUT, "sample_matched.csv"), index=False)
hn[~hn["kw_aml_or_fraud"]].sample(30, random_state=42)[cols_s].to_csv(os.path.join(OUT, "sample_unmatched.csv"), index=False)
m.drop(columns=["narrative"]).to_csv(os.path.join(OUT, "main_table_ids.csv.gz"), index=False, compression="gzip")
print(json.dumps({k: S[k] for k in ["prep", "main", "hidden", "keywords"]}, indent=1, default=int))
