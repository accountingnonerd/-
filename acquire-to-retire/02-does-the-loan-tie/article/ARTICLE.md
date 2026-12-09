<!--
Published 2026-12-09 as a regular LinkedIn post with the tutorial video (https://www.linkedin.com/feed/update/urn:li:ugcPost:7536519349084368896); this article is the PDF in the repository.
One Painful Problem, Series 2, Agent 3 (Acquire-to-Retire, financing). For a regular LinkedIn post with the tutorial video (LINKEDIN-POST.txt);
this article is the long version, as a PDF (build_pdf.js) in the repository. LinkedIn's editor has no tables: lists are used instead.
SEO title (max 60): Does the loan tie to the lender? A free loan reconciliation
SEO description (140-160): Tie a loan to the lender at year end: each payment beside the lender's, the correcting entry, the current portion and accrued interest. Free and rebuildable.
-->

# Series 2 · Agent 3 | Does the loan tie to the lender?

![The verdict for Mapleton Landscaping: the books are $1,086.73 over the lender; after the entry they agree at $28,234.07.](images/01-verdict.png)

It is January, and the year-end trial balance for Mapleton Landscaping shows the Ford truck loan at $29,320.80. The lender's statement says $29,035.62.

They are $285.18 apart. It is tempting to call that interest, post it, and move on.

It would be wrong twice over. The $285.18 is two much larger amounts that partly cancel:
- **$1,086.73 of misposting.** From March, a recurring entry kept January's split between principal and interest. Every month put too little on the loan and too much in interest. Then August's whole payment went to Truck Expense.
- **$801.55 in transit.** The January payment was mailed on December 29. The books have it in 2026; the lender posted it on January 4.

Plug the $285.18 and interest expense stays wrong, Truck Expense stays wrong, and the next year starts from a balance nobody can prove. Doing it properly means lining up a year of payments against the lender's history, one by one. That takes about 45 minutes to an hour per loan (an estimate, not a measurement), before the current portion and the accrued interest.

Mapleton is invented. It is the sample client for this tool, and the same client as Agents 1 and 2. But every accountant who closes a year has met this loan.

This is Series 2, Agent 3: a free tool that ties the loan to the lender from two files you already have, and writes the entry that makes them agree.

## What it gives you

You drop in two files: the client's general ledger for the year (from QuickBooks Online, QuickBooks Desktop or Xero) and the lender's payment history, downloaded from its website. No history? The amortization schedule from the loan papers works too, or you type the loan's terms. You get:
- **The answer in one line.** For Mapleton: "the books are $1,086.73 over the lender at the year end (11 payments booked differently). After the entry in step 4 they agree: $28,234.07 owed."
- **Every payment beside the lender's.** Agrees, split differently, booked to another account, a different amount, paid twice, missing, in transit, or recorded after the year end.
- **The proof, to the cent.** Owed per books and per the lender, each adjusted, with every difference itemised.
- **The correcting entry,** with each payment's share of it.
- **What the statements need:** the current and long-term portions, the accrued interest, interest paid per the lender against the books, and the questions for the client.

The files are read on your computer. Nothing is uploaded, stored or sent.

## How it works: the page finds, you decide

![The four steps: give the two files, check what was read, decide what was found, print the reconciliation.](images/02-four-steps.png)

**1. Give the two files.** Each box says what it got. Put them in the wrong boxes and the page swaps them back and says so.

**2. Check what was read.** You check. The loan account (when the ledger has several loans, it picks the one whose payments match the lender's, and says why), the year and where it came from, the balance at the start of the year on both sides, and the rate. Type the balance and the interest from the lender's year-end statement, and the maturity date if you have it.

**3. Decide what was found.** You decide. Every lender payment of the year sits beside the books' entry. Payments that agree are folded away, so you read only what needs a look. Nothing missing is recorded until you say so. Returned (NSF) payments, late fees, escrow activity and new advances are set aside, never matched to a payment.

![Step 3: each lender payment beside the books' entry. From March, the books kept January's split.](images/03-payments.png)

**4. Print the reconciliation.** Built from your choices.

![The proof for Mapleton: owed per books and per the lender, each adjusted, $0.00 apart.](images/04-proof.png)

For Mapleton, the entry is Dr Ford Truck Loan $1,086.73, Cr Interest Expense $118.23, Cr Truck Expense $968.50. After it, the books and the lender both say $28,234.07. Of that, $9,985.73 is current and $18,248.34 long-term. There is no accrued interest: the December 29 payment paid interest to January 3.

![The correcting entry, with each payment's share of it.](images/05-entry.png)

The printout names its sources and the decisions, carries signature lines, and says DRAFT until step 2 is checked and nothing is left to decide.

## What the reviews found

Before release, a separate AI review played a skeptical CPA who reconciles debt at year end. It read the source and ran eleven file sets of its own. It found that the first version would mislead:
- A balloon note, a line of credit and an interest-only note all got a level-payment current portion.
- Two loans paid by autopay on the same day, with no reference number, were merged. The other loan's payment was then called escrow, and the entry credited the wrong loan.
- Late fees and NSF reversals were matched as payments.
- The interest correction could go to Accrued Interest Payable.

All of this is fixed, and each is now a test file.

A second review played a staff accountant opening the page for the first time. Its biggest finding: the headline said "it ties" in green when the books were wrong and only the entry made them agree. Now the verdict leads with how far apart the books are, then what the entry does. It also found that a figure typed in step 2 was dropped unless you pressed Update first. Each box is now used when you leave it.

The tool must pass 35 test files, 1,774 checks in all. To test the tests, 40 copies of the tool were made, each with one rule broken. The first run caught 26. Test data was added for the rest, and that also found a real bug: a lender reversal shown with plus amounts was not netted against its payment. Now 38 of the 40 are caught, and the two that are not are explained in the results.

## See it first

The post comes with a one-minute video of the tool on the Mapleton sample, from the two files to the entry. It is also in the repository, with captions.

## Build it yourself

You don't need to download anything from me to have this tool. It comes from one prompt, and you can rebuild it with an AI assistant in about 15 minutes. You need no coding and no Excel skills.

**What you need**
- A computer with a web browser and an internet connection. The page you build loads its spreadsheet reader from the internet each time it opens. (The ready-made tool in the repository works offline.)
- An AI chat assistant that can write a long piece of code in one reply, such as Claude at claude.ai. The reply is long, so a free plan may stop partway; a paid plan is safer.
- About 15 minutes, most of it waiting for the reply.

**Steps**
1. **Copy the prompt.** The repository's name is a single hyphen (github.com/accountingnonerd/-), and that is right. The prompt is in acquire-to-retire › 02-does-the-loan-tie. Open [PROMPT.txt](https://github.com/accountingnonerd/-/blob/main/acquire-to-retire/02-does-the-loan-tie/PROMPT.txt) and press the "Copy raw file" button (two small squares next to "Raw", top right of the file). The prompt is long, about 35,000 characters; some assistants show a paste that long as an attached file. That is normal. It is also printed in full below.
2. **Paste it into a new chat** in your AI assistant and send it.
3. **Wait for one long block of code.** If the assistant offers it as a file to download, or shows it in a side panel with a download or copy button, use that. If the reply stops partway, write: "Please send the complete file again in one code block."
4. **Save it as a web page.** If there was no download, copy the whole code block into a plain-text editor and save it as does-the-loan-tie.html. On Windows, use Notepad: in the Save dialog, set "Save as type" to "All files", or it saves as .html.txt. On a Mac, use TextEdit: first choose Format, then Make Plain Text, and when it asks, choose "Use .html".
5. **Open it.** Double-click the file. You should see "Does the loan tie to the lender?" and two boxes to drop files into.
6. **Try it on the sample client** before any real file. The two files are in the repository's `sample` folder (acquire-to-retire › 02-does-the-loan-tie › sample). Download the [general ledger](https://github.com/accountingnonerd/-/blob/main/acquire-to-retire/02-does-the-loan-tie/sample/mapleton-general-ledger.xlsx) and the [lender's history](https://github.com/accountingnonerd/-/blob/main/acquire-to-retire/02-does-the-loan-tie/sample/mapleton-ford-credit-history.csv). On each page, press "Download raw file". Drop the ledger in "The general ledger" and the history in "The lender's file".

**What you should see.** The top line reads "Ford Truck Loan, year ended 12/31/2026: the books are $1,086.73 over the lender at the year end (11 payments booked differently). After the entry in step 4 they agree: $28,234.07 owed." Under it: 13 payments checked: 2 agree, 9 split differently, 1 booked to another account, 1 in transit. In step 2 there is nothing you must type, because the lender's file reaches the year end. (The video types the statement's balance, 29,035.62, as a check; it is the same as the file's, so nothing changes.) Press "This is right: go to step 3". Step 3 has nothing to decide. In step 4 the entry is Dr Ford Truck Loan $1,086.73, Cr Interest Expense $118.23, Cr Truck Expense $968.50, and the current portion is $9,985.73. The full walkthrough is in the [sample's README](https://github.com/accountingnonerd/-/blob/main/acquire-to-retire/02-does-the-loan-tie/sample/README.md).

**If it does not work**
- *A blank page, or half a page:* the code was cut off. Ask the assistant for the complete file again.
- *Nothing happens when you drop a file:* the page could not load its spreadsheet reader. Check your internet connection; a company firewall can block it. Or use the ready-made tool.
- *A figure you typed in step 2 is ignored:* tell the assistant exactly that, and ask it to use each box when you leave it.
- *Different numbers:* tell the assistant what you expected, quoting the line above, and ask it to fix the file so it follows the prompt exactly.
- *Still stuck:* the ready-made, tested tool is in the repository. It is one file that works offline.

**The repository.** [The One Painful Problem repository on GitHub](https://github.com/accountingnonerd/-/tree/main/acquire-to-retire/02-does-the-loan-tie) holds everything for this tool:
- a README with these same steps;
- the master prompt;
- the sample client and what you should see;
- the tutorial video;
- the ready-made tool;
- the 35 test files and their results.

**The prompt.** Copy it from the master copy on GitHub if you can. LinkedIn can change quotes and line breaks.

```text
{{PROMPT}}
```

## What it doesn't do

- **It does not read a PDF statement.** Download the history as CSV or Excel, or type the year-end balance and interest from the statement.
- **It reconciles one loan at a time.** Run it once per loan.
- **It does not know the loan agreement.** The current portion is projected from the payments unless you type the maturity date. A balloon, a demand note or a covenant breach is yours to classify.
- **It does not correct a different amount, or a payment booked to another loan.** Those need the bank and the client: they are listed with a question.
- **It has not met real client exports yet.** It was tested on files built from the products' published report layouts and lenders' downloads. If your file doesn't read, tell me and I will add the layout.

---

## What's next

This is the third agent of Series 2. Next: payroll, tied to the general ledger.

**Follow me** so the next one reaches you, with its video, its prompt, its sample and its tests.

**Rebuilt it?** Tell me in the comments what your AI assistant got right the first time, and what you had to ask it twice.
