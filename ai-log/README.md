# AI log

**AI tool used:** Claude (Anthropic), in one Claude project, from 8 December 2026 (topic and proposal) and 12 December 2026 onward (analysis, build, drafting).

**Evidence of the AI sessions:** screenshots of the key chats, where I asked the important questions, are in `screenshots/` in this folder:

| Screenshot | What it shows |
| --- | --- |
| `Struggle1_SS.png` | 12 Dec 2026: the AI could not read my proposal feedback from the link, so I pasted it in myself |
| `Struggle_with_link.png` | I asked why the AI could not read my feedback from the proposal link and why I had to screenshot every part: the feedback is private to my sign-in |
| `Struggle1_approval.png` | Typing "I approve" in chat did not work; I had to approve the AI's access to the CFPB, FCA and US rules websites on a card in the thread |
| `Struggle_with_Github_file_uploading.png` | GitHub Copilot suggested a commit message for my Hunch; I replaced it with my own |
| `File_sorting.png` | 14 Dec 2026: I asked why there were so many files and which ones I had to submit |
| `Struggle3_too_many_files.png` | 14 Dec 2026: the full answer to my question about which files to submit and which to fill in myself |
| `Github_help.png` | I asked for step-by-step GitHub upload instructions after committing my Hunch |
| `AI_error.png` | The build tests found a display error (8% shown instead of 8.0%), which was fixed and retested |

The rest of the evidence of what the AI did is kept in this repository:

- `build-prompts.md` (this folder): each request I gave the AI for the build, what it changed, and how I checked it.
- `../analysis/outputs/`: every output the AI's code produced, including the independent checks (`check_cfpb_api.txt`, `check_independent_output.txt`) and the hand-check sample.
- `../tests/`: the six build tests, including the failed run that was fixed, and my own calculator checks of the expected answers.
- `../dead-ends/`: approaches the AI suggested or I tried and then abandoned, with the reason.
- `../screenshots/`: the pages as built.
- The evidence appendix (section 2.9, AI-use log) in the submitted PDF.

No AI personas were used. No personal data or employer data was given to the AI. The Struggle journal was written by me without AI.
