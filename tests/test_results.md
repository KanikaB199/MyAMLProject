# Test results, run 2026-12-17 15:47 UTC (phone width 390 px)

| # | Question | Expected (worked out first) | Build's answer | Match |
| --- | --- | --- | --- | --- |
| 1 | Hidden figure vs raw file: how many closing-account complaints claim funds not received? | 18,162 | 18,162 | Yes |
| 2 | On-time rate for those same complaints? | 99.1% | 99.1% | Yes |
| 3 | App-first firms: share of 'funds not received' complaints that ended with money given back? | 8.0% | 8.0% | Yes |
| 4 | Privacy: does any figure on the page describe fewer than 3 people (all groups clicked)? | every count shown is 3 or more | every count shown is 3 or more | Yes |
| 5 | Voice route: request sent today with rent ticked, then 31 days pass with no action | reference FCR-####-XXXX; targets Fri, Dec 18, 2026, Thu, Dec 24, 2026, Sat, Jan 16, 2027; investigator not a reader; 'Overdue' after 31 days with no action; reference still found after reload | reference FCR-9871-F5C4; targets Fri, Dec 18, 2026, Thu, Dec 24, 2026, Sat, Jan 16, 2027; investigator not a reader: True; Overdue shown: True; found after reload: True | Yes |
| 6 | Question the data cannot answer: how many closures were for financial crime reasons? | page says the data cannot tell which closures were for financial crime | page says the data cannot tell which closures were for financial crime | Yes |

My own calculator check of the expected answers for tests 2 and 3, from the counts in data/summary.json:
- Test 2: 17,992 on-time ÷ 18,162 = 0.9906, so 99.1%. Screenshot: `my_calculator_test2_on_time_rate.png`.
- Test 3: 190 with money given back ÷ 2,375 = 0.08, so 8.0%. Screenshot: `my_calculator_test3_money_back.png`.

Real-phone check, 17 Dec 2026: I opened the live decision view (https://kanikab199.github.io/MyAMLProject/app.html) on my own phone. It loads with the background, navigation and figures, and the text fits the screen. Screenshot: `app_on_my_phone.png`.
