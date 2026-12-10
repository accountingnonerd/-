# The series

Each series is five agents, one for each of the five accounting processes below. Each agent
is one tool for one step of its process, plus one article, built one at a time through the
full cycle (evidence, acceptance test, build, proof, repository, rebuild prompt, article).
Series 1 takes the most painful step of each process; later series take the next ones.

| Series 1 | Process | Agent | Status |
|---|---|---|---|
| Agent 1 | Procure-to-Pay | Who gets a 1099? | published 2026-11-11 |
| Agent 2 | Hire-to-Retire | Do the 941s match the W-3? | published 2026-11-12 |
| Agent 3 | Record-to-Report | Did last year change? | published 2026-11-13 |
| Agent 4 | Order-to-Cash | What's really collectible? (receivables and collections) | published 2026-11-16 (Does the 1099-K tie? built and parked) |
| Agent 5 | Acquire-to-Retire | What goes on the asset schedule? (fixed assets, year end) | published 2026-11-25 (regular post with the article as a PDF; the LinkedIn article and newsletter kit is kept for later) |

The folders in this repository are organized by process, so later series' agents for the
same process sit beside Series 1's.

## Series 2 (started 2026-11-28)

Series 2 takes the next common, monthly problem in each process, from the roadmap below. Each agent
now ships the standard set by Series 1, Agent 5: the tool, the prompt that rebuilds it
(`PROMPT.txt`), an invented sample client with the result you should see, and two checks by fresh
AI sessions, one rebuilding from the prompt and one following the post as a non-technical reader.
The screens follow the four-step pattern: each step says where you are, what it is for, and
whether the page or you acts.

From 2026-11-30 each agent also ships a 30 to 60 second tutorial video (`video/tutorial.mp4`), made
with `tools/video/` from a storyboard: the real tool on the sample client, one idea per scene, narration
with on-screen captions, and an end card that says how to get the tool and where the prompt is. Readers
had said they could not see how the tools work or where to find the prompt. See `tools/video/README.md`.
From 2026-12-10 the video's first frame is the title card with the question the tool answers, shown
fully from frame 0: LinkedIn uses that frame as the cover in the feed. Check it before posting.

| Series 2 | Process | Agent | Status |
|---|---|---|---|
| Agent 1 | Record-to-Report | [Bank reconciliation](record-to-report/02-why-wont-the-bank-rec-tie/) | published 2026-11-28 ([post](https://www.linkedin.com/feed/update/urn:li:ugcPost:7532513131529674752)) |
| Agent 2 | Order-to-Cash and Procure-to-Pay | [13-week cash flow](order-to-cash/03-will-the-cash-last/) from the bank and the AR and AP agings | published 2026-11-30 ([post](https://www.linkedin.com/feed/update/urn:li:ugcPost:7533271500846600193)) |
| Agent 3 | Acquire-to-Retire (financing) | [Loan tied to the lender](acquire-to-retire/02-does-the-loan-tie/) | published 2026-12-09 ([post](https://www.linkedin.com/feed/update/urn:li:ugcPost:7536519349084368896)) |
| Agent 4 | Hire-to-Retire | Payroll tied to the general ledger | to be chosen in Stage 1 |
| Agent 5 | to be chosen | Leases, or the next common problem readers ask for | to be chosen in Stage 1 |

The order can change when a Stage 1 finds a candidate fails the value test.

## Common problems first (set 2026-11-15)

Each agent solves a problem that most small-firm accountants meet every month in the core work,
not a niche corner. The roadmap, from the account owner's list:

| Area | Process | Example tool |
|---|---|---|
| Receivables and collections | Order-to-Cash | AR aging review: collections worklist, clean-up, allowance |
| Cash in and out through AR and AP | Order-to-Cash and Procure-to-Pay | 13-week cash flow forecast from the AR and AP agings |
| Bank reconciliation | Record-to-Report | bank rec matcher with stale-item cleanup |
| Fixed assets (PPE register) | Acquire-to-Retire | register and depreciation roll-forward tied to the trial balance |
| Debt | Acquire-to-Retire and financing | loan schedule: interest and principal tied to the lender statement |
| Leases | Acquire-to-Retire and financing | lease schedule |

A narrower tool that is built and tested but fails this test is parked, not deleted (see README).

## The idea behind every tool: work between the apps, not instead of them

Accountants already have their tools. The [2026 Intuit QuickBooks Accountant Technology Survey](https://www.cpapracticeadvisor.com/2026/07/02/the-2026-accountant-technology-survey-turning-data-revelations-into-a-firm-of-the-future/185807/)
(725 US accounting and bookkeeping professionals) found:
- the average firm runs on about 10 apps, and one in three uses 11 or more;
- only 41% say their tools are fully integrated;
- accountants lose an average of five hours a week "moving, re-entering, or reconciling
  data across disconnected systems";
- 30% name manual data cleanup as the main thing keeping them from advisory work.

So a tool in this series never replaces the ledger, the tax software or the practice
manager. It takes an export she can already produce, does the checking or bridging she
now does by hand, and returns something that goes straight back into what she already
uses: a workpaper for the file, a journal entry her software imports, or a list of
questions for the client.

## The value test

Every candidate must pass these five questions before anything is built. The answers go
in the episode's README.

1. **What does she already use for this step?** Name the software and what it does.
2. **What does it leave her to do by hand?** With evidence: practitioners' own words,
   the vendor's own help pages, or the primary documents.
3. **Can the tool start from an export she already has?** No new subscription, login or
   setup. One file in.
4. **Does the result go somewhere she already works?** A workpaper, an importable
   entry, or a client request.
5. **If her software is set up perfectly, is there still something left?** Say plainly
   what. If nothing, drop the idea.

## The five processes

The order is the release order. Each series starts in the season when its work peaks.

| No. | Process | What the accountant does for clients | Starts | Why then |
|---|---|---|---|---|
| 1 | [Procure-to-Pay](procure-to-pay/) | vendors, bills, payments, vendor statements, 1099s | Dec 2026 | 1099s are due February 1, 2027 |
| 2 | [Hire-to-Retire (payroll)](hire-to-retire/) | payroll runs, tax deposits, 941s, W-2s, payroll on the books | Jan 2027 | W-2s and the fourth-quarter 941 |
| 3 | Record-to-Report (close) | bank recs, accruals, review, financial statements | Feb 2027 | year-end close before tax returns |
| 4 | Order-to-Cash | invoices, customer payments, card and platform payouts, receivables, sales tax | Mar 2027 | year-end receivables and sales tax |
| 5 | Acquire-to-Retire (fixed assets) | purchases, capitalize or expense, depreciation, disposals | Apr 2027 | the depreciation schedule on the return |

### 1. Procure-to-Pay
- **She already has:** bills and payments in QuickBooks or Xero, bank feeds, a receipt
  app such as Dext or Hubdoc, the software's own 1099 report, and a filing service
  such as Track1099.
- **Left by hand:** deciding who gets a 1099 when the software's report only counts
  vendors someone flagged; matching a vendor's statement to the client's payables; at
  year end, finding January bills that belong to December.
- **Episodes:**
  - 01 [Who gets a 1099?](procure-to-pay/01-who-gets-a-1099/), built, version 1.1.0;
  - candidate: vendor statement against the payables ledger;
  - candidate: bills paid after year end that belong to the old year.

### 2. Hire-to-Retire (payroll)
- **She already has:** a payroll provider (Gusto, ADP, Paychex or the ledger's own
  payroll) that files the returns.
- **Left by hand:** proving the books agree with what the provider filed, above all when
  the client switched providers mid-year or booked payroll by hand.
- **Episodes:**
  - 01 [Do the 941s match the W-3?](hire-to-retire/01-do-the-941s-match-the-w3/), built, version 1.0.0;
  - candidate: W-2 review before filing (wage base, box 12 codes, 2% shareholder health insurance);
  - candidate: the payroll provider's annual report against the general ledger.

### 3. Record-to-Report (close)
- **She already has:** bank reconciliation in the ledger, a close checklist in her
  practice manager. Flux-analysis software exists but is sold to larger finance teams.
- **Left by hand:** explaining month-over-month swings and turning them into questions
  for the client; noticing that last year's closed books were changed after the return
  was filed; chasing reconciling items that have sat for months.
- **Episodes:**
  - 01 [Did last year change?](record-to-report/01-did-last-year-change/), built, version 1.0.0;
  - candidate: month-over-month changes with client questions (small-firm review tools
    such as Xenett and Keeper already do this inside QuickBooks Online and Xero);
  - candidate: stale reconciling items.

### 4. Order-to-Cash
- **She already has:** invoicing in the ledger, Stripe, Square or Shopify dashboards, and
  for some clients a sync app.
- **Left by hand:** turning a payout that is net of fees and refunds into gross sales,
  fees and refunds that tie to the bank deposit, for clients with no sync app;
  reviewing old receivables.
- **Episodes:**
  - 01 [Does the 1099-K tie?](order-to-cash/01-does-the-1099k-tie/), built, version 1.0.0 (its year-end entry also covers the payout gross-up);
  - candidate: a receivables aging review with a memo for the file;
  - candidate: Shopify, Venmo and marketplace exports for the 1099-K reconciliation.

### 5. Acquire-to-Retire (fixed assets)
- **She already has:** the depreciation module in her tax software, or an Excel schedule.
- **Left by hand:** finding equipment and improvements expensed as repairs or supplies;
  tying the asset schedule to the trial balance.
- **Candidates:**
  - a general ledger sweep for items that may need to be capitalized;
  - the fixed asset roll-forward against the trial balance.

The candidates above have not yet been through Stage 1. Each will be tested against the
evidence and the value test before it is chosen. A candidate that fails is recorded in
`BACKLOG.md` with the reason.

## Work that does not belong to one of the five

Individual tax work, such as summarizing a client's brokerage 1099s, starts from documents
outside the five processes. It is parked in `BACKLOG.md` and may become its own short
series.
