Agent file: `does-the-loan-tie.html`

**35 of 35 cases passed; 1774 of 1774 individual checks.**

| Case | What it is | Type | Checks passed | Run time (ms) | Result |
|---|---|---|---|---|---|
| 01 | Every 2026 payment split as the lender split it: the books tie to the lender, with the current portion and accrued interest | clean | 52/52 | 108 | PASS |
| 02 | Planted: every payment split the way January was split, so interest is overstated and the loan understated paid down: one entry fixes it; May's interest went to Credit Card Interest, listed before Interest Expense, but the correction goes to Interest Expense, which the year's payments used most | planted | 53/53 | 131 | PASS |
| 03 | Planted: three payments booked to Auto Expense, one all to the loan, one all to interest; QuickBooks Desktop ledger, lender history newest first | planted | 56/56 | 104 | PASS |
| 04 | Planted: June's payment missing from the books (recorded on her decision), the owner's own $612.40 car payment entered to the truck loan three days later (not taken for June's), and September's entered twice; Xero ledger | planted | 55/55 | 214 | PASS |
| 05 | December's payment sent on the 15th, posted by the lender on January 4: in transit, not an error; the lender's year-end balance and interest typed | ugly | 53/53 | 141 | PASS |
| 06 | A mortgage with escrow: the amortization schedule from the loan papers (principal and interest only); three payments put the escrow in interest, and June's put the interest and the escrow in Property Taxes | planted | 54/54 | 131 | PASS |
| 07 | No lender file: the loan terms typed (balance at the start of the year, 8.5%, $3,682.00 on the 5th); the bookkeeper split every payment half and half | ugly | 53/53 | 158 | PASS |
| 08 | Planted: every payment right, but the books started the year $1,250.00 above the lender's balance: it does not tie, and the page says the year started off (the history runs to November 2027: 11 payments after the year end, so the current portion is projected) | planted | 54/54 | 84 | PASS |
| 09 | Planted: December's payment entered in the books on January 5, 2027 (the ledger runs to January 31, 2027: the year is taken from its heading); recorded after the year end; she moves it into 2026 | planted | 54/54 | 147 | PASS |
| 10 | Planted: a $15,000 advance on the note in June, deposited and booked as Other Income: the advances differ and it does not tie by $15,000 | planted | 54/54 | 87 | PASS |
| 11 | The history file stops in October; the year-end balance and the year's interest typed from the statement disagree with the file's last balance: the page says the lender's figures differ | ugly | 52/52 | 127 | PASS |
| 12 | Two loans in the ledger; the lender's file is for the equipment note: the page picks the loan whose payments match the lender's | ugly | 53/53 | 88 | PASS |
| 13 | The loan kept as a sub-account (Notes Payable:Truck Loan): the parent with its sub-account is the loan; the rate typed (7.25%) | ugly | 51/51 | 120 | PASS |
| 14 | A fiscal year ending June 30, 2026, from the ledger's heading: the year runs July to June | ugly | 52/52 | 80 | PASS |
| 15 | Planted: May's payment entered as $1,253.00 instead of $1,235.00 (digits transposed): the amount differs, it is not corrected for her, and it does not tie by $18.00 | planted | 54/54 | 82 | PASS |
| 16 | The lender's file has no balance column and no year-end balance is typed: the payments are checked, the proof waits for the balance | ugly | 52/52 | 96 | PASS |
| 17 | A trial balance instead of the general ledger: the page stops and says which report to export | ugly | 4/4 | 61 | PASS |
| 18 | A bank download given as the lender's file: no principal or interest, so the page stops and says what it needs | ugly | 4/4 | 69 | PASS |
| 19 | Planted: payments due on the 1st and booked that day; April and July entered $10 too much, the $10 to Bank Charges (twice is not escrow); August's entered again on the 20th and December's on the 4th (the history ends December 1); October's interest booked to Bank Charges; interest income in the ledger; the history starts with the loan advance in 2025 | planted | 56/56 | 90 | PASS |
| 20 | An interest-only building note: October's payment is not in the books and she has not decided it yet; the balances agree, but it is not finished until she decides; no principal is paid, so the current portion waits for the maturity date | planted | 55/55 | 85 | PASS |
| 21 | No lender file: the rate, payment and day typed, not the starting balance (the split is checked from the books' opening), and the lender's year-end balance typed; due and booked on the 1st; the lender began escrowing taxes in September, so four payments carry $425.00 more | ugly | 53/53 | 151 | PASS |
| 22 | The readers' sample: Mapleton Landscaping's Ford truck loan, $968.50 a month; from March a recurring entry with January's split, August's payment booked to Truck Expense, January's check mailed December 29 | planted | 56/56 | 90 | PASS |
| 23 | An extra $10,000.00 of principal paid on December 22; the history covers 2026 only: the current portion is projected with the regular payment, not the extra one | ugly | 53/53 | 86 | PASS |
| 24 | Two loans at the same bank, both paid by autopay on the same day as Expenses with no reference number: each payment is kept apart, the truck loan is picked, and it ties with no entry | ugly | 54/54 | 81 | PASS |
| 25 | A five-year balloon note due June 1, 2027 (the maturity typed): the whole balance is current; March and April paid with one check on February 27, and June, July and August with one on July 15 | ugly | 53/53 | 129 | PASS |
| 26 | June's check came back NSF (the books reversed it), the lender charged a $61.75 late fee, and a replacement check paid both: the returned payment and the fee are set aside, not matched | ugly | 55/55 | 92 | PASS |
| 27 | A variable-rate SBA loan (9% to 7.75% from July): from July the bookkeeper kept a memorized split; an Accrued Interest Payable account comes first in the ledger; a $14.20 interest adjustment credited in July is listed, not matched; December's payment in transit | planted | 55/55 | 79 | PASS |
| 28 | A new truck loan in March: the lender financed $53,850.00 (fees and add-ons), the books show $52,000.00 borrowed: a new loan, not a wrong opening; it does not tie by $1,850.00 | planted | 52/52 | 83 | PASS |
| 29 | A mortgage history with an "Escrow/Impound" column, a property tax paid from escrow, an escrow refund, and March's payment reversed by the servicer (shown with plus amounts) and posted again: every payment agrees, the escrow activity is listed, nothing is matched to it | ugly | 55/55 | 77 | PASS |
| 30 | "Loan Origination Costs" (an asset) and "Loan from Owner" come before the truck loan, and August's payment was charged to the Amex: the truck loan is picked and it ties | ugly | 53/53 | 85 | PASS |
| 31 | No lender file and no starting balance typed, and the books started the year $1,250.00 too high: the split is checked against a schedule from the books' own balance, so nothing is corrected and nothing is proven | ugly | 54/54 | 153 | PASS |
| 32 | A line of credit: two draws (shown by the lender as plus amounts), interest paid monthly, two paydowns; it matures April 30, 2027 (typed), so all of it is current | ugly | 54/54 | 149 | PASS |
| 33 | The loan account is called "Ford Credit": the page finds no loan by name and asks; she chooses it and it ties | ugly | 52/52 | 91 | PASS |
| 34 | The history was downloaded in October and stops at September's payment, and nothing is typed: October to December in the books are after the file ends, and the page asks for the lender's year-end balance instead of proving against September's | ugly | 51/51 | 84 | PASS |
| 35 | An interest-only note due June 1, 2029 (typed): October's payment is not in the books and she leaves it out: no principal is involved, so the balances agree, but the verdict says what was left out; none of it is current | ugly | 53/53 | 210 | PASS |
