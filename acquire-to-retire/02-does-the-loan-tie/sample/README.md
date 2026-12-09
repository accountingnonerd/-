# Sample: Mapleton Landscaping LLC (invented)

Use these files to try the tool, or to check a version you rebuilt from the prompt, before you use a
real client's file. Everything here is made up: the business, the lender's file, the amounts.

| File | What it is |
|---|---|
| `mapleton-general-ledger.xlsx` | The client's general ledger for 2026, as QuickBooks Online exports it (Reports, General Ledger, Export to Excel). The truck loan is "Ford Truck Loan"; it is paid $968.50 a month by check. |
| `mapleton-ford-credit-history.csv` | The lender's payment history for the loan, downloaded from its website: each payment's date, principal, interest and the balance after it, from the first payment in October 2024 to January 4, 2027. |

What the bookkeeper did: January and February were split the way the lender split them. From March a
recurring entry kept January's split, so every payment put too little on the loan and too much in
interest. August's payment was booked to Truck Expense. The check for January 2027 was mailed on
December 29 and the lender posted it on January 4.

## What you should see

**Step 1. Drop in the two files** (the ledger in box 1, the lender's file in box 2; if you swap them,
the page swaps them back and says so). The line at the top reads:

> Ford Truck Loan, year ended 12/31/2026: the books are $1,086.73 over the lender at the year end
> (11 payments booked differently). After the entry in step 4 they agree: $28,234.07 owed.

Under it: 13 payments checked: 2 agree, 9 split differently, 1 booked to another account, 1 in transit.

**Step 2. Check what was read.**
- The loan account is Ford Truck Loan; interest is Interest Expense.
- The year is 1/1/2026 to 12/31/2026, from the ledger's heading.
- Owed at the start of the year: $38,304.10 in the books and at the lender. They agree.
- The lender's file shows $29,035.62 owed at 12/3/2026 and $2,353.52 of interest paid in the year.
- The rate, 6.900%, is worked out from the lender's latest interest. A real note would tell you; here
  it is right.

Nothing to type: the lender's file reaches the year end. (The tutorial video types the balance from the
lender's statement, 29,035.62, as a check. It is the same as the file's, so nothing changes.) Press
"This is right".

**Step 3. Decide what was found.** Nothing to decide. "Needs a look" lists 11 payments: nine split
differently (books $748.25 principal and $220.25 interest each month, lender more principal each
month), August's booked all to Truck Expense, and the December 29 check, in transit. January and
February agree and are folded away.

**Step 4. The reconciliation.**

| | |
|---|---|
| Owed per books, 12/31/2026 | $29,320.80 |
| Principal the entry corrects | ($1,086.73) |
| **Owed per books, adjusted** | **$28,234.07** |
| Owed per the lender, 12/31/2026 (its file, 12/3/2026) | $29,035.62 |
| Payments in transit | ($801.55) |
| **Owed per the lender, adjusted** | **$28,234.07** |
| **Books over (under) the lender** | **$0.00** |

- **Interest:** the lender $2,353.52; the books now $2,638.70, after the entry $2,520.47. The
  $166.95 between them is the December 29 check's interest: in the books' 2026, the lender's 2027.
- **The entry,** AJE 1 at 12/31/2026: Dr Ford Truck Loan $1,086.73; Cr Interest Expense $118.23;
  Cr Truck Expense $968.50. Under it, each payment's share.
- **For the year-end statements:** current portion $9,985.73, long-term $18,248.34 (the next 12
  payments projected at 6.900% with the regular payment). No accrued interest: interest is paid to
  1/3/2027, past the year end.
- **Questions for the client:** why August's payment went to Truck Expense (a bank rule?), and
  whether there is any other loan, line of credit or note.

Print it: the printout carries the sources, the decisions and signature lines, and says DRAFT until
step 2 is checked and nothing is left to decide.
