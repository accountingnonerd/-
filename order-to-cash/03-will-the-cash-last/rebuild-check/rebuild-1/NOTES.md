# Rebuild check 1: "Will the cash last?" built from PROMPT-as-given.txt alone

I built `will-the-cash-last.html` from the specification only. I did not open the agent folder, the answer key, the case files, make_cases.py, rules.py, sample-expected.json or the sample README. I did read `tests/run-tests.js`, which the rules allow, to see how the harness drives the page. Before the first test run I loaded the three sample input files once in a throwaway Playwright script, only to check that the page ran without errors. I deleted that script and did not tune any numbers against it.

## Scores

| Run | Cases | Checks |
|---|---|---|
| First run (`first-run.txt`) | **28 / 30** | **4519 / 4550** |
| Second run, after one round of fixes (`second-run.txt` = `final-run.txt`) | **30 / 30** | **4550 / 4550** |

`RESULTS.md` is the final run with `--md`. One round of fixes was enough; I did not need the second.

## First-run failures and fixes

### 1. Case 15: NEED_BALANCES still raised after the balance was typed (1 check)

`x raises nothing else: expected "none", got "NEED_BALANCES"`

What the spec says:
> - NEED_BALANCES (care): the download has no balances; type the ending balance in step 2.

> MESSAGES (code, level), only when they apply.

My build raised the message whenever the file had no ending balance. I treated it as a fact about the download, like SHORT_HISTORY. The spec expects it to go away once the accountant types the balance: the message is an instruction, and once it has been followed it no longer "applies". **Fix:** raise it only when the file has no ending balance and none has been typed.

Cause: the spec is **unclear**, and I also read it narrowly. The words "the download has no balances" stay true after typing, so the line reads like a property of the file. Nothing says the message is cleared by typing.

### 2. Case 28: typed weekly new sales and purchases (30 checks, all knock-on effects of one rule)

`x week 1 newIn: expected 9000, got 0`, `x week 1 newOut: expected -6500, got 0`, then net, closing, low and the later weeks.

What the spec says (rule 7):
> Days to collect = what the counted A/R comes to / the daily rate in (rounded, at most 90); new sales are collected from the start + that many days, at the daily rate (each week gets round(total in x days counted / history days)). The same for new purchases and the counted A/P. The accountant can type a weekly amount for either (0 leaves it out).

and 3e:
> boxes id="new-in" and id="new-out" (weekly amounts; empty = the recent rate; 0 = leave out)

I applied the typed weekly amount through the same days-to-collect lag: round(weekly x days counted / 7). The 3e text, "the weekly amounts and from how many days out", made me think the lag stayed. The intended rule is simpler: a typed weekly amount goes into every week in full, from week 1. **Fix:** a typed amount is used as is in every week.

Cause: the spec is **unclear or incomplete**. The sentence about the typed amount comes right after the lag rule, and nothing says whether the lag still applies. Honestly, re-reading the spec, "a weekly amount" leans toward "every week", but the test output is what settled it.

## Judgment calls that passed (luck or untested; the spec does not settle them)

These did not fail, but I had to guess each one. A different builder could guess the other way, so each is a gap in the spec.

1. **"owner or capital contribution (whole words)"**: is it "owner" alone, or "owner contribution"? I used "owner contribution" and "capital contribution".
2. **The 10% rule**: "invoices under 10% of what the customer owes in all". Is that the net of all items (credits included) or the gross of the invoices? I used the net.
3. **Dates already past at the start count once, in week 1**: which date does the report list? The first missed date, the last one, or the start? I used the start date. It also feeds the bills check, through "within 10 days".
4. **Twice a month**: is "every line within 4 days before the 15th or the month's last day" a filter while building the chain, or a test on the finished chain? I used it as a filter while building the chain, and the latest line must also pass.
5. **Cadence order**: "Cadences, tried in this order": take the first cadence whose chain is long enough, or the first that also passes the amount test? I used the first that passes both.
6. **"1.5 cadences"** for twice a month and monthly: 15 or 15.2 days, 30 or 30.4 or 31 days? With whole days, 30 and 30.4 give the same result, but 31 would not.
7. **Already in the bills**:
   - Which date of the bill: its expected date, or the date it falls on after the week-1 floor? I used the floored date.
   - Which bill wins when several match? I preferred a name match, then the nearest date, then the nearest amount.
   - Do items that are left out also use up bills? I ran the check on every money-out item, in id order.
8. **Customer deposits**: does "a name that shares a word with a customer" compare the key or the full description? Against all customers, or only those with counted invoices? I used the key's words against all customers in the A/R aging.
9. **STOPPED / CUSTOMER_DEPOSITS when the item is ticked back**: is the message raised when the item is flagged, or only while it is actually left out? I raised it whenever the item is flagged. Case 28 ticks one back and passed, so this guess was right, but the spec says "recurring items left out".
10. **Signs that are not stated**: wait/payments `amount` (I used positive bill amounts), `unusedCredit` (positive), `gap` when there is no crunch week (I used 0; the harness needs a number, so null would fail).
11. **Collect sooner**: may receipts expected after week 13 be listed, and what is their `week`? I included them with their raw week number (14 or more).
12. **"Repeating, not forecast"**: "groups with 2 lines or more, each $1,000 or more". Every line of the group, or only the lines over $1,000? I required every line. The order of the list is not given; I sorted by key.
13. **Bank ending balance without a balance column**: if a beginning balance is known, is the ending beginning + lines ("the running total at the end")? I did that. The spec only describes the running total for files with balances.
14. **"Payroll taxes (...)", "Insurance (...)" labels and crunchPayroll**: the spec gives no trigger words for "payroll taxes" or "insurance", and does not say which recurring items count as "payroll tax" when they are added to the crunch-week payroll. I guessed (eftps/irs/tax; insur/geico/...).
15. **Several bad files at once**: which NOT_RECOGNIZED message wins, and should `__report` be set before all three files are in? I used box order (bank, A/R, A/P) and set the report as soon as one file is refused.
16. **The statement end date** ("as of" on the ending-balance row) is read, but the spec never says what it is used for.
17. **Report fields with no meaning given**: `open`, `oldest`, `overdue`, `estimated` vs `typed`, `shortNow` when the cash is unknown, and the `message` field on NOT_RECOGNIZED.

## Requirements the harness needs that the spec does not state

- **Ticking a checkbox must not replace that checkbox in the page.** Playwright's `check()` reads the element's state again after clicking. If the step 3 tables were simply redrawn, the check could fail with "element not attached". The spec says "moving between boxes must not redraw the page", but nothing about ticks. I patched the table cells in place.
- **There must be exactly one `button#apply`, and every action must change `window.__report`** (the harness waits for a change). The spec covers both indirectly.
- **The `#problem` element must not be visible in cases that are not stopped.** The spec covers this by saying the start screen is replaced.

## Defects in the text of the spec itself

- The forecast section has leftover internal wording: *"The rules of "Will the cash last?" (version 2, after the accounting review), written out. make_cases.py uses forecast() to work out the answer key from the model's own records (never by reading the test files back). Money is whole cents; dates are datetime.date."* This talks about the test generator and Python types. It means nothing to someone building the page and should be cut.
- "If the title lines say ... it is a report from the books, not the bank's download (see the forecast's first step)": no "first step" of the forecast deals with this. The reference points nowhere.
- The "details" rule in the bank headings ("if it is "details" and there is also "description", use "description"") can never fire, because "description" comes first in the list. It only matters if "first" means column order, which the spec does not say.

## Suggestions to improve the specification

1. Say for each message whether typing in step 2 clears it. For example: "NEED_BALANCES: the file has no ending balance and none has been typed."
2. In rule 7, say plainly: "A typed weekly amount goes into every week, from week 1, with no lag."
3. Say which date a past-due recurring date gets in `dates` (for example, "listed as the start date").
4. State every sign convention in the report: payments/wait `amount`, `unusedCredit`, and `gap` (and give its value when there is no crunch week).
5. Define "what the customer owes in all" (net of credits or not), and write "owner contribution" if that is what is meant.
6. For the bills check, give the bill's date (expected or floored), the tie-break between several matching bills, and whether items that are left out still use up bills.
7. Give the cadence lengths in days used for "1.5 cadences".
8. For twice a month, say whether the day-of-month condition filters the lines while the chain is built, or tests the finished chain.
9. Say whether "tried in this order" means the first cadence long enough, or the first that also passes the amount test.
10. Give trigger words for every label kind (Payroll taxes, Insurance) and define "payroll tax" for crunchPayroll.
11. Say whether "Collect sooner" includes receipts after week 13, and what `week` they report.
12. Give the order of the `repeating` list, and say whether "each $1,000 or more" applies to every line of the group.
13. Say whether STOPPED/CUSTOMER_DEPOSITS follow the flag or the actual left-out state.
14. Add one sentence on interaction: "a tick reworks the forecast without replacing the checkbox element".
15. Remove the make_cases.py / datetime.date paragraph and the dangling "(see the forecast's first step)".
16. Define each report field that is listed but never explained (`open`, `oldest`, `overdue`, `estimated`, `typed`), and say what the NOT_RECOGNIZED report holds.

## Follow-up (by the requester, after this rebuild)

The rebuild was made from `PROMPT-as-given.txt`, a frozen copy. Afterwards the master `PROMPT.txt` got a
"Clarifications" block that answers each gap listed above: the typed weekly amount from week 1 with no
lag; NEED_BALANCES following the typed balance; the start date for a date already past; the order and
dates used by the bills check; the cadence order and the twice-a-month test on the finished chain;
1.5 cadences in days; signs and definitions of the report fields; which box is checked first; the
"owner" and "what the customer owes" readings; the payroll and label words. The leftover internal
paragraph, the dangling reference and the unused "as of" and "details" rules were removed.
