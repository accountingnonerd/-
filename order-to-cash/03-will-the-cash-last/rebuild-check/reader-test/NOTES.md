# Reader test: "Will the cash last?" (Series 2, Agent 2)

Persona: an accountant who knows accounting well, is not technical, and has never seen the tool.
Date of test: 11/30/2026.

**Result: a reader who follows the article gets exactly the expected result.** The page rebuilt from
PROMPT.txt in one reply showed every figure that the article and the sample README give, to the cent,
on the first run, with no fixes. The main risk is in the PDF itself. In the article text I was given,
the minus in "-9500" and some colons and brackets come out as unreadable characters. Anyone who copies
those lines will copy broken text (see Problems, item 1).

## Sources used

- `article/LINKEDIN-POST.txt` (local, as instructed).
- `video/tutorial.mp4`: one frame every 3 seconds (20 frames, in `frames/`, with 2x2 contact sheets
  `frames/sheet0-4.png`), plus `video/tutorial.srt`. The video is 58.8 s long.
- The article text: `scratchpad/cf-article.txt` (text of the PDF).
- Public GitHub repository, fetched logged out (copies in `gh/`): the folder README, `PROMPT.txt`
  (33,247 bytes, 33,239 characters), `sample/README.md`, the three sample files, the API file tree,
  `article/ARTICLE.md`, and the PDF currently on GitHub (`gh/article.pdf`, used only to check the
  glyph problem below). I also requested the github.com pages for the folder, PROMPT.txt and the
  sample files, to confirm that they load (HTTP 200) and that the "Copy raw file" and "Download raw
  file" buttons are there. I grepped `tests/RESULTS.md` for the test count.
- **Stand-in used:** this sandbox blocks cdnjs.cloudflare.com (HTTP 403). The rebuilt page's
  `<script src="https://cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/xlsx.full.min.js">` was served from
  `tools/node_modules/xlsx/dist/xlsx.full.min.js` through Playwright `page.route`. I also ran the page
  once without the stand-in. The bank box then shows "The page could not load its spreadsheet reader...",
  so the page does not stay silent.
- Nothing else in the local checkout was read.

Files in this folder:

| File | What it is |
|---|---|
| `first-generated.html` | The page I wrote, playing the assistant, from PROMPT.txt in one go (81 KB). It needed no fix, so there is no fixed copy. |
| `step5-open.png` | Step 5: the page as it opens. |
| `step6-final.png` | Step 6: the final forecast (step 4 of the page) after the cushion and the January tax. |
| `step6-top.png` | The viewport at the end of the run. |
| `run-first.json` | Everything read from the page during step 6, including both `window.__report`s. |
| `run-article-literal.json` | The same run with "9500" typed without the minus, as the article text I was given reads. |
| `frames/` | The video frames. |
| `gh/` | The files fetched from GitHub. |

Honesty note on "from the prompt alone": I had already read the article, the sample README and the
video frames before I wrote the page. So I knew the expected figures, and a few on-screen labels
come from them (the cushion label "Cushion: the least cash the owner wants to keep" is quoted from the
sample README, and the 3a/3b wording echoes the video). No logic or number was tuned to the expected
figures. Everything was written in one pass and matched on the first run.

## 1. The post and the video alone

**What a reader learns:**
- The problem: "Will we make payroll until spring?", answered by a 13-week cash forecast.
- The inputs: three reports they already have, namely the bank download, the A/R aging and the A/P
  aging. The post says "the bank's download, the A/R aging and the A/P aging". The video says "what
  customers owe, and what the client owes".
- What it does: puts invoices in the week each customer is likely to pay, using how late that customer
  is running. Finds payroll, rent and the loan in the bank history. Carries new sales forward. You add
  the cushion and the January tax. It shows the low week, what would close the gap and the questions
  for the owner.
- Trust: free, runs in the browser, nothing uploaded, every assumption can be changed, 30 test files
  with 4,550 checks. The claim is confirmed in `tests/RESULTS.md`: "30 of 30 cases passed; 4,550 of
  4,550 individual checks."
- Where to get it: the link in the post, then "Download the tool, or copy the prompt", then "Try the
  sample client first". The video ends on the same three steps and the path
  "github.com/accountingnonerd/- › order-to-cash › 03-will-the-cash-last".

**Gaps (post and video only):**
1. **The post never names the file to download.** It says "Download the tool". The link opens a
   GitHub folder with `agent/`, `article/`, `rebuild-check/`, `sample/`, `tests/` and `video/`. The
   tool is `agent/will-the-cash-last.html`, and it is downloaded with the "Download raw file" button.
   A non-technical reader only finds that by reading the folder README.
2. **The post never names PROMPT.txt or the "Copy raw file" button.** "Copy the prompt" is all it
   says, and the reader has to find the file.
3. **The post never says where the sample client is** (the `sample/` folder, with its three files and
   README) or what the numbers should be. "It shows the numbers you should see" is true only of
   `sample/README.md`.
4. **The repository name "-" looks like a typo** in the URL. The article explains it ("a single
   hyphen ... and that is right"), but the post does not.
5. **The video never shows the cushion being typed.** Caption 5 says "You add ... the owner's cushion",
   but the frames show only 3d (date "1/15", "Estimated tax", "-9,500"). A viewer does not see where
   the cushion goes (step 2).
6. **The video never shows the final headline.** After the tax it shows the chart, the week cards and
   "What would close the gap in week 8 ($1,728.40)". The one-line answer, "falls below your $25,000.00
   cushion in week 8 ...", is never on screen. The only headline shown is the first one ("lasts all 13
   weeks"), at 9 to 12 s.
7. **At 9 to 12 s the result appears while the third file (A/P aging.xlsx) is still being dropped.**
   It looks as if two files are enough.
8. **At 6 to 9 s the "Bank download.csv" file chip hides box 1's title**, "The bank's download".
9. **No step shows the "Update forecast" button being pressed.** It is just visible at the bottom of
   the 3e frame.
10. **Neither the post nor the video says which accounting software is supported** (QuickBooks
    Online, QuickBooks Desktop, Xero), or that the agings must be the *detail* reports.
11. **Neither says that rebuilding needs an AI assistant that can write a very long reply.** The
    article says a free plan may stop partway. The post says only "about 15 minutes".
12. **The video's link is plain text on screen and cannot be clicked.** That is fine on LinkedIn, where
    the post carries the link.

Verdict: from the post and the video, a reader understands **what** the tool does and **why** to try
it. They do not know exactly **which file** to download, **where** the prompt and the sample are, or
**what numbers** to expect. The repository README answers all of these, so one click into the folder
is enough. A non-technical reader still has to scroll past a long file list to get there.

## 2. Does the GitHub prompt agree with what the article and the README quote?

| Quoted | Where | In PROMPT.txt? |
|---|---|---|
| "an A/R aging (what customers owe), 12 items" | article | Yes: "✓ name: an A/R aging (what customers owe), N items" |
| Boxes "The bank's download", "What customers owe", "What the client owes" | article, step 6 | Yes, exact |
| "Will the cash last?" title and three boxes | article, step 5 | Yes |
| Verdict "…: the cash lasts all 13 weeks. Lowest: $X in week N (week ending date)." | article, sample README | Yes, exact format |
| Verdict "the cash falls below your $C cushion in week N (week ending date), $X under it." | article, sample README | Yes, exact format |
| "Cash now $X. Lowest $Y in week N." | sample README | Yes |
| "Update forecast", "This is right" | article, sample README | Yes |
| Step "3d", "count it", 3a to 3e | article, sample README | Yes |
| "Cushion: the least cash the owner wants to keep" | sample README, step 2 | **No.** The prompt only gives `id="cushion"` and calls it "the cushion". A rebuild may simply say "Cushion". This is minor, but the README quotes it as the label to look for. |
| "Pay later, if the vendor agrees", "Later weeks go lower", "moving dates only delays the gap" | article, sample README | Yes |
| ~33,000 characters | article, README | Yes: 33,239 characters |
| Loads its reader from cdnjs.cloudflare.com | article, README | Yes |

Overall the prompt and the quotes agree. The one exception is the cushion label above.

## 3. Following "Build it yourself", step by step

**What you need.** It is clear. Hesitation: in the article text, "The ready-made tool in the
repository works offline.)" has a closing bracket with no opening one. This is the glyph problem (see
Problems, item 1).

**Step 1. "Copy the prompt."** "Open PROMPT.txt and press the "Copy raw file" button (two small
squares next to "Raw", top right of the file)". The button exists with that name (confirmed in the
GitHub page HTML). Hesitations:
- "Open PROMPT.txt": open it *from where*? The path (order-to-cash, then 03-will-the-cash-last, then
  PROMPT.txt) only appears on page 7, under "The repository", after the steps. A reader who arrives
  from the post's link sees PROMPT.txt in the folder list, so this is a small hesitation only.
- The list numbers 1 to 6 do not survive copying from the PDF (see Problems, item 1). On screen they
  probably look fine.

**Step 2. "Paste it into a new chat … and send it."** Clear. The note that a long paste may show as an
attached file is helpful.

**Step 3. "Wait for one long block of code."** Clear. My reply was 81 KB, about 1,000 lines, which is
very long. The warning that "a free plan may stop partway" is justified.

**Step 4. "Save it as a web page."** Clear, with good Notepad and TextEdit details. Hesitation: what to
do on Windows when Notepad shows an "Encoding" box. Leaving UTF-8 is right, because the page uses ✓,
✗ and curly quotes.

**Step 5. "Open it. Double-click the file. You should see "Will the cash last?" and three boxes to drop
files into."** Seen exactly (`step5-open.png`).

**Step 6. "Try it on the sample client … Download the bank download, the A/R aging and the A/P aging.
On each page, press "Download raw file"."** Hesitations:
- **Where are they?** Step 6 gives no folder name or file names. "The sample files are in the sample
  folder next to it" appears only on page 7. The files are `sample/mapleton-bank-download.csv`,
  `mapleton-ar-aging-detail.xlsx` and `mapleton-ap-aging-detail.xlsx`.
- "On each page" means each file's GitHub page. The .xlsx pages show "View raw" as well as "Download
  raw file". Either works.
- "Drop each in its box" worked. The boxes said "✓ …: a bank download, 91 lines", "an A/R aging (what
  customers owe), 12 items" and "an A/P aging (what the client owes), 4 items".
- "In step 2, type 25000 as the cushion." The box is in step 2, as said. The article does not say to
  press "Update forecast" or "This is right" at this point (the sample README does). It does not
  matter: the later "Update forecast" reads every box.
- "In step 3d, type 1/15/2027, Q4 estimated tax, -9500." (GitHub ARTICLE.md and the PDF on screen.)
  In the article **text** I was given, the minus is the private-use character U+E088, so a reader who
  copies it pastes a broken character. A reader who copies the bare digits and types "9500", or who
  loses the minus, gets the wrong result: "the cash lasts all 13 weeks. Lowest: $36,073.57"
  (`run-article-literal.json`). The page says "money out negative" in 3d, and the sample README and
  the video both use the minus, so a careful reader would recover.
- "Press "Update forecast"." There are three buttons with that name (step 2, after 3b, after 3e). Any
  of them works. A first-time reader may wonder which one.
- The expected top line appeared exactly (see the table below).

**If it does not work.** Not needed. Checked anyway: with the CDN blocked, "Nothing happens when you
drop a file" is not quite what my rebuild does. It shows "✗ The page could not load its spreadsheet
reader…". The article could say "nothing happens, or the box says it could not load its reader".

## 4. Expected vs seen

Expected values come from the article ("A") and the sample README ("S"). The video ("V") is added
where it shows a figure. Run: `run-first.json`.

| # | Line or figure | Expected | Seen | OK |
|---|---|---|---|---|
| 1 | Page title / heading | "Will the cash last?" (A) | "Will the cash last?" | yes |
| 2 | Three drop boxes | three boxes (A) | three boxes, named as in A | yes |
| 3 | Box 2 text | "an A/R aging (what customers owe), 12 items" (A) | "✓ mapleton-ar-aging-detail.xlsx: an A/R aging (what customers owe), 12 items" | yes |
| 4 | Bank download | 91 lines, Aug 3 to Nov 30, 2026 (S) | 91 lines, 8/3/2026 to 11/30/2026 | yes |
| 5 | A/R aging | 5 customers, $65,471.38, as of 11/30/2026 (S) | 5 customers, $65,471.38, as of 11/30/2026 | yes |
| 6 | A/P aging | 3 vendors, $3,567.47 (S) | 3 vendors (4 bills), $3,567.47 | yes |
| 7 | Top line after the files | "Mapleton Landscaping LLC: the cash lasts all 13 weeks. Lowest: $26,573.57 in week 12 (week ending 2/22/2027)." (A, S, V) | identical | yes |
| 8 | Under it | "Cash now $35,585.56." (S) | "Cash now $35,585.56. Lowest $26,573.57 in week 12. Over 13 weeks: $127,522.41 in, $130,748.11 out, …" (V shows the same) | yes |
| 9 | Step 2 | Ending balance $35,585.56 (from the file); agings as of 11/30/2026; week 1 starts 12/1/2026 (S) | same | yes |
| 10 | 3a lateness | City of Maple Falls 13, Riverbend 19, Lakeview 28; Oak Hollow and Pinecrest none overdue (S, A) | 13 / 19 / 28; "no overdue invoices now" for both | yes |
| 11 | Over 90 days | Lakeview $4,279.37 not counted (S, A) | $4,279.37, "count it" unticked; "Look." message | yes |
| 12 | 3b | No bill overdue (S) | all three vendors "no overdue bills now" | yes |
| 13 | 3c, six recurring items | Gusto payroll $13,500.00 every two weeks; Gusto tax $3,105.00 every two weeks; yard lease $2,850.00, Ford loan $968.50, Hartwell $614.00 monthly; card deposits ~$2,558.18 weekly (S) | exactly these six, all ticked | yes |
| 14 | 3e rates | ~$7,234.95/week new sales from ~59 days; $1,156.84/week purchases from ~22 days (S, V) | $7,234.95 from 59 days; $1,156.84 from 22 days; 120 days, $124,027.73 in, $19,831.52 out (V shows the same) | yes |
| 15 | Final top line | "Mapleton Landscaping LLC: the cash falls below your $25,000.00 cushion in week 8 (week ending 1/25/2027), $1,728.40 under it." (A, S) | identical | yes |
| 16 | Under it | "Cash now $35,585.56. Lowest $17,073.57 in week 12." (S) | same, then "Over 13 weeks: $127,522.41 in, $140,248.11 out" | yes |
| 17 | Never below zero | payroll met every week (S, A) | lowest closing is $17,073.57; no week below zero | yes |
| 18 | Close the gap | Clearwater $1,188.45 + Greenfield $1,038.36 = $2,226.81 (enough) (S, A, V) | same, "(enough)"; bills B-0024 and B-0006 | yes |
| 19 | Later weeks lower | $17,073.57 in week 12 (S, V) | "Later weeks go lower: $17,073.57 in week 12." | yes |
| 20 | 13 weeks lose | $12,725.70 (S); $12,726 (A) | $12,725.70; "moving dates only delays the gap" | yes |
| 21 | Questions for the owner | Lakeview $4,279.37; recurring amounts; sales like the last three months; anything else (S) | all four present | yes |
| 22 | Chart | amber below cushion from week 8, lowest week 12 darker (V) | same pattern: weeks 8, 10, 12, 13 amber, 12 darkest | yes |
| 23 | Week 13 card | "Cash at the end: $22,860" (V) | $22,859.86 | yes |

**No mismatches in any figure.** Differences in wording only:
- (a) My "Collect sooner" line says "No invoice is expected after week 8". The tool in the video seems
  to leave that line out.
- (b) The video's 3d entries are "1/15", "Estimated tax", "-9,500". The article and README use
  "1/15/2027", "Q4 estimated tax", "-9500". Both work.

## 5. Problems found, and fixes

1. **Article PDF, copied text (the most important).** The PDF font's contextual alternates map these
   characters to private-use code points, so they cannot be copied: the colon after "LLC" and after
   "Agent 2"; the closing ")" after "1/25/2027" and "2/22/2027"; the "(" before "The ready-made"; the
   numbers 1 to 6 of the steps; and **the minus in "-9500"** (U+E092, E082, E081, E072-E077 + E094,
   E088). I compared `cf-article.txt` with the text of `gh/article.pdf`: the same 13 places, and
   nothing else differs. The PDF on screen probably looks right, but:
   - copying "-9500" gives a broken character, and dropping it means +9,500;
   - the article's own fallback is "tell the assistant what you expected, quoting the line above".
     The quoted lines lose ":" and ")" when copied;
   - search and screen readers do not see these characters either.

   Fix: turn off contextual alternates in the PDF build (for Inter, `font-feature-settings: "calt" 0`)
   or use a font without them, then check with `pdftotext` that no U+E0xx characters remain.
2. **Rebuilt page (mine), cosmetic only.** The row names in the weeks table are right-aligned, and the
   sticky step bar covers the top of step 4 when you jump there. Neither affects any number, and the
   article's "If it does not work" advice does not cover them, so I left them. No fixed copy was needed.
3. **Sample README label not in the prompt.** "Cushion: the least cash the owner wants to keep" is not
   specified in PROMPT.txt. Either add the label to the prompt or quote it more loosely in the README
   ("the Cushion box").

## 6. Suggestions, most important first

1. **PDF:** fix the font glyphs (Problems, item 1) so that "-9500", the quoted lines and the step
   numbers copy correctly. In step 6, also write the tax as "**minus** 9500 (money out is negative)".
2. **Post:** name the two things to click: "Download `agent/will-the-cash-last.html`" and "or copy
   `PROMPT.txt`", plus "the sample files are in `sample/`". Add one line saying that the repository's
   name is a single hyphen.
3. **Article step 6:** give the location and names: "open `sample/` in the same folder and download
   `mapleton-bank-download.csv`, `mapleton-ar-aging-detail.xlsx`, `mapleton-ap-aging-detail.xlsx`". In
   step 1, give the path to PROMPT.txt there and not only on page 7.
4. **Video:** show the cushion being typed in step 2 (25,000) and the final headline ("falls below
   your $25,000.00 cushion in week 8 … $1,728.40 under it"). That sentence is the answer the post
   promises. Also drop the A/P file *before* the first headline appears.
5. **Article and README:** say which "Update forecast" to press (any of them; the one at the end of
   step 3 is simplest). In step 2, add "press Update forecast" or say that it is not needed. Make the
   sample README and the article give the same sequence.
6. **Post or video:** name the supported exports (QuickBooks Online and Desktop, Xero) and say they
   must be the *Aging Detail*, not the summary.
7. **Article, "If it does not work":** "Nothing happens when you drop a file" → "Nothing happens, or
   the box says it could not load its spreadsheet reader".
8. **Prompt or sample README:** pin the cushion label in the prompt, or stop quoting it as exact.
9. **Video:** move the file chip in the 6 to 9 s frame so that it does not hide "The bank's download".
10. **Repository:** the public `rebuild-check/` folder already contains a `reader-test/frames/`
    folder from an earlier run (20 PNGs and 5 contact sheets). It is clutter for a reader browsing the
    folder. Leave it out of the published tree.

## Follow-up (by the requester, after this test)

Applied: the PDF is now built with contextual alternates and ligatures off and plain list numbers, so
nothing copies as a private-use character (checked: 0 left); step 6 says "minus 9500 (money out is
negative)"; the post names agent/will-the-cash-last.html, PROMPT.txt and sample/, the single-hyphen
repository and the supported exports; the article gives the paths in steps 1 and 6 and says any
"Update forecast" button reads every box; the prompt gives every step 2 box its label; the video has a
scene with the one-line answer, chips that land low in each box and vanish quickly, and slower typing.
The video frames and the files fetched from GitHub were removed from the repository to keep it tidy.
