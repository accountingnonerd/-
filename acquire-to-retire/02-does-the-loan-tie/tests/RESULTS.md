# Results: Acquire-to-Retire 02, "Does the loan tie to the lender?"

Version 2.0.0, run with `node run-tests.js` against `agent/does-the-loan-tie.html`.

**35 of 35 cases passed; 1,774 of 1,774 individual checks.**

The acceptance test has 35 cases. Each is a general ledger for 2026 (QuickBooks Online, QuickBooks
Desktop or Xero) and, in most, the lender's file: a payment history (CSV, oldest or newest first,
with or without an escrow column or a balance column) or an amortization schedule from the loan
papers (Excel). Three have no lender file and type the loan's terms. All are built from a model of
each loan: the lender's schedule from the day the loan was made, the payments actually sent, and how
the bookkeeper recorded each one. 1 is clean, 13 have a mistake planted in them, and 21 are ugly.
Each case checks:
- the status, the verdict and every message;
- the loan account (with its sub-accounts), the interest accounts and the one corrections go to, the
  year and where it came from;
- every lender payment of the year: what it is, the lender's split, the books' date and split, in
  transit or not, and the decision;
- the payments in the books and not at the lender, and those after the lender's file ends;
- the correcting entry, account by account, and the payments to record and the bank they came from;
- the proof: owed per books and per the lender, both adjusted, the difference and what is left
  unexplained (0 in every case);
- the opening balances, advances, interest paid (lender, books now, books after the entry), the rate,
  the current portion and the accrued interest;
- returned payments and lender rows that are not payments;
- that a stop message is shown when, and only when, it should be, and that nothing throws.

Where a case says so, the test chooses the loan account, types the lender's figures, the rate, the
maturity or the terms, and makes the accountant's decisions, then checks the result. Case 22 is the
readers' sample, Mapleton Landscaping. The rules are in `rules.py`; the key is worked out from the
model with them, never by reading the files back.

## Case by case

| Case | What it is | Type | Expected verdict | Checks passed | Run time (ms) | Result |
|---|---|---|---|---|---|---|
| 01 | Every 2026 payment split as the lender split it: the books tie to the lender, with the current portion and accrued interest | clean | ties | 52/52 | 121 | PASS |
| 02 | Planted: every payment split the way January was split, so interest is overstated and the loan understated paid down: one entry fixes it; May's interest went to Credit Card Interest, listed before Interest Expense, but the correction goes to Interest Expense, which the year's payments used most | planted | ties after the entry | 53/53 | 102 | PASS |
| 03 | Planted: three payments booked to Auto Expense, one all to the loan, one all to interest; QuickBooks Desktop ledger, lender history newest first | planted | ties after the entry | 56/56 | 128 | PASS |
| 04 | Planted: June's payment missing from the books (recorded on her decision), the owner's own $612.40 car payment entered to the truck loan three days later (not taken for June's), and September's entered twice; Xero ledger | planted | does not tie | 55/55 | 199 | PASS |
| 05 | December's payment sent on the 15th, posted by the lender on January 4: in transit, not an error; the lender's year-end balance and interest typed | ugly | ties | 53/53 | 183 | PASS |
| 06 | A mortgage with escrow: the amortization schedule from the loan papers (principal and interest only); three payments put the escrow in interest, and June's put the interest and the escrow in Property Taxes | planted | ties after the entry | 54/54 | 170 | PASS |
| 07 | No lender file: the loan terms typed (balance at the start of the year, 8.5%, $3,682.00 on the 5th); the bookkeeper split every payment half and half | ugly | ties after the entry | 53/53 | 212 | PASS |
| 08 | Planted: every payment right, but the books started the year $1,250.00 above the lender's balance: it does not tie, and the page says the year started off (the history runs to November 2027: 11 payments after the year end, so the current portion is projected) | planted | does not tie | 54/54 | 105 | PASS |
| 09 | Planted: December's payment entered in the books on January 5, 2027 (the ledger runs to January 31, 2027: the year is taken from its heading); recorded after the year end; she moves it into 2026 | planted | ties after the entry | 54/54 | 185 | PASS |
| 10 | Planted: a $15,000 advance on the note in June, deposited and booked as Other Income: the advances differ and it does not tie by $15,000 | planted | does not tie | 54/54 | 113 | PASS |
| 11 | The history file stops in October; the year-end balance and the year's interest typed from the statement disagree with the file's last balance: the page says the lender's figures differ | ugly | ties | 52/52 | 164 | PASS |
| 12 | Two loans in the ledger; the lender's file is for the equipment note: the page picks the loan whose payments match the lender's | ugly | ties | 53/53 | 113 | PASS |
| 13 | The loan kept as a sub-account (Notes Payable:Truck Loan): the parent with its sub-account is the loan; the rate typed (7.25%) | ugly | ties | 51/51 | 178 | PASS |
| 14 | A fiscal year ending June 30, 2026, from the ledger's heading: the year runs July to June | ugly | ties | 52/52 | 125 | PASS |
| 15 | Planted: May's payment entered as $1,253.00 instead of $1,235.00 (digits transposed): the amount differs, it is not corrected for her, and it does not tie by $18.00 | planted | does not tie | 54/54 | 117 | PASS |
| 16 | The lender's file has no balance column and no year-end balance is typed: the payments are checked, the proof waits for the balance | ugly | not proven | 52/52 | 111 | PASS |
| 17 | A trial balance instead of the general ledger: the page stops and says which report to export | ugly | NOT_RECOGNIZED | 4/4 | 84 | PASS |
| 18 | A bank download given as the lender's file: no principal or interest, so the page stops and says what it needs | ugly | NOT_RECOGNIZED | 4/4 | 97 | PASS |
| 19 | Planted: payments due on the 1st and booked that day; April and July entered $10 too much, the $10 to Bank Charges (twice is not escrow); August's entered again on the 20th and December's on the 4th (the history ends December 1); October's interest booked to Bank Charges; interest income in the ledger; the history starts with the loan advance in 2025 | planted | does not tie | 56/56 | 110 | PASS |
| 20 | An interest-only building note: October's payment is not in the books and she has not decided it yet; the balances agree, but it is not finished until she decides; no principal is paid, so the current portion waits for the maturity date | planted | not finished | 55/55 | 96 | PASS |
| 21 | No lender file: the rate, payment and day typed, not the starting balance (the split is checked from the books' opening), and the lender's year-end balance typed; due and booked on the 1st; the lender began escrowing taxes in September, so four payments carry $425.00 more | ugly | ties | 53/53 | 195 | PASS |
| 22 | The readers' sample: Mapleton Landscaping's Ford truck loan, $968.50 a month; from March a recurring entry with January's split, August's payment booked to Truck Expense, January's check mailed December 29 | planted | ties after the entry | 56/56 | 122 | PASS |
| 23 | An extra $10,000.00 of principal paid on December 22; the history covers 2026 only: the current portion is projected with the regular payment, not the extra one | ugly | ties | 53/53 | 101 | PASS |
| 24 | Two loans at the same bank, both paid by autopay on the same day as Expenses with no reference number: each payment is kept apart, the truck loan is picked, and it ties with no entry | ugly | ties | 54/54 | 113 | PASS |
| 25 | A five-year balloon note due June 1, 2027 (the maturity typed): the whole balance is current; March and April paid with one check on February 27, and June, July and August with one on July 15 | ugly | ties | 53/53 | 163 | PASS |
| 26 | June's check came back NSF (the books reversed it), the lender charged a $61.75 late fee, and a replacement check paid both: the returned payment and the fee are set aside, not matched | ugly | ties | 55/55 | 104 | PASS |
| 27 | A variable-rate SBA loan (9% to 7.75% from July): from July the bookkeeper kept a memorized split; an Accrued Interest Payable account comes first in the ledger; a $14.20 interest adjustment credited in July is listed, not matched; December's payment in transit | planted | ties after the entry | 55/55 | 117 | PASS |
| 28 | A new truck loan in March: the lender financed $53,850.00 (fees and add-ons), the books show $52,000.00 borrowed: a new loan, not a wrong opening; it does not tie by $1,850.00 | planted | does not tie | 52/52 | 110 | PASS |
| 29 | A mortgage history with an "Escrow/Impound" column, a property tax paid from escrow, an escrow refund, and March's payment reversed by the servicer (shown with plus amounts) and posted again: every payment agrees, the escrow activity is listed, nothing is matched to it | ugly | ties | 55/55 | 118 | PASS |
| 30 | "Loan Origination Costs" (an asset) and "Loan from Owner" come before the truck loan, and August's payment was charged to the Amex: the truck loan is picked and it ties | ugly | ties | 53/53 | 124 | PASS |
| 31 | No lender file and no starting balance typed, and the books started the year $1,250.00 too high: the split is checked against a schedule from the books' own balance, so nothing is corrected and nothing is proven | ugly | not proven | 54/54 | 199 | PASS |
| 32 | A line of credit: two draws (shown by the lender as plus amounts), interest paid monthly, two paydowns; it matures April 30, 2027 (typed), so all of it is current | ugly | ties | 54/54 | 191 | PASS |
| 33 | The loan account is called "Ford Credit": the page finds no loan by name and asks; she chooses it and it ties | ugly | ties | 52/52 | 158 | PASS |
| 34 | The history was downloaded in October and stops at September's payment, and nothing is typed: October to December in the books are after the file ends, and the page asks for the lender's year-end balance instead of proving against September's | ugly | not proven | 51/51 | 131 | PASS |
| 35 | An interest-only note due June 1, 2029 (typed): October's payment is not in the books and she leaves it out: no principal is involved, so the balances agree, but the verdict says what was left out; none of it is current | ugly | left out | 53/53 | 243 | PASS |

## What went wrong along the way

### Version 1: 22 of 22, which proved too little
The first version passed its own 22 cases, and 14 of 29 broken copies (each with one rule broken)
got past them. Test data was added for each. Then two reviews showed that the rules themselves were
not good enough.

### The accounting review
A separate AI session, told to act as a skeptical CPA who reconciles debt at year end, read the
source and ran eleven file sets of its own and three of the test cases. It found the first version would mislead. Its findings, all
fixed and now in the tests:
- **The current portion was projected for every loan.** A balloon note, a line of credit or an
  interest-only note got a level-payment projection. Now a typed maturity date within a year makes
  it all current, an interest-only note waits for the maturity, and the projection uses the regular
  payment on the balance after the entry (cases 20, 23, 25, 32, 35).
- **Two autopays with no reference number were merged,** and the other loan's payment was then
  called escrow, giving an entry that credited the wrong loan. Each payment is now kept apart, and the
  loan is picked by which account's payments match the lender's (cases 12, 24).
- **An escrow column with an unusual name gave a one-sided entry.** Other is now the payment total
  less principal and interest, whatever the column is called, and an entry that does not balance is
  never shown (cases 06, 29).
- **Fees, escrow refunds and NSF reversals were matched as payments,** and one wrong match carried on
  to the next month. Lender rows are now sorted into payments, advances, returned payments and other
  activity; exact matches are made first, the wider match only after (cases 19, 26, 27, 29).
- **Accrued interest ran from the wrong date, at a stale rate.** It now runs from the date interest
  is paid to, counting payments in transit, and uses the next payment's interest when the file has it
  (cases 05, 11, 22, 27).
- **The interest correction went to Accrued Interest Payable.** Liability and asset accounts with
  "interest" in the name are no longer interest accounts (cases 02, 27).
- **Typed terms with no starting balance "tied" by construction.** That is now "not proven", and
  nothing is corrected (cases 21, 31).
- **The year came from the ledger's last date.** It now comes from the ledger's heading (cases 09, 14).
- Also: a returned (NSF) payment with its replacement and late fee; two months paid with one check; a
  new loan in the year (an amount financed, not a wrong opening); an advance booked as income; the
  "interest after the entry" figure; the wording of the advances message.

### The first-time-user review
A separate session played a staff accountant who had never seen the tool, working from the screen
only, on a laptop and a phone. Its blockers, all fixed:
- **Figures typed in step 2 were dropped** unless Update was pressed first. Each box is now used when
  you leave it, and "This is right" applies anything typed.
- **The headline said "it ties" in green when the books were wrong** and only the entry made them
  agree. The verdict now leads with how far apart the books are, in amber, then what the entry does.
- **The year was guessed as 2027** from one January entry. **The wrong loan was used quietly.**
  **"Leave it" gave "no entry: every payment agrees".** **"Move it into the year" double-recorded the
  payment.** Each is fixed: the year is shown with its source, the loan picker lists the loans first
  and says why one was picked, the verdict says what was left out, and a payment recorded after the
  year end is redated (or posted and reversed) rather than recorded again.
- Also: the proof itemises the difference; the interest table foots; the printout names its sources,
  decisions and signature lines and says DRAFT until finished; the two files are swapped back if put
  in the wrong boxes; the messages name the payments; questions for the client give both amounts and
  the check numbers.

### Broken copies
Version 2 was tested with 40 copies of the tool, each with one rule broken. The first run caught 26.
For the 14 that got past, test data was added: a lender reversal shown with plus amounts (which also
showed the tool did not net such a reversal against the payment: fixed), an interest adjustment
credit, line-of-credit draws shown with plus amounts, a $10 extra booked twice to bank charges (not
escrow), three months paid with one check, a transposed amount, the owner's own car payment near a
missing one, an interest payment in a second interest account, escrow and interest booked together to
property taxes, a history that stops in September with nothing typed (case 34), and an interest-only
payment left out by decision (case 35). Now 38 of the 40 are caught. The other two:
- comparing the books' "other" with the lender's once principal and interest agree changes nothing:
  with the totals equal, the other must agree too;
- counting accrued days as actual days instead of 30/360 gives the same answer unless interest was
  last paid two or more months before the year end with no later payment known. No case has that.

### Rebuilt from the prompt
A fresh AI session, given only `PROMPT.txt` (frozen in `rebuild-check/rebuild-1/PROMPT-as-given.txt`)
and the test runner, wrote the tool from scratch. It never saw this tool, the rules, the generator or
the answer key. Its first build passed 30 of 35 cases. Four of the failures were its own coding slip
(a table helper that dropped the decision buttons and the account picker). One was the prompt's: it
did not say in what order the loan's sub-accounts are listed (case 13). After one round of fixes its
build passed 35 of 35, 1,774 of 1,774. Its notes list 24 sentences it found unclear. These were
changed in the prompt afterwards:
- the order of the loan accounts (the ledger's own order);
- what a trailing CR or DR does to an amount;
- which stop wins when a ledger has both unread rows and accounts that do not add up.

It also found that the test runner waited for the report to change after every action, which an
action that changes no figure (a maturity more than a year out) would not do. The runner now waits up
to 3 seconds and goes on; both builds still pass 35 of 35. The other ambiguities are in its notes;
none changes a figure in any of the 35 cases. While it ran, case 02 and its key were changed (May's
interest booked to a second interest account); its final run used the new case and passed it.

## Timing

Each case runs in a real browser in 80 to 200 ms, files read and every figure worked out.
