# Rebuild 1: notes

## What I read and did not read

Read:
- `rebuild-check/rebuild-1/PROMPT-as-given.txt` (the whole prompt, once, before building)
- `tests/run-tests.js` (to see the element ids, the order of actions and how it waits for `window.__report` to change)
- The names of the files in `tests/cases/` (a directory listing only, to confirm the harness ran; I did not open any case file)

Not read: anything in `agent/`, `tests/answer-key.json`, `tests/rules.py`, `tests/make_cases.py`, `tests/MANUAL-BASELINE.md`, `sample/README.md`, `README.md`, `PROMPT.txt`, git history or any other folder.

To debug, I used a scratch copy of the harness (in the session scratchpad, not in the repo). It loaded one case and printed only what my page showed: the report's status, whether `#recon` was rendered, the `select#account` options and the `input.dec` radios. It printed no answer-key values. It did read the key's `chooseAccount`/`decide` instructions to repeat the harness's clicks, as the real harness does.

## Runs

| Run | Cases passed | Checks passed | File |
|---|---|---|---|
| First (the main measure) | 30 / 35 | 1563 / 1572 | `first-run.txt` |
| Second (after one round of fixes) | 35 / 35 | 1774 / 1774 | `second-run.txt` = `final-run.txt` |

The first run has fewer checks in total because the four cases that timed out produced no report, so most of their checks were never made. `RESULTS.md` is the `--md` output of the final build.

## Failures in the first run

### Cases 04, 09 and 35: the decision radios could not be clicked
- Failing check: `runs without errors: expected "no errors", got "TimeoutError: page.check: Timeout 30000ms exceeded."` (followed by `produces a report: ... got "nothing"`).
- Prompt: "for a payment to decide, two radio buttons `<input type="radio" class="dec" data-id="PAYMENT ID" value="record">` ... and value="leave"".
- What happened: my `table()` helper took a cell's content as `c[0]` whenever `c[0]` was defined. For a plain string cell, `c[0]` is the string's first character, so every string cell (the radios included) was cut down to `<`. The numbers were right; the controls were never in the DOM.
- Fix: only take a cell apart when it is an array (`Array.isArray(c)`).
- Cause: **my own coding error** (closest category: "you misread it"). The prompt was clear here.

### Case 33: the account select could not be used
- Failing check: `runs without errors: ... "TimeoutError: page.selectOption: Timeout 30000ms exceeded."`
- Prompt: "the loan account in a full-width `<select id="account">` listing the candidates first ("Named like a loan") then the other accounts (an empty "Choose the loan account..." first when none was found)".
- What happened and fix: the same `table()` bug as above. The select sat in a table cell.
- Cause: **my own coding error**.

### Case 13: the order of the loan accounts
- Failing check: `loan accounts: expected "Notes Payable:Truck Loan,Notes Payable", got "Notes Payable,Notes Payable:Truck Loan"`.
- Prompt: "The loan accounts are the loan and its sub-accounts." With READING THE GENERAL LEDGER 3: "Keep only accounts with lines or a non-zero opening; then add, after them, every parent seen only through a kept sub-account's full name".
- What happened: I listed the loan first, then its sub-accounts. The key keeps the ledger's account order, where a parent that is only inferred comes after its sub-account.
- Fix: `loanAccounts = accounts.filter(x => x === loan || x.startsWith(loan + ":"))`, which is the accounts list in its own order.
- Cause: **the prompt is silent** on the order. It could say "the loan and its sub-accounts, in the order of `accounts`".

## Prompt sentences that were unclear even where the tests passed

These are guesses I had to make. Either the tests did not exercise them, or my guess happened to match. The most important come first.

1. **The harness needs the report to change after every action, and the prompt never says so.** `run-tests.js` waits until `window.__report` differs after each select, Update and radio. Typing a maturity later than a year, or a rate equal to the estimated one, can leave every listed field unchanged, and the test then hangs for 10 s and fails. I added an extra `typed` field (and `step2Checked`) to the report so it always changes. The prompt should require something like this, or the harness should not depend on it.
2. **"until the rate, payment and day are typed: status COMPUTED, needTerms true, message NEED_TERMS, booksOpen given, nothing else"** and **NO_LOAN_ACCOUNT "(nothing else is worked out)"**: it is unclear which report fields exist in these states (loan? yearEnd? company? accounts? computed?) and whether other messages such as YEAR_END_ASSUMED are still raised. I took both literally: a minimal report and only that one message. No case ends in either state, so this was not tested.
3. **"1,234.56 CR (DR makes it negative)"** reads as "CR is positive, DR is negative". That contradicts "debit positive" everywhere else. I followed the words, but they look like a slip.
4. **UNREAD_ROWS vs BOOKS_DO_NOT_ADD_UP**: an unread ledger row (an amount with no date) usually also makes an account's Total not add up. The prompt lists the add-up check first but does not say which stop wins. I put UNREAD_ROWS first.
5. **Rule 5, "returned = their count (lender rows plus book transactions)"**: it does not say whether to count only the reversal (lender "returned" rows plus book transactions with Pc and Ic), or the cancelled payments and set-aside partners too. It also does not say whether lender rows outside the year count, or whether a book reversal with no partner is still set aside. I counted reversals only, in any year, and set the reversal aside either way.
6. **Rule 2, "on a tie or none, the first interest account"**: this could mean the first of all interest accounts or the first of the tied ones. I used the first of all.
7. **Rule 2, candidates "minus their openings and lines dated before the year, or up to the year end, is more than 0"**: I read this as owed at the start OR owed at the end.
8. **Rule 2, the candidate whose transactions "match the most lender payments"**: it does not say whether to count every payment that has some matching transaction, or to match one-to-one. I counted any match.
9. **Rule 6 b), "over all transactions within 21 days"**: does this include transactions already used in a)? And are the "still unmatched" payments limited to the year, or do they run to 21 days after it? I used all transactions and the whole rule-6 window.
10. **Rule 6 c), "the first run of two (else three) consecutive still-unmatched payments"**: consecutive in the full payment list, or in the list of unmatched ones? I used the unmatched list.
11. **Rule 6 a)** puts no P > 0 condition on an equal-total match, unlike b) to d), so any same-total transaction within 21 days can be taken. That looks intended, since "booked all to X" needs it, but it is easy to doubt.
12. **Rule 8, "if O's lines are all in one account"** is vacuously true when O is empty. I treated empty O as the "else" branch, so nothing is reversed and "Escrow and loan fees" gets other. Also, "the account its transaction credited" for a payment recorded after the year end does not say which account to use when there are several credits. I used the largest.
13. **`entry` in the report**: it is not said whether the separate record entries belong in `entry` or only in `recordList`. I kept `entry` as AJE 1 only, and that passed.
14. **Rule 9, the lender's balance "on the last payment or advance row"**: it does not say whether a payment later cancelled by a returned row counts. And for LENDER_FIGURES_DIFFER, does "the file's last balance up to the year end" use the 31-day proviso? I said cancelled payments count and the proviso does not apply.
15. **Rule 13, "when no lender payment of the year had principal (interest only)"** also fires when there are no lender payments in the year at all, for example a new loan with its first payment next year. It is unclear if that is meant.
16. **Rule 14, "plus a month for each payment in transit..."**: it does not say whether to add the months one at a time (Jan 31, then Feb 28, then Mar 28) or all from the original date (Mar 31). "A later lender payment" does not say whether it is the next one. And paidTo is undefined when no payment of the year has interest. I added the months one at a time, used the next payment, and left accrued interest null.
17. **Rule 1, LEDGER_PAST_YEAR_END "names the ledger's last day"**: this could be the period's end from the heading or the last line's date. I used the period end.
18. **NOT_RECOGNIZED "naming what it is when the title lines say trial balance..."**: with no heading row there are no "rows above the heading row", so it is unclear which rows count as title lines. I used the first 10 rows.
19. **The terms schedule, "for each month from the start of the year, 24 in all"**: it is silent on what happens when the balance reaches 0 before 24 payments (I stopped), and on a year that starts mid-month.
20. **Rule 10**: when booksOpen is not 0 and the first row with a balance in the year is an advance, lenderOpen is left undefined.
21. **Swap**: "swap them and say so" gives no message code. I showed a note outside `exceptions` so "raises nothing else" still holds.
22. **Lender escrow and fee columns**: /tax|other/ also catches columns like "Escrow Balance" or "Other Balance". These are added into other when there is no total column.
23. **Reading files**: it is unclear whether the page should produce any report when only one file is in. I produced it only once both files are in (or No lender file is pressed). A refusal (PDF or a wrong extension) sets the NOT_RECOGNIZED report at once.
24. **Smaller points**: whether Excel serials given as text in a CSV count as dates (I accepted 5-digit text). The case sensitivity of "exactly 'Total'" (I ignored case). How groups sort by type/num/name: plain string order, so "10" comes before "9".

## Afterwards (added by the main session)

- While this rebuild ran, case 02 and the answer key were changed: May's interest is now booked to a
  second interest account, Credit Card Interest. The final run above used the new case and passed it.
- From these notes, the prompt now says: the loan accounts are listed in the ledger's own order; a
  trailing CR leaves an amount as written and DR makes it negative; UNREAD_ROWS wins over
  BOOKS_DO_NOT_ADD_UP, and the ledger's stops come before the lender file's.
- Problem 1 was fixed in the test runner instead: it now waits up to 3 seconds for the report to change
  and then goes on, so a page is not failed for an action that changes no figure. This build and the
  tool both pass 35 of 35 with it.

