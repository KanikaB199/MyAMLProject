"""
Six build tests for app.html. Expected answers are worked out BEFORE opening the page:
from the raw-file recount (analysis/outputs/check_independent_output.txt), by hand arithmetic,
or from the voice-route rules. The script then opens the real page in Chrome and reads
what it shows. Run: python tests/test_build.py   (needs: pip install playwright, and Chrome)
Writes tests/test_results.md and screenshots in tests/.
"""
import asyncio, datetime as dt, os, re
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "file://" + os.path.join(ROOT, "app.html")
raw = dict(l.split(": ") for l in open(os.path.join(ROOT, "analysis/outputs/check_independent_output.txt")).read().split("\n") if ": " in l)

def add_business_days(d, n):
    while n:
        d += dt.timedelta(days=1)
        if d.weekday() < 5: n -= 1
    return d
fmt = lambda d: d.strftime("%a, %b ") + str(d.day) + d.strftime(", %Y")   # en-US style used by the page
today = dt.date.today()

EXPECTED = {
  1: f"{int(raw['funds']):,}",                                   # raw CSV recount, not the summary
  2: f"{round(100 * int(raw['funds_timely']) / int(raw['funds']), 1)}%",  # 17,992 / 18,162
  3: "8.0%",                                                     # 190 / 2,375 worked by hand = 7.99%
  4: "every count shown is 3 or more",
  5: f"reference FCR-####-XXXX; targets {fmt(add_business_days(today,1))}, {fmt(add_business_days(today,5))}, {fmt(today+dt.timedelta(days=30))}; investigator not a reader; 'Overdue' after 31 days with no action; reference still found after reload",
  6: "page says the data cannot tell which closures were for financial crime",
}
QUESTIONS = {
  1: "Hidden figure vs raw file: how many closing-account complaints claim funds not received?",
  2: "On-time rate for those same complaints?",
  3: "App-first firms: share of 'funds not received' complaints that ended with money given back?",
  4: "Privacy: does any figure on the page describe fewer than 3 people (all groups clicked)?",
  5: "Voice route: request sent today with rent ticked, then 31 days pass with no action",
  6: "Question the data cannot answer: how many closures were for financial crime reasons?",
}

async def main():
    got = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 900})
        pg = await ctx.new_page()
        await pg.goto(URL)
        nums = await pg.locator("#hiddenStats .num").all_inner_texts()
        got[1], got[2] = nums[0], nums[1]
        ans = await pg.inner_text("#answer")
        got[3] = re.search(r"money came back in ([\d.]+%)", ans).group(1)
        counts = []
        for seg in ["all", "digital", "others", "older", "service"]:
            await pg.click(f"[data-seg={seg}]")
            counts += [int(x.replace(",", "")) for x in re.findall(r"\b\d{1,3}(?:,\d{3})+\b|(?<![.\d])\b\d+\b(?![.%\d-])", await pg.inner_text("main")) if x.replace(",", "").isdigit()]
        years = set(range(2017, 2028))
        small = [c for c in counts if c < 3 and c not in years]
        hidden_text = "fewer than 3 (hidden)" in await pg.inner_text("main")
        got[4] = "every count shown is 3 or more" if not small else f"found counts under 3: {sorted(set(small))}"
        # voice route
        await pg.select_option("#what", index=3)
        await pg.check("input[value='Rent or mortgage']")
        await pg.fill("#words", "Test: my rent money is stuck in the account")
        await pg.click("#vform button[type=submit]")
        res = await pg.inner_text("#vresult")
        ref = re.search(r"FCR-\d{4}-[A-Z0-9]{4}", res).group(0)
        dates = re.findall(r"(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun), \w{3} \d{1,2}, \d{4}", res)
        readers = await pg.inner_text("#voice")
        await pg.click("text=Staff side of the simulation")
        await pg.click("text=Jump 31 days ahead")
        late = "Overdue" in await pg.inner_text("#vresult")
        await pg.screenshot(path=os.path.join(ROOT, "tests", "voice_route_phone.png"), full_page=True)
        await pg.reload()
        await pg.fill("#refin", ref); await pg.click("#lookup button")
        found = ref in await pg.inner_text("#lresult")
        got[5] = f"reference {ref}; targets {', '.join(dates[:3])}; investigator not a reader: {'Not the investigator who closed the account' in readers}; Overdue shown: {late}; found after reload: {found}"
        body = await pg.inner_text("body")
        got[6] = "page says the data cannot tell which closures were for financial crime" if "cannot tell which closures were for financial crime" in body else "not stated"
        await b.close()
    exp_dates = [fmt(add_business_days(today,1)), fmt(add_business_days(today,5)), fmt(today+dt.timedelta(days=30))]
    match = {1: got[1] == EXPECTED[1], 2: got[2] == EXPECTED[2], 3: got[3] == EXPECTED[3], 4: got[4] == EXPECTED[4],
             5: dates[:3] == exp_dates and "True" in got[5] and "False" not in got[5], 6: got[6] == EXPECTED[6]}
    out = [f"# Test results, run {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC (phone width 390 px)\n",
           "| # | Question | Expected (worked out first) | Build's answer | Match |", "| --- | --- | --- | --- | --- |"]
    for i in range(1, 7):
        out.append(f"| {i} | {QUESTIONS[i]} | {EXPECTED[i]} | {got[i]} | {'Yes' if match[i] else 'NO'} |")
    open(os.path.join(ROOT, "tests", "test_results.md"), "w").write("\n".join(out) + "\n")
    print("\n".join(out))
asyncio.run(main())
