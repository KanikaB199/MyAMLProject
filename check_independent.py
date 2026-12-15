"""Second route to the key numbers, from the raw file, using only Python's csv module (no pandas).
Run: python analysis/check_independent.py <path to complaints.csv>"""
import csv, sys
csv.field_size_limit(10**9)
P, I, F = "Checking or savings account", "Closing an account", "Funds not received from closed account"
c = {"rows": 0, "main": 0, "funds": 0, "funds_timely": 0, "funds_money_relief": 0, "older": 0, "service": 0,
     "main_timely": 0, "n26_rows": 0}
with open(sys.argv[1], newline="", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        c["rows"] += 1
        if r["Product"] == P and r["Issue"] == I:
            c["main"] += 1
            c["main_timely"] += r["Timely response?"] == "Yes"
            c["older"] += "Older American" in r["Tags"]
            c["service"] += "Servicemember" in r["Tags"]
            c["n26_rows"] += r["Company"] == "N26 Inc."
            if r["Sub-issue"] == F:
                c["funds"] += 1
                c["funds_timely"] += r["Timely response?"] == "Yes"
                c["funds_money_relief"] += r["Company response to consumer"] == "Closed with monetary relief"
for k, v in c.items(): print(f"{k}: {v}")
