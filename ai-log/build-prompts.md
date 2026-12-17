# Build prompts and changes (summary)

Short record of the requests given to the AI for the build, and what it changed. Screenshots of the key chats, where I asked the important questions, are in `screenshots/` in this folder.

| Date | Request (my words, summarised) | What the AI changed | How I checked |
| --- | --- | --- | --- |
| 12 Dec 2026 | Build the decision view (app.html) and landing page (index.html) from the stored summary, with the hidden figure, a simulated voice route and at most three sourced claims | First versions of both pages | Six tests (tests/), phone width |
| 14 Dec 2026 | Build a test log of six checks for the pages | Added tests/test_build.py, which opens the real page; found and fixed a percentage display bug (8% shown instead of 8.0%) | Reran all six tests: pass |
| 14 Dec 2026 | Use my office photo as the background of both pages and make them look professional; review the code for bugs | Background photo (assets/background.jpg) behind a dark overlay so text stays readable; white content cards; top navigation; print style. Bugs fixed: footer text colour, the "language or help" field was saved but never shown, and text typed into the form is now escaped everywhere it is shown | Reran all six tests: pass; screenshots at desktop and phone width; no page errors |
| 14 Dec 2026 | Lighten the text boxes; they cover the whole background | Panels changed to 70% white with a light blur so the photo shows through; body text darkened slightly to keep contrast. Also fixed: the per-1,000 figure showed "61" instead of 61.0 | Reran all six tests: pass; screenshots checked |
| 15 Dec 2026 | Check the app and index pages for bugs | Checked both pages for bugs | Reviewed and uploaded my hand_check_keyword_sample file |
| 17 Dec 2026 | Review the solution and upload the final files to GitHub (GitHub access provided); I provided the screenshots of tests 2 & 3 | Reviewed the solution; sorted the files into folders, removed duplicate copies and published both pages on GitHub Pages | App link checked on the phone |
