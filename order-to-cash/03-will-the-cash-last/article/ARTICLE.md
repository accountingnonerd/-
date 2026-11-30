<!--
Published 2026-11-30 as a regular LinkedIn post with the tutorial video (https://www.linkedin.com/feed/update/urn:li:ugcPost:7533271500846600193); this article is the PDF in the repository.
One Painful Problem, Series 2, Agent 2 (Order-to-Cash). For a regular LinkedIn post with the tutorial video (LINKEDIN-POST.txt);
this article is the long version, as a PDF (build_pdf.js) in the repository. LinkedIn's editor has no tables: lists are used instead.
SEO title (max 60): Will the cash last? A free 13-week cash forecast
SEO description (140-160): Build a client's 13-week cash forecast from the bank download and the A/R and A/P agings, with every assumption on screen. Free, rebuildable from one prompt.
-->

# Series 2 · Agent 2 | Will the cash last?

![The 13 weeks for Mapleton Landscaping: cash dips below the $25,000 cushion in late January.](images/01-forecast.png)

It is the end of November, and the owner of Mapleton Landscaping calls with one question: "Winter's coming. Will we make payroll until spring?"

Everything needed to answer is already in the books:
- $35,586 in the bank;
- $65,471 that five customers owe, one of them running 28 days late with $4,279 more than 90 days past due;
- payroll of $13,500 plus $3,105 of taxes every two weeks, rent, a truck loan and insurance, all visible in the bank's history;
- a $9,500 estimated tax payment in January that is in no report at all.

What is missing is the calendar: which week each of those lands in. Built by hand in a spreadsheet, that takes us about two hours the first time and an hour every week after (an estimate, not a measurement).

Mapleton is invented. It is the sample client for this tool, and the same client as the bank reconciliation in Agent 1. But every accountant whose clients run tight has had this call.

This is Series 2, Agent 2: a free tool that builds the 13-week cash forecast from three reports you already have, so the hour goes on the conversation with the owner.

## What it gives you

You drop in three files, all as of the same day: the bank's download for the last few months, the A/R aging detail and the A/P aging detail, from QuickBooks Online, QuickBooks Desktop or Xero. You get:
- **The 13 weeks.** A chart and a table: cash at the start, customer invoices, new sales, recurring receipts, bills, recurring payments, anything you added, and cash at the end of each week.
- **The answer in one line.** For Mapleton, with the owner's $25,000 cushion and the January tax: "the cash falls below your $25,000.00 cushion in week 8 (week ending 1/25/2027), $1,728.40 under it." Payroll is met every week; the cushion is not.
- **What would close the gap.** Invoices that could be collected sooner, bills that could wait if the vendor agrees, and whether they are enough. For Mapleton, two bills of $2,226.81 together cover week 8, but later weeks go lower, and the winter as a whole loses $12,726. The page says plainly that moving dates only delays that.
- **The questions for the owner,** and every assumption, written out for the file.

The files are read on your computer. Nothing is uploaded, stored or sent.

## How it works: the page proposes, you decide

![The four steps: give the three files, check what was read, decide the timing, print the forecast.](images/02-four-steps.png)

**1. Give the three files.** Each box says what it got ("an A/R aging (what customers owe), 12 items"), and a file in the wrong box is caught at once.

**2. Check what was read.** You check. Today's balance, checks written but not yet cleared, deposits not yet in the bank, and the cushion the owner wants to keep.

**3. Decide the timing.** You decide. This is where a forecast is usually guessed, and where the tool helps most:
- **Customers.** Each customer is expected to pay its invoices in order, as late as it is running now. For Mapleton: City of Maple Falls 13 days late, Riverbend Apartments 19, Lakeview Builders 28. Invoices more than 90 days past due are left out unless you tick them. Type another number of days for any customer you know better.
- **What recurs in the bank.** Payroll, payroll taxes, rent, loan payments, insurance and card deposits are found in the bank's history and carried forward. Anything that seems to have stopped, deposits from customers already counted, and transfers or borrowing are left out, and you can tick them back.
- **What only you know.** The January estimated tax, a loan coming in, a big purchase.
- **New sales and purchases.** Today's invoices run out in a few weeks, but the business goes on. New sales and purchases continue at the bank's recent rate, from when today's invoices are mostly collected. Type your own weekly amounts if the owner expects a change.

![Step 3a: how late each customer is running, and the box to change it.](images/03-customers.png)

**4. Print the forecast.** Built from your choices: a landscape page for the owner, with the chart, the 13 weeks, the gap, the questions and the assumptions.

## What the reviews found

Before release, a separate AI review played a skeptical CPA who prepares cash forecasts, and ran seven file sets of its own. It found that the first version would have misled an owner. It assumed no new sales, so receipts dropped to zero after a few weeks. Payroll on the 15th and the last day of the month fitted no pattern and disappeared. Line of credit advances were counted as income. An overdrawn account was reported as "runs out in week 8". All of this is fixed, and each is now a test file. The tool must pass 30 test files, 4,550 checks in all.

A second review played a staff accountant opening the page for the first time. It found the same two blockers, and that the headline did not answer the owner's real question. Now it names the payroll that cannot be paid when that is the case.

## See it first

The post comes with a one-minute video of the tool on the Mapleton sample, from the three files to the forecast. It is also in the repository, with captions.

## Build it yourself

You don't need to download anything from me to have this tool. It comes from one prompt, and you can rebuild it with an AI assistant in about 15 minutes. You need no coding and no Excel skills.

**What you need**
- A computer with a web browser and an internet connection. The page you build loads its spreadsheet reader from the internet each time it opens. (The ready-made tool in the repository works offline.)
- An AI chat assistant that can write a long piece of code in one reply, such as Claude at claude.ai. The reply is long, so a free plan may stop partway; a paid plan is safer.
- About 15 minutes, most of it waiting for the reply.

**Steps**
1. **Copy the prompt.** The repository's name is a single hyphen (github.com/accountingnonerd/-), and that is right. The prompt is in order-to-cash › 03-will-the-cash-last. Open [PROMPT.txt](https://github.com/accountingnonerd/-/blob/main/order-to-cash/03-will-the-cash-last/PROMPT.txt) and press the "Copy raw file" button (two small squares next to "Raw", top right of the file). The prompt is long, about 33,000 characters; some assistants show a paste that long as an attached file. That is normal. It is also printed in full below.
2. **Paste it into a new chat** in your AI assistant and send it.
3. **Wait for one long block of code.** If the assistant offers it as a file to download, or shows it in a side panel with a download or copy button, use that. If the reply stops partway, write: "Please send the complete file again in one code block."
4. **Save it as a web page.** If there was no download, copy the whole code block into a plain-text editor and save it as will-the-cash-last.html. On Windows, use Notepad: in the Save dialog, set "Save as type" to "All files", or it saves as .html.txt. On a Mac, use TextEdit: first choose Format, then Make Plain Text, and when it asks, choose "Use .html".
5. **Open it.** Double-click the file. You should see "Will the cash last?" and three boxes to drop files into.
6. **Try it on the sample client** before any real file. The three files are in the repository's `sample` folder (order-to-cash › 03-will-the-cash-last › sample). Download the [bank download](https://github.com/accountingnonerd/-/blob/main/order-to-cash/03-will-the-cash-last/sample/mapleton-bank-download.csv), the [A/R aging](https://github.com/accountingnonerd/-/blob/main/order-to-cash/03-will-the-cash-last/sample/mapleton-ar-aging-detail.xlsx) and the [A/P aging](https://github.com/accountingnonerd/-/blob/main/order-to-cash/03-will-the-cash-last/sample/mapleton-ap-aging-detail.xlsx). On each page, press "Download raw file". Drop each in its box: "The bank's download", "What customers owe", "What the client owes".

**What you should see.** The top line reads "Mapleton Landscaping LLC: the cash lasts all 13 weeks. Lowest: $26,573.57 in week 12 (week ending 2/22/2027)." In step 2, type 25000 in "Cushion: the least cash the owner wants to keep". In step 3d, type 1/15/2027, Q4 estimated tax, and minus 9500 (money out is negative: -9500). Press any "Update forecast" button: each one reads every box. The top line then reads "the cash falls below your $25,000.00 cushion in week 8 (week ending 1/25/2027), $1,728.40 under it." The full walkthrough is in the [sample's README](https://github.com/accountingnonerd/-/blob/main/order-to-cash/03-will-the-cash-last/sample/README.md).

**If it does not work**
- *A blank page, or half a page:* the code was cut off. Ask the assistant for the complete file again.
- *Nothing happens when you drop a file:* the page could not load its spreadsheet reader. Check your internet connection; a company firewall can block it. Or use the ready-made tool.
- *Different numbers:* tell the assistant what you expected, quoting the line above, and ask it to fix the file so it follows the prompt exactly.
- *Still stuck:* the ready-made, tested tool is in the repository. It is one file that works offline.

**The repository.** [The One Painful Problem repository on GitHub](https://github.com/accountingnonerd/-/tree/main/order-to-cash/03-will-the-cash-last) holds everything for this tool:
- a README with these same steps;
- the master prompt;
- the sample client and what you should see;
- the tutorial video;
- the ready-made tool;
- the 30 test files and their results.

**The prompt.** Copy it from the master copy on GitHub if you can. LinkedIn can change quotes and line breaks.

```text
{{PROMPT}}
```

## What it doesn't do

- **It does not know the future.** New sales and purchases continue at the last few months' rate, with no seasons. When the owner expects a change, type your own weekly amounts.
- **It sees one bank account.** Savings and an unused line of credit can be typed in as "other money"; they are shown next to the gap, not added to the weeks.
- **It only knows what is in the files.** Estimated taxes, sales tax, an annual premium or a balloon payment go in 3d.
- **It has not met real client exports yet.** It was tested on files built from the banks' and the products' published layouts. If your file doesn't read, tell me and I will add the layout.

---

## What's next

This is the second agent of Series 2. Next: the loan schedule, tied to the lender's statement.

**Follow me** so the next one reaches you, with its video, its prompt, its sample and its tests.

**Rebuilt it?** Tell me in the comments what your AI assistant got right the first time, and what you had to ask it twice.
