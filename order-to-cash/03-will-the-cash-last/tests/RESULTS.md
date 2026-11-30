# Results: Order-to-Cash 03, "Will the cash last?"

Version 1.0.0, run with `node run-tests.js` against `agent/will-the-cash-last.html`.

**30 of 30 cases passed; 4,550 of 4,550 individual checks.**

The acceptance test has 30 cases, each three files for an invented business, as of November 30, 2026:
the bank's download (four layouts: amount and balance; newest first with a check-number column; no
heading row; withdrawals and deposits columns), the A/R aging detail and the A/P aging detail
(QuickBooks Online, QuickBooks Desktop or Xero). They are written from a model of the business:
customers who pay on time or late, vendors, payroll every two weeks or twice a month, rent, loans,
insurance, card deposits, financing, and what is still open on the last day. 1 case is clean, 15 have
problems planted in them, and 14 are ugly. Each case checks:
- the status and every message;
- the start, the opening cash, and each of the 13 weeks: every row and the closing cash;
- the low point, the week it runs short or falls below the cushion, and the gap;
- each customer's and vendor's lateness, doubtful invoices and unused credits;
- each recurring item: cadence, amount, dates, whether it is counted, stopped, a customer's, or
  already a bill; payees repeating without a pattern;
- days to collect and to pay (the recent rates), and what would close the gap.

Case 29 is the readers' sample, Mapleton Landscaping (also in `../sample/`). The rules are written out
in `rules.py`; the answer key is worked out from the model with those rules in `make_cases.py`, never
by reading the files back.

## Case by case

| Case | What it is | Type | Checks passed | Run time (ms) | Result |
|---|---|---|---|---|---|
| 01 | A normal quarter ahead: QuickBooks Online agings, a generic bank download; payroll, rent, loan, insurance and card deposits found in the bank | clean | 167/167 | 165 | PASS |
| 02 | Planted: less cash and a big customer running 40 days late: payroll week runs short, with what to chase and what could wait | planted | 169/169 | 137 | PASS |
| 03 | Planted: a customer more than 90 days late: its old invoices are not counted, and the page says how much | planted | 168/168 | 152 | PASS |
| 04 | Same files as 03; the accountant counts the old invoices: they fall in week 1 | planted | 167/167 | 205 | PASS |
| 05 | Planted: an unapplied payment, a credit memo and a vendor credit; a job under Cedar Apartments that pays like Cedar; one $95,000 invoice that is most of the money coming in | planted | 169/169 | 130 | PASS |
| 06 | Planted: December's rent is already a bill in the A/P aging: the rent the bank shows recurring is not counted twice | planted | 168/168 | 111 | PASS |
| 07 | The accountant types how late a customer and a vendor run: 10 days for Cedar Apartments, 15 for Harbor Supply Co; rent went up in November | ugly | 167/167 | 206 | PASS |
| 08 | QuickBooks Desktop agings (no title or date in the cells); the bank's download newest first; November's insurance not yet paid, so it falls in week 1 | ugly | 167/167 | 144 | PASS |
| 09 | Xero's Aged Receivables and Aged Payables Detail; withdrawals and deposits columns; utilities that vary too much to forecast; card deposits moved around Thanksgiving | ugly | 167/167 | 132 | PASS |
| 10 | Typed: $12,650 of checks not yet cleared, a $90,000 cushion, a tax payment and an owner loan: it dips below the cushion | ugly | 168/168 | 240 | PASS |
| 11 | The loan was paid off: the accountant leaves it out; weekly mobile deposits of customer checks (already in the aging); an insurance renewal bill | ugly | 167/167 | 228 | PASS |
| 12 | The A/R aging summary instead of the detail: it has no invoices, so the page stops and says which report to export | ugly | 4/4 | 111 | PASS |
| 13 | The A/P aging dropped in the A/R box and the other way round: the page reads them the right way round and says so | ugly | 168/168 | 168 | PASS |
| 14 | The A/R aging in both boxes: the page stops and asks for the A/P aging | ugly | 4/4 | 114 | PASS |
| 15 | No heading row and no balances in the bank's download: the accountant types the ending balance from the statement | ugly | 168/168 | 191 | PASS |
| 16 | Same files as 15 with no balance typed: the page lays out the weeks but cannot give the cash, and asks for the balance | ugly | 8/8 | 123 | PASS |
| 17 | Only 40 days of bank history: monthly payments cannot be seen recurring, and the page says so | ugly | 168/168 | 122 | PASS |
| 18 | The agings say as of November 16 while the bank runs to November 30: the page warns that they should be the same day | ugly | 168/168 | 119 | PASS |
| 19 | Planted: a $24,000 invoice due in the week cash runs short does not close that week's gap; later receipts do | planted | 169/169 | 217 | PASS |
| 20 | Payroll on the 15th and the last day (moved to Friday before a weekend): found twice a month; an Amex autopay that varies (forecast monthly); two equipment finance payments with no pattern, listed | planted | 168/168 | 111 | PASS |
| 21 | Payroll went up 15% in October and there was one bonus run: still found every two weeks, at the new amount; the bonus is left aside | planted | 167/167 | 121 | PASS |
| 22 | Planted: a weekly equipment rental that ended in October: it seems to have stopped, so it is not forecast (and never piles up in week 1) | planted | 168/168 | 117 | PASS |
| 23 | Planted: line of credit advances, transfers from savings and a weekly sweep to savings: financing, listed but not forecast | planted | 168/168 | 125 | PASS |
| 24 | Planted: a hospital that pays by ACH every month: its deposits recur in the bank, but its open invoices are already counted, so the deposits are left out | planted | 168/168 | 139 | PASS |
| 25 | Planted: an American Express bill and an SBA loan bill in the A/P aging, while the bank shows "AMEX EPAYMENT" and "SBA LOAN PMT": counted once | planted | 168/168 | 118 | PASS |
| 26 | Planted: a $480 disputed invoice 85 days old does not make a customer who pays on time late; an invoice over 90 days and an unapplied payment of the same amount cancel out | planted | 167/167 | 132 | PASS |
| 27 | Planted: the account is already overdrawn: the page says short now, not in some later week | planted | 169/169 | 118 | PASS |
| 28 | Same files as 22: the accountant ticks the rental back, types deposits in transit, checks not cleared, a cushion, and weekly new sales and purchases | ugly | 168/168 | 306 | PASS |
| 29 | The readers' sample: Mapleton Landscaping going into winter, with a $25,000 cushion and the January estimated tax typed | planted | 170/170 | 252 | PASS |
| 30 | No payroll in the bank's history (paid from another account): the page says no payroll was found, so the forecast is not trusted blindly | ugly | 168/168 | 139 | PASS |

## What changed the tool

### The accounting review
A separate AI session, told to act as a skeptical CPA who prepares 13-week cash forecasts, read the
source and the rules and ran 7 file sets of its own. The first version would have misled an owner:
- **No new sales.** It ran only on today's agings, so receipts fell to zero after a few weeks while
  payroll went on, and "spending more than it brings in" was mostly that. Now new sales and new
  purchases continue at the bank's recent rate, starting when today's invoices and bills are mostly
  collected and paid; the accountant can type her own weekly amounts (cases 01 to 28).
- **Payroll could vanish.** Payroll on the 15th and the last day fitted no pattern, and a raise or one
  bonus run dropped the whole payroll. Now there is a twice-a-month pattern, the pattern is found
  back from the latest payment with one-offs set aside, amounts are judged on the last three, and the
  page says when no payroll was found (cases 20, 21 and 30).
- **Stopped items piled into week 1.** A rental that ended in October put eight missed payments in
  week 1. Now an item more than one and a half cycles old is left out unless ticked, and only one
  catch-up payment ever goes in week 1 (cases 22 and 28).
- **Borrowing counted as income.** Line of credit advances and transfers from savings were forecast
  as receipts. Now financing and transfers are listed and never forecast (case 23).
- **Counted twice.** A customer paying by monthly ACH was forecast both from its invoices and as a
  recurring deposit; "AMEX EPAYMENT" did not match a bill from American Express. Now recurring
  deposits from customers in the aging are left out, and bills match by name, by a short list of
  aliases, or by amount and date (cases 24 and 25).
- **Overdrawn now** read as "runs out in week 8". Now it says short now (case 27).
- **One small invoice set a customer's lateness.** Now lateness is the amount-weighted median days
  past due of overdue invoices, small ones aside, and older invoices come in later (case 26). Credits
  are set against invoices over 90 days first (case 26). The aging-date warning is tighter, deposits in
  transit and other money the owner can use can be typed, and one customer that is most of the money
  coming in is flagged (case 05).

### The first-time-user review
A separate session played a staff accountant with no instructions, working from the screen. It
reached the same two blockers (overdrawn not said; no new sales) and also found: the headline did not
answer "will we make payroll"; three different apply buttons; a step ticked by the wrong button;
dates in 3d rejected without saying which line; typed items missing from the assumptions; the table
cut off at week 9 on a laptop and unreadable on a phone; a wrong file accepted with a tick. Now the
headline names the payroll that cannot be paid; there is one "Update forecast" button; each box says
what file it got; 3d says which line is wrong and accepts dates without a year; the table keeps its
labels in view and a phone gets a week-by-week list; the printout is a landscape page for the owner.

### Broken copies
25 copies of the first version were made, each with one rule broken; 8 got past the first tests (a
holiday gap in weekly deposits, amount tolerance, a rent increase, a payment due before the start,
the overlap window, a receipt in the crunch week, generic deposits, sub-customers). Test data was added
for each. After the reviews, 22 more copies of the second version were made; 2 got past (the
twice-a-month minimum and the name aliases) and data was added. All 47 are caught.

## How long it takes
By hand, a first 13-week forecast takes about 2 to 2.5 hours, and an hour a week to roll forward (see
`MANUAL-BASELINE.md`; estimates, not measurements). The page builds it in under a second for every
case above. What it leaves to the accountant: how late each customer will really pay, what has
stopped or changed, and what else the owner knows about.
