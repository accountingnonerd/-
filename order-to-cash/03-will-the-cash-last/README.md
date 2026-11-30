# Order-to-Cash, episode 03: Will the cash last?

Version 1.0.0. Series 2, Agent 2. Part of [Order-to-Cash](../README.md), which holds the Stage 1
evidence and the value test this tool had to pass.

## The problem

When cash is tight, the owner asks the accountant one question: will we make payroll? Answering it
means a 13-week cash forecast. The pieces are all in the books: what customers owe, what the client
owes, and the bank's history of payroll, rent and loan payments. Nothing puts them on one weekly
calendar, with each customer paying as late as it really pays. So the forecast gets built by hand in
a spreadsheet, or not at all.

## What it does

You give it three files, all as of the same day: the bank's download for the last three months or
more, the A/R aging detail and the A/P aging detail (Excel or CSV, from QuickBooks Online, QuickBooks
Desktop or Xero). It works in four steps, and each screen says which step you are on and what is yours
to do:

1. **Give the three files.** Each box says what it got. The page checks that the bank's download adds
   up, and reads the agings the right way round if they are swapped.
2. **Check what was read** (you check): today's balance, checks not yet cleared, deposits not yet in
   the bank, and the cushion the owner wants to keep.
3. **Decide the timing** (you decide):
   - each customer's invoices in the week it is likely to pay, from how late it is running now; you can
     type another number of days; invoices more than 90 days past due are left out unless you tick
     them;
   - each vendor's bills, the same way;
   - what recurs in the bank's history (payroll, payroll taxes, rent, loan payments, insurance, card
     deposits), with anything that seems to have stopped, deposits from customers already counted,
     and transfers or borrowing left out;
   - anything else you know about: estimated taxes, a loan, a big purchase;
   - new sales and purchases at the recent rate, or your own weekly amounts.
4. **Print the forecast** (built from your choices): the 13 weeks as a chart and a table, the low
   point, what would close a gap (invoices to collect sooner, bills that could wait), the questions
   for the owner, and every assumption.

The files are read on your computer. Nothing is uploaded, stored or sent.

## Watch it first

[`video/tutorial.mp4`](video/tutorial.mp4): under a minute, the tool on the sample client from the
three files to the forecast, and where to get it. Captions are in
[`video/tutorial.srt`](video/tutorial.srt).

## Use it

Download [`agent/will-the-cash-last.html`](agent/will-the-cash-last.html) (on GitHub: open it, then
"Download raw file") and double-click it. It works in any browser, with no installation and no
internet. Try it first with the made-up client in [`sample/`](sample/), which also says what you should
see.

## Build it yourself

The whole tool comes from one prompt, [`PROMPT.txt`](PROMPT.txt). You can paste it into an AI
assistant and get your own copy, then check it against the sample.

**What you need:** a computer with a browser and an internet connection (the page you build loads its
spreadsheet reader from cdnjs.cloudflare.com each time it opens; the ready-made tool in `agent/` works
offline), and an AI chat assistant that can write a long piece of code in one reply, such as Claude at
claude.ai. The reply is long, so a free plan may hit its limit partway; a paid plan is safer. About 15
minutes, most of it waiting. The prompt was checked by having a fresh Claude session rebuild the tool
from it and run it against the tests (see `rebuild-check/`).

1. Open [`PROMPT.txt`](PROMPT.txt) on GitHub and press the **Copy raw file** button (the two squares
   next to "Raw", at the top right of the file). The prompt is about 31,000 characters; some
   assistants show a paste that long as an attached file. That is normal.
2. Start a new chat in your AI assistant, paste the prompt, and send it.
3. Wait for the reply: one long block of code. If the assistant offers the file as a download, or
   shows it in a side panel with a download or copy button, use that. If the reply stops partway,
   write: "Please send the complete file again in one code block."
4. If there is no download: copy the whole code block into a plain-text editor and save it as
   `will-the-cash-last.html`. On Windows, use Notepad, and set "Save as type" to "All files", or it
   saves as .html.txt. On a Mac, use TextEdit: choose Format, then Make Plain Text, and when it asks,
   choose "Use .html".
5. Double-click the file. It opens in your browser with the title "Will the cash last?" and three
   boxes to drop files in.
6. Download the three files in [`sample/`](sample/) and drop each in its box: the bank download, then
   the A/R aging, then the A/P aging. Follow the steps on the screen, then compare with
   [`sample/README.md`](sample/README.md).

**If it does not work:**
- *A blank page or half a page:* the code was cut off. Ask for the complete file again.
- *Nothing happens when you drop a file:* the page could not load its spreadsheet reader. Check the
  internet connection or the firewall, or use the ready-made file in `agent/`.
- *A box forgets what you typed:* tell the assistant exactly that, and ask it to keep what you type
  and apply it only when you press "Update forecast".
- *Different numbers from the sample:* tell the assistant what you expected, quoting the line from
  `sample/README.md`, and ask it to fix the file so it follows the prompt exactly.
- *Still stuck:* use the ready-made file in `agent/`. It is the same tool, tested.

## Limits

It does not:
- know the future. New sales and purchases are assumed to continue at the last few months' rate,
  with no seasons; type your own weekly amounts when the owner expects a change;
- see accounts other than the one in the bank's download, or a line of credit, unless you type them;
- know about payments that are not in the bank's history or the agings (estimated taxes, sales tax,
  annual insurance, a balloon payment): add them in 3d;
- forecast by invoice what is disputed or held back (retainage): type that customer's days late, or
  leave its old invoices unticked;
- line weeks up with a payday or a Friday; type a start date if you want weeks to end on a Friday;
- read a layout it has not seen. The layouts were built from the banks' and the products' published
  formats, not from real client exports.

## What is in this folder

| Path | What it is |
|---|---|
| `agent/will-the-cash-last.html` | The tool. One file, works offline. |
| `agent/will-the-cash-last.src.html` | The readable source; it loads its spreadsheet reader from a CDN. |
| `agent/build.py` | Pastes the spreadsheet reader into the source to make the offline file. |
| `PROMPT.txt` | The prompt that rebuilds the tool. The master copy. |
| `sample/` | An invented client: the bank download, both agings, and what you should see. |
| `video/` | The tutorial video, its captions and the storyboard it is made from (`tools/video/`). |
| `tests/cases/` | The test files, all invented businesses. |
| `tests/rules.py` | The rules, written out, and the model that applies them. |
| `tests/make_cases.py` | Builds the test files from a model of a business and works out the answer key with `rules.py`. |
| `tests/answer-key.json` | The answer key. |
| `tests/run-tests.js` | Runs any build of the tool against the key in a real browser. |
| `tests/RESULTS.md` | Results case by case, what the reviews changed, and the broken copies the tests caught. |
| `tests/MANUAL-BASELINE.md` | The same work by hand, with estimated minutes. |
| `ACCOUNTANT-TEST-SCRIPT.md` | A 25-minute script for testing with a real accountant. |
| `rebuild-check/` | A build made from the prompt by a fresh AI session, and its test results. |

## Run the tests

```bash
cd tools && npm install
```

```bash
cd order-to-cash/03-will-the-cash-last/tests && node run-tests.js
```

## Third-party code

The offline file contains [SheetJS](https://sheetjs.com) Community Edition 0.18.5 (Apache License
2.0), used to read Excel and CSV files.
