# Acquire-to-Retire, episode 02: Does the loan tie to the lender?

Version 2.0.0. Series 2, Agent 3. Part of [Acquire-to-Retire](../README.md), which holds the
Stage 1 evidence and the value test this tool had to pass.

## The problem

At year end the loan on the balance sheet has to agree with what the lender says is owed. It often
doesn't, because of how the payments were booked. A bank rule or a memorized transaction keeps
January's split between principal and interest all year, so interest is overstated and the loan is
paid down too slowly. One payment lands in Truck Expense. One is entered twice, one is missing, one
is in transit at December 31. Finding them means lining up a year of payments against the lender's
history, one by one. Then come the correcting entry, the current portion and the accrued interest.

## What it does

You give it the client's general ledger for the year (Excel or CSV, from QuickBooks Online,
QuickBooks Desktop or Xero) and the lender's file for the loan (the payment history from the
lender's website, or the amortization schedule from the loan papers). No file? You type the loan's
terms. It works in four steps, and each screen says which step you are on and what is yours to do:

1. **Give the two files.** The page reads both and checks that the ledger adds up to its own totals.
   Put them in the wrong boxes and it swaps them back.
2. **Check what was read** (you check). It shows the loan account (picked by matching the lender's
   payments when the ledger has several loans), the year, the opening balances on both sides, and
   the rate. You type the balance and interest from the lender's year-end statement, and the
   maturity date if you have it.
3. **Decide what was found** (you decide). Every lender payment of the year sits beside the books'
   entry: agrees, split differently, booked to another account, all to the loan, all to interest, a
   different amount, paid with one check, in transit, recorded after the year end, or not in the
   books. Nothing missing is recorded until you decide. Returned (NSF) payments, fees, escrow
   activity and advances are set aside.
4. **Print the reconciliation** (built from your choices). It gives the proof against the lender with
   every difference itemised, interest paid against the books, the correcting entry with each
   payment's share, the current and long-term portions, the accrued interest, and the questions for
   the client. It is marked DRAFT until step 2 is checked and nothing is left to decide.

The files are read on your computer. Nothing is uploaded, stored or sent.

## Use it

Download [`agent/does-the-loan-tie.html`](agent/does-the-loan-tie.html) (on GitHub: open it, then
"Download raw file") and double-click it. It works in any browser, with no installation and no
internet. Try it first with the made-up client in [`sample/`](sample/), which also says what you
should see.

## Build it yourself

The whole tool comes from one prompt, [`PROMPT.txt`](PROMPT.txt). You can paste it into an AI
assistant and get your own copy, then check it against the sample.

**What you need:** a computer with a browser and an internet connection (the page you build loads
its spreadsheet reader from cdnjs.cloudflare.com each time it opens; the ready-made tool in `agent/`
works offline), and an AI chat assistant that can write a long piece of code in one reply, such as
Claude at claude.ai. The reply is long, so a free plan may hit its limit partway; a paid plan is
safer. About 15 minutes, most of it waiting. The prompt was checked by having fresh Claude sessions
rebuild the tool from it and run it against the tests and the sample.

1. Open [`PROMPT.txt`](PROMPT.txt) on GitHub and press the **Copy raw file** button (the two
   squares at the top right of the file). Copying it from the page itself can change quotes and
   line breaks.
2. Start a new chat in your AI assistant, paste the prompt, and send it.
3. Wait for the reply: one long block of code, around 1,000 lines or more. If the assistant offers
   the file as a download, or shows it in a side panel with a download or copy button, use that. If
   the reply stops partway, write: "Please send the complete file again in one code block."
4. If there is no download: copy the whole code block into a plain-text editor and save it as
   `does-the-loan-tie.html`. On Windows, use Notepad, and set "Save as type" to "All files", or it
   saves as .html.txt. On a Mac, use TextEdit: choose Format, then Make Plain Text, and when it asks,
   choose "Use .html".
5. Double-click the file. It opens in your browser with the title "Does the loan tie to the lender?"
   and two boxes for files.
6. Download the two files in [`sample/`](sample/), drop the ledger in the first box and the lender's
   history in the second. Follow the steps on the screen, then compare with
   [`sample/README.md`](sample/README.md).

**If it does not work:**
- *A blank page or half a page:* the code was cut off. Ask for the complete file again.
- *Nothing happens when you drop a file:* the page could not load its spreadsheet reader. Check the
  internet connection or the firewall, or use the ready-made file in `agent/`.
- *A figure you typed in step 2 is ignored:* tell the assistant exactly that, and ask it to use each
  box when you leave it, and to apply any typed boxes when you press "This is right".
- *Different numbers from the sample:* tell the assistant what you expected, quoting the line from
  `sample/README.md`, and ask it to fix the file so it follows the prompt exactly.
- *Still stuck:* use the ready-made file in `agent/`. It is the same tool, tested.

## Limits

It does not:
- read a PDF statement. Download the history as CSV or Excel, or type the year-end balance and
  interest from the statement;
- reconcile more than one loan at a time. Run it once per loan;
- know the loan agreement. The current portion is projected from the payments unless you type the
  maturity date; a balloon, a demand note or a covenant breach is yours to classify;
- work out interest expense on the accrual basis. It compares interest paid in the year, and gives
  the accrual at the year end for you to post;
- follow a lender's actual/365 day count. Accrued interest is 30/360, or a share of the next
  payment's interest when the file has it;
- correct a payment entered for a different amount, or one booked to another loan. Those need the
  bank and the client: they are listed with a question;
- read a layout it has not seen. The layouts were built from the products' published report layouts
  and lenders' downloads, not from real client exports.

## What is in this folder

| Path | What it is |
|---|---|
| `agent/does-the-loan-tie.html` | The tool. One file, works offline. |
| `agent/does-the-loan-tie.src.html` | The readable source; it loads its spreadsheet reader from a CDN. |
| `agent/build.py` | Pastes the spreadsheet reader into the source to make the offline file. |
| `PROMPT.txt` | The prompt that rebuilds the tool. The master copy. |
| `sample/` | An invented client: the ledger, the lender's history, and what you should see. |
| `tests/cases/` | 35 test cases, all invented businesses and loans. |
| `tests/rules.py` | The rules, written out; the answer key is worked out with them. |
| `tests/make_cases.py` | Builds the test files from a model of each loan and works out the answer key. |
| `tests/answer-key.json` | The answer key. |
| `tests/run-tests.js` | Runs any build of the tool against the key in a real browser. |
| `tests/RESULTS.md` | Results case by case, what the reviews changed, and the broken copies the tests caught. |
| `tests/MANUAL-BASELINE.md` | The same work by hand, with estimated minutes. |
| `ACCOUNTANT-TEST-SCRIPT.md` | A 25-minute script for testing with a real accountant. |
| `rebuild-check/` | Builds made from the prompt by fresh AI sessions, and their test results. |
| `article/` | The LinkedIn post, the article and the tutorial video. |

## Run the tests

```bash
cd tools && npm install
```

```bash
cd acquire-to-retire/02-does-the-loan-tie/tests && node run-tests.js
```

To rebuild the cases and the key: `python3 make_cases.py` (needs openpyxl).

## Third-party code

The offline file contains [SheetJS](https://sheetjs.com) Community Edition 0.18.5 (Apache License
2.0), used to read Excel and CSV files.
