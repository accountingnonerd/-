# Acquire-to-Retire

Everything from a client deciding to buy equipment, a vehicle or an improvement, to the year it is
sold, scrapped or fully depreciated.

```
Purchase  ->  Capitalize or expense  ->  Asset schedule  ->  Depreciation  ->  Sale or disposal
 (bill)        (policy, de minimis)       (tax software or      (tax return,      (gain or loss,
                                           Excel)                books)            schedule updated)
```

## Episodes

| No. | Tool | Step | What it adds to what she already has | Version | Date |
|---|---|---|---|---|---|
| 01 | [What goes on the asset schedule?](01-what-goes-on-the-asset-schedule/) | Year end | Reads the client's general ledger for the year and finds what the depreciation schedule needs: purchases recorded as assets, purchases buried in repairs and supplies, assets sold or written off, and whether the books still agree with last year's schedule and this year's depreciation. | 1.0.0 | 2026-11-25 |
| 02 | [Does the loan tie to the lender?](02-does-the-loan-tie/) | Year end (and any month) | Matches each loan payment in the general ledger to the lender's payment history or schedule, finds payments split wrong between principal and interest, booked all to expense, missing or doubled, and gives the proof against the lender's balance and interest, the correcting entry, the current portion and the accrued interest. | built and tested (2.0.0); not yet published | |

## Stage 1: how episode 01 was chosen (2026-11-18)

### Evidence
- **It is every client with equipment, every year end.** Year-end checklists start depreciation
  from a list of additions and disposals: "Depreciation starts from this list, and reconstructing it
  in March from faded memory is how deductions get missed"
  ([Beancount year-end checklist, Oct 2026](https://beancount.io/blog/2026/10/13/year-end-bookkeeping-closing-checklist-cpa-handoff-lock-guide)).
  A fixed asset checklist asks for "Beginning balance + additions - disposals = ending balance, by
  asset class, for both cost and accumulated depreciation"
  ([Manifest checklist](https://app.manifest.ly/public/checklists/fixed-assets-management-checklist)).
- **Purchases end up in expense accounts.** A practice-management article on client mistakes:
  "Clients who are not knowledgeable about accounting may charge fixed assets to expense accounts"
  ([Woodard](https://report.woodard.com/articles/those-mistakes-clients-always-make-dembwr), via a
  search summary; the page could not be opened from the build environment).
- **The books and the depreciation schedule drift apart.** The depreciation schedule usually lives in
  the tax software; the books have their own fixed asset and accumulated depreciation accounts.
  Intuit's community answers for a mismatch are a manual adjusting entry, account by account, and
  QuickBooks Online computes depreciation itself only on its Advanced plan
  ([QuickBooks community](https://quickbooks.intuit.com/learn-support/en-us/reports-and-accounting/why-doesn-t-the-quickbooks-balance-for-my-fixed-assets-match-my/00/889813);
  [Intuit help, via search summary](https://quickbooks.intuit.com/learn-support/en-us/manage-fixed-assets/record-and-depreciate-assets/00/186373)).
  Tax software support pages exist for the result: "balance sheet out of balance, depreciation
  difference" ([Thomson Reuters UltraTax help](https://www.thomsonreuters.com/en-us/help/ultratax-cs/depreciation/balance-sheet-out-of-balance-depreciation-diff)).
- **The rule the review applies.** The de minimis safe harbor lets a business without an applicable
  financial statement expense items of $2,500 or less per invoice or item ($5,000 with one), if it
  also expenses them in its books and elects it on each year's return (Treas. Reg.
  1.263(a)-1(f); IRS Notice 2015-82). Anything above it is a capitalization question.

### What she already has, and what it leaves
- **The depreciation module in her tax software** (or Excel): it depreciates what is entered. It
  does not know what was bought this year unless someone finds it.
- **The ledger:** QuickBooks Online Advanced and Xero have fixed asset registers; most small clients
  do not use them, and a register still only knows what was coded to it.
- **Left by hand:** reading the year's ledger for purchases, in the asset accounts and in repairs,
  supplies and computer expense; finding sales and write-offs; rolling cost and accumulated
  depreciation forward and tying them to last year's schedule and this year's depreciation.

### Candidates considered

| Candidate | Who, how often | By hand | Error cost | Why software has not solved it | Verdict |
|---|---|---|---|---|---|
| **Year-end fixed asset review from the general ledger** | Every client with equipment, vehicles or improvements, every year end | 45 to 90 minutes per client (estimate) | Missed depreciation, expensed items that should be capitalized (or the reverse), gains on sales never recorded, books that do not agree with the return | The depreciation module only sees what is entered; nobody reads the ledger for it | **Chosen** |
| A depreciation calculator (book and tax) | Same | Done by the tax software already | High if wrong: MACRS tables, bonus and section 179 rules change | Tax software does it; duplicating it adds risk, not value | Rejected |
| Loan schedule tied to the lender statement | Clients with debt, monthly and year end | 20 to 60 minutes per loan | Interest and principal split wrong; current portion missing | Lenders send statements; nobody splits them | Next, under financing |

### Value test
1. **Common:** every business client with equipment, every year. Passes.
2. **Painful by hand:** a year of ledger lines read account by account. Passes.
3. **Between the apps:** reads the ledger export and produces the list the depreciation module and
   the adjusting entries need. Passes.
4. **Checkable:** every line on the output points to a ledger line. Passes.


## Stage 1: how episode 02 was chosen (2026-12-09)

Series 2, Agent 3. Buying equipment, vehicles and buildings is usually financed, and the loan is where
the books drift furthest from what the lender says.

### Evidence
Some pages could not be opened from the build environment, so some quotes come from search summaries.
- **Most small businesses carry debt.** In the Federal Reserve's 2025 Small Business Credit Survey,
  69% of employer firms had debt outstanding, and 38% held more than $100,000.
  ([Federal Reserve, 2026 report on employer firms](https://www.fedsmallbusiness.org/2026-report-on-employer-firms);
  [FRED](https://fred.stlouisfed.org/series/SBCSS11B0V0FRB))
- **Every payment has to be split, and the split changes every month.** Practitioner guides describe
  each payment as one amount in the bank that must be split between interest expense and the loan,
  from the lender's amortization schedule, "since the ratio of principal to interest changes every
  month". The usual differences: payments in transit at year end, payments posted to the wrong loan,
  rounding, lender errors.
  ([Kick, loans close workflow](https://docs.kick.co/accountants/close-workflows/loans))
- **The books get it wrong in predictable ways.** QuickBooks community threads: "interest expense
  recorded as principal"; loan payments recorded as an expense; how to split without percentages.
  Intuit's answer is always the same: get the lender's amortization schedule and fix each payment's
  split; failing that, one adjusting entry between interest expense and the loan.
  ([QuickBooks community](https://quickbooks.intuit.com/community/reports-and-accounting-5/interest-expense-recorded-as-principal-50717);
  [Intuit](https://quickbooks.intuit.com/learn-support/en-us/reports-and-accounting/how-do-i-categorize-a-loan-payment-splitting-interest-and/00/497464))
- **For a business loan, the lender's statement is often the only interest record.** The IRS
  instructions for Form 1098 say a loan secured by real property but used in a business may be treated
  as a commercial loan and not reported on Form 1098.
  ([IRS, Instructions for Form 1098](https://www.irs.gov/instructions/i1098))

### What she already has, and what it leaves
- **QuickBooks Online and Desktop:** a loan liability account and, in Desktop, a Loan Manager that
  builds a schedule from typed terms. Neither compares the books with the lender's own figures.
- **Xero:** a loan account and manual splits. The same gap.
- **The lender:** a year-end statement (balance, interest paid) and often a payment history or
  amortization schedule to download. Nobody lines it up with the ledger.

### Candidates considered

| Candidate | Who, how often | By hand | Error cost | Why software has not solved it | Verdict |
|---|---|---|---|---|---|
| **Does the loan tie to the lender?** Each payment in the ledger against the lender's history | Most business clients, at year end and whenever a loan balance looks off | 30 to 60 min per loan (estimate) | Interest deduction overstated or understated; a balance sheet that disagrees with the lender; the current portion wrong on statements a bank reads | The ledger knows the payments, the lender knows the split; neither sees the other | **Chosen** |
| Credit card statements against the books | Many clients, monthly | 30 min a card | Missing charges, double-counted payments | Close to the bank reconciliation (Series 2, Agent 1), which could be extended to cards | Later, as an extension of Agent 1 |
| Equipment leases (finance or operating) | Fewer small clients; GAAP statements only | 1 to 2 hours | Wrong classification on reviewed statements | Specialist lease software exists; rare in tax-basis books | Later (a candidate for Agent 5) |

### What a top practitioner would insist on
- **The lender's figures are the authority:** the balance at year end and the interest paid in the
  year, from the lender's statement. The books are corrected to them, with each difference explained.
- **Payment by payment, not just the total.** A wrong split, a payment booked all to expense, a
  payment missing or entered twice: each has its own cause and its own fix.
- **Timing is not an error.** A payment sent on December 31 and posted by the lender on January 2 is
  a reconciling item, not an entry.
- **Escrow, fees and late charges are not interest.**
- **The balance sheet needs the current portion:** the principal due in the next 12 months.
- **On the accrual basis, interest accrued since the last payment** belongs at year end.
- **Hand back the entry,** with each line explained, and leave posting to her.

### Value test
1. **She already has:** the general ledger, the lender's year-end statement, and often the lender's
   payment history or the schedule from the loan papers.
2. **Left by hand:** lining up each payment, finding which ones were split wrong or booked elsewhere,
   working out the entry, the current portion and the accrued interest.
3. **Input she has:** the general ledger export, and the lender's history or schedule (or the loan
   terms typed in), plus two figures from the year-end statement.
4. **Output where she works:** the proof, the payment-by-payment list, the correcting entry, the
   current portion and the accrued interest, printable for the file.
5. **If everything is set up perfectly** (each payment split from the lender's schedule as it is
   entered), she still has to prove the year-end balance agrees with the lender; the tool does that in
   a minute and finds the payment that broke it when it does not.

