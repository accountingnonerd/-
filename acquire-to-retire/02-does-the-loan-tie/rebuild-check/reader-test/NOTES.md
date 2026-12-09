# Reader test: "Does the loan tie to the lender?" (Series 2, Agent 3)

**Persona:** an accountant who knows loan reconciliations well, is not technical, and has never seen the tool. I followed only the LinkedIn post, the video and the article, and the public GitHub pages they point to.

**Date:** 12/9/2026

**Result: the promise holds, with one wording mismatch.** A reader can find the prompt from the post or the article. The page I wrote from PROMPT.txt in one go got every figure right on the sample: the top line word for word, the entry, both adjusted balances, the transit, the current portion, the long-term part, no accrued interest, and all three interest figures. Step 2 had nothing to type and step 3 had nothing to decide. One line did not match. My page said "13 payments checked: 2 agree, 9 split differently, **1 booked all to Truck Expense**, 1 in transit." The article and the sample README say "1 booked to another account". The cause is the prompt: its example of that line leaves this category out and gives no label for it. One follow-up fixed it, so it took 2 tries. The ready-made tool, downloaded from GitHub, gives the expected figures exactly and works offline.

## Sources used

- The post: `article/LINKEDIN-POST.txt` (read locally).
- The video: `video/tutorial.mp4` (58.7 s) and `video/tutorial.srt`. I took one frame every 3 s (20 frames) into `frames/` and made contact sheets.
- The article: the PDF as text (`lt-article.txt` in the session scratchpad). I also pulled the link targets out of the PDF file.
- GitHub, fetched logged out. raw.githubusercontent.com returned 200 for `PROMPT.txt`, `sample/README.md`, both sample files and `agent/does-the-loan-tie.html`. Copies are in `gh/`. All five are byte-identical to the local checkout. No fallback to the local copy was needed.
- **Stand-in:** the sandbox blocks cdnjs.cloudflare.com. The page's SheetJS URL (`https://cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/xlsx.full.min.js`) was served from `tools/node_modules/xlsx/dist/xlsx.full.min.js` through Playwright `page.route`. A real reader's browser loads it from cdnjs.
- Dropping the files was simulated with Playwright `setInputFiles` on `#books-file` and `#lender-file`, in that order.
- The test count was checked in `tests/RESULTS.md`.

## Files

| File | What it is |
|---|---|
| `first-generated.html` | The page I wrote from PROMPT.txt in one go (about 91 KB) |
| `first-fixed.html` | The same page with the one fix (a one-line change to the label in the count line) |
| `step5-open.png` | Step 5: the page as first opened |
| `step6-final.png` | Step 6: the whole page after both sample files and "This is right: go to step 3" (first page) |
| `fixed-open.png`, `fixed-final.png` | The same two views for the fixed page |
| `readymade-open.png`, `readymade-final.png` | The same two views for the ready-made tool from GitHub |
| `run-first.json`, `run-fixed.json`, `run-readymade.json` | What I read from each page: verdict, step 2 boxes, step 2 text, proof, interest, entries, year-end text, messages, and `window.__report` |
| `frames/f001.png` … `f020.png`, `frames/sheet1-4.png` | Video frames every 3 s, and contact sheets |
| `gh/` | Logged-out downloads from GitHub: PROMPT.txt, README.md (sample), the two sample files, does-the-loan-tie.html |

## Honesty note

Before I wrote the page, I had read the post, the article text, the video captions and frames, the sample README (with every expected figure), the lender's CSV, and PROMPT.txt. I had not opened the ledger .xlsx. I had not read the repository's `agent/` folder, its tests or its rules. Knowing the expected figures may have helped me. In particular, I had read "booked to another account" in the article and README, but I followed the prompt for that label and did not use it. A real AI assistant would see only the prompt.

## 1. The post and the video alone

- **Problem.** Clear and concrete: books $29,320.80, lender $29,035.62, $285.18 apart. The post shows that this is $1,086.73 of misposting less $801.55 in transit, and why a plug is wrong.
- **Inputs.** Clear: the general ledger (QuickBooks Online, QuickBooks Desktop or Xero) and the lender's payment history as CSV or Excel. With no history, you type the terms.
- **What it does.** Clear from the bullets and the video: each payment beside the lender's, the correcting entry with each payment's share, a proof to the cent, the current portion, the accrued interest, and questions for the client. The video shows each of these on Mapleton with readable figures. They match the article.
- **Where to get it.** The post has one link, to the tool folder on GitHub, and warns that the repository's name is a single hyphen. Step 2 of the post names `agent/does-the-loan-tie.html` with "Download raw file", and PROMPT.txt with "Copy raw file". Both button labels exist on the logged-out GitHub file page. The video's last card shows `github.com/accountingnonerd/- › acquire-to-retire › 02-does-the-loan-tie`. So it is clear where the prompt is.
- **Inconsistency: does step 2 need typing?** The video's caption says "You check the loan, the year and the rate, and **type the balance from the lender's statement**". The frame shows $29,035.62 being typed, and the proof says "(typed from its statement)". The article and README say "In step 2 there is nothing to type", and the proof source on the sample is "(its file, 12/3/2026)". A reader may wonder which is right. The figures are the same either way.
- **Small README slip.** sample/README.md says the lender's file runs "from December 2025 to January 4, 2027". In fact the file has 28 rows, from 10/3/2024 to 1/4/2027. The video's step 2 frame shows "28 rows to 1/4/2027". This is harmless.
- The test count in the post and the article (35 test files, 1,774 checks) matches `tests/RESULTS.md`: "35 of 35 cases passed; 1,774 of 1,774 individual checks."

## 2. Following the article

1. **Copy the prompt.** The folder and PROMPT.txt load logged out (200). The page has a "Copy raw file" button. The prompt is 34,457 characters, which matches "about 34,000".
2. **Paste it and send.** I played the assistant.
3. **One long block of code.** I wrote one HTML file in one go, about 91 KB. That reply is long. The article's warning that a free plan may stop partway is fair.
4. **Save as .html.** Done.
5. **Open it.** The title "Does the loan tie to the lender?" shows, with two drop boxes, as the article says (`step5-open.png`).
6. **The sample.** Ledger in "The general ledger", history in "The lender's file". No errors. The top line matched word for word. The count line did not match (see section 3). Step 2: every box was empty and nothing needed typing. I pressed "This is right: go to step 3". Step 3: "Needs a look (11)" with no decision buttons, and 2 payments folded away. Step 4 matched every figure.

**Tries: 2.** Try 1 (the one-go page) had one mismatch, the label for August's payment in the count line. Try 2 was a one-line fix, as if I told the assistant "the line under the verdict should say '1 booked to another account'". After it, everything matched. **Cause: the prompt, not my slip.** The prompt's verdict text says: Under it: "N payments checked: 2 agree, 9 split differently, 1 in transit." The example leaves out the booked-to-another-account category, and nowhere does the prompt say how to word the kinds in that line. I used the kind name from rule 7 ("booked all to Truck Expense"). A related gap, which I got right by inference: the prompt never defines N in "(N payments booked differently)". I counted the payments in AJE 1, which gives 11.

**Ready-made tool.** I downloaded `agent/does-the-loan-tie.html` from raw.githubusercontent.com (200; identical to the checkout). It has no external script, so it works offline (no cdnjs request was made). Run on the same two files, it gives every expected figure, including "1 booked to another account" (`run-readymade.json`).

## 3. The figures

| Expected (article, sample README) | First page (try 1) | Match | Fixed page | Ready-made |
|---|---|---|---|---|
| Top line: "Ford Truck Loan, year ended 12/31/2026: the books are $1,086.73 over the lender at the year end (11 payments booked differently). After the entry in step 4 they agree: $28,234.07 owed." | Identical | Yes | Yes | Yes |
| "13 payments checked: 2 agree, 9 split differently, 1 booked to another account, 1 in transit." | "13 payments checked: 2 agree, 9 split differently, 1 booked all to Truck Expense, 1 in transit." | **No** (wording) | Yes | Yes |
| Step 2: nothing to type | All step 2 boxes empty; the lender balance came from the file | Yes | Yes | Yes |
| Step 3: nothing to decide | 0 undecided; no decision buttons; Needs a look (11) | Yes | Yes | Yes |
| Entry: Dr Ford Truck Loan $1,086.73 | $1,086.73 | Yes | Yes | Yes |
| Cr Interest Expense $118.23 | $118.23 | Yes | Yes | Yes |
| Cr Truck Expense $968.50 | $968.50 | Yes | Yes | Yes |
| Owed per books, adjusted $28,234.07 | $28,234.07 | Yes | Yes | Yes |
| Owed per the lender, adjusted $28,234.07 | $28,234.07 (from $29,035.62, "its file, 12/3/2026") | Yes | Yes | Yes |
| Payments in transit $801.55 | ($801.55) | Yes | Yes | Yes |
| Books over (under) the lender $0.00 | $0.00 | Yes | Yes | Yes |
| Current portion $9,985.73 | $9,985.73 (projected at 6.900%, payment $968.50) | Yes | Yes | Yes |
| Long-term $18,248.34 | $18,248.34 | Yes | Yes | Yes |
| No accrued interest (paid to 1/3/2027) | "none; interest is paid to 1/3/2027" | Yes | Yes | Yes |
| Interest per the lender $2,353.52 | $2,353.52 | Yes | Yes | Yes |
| Interest per books now $2,638.70 | $2,638.70 | Yes | Yes | Yes |
| Interest per books after the entry $2,520.47 | $2,520.47 | Yes | Yes | Yes |
| README: opening $38,304.10 both sides; rate 6.900% from the lender's latest interest | $38,304.10 / $38,304.10; 6.900%, estimated | Yes | Yes | Yes |
| README: questions are August to Truck Expense (a bank rule?) and any other loan | Both | Yes | Yes | Yes |

Small differences that the article and README do not specify: my page labels the payments "split differs" in step 3, where the video and the ready-made tool say "Split differently". My entry is a debit/credit table, where the video shows cards.

## Problems

1. **The prompt's count line leaves out one category and gives no labels.** This is the only mismatch.
   - Where: PROMPT.txt, THE SCREEN, the verdict bullet: `Under it: "N payments checked: 2 agree, 9 split differently, 1 in transit."`
   - What happens: a faithful build words "booked all to X" its own way, and the sample's promised line is not reproduced.
   - Fix: give the full sample line, "2 agree, 9 split differently, 1 booked to another account, 1 in transit". Add one line with the label for each kind ("agree", "split differently", "booked to another account", "booked to another loan", "all to the loan", "all to interest", "amount differs", "paid together", "not in the books", "recorded after year end", "in transit"). Say that a payment in transit counts as "in transit", not by its kind.
2. **The video says to type the lender's balance in step 2. The article and README say there is nothing to type.**
   - Where: video at 0:18 to 0:23 (caption 4 and the frame with "29,035." typed), against article step 6 "What you should see" and sample/README.md step 2.
   - Fix: change caption 4 to "…and, if the lender's file stops before the year end, type the balance from its statement". Or add one article sentence: "The video types it to show the box; with the sample file you don't need to."
3. **"N payments booked differently" is not defined in the prompt.**
   - Where: PROMPT.txt, the "ties after the entry" verdict sentence.
   - What happens: I counted the payments in AJE 1 (11). Another assistant could count the payments that are not "agrees" without the one in transit (10), or count the corrections.
   - Fix: say "N = the number of payments with a share in AJE 1 (plus payments to record)".
4. **The README misdescribes the lender file's date range.**
   - Where: sample/README.md, file table: "from December 2025 to January 4, 2027". The file runs from 10/3/2024 (28 rows).
   - Fix: "from October 2024 to January 4, 2027 (28 rows)".
5. **The built page is a very long reply.** My one-go page was about 91 KB. The article already warns about this ("a free plan may stop partway"), so this is only a note. A reader on a free plan is likely to need "Please send the complete file again".

## Links

| Link | Where | Status |
|---|---|---|
| https://github.com/accountingnonerd/-/tree/main/acquire-to-retire/02-does-the-loan-tie | Post (the only link); PDF | 200 |
| https://github.com/accountingnonerd/-/blob/main/acquire-to-retire/02-does-the-loan-tie/PROMPT.txt | PDF | 200 |
| https://github.com/accountingnonerd/-/blob/main/acquire-to-retire/02-does-the-loan-tie/sample/README.md | PDF | 200 |
| https://github.com/accountingnonerd/-/blob/main/acquire-to-retire/02-does-the-loan-tie/sample/mapleton-general-ledger.xlsx | PDF | 200 |
| https://github.com/accountingnonerd/-/blob/main/acquire-to-retire/02-does-the-loan-tie/sample/mapleton-ford-credit-history.csv | PDF | 200 |
| github.com/accountingnonerd/- (typed, as the article says) | Article text, video end card | 200 |
| https://github.com/accountingnonerd/-/blob/main/acquire-to-retire/02-does-the-loan-tie/agent/does-the-loan-tie.html | Post step 2 (path named, not linked) | 200 |
| raw.githubusercontent.com: PROMPT.txt, sample/README.md, both sample files, agent/does-the-loan-tie.html | What "Copy/Download raw file" fetches | 200 each |
| claude.ai | Article, as text (not a link) | 403 to curl: a Cloudflare bot challenge (`cf-mitigated: challenge`), not the sandbox proxy. It opens normally in a browser. |

The "Copy raw file" and "Download raw file" labels named in the post and article are both present on the logged-out GitHub file page.

## Afterwards (added by the main session)

- Problem 1: PROMPT.txt now gives the full count line ("13 payments checked: 2 agree, 9 split
  differently, 1 booked to another account, 1 in transit."), a label for each kind, and says a payment in
  transit counts as "in transit".
- Problem 2: the article and sample/README.md now say the video types the statement's balance as a
  check, and that it changes nothing because it is the same as the file's.
- Problem 3: PROMPT.txt now defines N: the year's lender payments that do not agree and are not
  decided, in transit included.
- Problem 4: sample/README.md now says the lender's file starts with the first payment in October 2024.
