# Sample: Mapleton Landscaping LLC going into winter (invented)

Use these files to try the tool, or to check a version you rebuilt from the prompt, before you use a
real client's files. Everything here is made up: the business, the customers, the vendors, the
amounts. (Mapleton is also the sample client of the bank reconciliation, Record-to-Report 02.)

| File | What it is |
|---|---|
| `mapleton-bank-download.csv` | The checking account's transactions from the bank's website, August 3 to November 30, 2026: date, description, amount, balance. 91 lines. |
| `mapleton-ar-aging-detail.xlsx` | The A/R Aging Detail as of November 30, 2026, as QuickBooks Online exports it: 5 customers, $65,471.38. |
| `mapleton-ap-aging-detail.xlsx` | The A/P Aging Detail as of November 30, 2026: 3 vendors, $3,567.47. |

The owner's question: landscaping slows down in winter. Will we make payroll until spring?

## What you should see

**Step 1. Give the three files.** The bank download goes in box 1, the A/R aging in box 2 and the
A/P aging in box 3. Each box says what it found. The line at the top reads:

> Mapleton Landscaping LLC: the cash lasts all 13 weeks. Lowest: $26,573.57 in week 12 (week ending
> 2/22/2027).

and under it: "Cash now $35,585.56."

**Step 2. Check what was read.** Ending balance $35,585.56 (from the file); both agings as of
11/30/2026; week 1 starts 12/1/2026. Type the owner's cushion, **25000**, in "Cushion: the least cash
the owner wants to keep". Press "Update forecast" (any of these buttons reads every box), then "This is right".

**Step 3. Decide the timing.**
- *3a. Customers.* City of Maple Falls is running 13 days late, Riverbend Apartments 19, Lakeview
  Builders 28; Oak Hollow Golf Club and Pinecrest HOA have no overdue invoices now. Lakeview's
  $4,279.37 more than 90 days past due is not counted. Leave it unticked.
- *3b. Bills.* No bill is overdue. Nothing to change.
- *3c. What recurs.* Six things, all right: Gusto payroll $13,500.00 and Gusto tax $3,105.00 every two
  weeks; the yard lease $2,850.00, the Ford loan $968.50 and Hartwell Insurance $614.00 monthly; card
  deposits about $2,558.18 a week.
- *3d. Anything else.* The owner pays the fourth-quarter estimated tax in January. Type **1/15/2027**,
  **Q4 estimated tax**, **-9500** (minus: money out is negative).
- *3e. New sales and purchases.* At the recent rate: about $7,234.95 a week of new sales from about
  59 days out, and $1,156.84 a week of new purchases from about 22 days out. Leave them.

Press "Update forecast".

**Step 4. The forecast.** The line at the top now reads:

> Mapleton Landscaping LLC: the cash falls below your $25,000.00 cushion in week 8 (week ending
> 1/25/2027), $1,728.40 under it.

and under it: "Cash now $35,585.56. Lowest $17,073.57 in week 12." The cash never goes below zero:
payroll is met every week, but from late January the cushion is gone.

- **What would close the gap in week 8:** paying two bills later, if the vendors agree: Clearwater
  Irrigation $1,188.45 and Greenfield Tools $1,038.36, $2,226.81 together (enough). Later weeks go
  lower: $17,073.57 in week 12.
- **The 13 weeks together lose $12,725.70,** even with new sales at the recent rate. Moving dates
  only delays the gap: the owner needs more coming in, less going out, or financing for the winter.
- **Questions for the owner:** whether Lakeview Builders will ever pay the $4,279.37; whether the
  recurring amounts are still right; whether sales over the next three months will be like the last
  three; anything else coming in or going out.

If your rebuilt tool shows the same, it works. If it does not, see "If it does not work" in the
episode's README.
