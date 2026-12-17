# Build prompts and changes (summary)

Short record of the requests given to the AI for the build, and what it changed. Screenshots of the key chats, where I asked the important questions, are in `screenshots/` in this folder.

| Date | Request (my words, summarised) | What the AI changed | How I checked |
| --- | --- | --- | --- |
| 12 Dec 2026 | Build the decision view (app.html) and landing page (index.html) from the stored summary, with the hidden figure, a simulated voice route and at most three sourced claims | First versions of both pages | Six tests (tests/), phone width |
| 14 Dec 2026 | Check the test log meets the brief | Added tests/test_build.py, which opens the real page; found and fixed a percentage display bug (8% shown instead of 8.0%) | Reran all six tests: pass |
| 14 Dec 2026 | Use my office photo as the background of both pages and make them look professional; review the code for bugs | Background photo (assets/background.jpg) behind a dark overlay so text stays readable; white content cards; top navigation; print style. Bugs fixed: footer text colour, the "language or help" field was saved but never shown, and text typed into the form is now escaped everywhere it is shown | Reran all six tests: pass; screenshots at desktop and phone width; no page errors |
| 14 Dec 2026 | Lighten the text boxes; they cover the whole background | Panels changed to 70% white with a light blur so the photo shows through; body text darkened slightly to keep contrast. Also fixed: the per-1,000 figure showed "61" instead of 61.0 | Reran all six tests: pass; screenshots checked |
| 15 Dec 2026 | Review the whole project against the marking rubric; add the AI-session link everywhere it belongs | Added the link to this folder and the README; added screenshots/; marked the hand-check column for me to fill | I filled the hand-check column and the Struggle myself |
| 17 Dec 2026 | Put the files into their folders in the repository; rename my hand-check column; remove the full chat link, as I am supplying screenshots of the key chats instead | Uploaded the files into their folders; renamed the column to my_confirmed_label; replaced the link with my chat screenshots (screenshots/) and my calculator checks (../tests/) | Searched every file: the link no longer appears |
