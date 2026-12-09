"""
The rules of "Does the loan tie to the lender?", written out. make_cases.py uses tie() to work out the
answer key from the model's own records (never by reading the test files back). Money is whole cents;
dates are datetime.date. In the ledger, debits are positive: a loan's balance owed is minus its balance.

1. The year. The year end is the date typed, else December 31 of the year of the ledger's last line.
   The year runs from the day after the same date a year earlier to the year end.
2. The accounts. The loan account is the one chosen, else the first account (not a sub-account) whose
   name has loan, note payable, notes payable, mortgage, sba or financing and not receivable, due from,
   officer, shareholder, fee, escrow, interest or expense; its sub-accounts are part of it. A parent seen only
   through its sub-accounts ("Notes Payable:Truck Loan") counts as an account, after the others, with nothing in it of its own. Interest accounts: every account whose
   name has interest and not income, receivable or earned.
3. The lender's side, one of:
   - the lender's file: each row with a date and a principal or interest amount. A row is an advance
     when its principal is negative or its description has advance, disbursement, draw or funding;
     otherwise a payment: total = the total column, else principal + interest + escrow + fees; other =
     escrow + fees. Rows after the year end are kept for timing and the current portion.
   - the loan terms she types (no file): the balance owed at the start of the year (if not typed, the
     books' balance owed the day before the year starts), the annual rate,
     the monthly payment (principal and interest) and the day of the month it is due. Payments are due
     on that day (the month's last day if shorter) of each month of the year and of the next 12 months;
     each month's interest = balance x rate / 12, rounded half up to the cent; principal = payment -
     interest (the balance at most).
4. The ledger's transactions: lines of every account grouped by date, type, number and name. A
   transaction's total is the sum of its debit lines; its loan part (P) the debits to the loan account,
   its interest part (I) the debits to interest accounts, its other part (O) the debits to any other
   account.
5. Matching, the lender's payments from the start of the year to 10 days after its end, in date order:
   first an unused transaction with total equal to the payment, dated from 21 days before to 21 days
   after the lender's date (the nearest, then the earliest); else, when no lender row has escrow or
   fees (a schedule of principal and interest only) and the same extra amount E appears in 3 payments
   of the year or more (E = the books' total - the lender's, over transactions with a loan debit in
   the window and a larger total; per payment each E counted once; the most frequent, then the
   smallest), an unused transaction with a loan debit in that window whose total is the lender's + E:
   E is taken as the lender's other (escrow);
   else an unused transaction with a loan debit in that window ("amount differs").
6. What each payment is, for a payment dated in the year matched to a transaction dated in the year:
   - agrees: P, I and O equal the lender's principal, interest and other;
   - amount differs: the totals are not equal (a question, not corrected);
   - booked all to [account]: P and I are 0;
   - all to the loan: I is 0 and P is the whole payment;
   - all to interest: P is 0 and I is the whole payment;
   - split differs: anything else.
   A lender payment dated after the year end matched to a transaction dated in the year is in
   transit: the lender has not counted it yet (its split is checked the same way). A payment dated in
   the year matched to a transaction after the year end was recorded after the year end. A payment dated
   in the year with no match is not in the books. For both, she decides: record it in the year, or
   leave it. Loan debits in the year in transactions matched to nothing are in the books, not at the
   lender; those dated more than 5 days after the lender file's last row are after the file ends.
7. Corrections (each matched payment the books recorded in the year, totals equal): loan dP = lender
   principal - P; interest dI = lender interest - I; when O is not the lender's other, the other lines
   are reversed and the lender's other goes to "Escrow and loan fees". A payment she decides to record:
   debit the loan, interest and escrow and fees, credit the bank account it was paid from.
8. The proof, as balances owed. Books = minus the loan accounts' balance at the year end. Adjusted
   books = books - the loan corrections - the principal of payments to record. Lender = the year-end
   balance typed, else the file's balance on its last row up to the year end, else (terms) the
   schedule's. Adjusted lender = lender - the lender's principal of payments in transit. Difference =
   adjusted lender - adjusted books; it ties at 0.
9. Interest for the year: the lender's (typed, else the interest of its payments dated in the year)
   against the books' after corrections (the lender's interest on payments the books recorded in the
   year, plus those to record).
10. The opening check: the lender's balance at the start of the year (the balance on the last row
   before it, else the first row's balance + its principal) against minus the books' opening.
11. The rate: typed, else estimated from the payment in the year with the largest balance before it:
   interest x 12 / (balance + principal), to the nearest thousandth of a percent.
12. The current portion: the principal of the next 12 payments after the year end: the file's rows
   when it has 12 or more after the year end, else projected from the lender's year-end balance at the
   rate with the payment (principal and interest) of the year's last payment.
13. Accrued interest at the year end: the lender's balance x rate x days / 360, days counted 30/360
   from the year's last lender payment to the year end.
"""
from datetime import date, timedelta
import calendar, re

def rhu(n, d):                      # n / d rounded half up, for n >= 0
    return (2 * n + d) // (2 * d)
def last_day(y, m): return calendar.monthrange(y, m)[1]
def days360(a, b):
    d1, d2 = min(a.day, 30), b.day
    if d2 == 31 and d1 == 30: d2 = 30
    return (b.year - a.year) * 360 + (b.month - a.month) * 30 + (d2 - d1)

LOAN_RE = re.compile(r"loan|notes? payable|mortgage|\bsba\b|financing", re.I)
NOT_LOAN_RE = re.compile(r"receivable|due from|officer|shareholder|fee|escrow|interest|expense", re.I)
INT_RE = re.compile(r"interest", re.I)
NOT_INT_RE = re.compile(r"income|receivable|earned", re.I)
ADV_RE = re.compile(r"advance|disbursement|draw|funding", re.I)

def guess_loan(names):
    c = [a for a in names if ":" not in a and LOAN_RE.search(a) and not NOT_LOAN_RE.search(a)]
    return c

def schedule_from_terms(start_bal, mp, payment, day, year_start, months):
    rows, bal = [], start_bal
    y, m = year_start.year, year_start.month
    for _ in range(months):
        d = date(y, m, min(day, last_day(y, m)))
        if d >= year_start:
            i = rhu(bal * mp, 1_200_000); p = min(payment - i, bal); bal -= p
            rows.append({"date": d, "desc": "Scheduled payment", "total": p + i, "principal": p, "interest": i, "other": 0, "balance": bal, "advance": False})
        m += 1
        if m > 12: y, m = y + 1, 1
    return rows

def tie(gl, loan, lender=None, terms=None, year_end=None, typed_end=None, typed_interest=None, typed_rate=None, decide=None):
    decide = decide or {}
    gl = dict(gl)
    for n in list(gl):
        parts = n.split(":")
        for j in range(1, len(parts)):
            gl.setdefault(":".join(parts[:j]), {"opening": 0, "lines": []})
    last = max(l["date"] for a in gl.values() for l in a["lines"])
    ye = year_end or date(last.year, 12, 31)
    ys = date(ye.year - 1, ye.month, ye.day) + timedelta(days=1) if not (ye.month == 2 and ye.day == 29) else date(ye.year - 1, 3, 1)
    loan_accts = [a for a in gl if a == loan or a.startswith(loan + ":")]
    int_accts = [a for a in gl if INT_RE.search(a) and not NOT_INT_RE.search(a)]
    computed = lender is None
    if computed:
        start = terms.get("start")
        if start is None: start = -sum(gl[a]["opening"] + sum(l["amount"] for l in gl[a]["lines"] if l["date"] < ys) for a in loan_accts)
        lender = schedule_from_terms(start, terms["mp"], terms["payment"], terms["day"], ys, 24)
    pays = sorted([r for r in lender if not r["advance"]], key=lambda r: r["date"])
    # transactions
    tx = {}
    for a, acc in gl.items():
        for l in acc["lines"]:
            k = (l["date"], l["type"], l["num"], l["name"])
            tx.setdefault(k, {"date": l["date"], "lines": []})["lines"].append((a, l["amount"]))
    txs = [tx[k] for k in sorted(tx)]          # by date, type, number, name
    for i, t in enumerate(txs):
        t["i"] = i
        t["total"] = sum(v for _, v in t["lines"] if v > 0)
        t["P"] = sum(v for a, v in t["lines"] if v > 0 and a in loan_accts)
        t["I"] = sum(v for a, v in t["lines"] if v > 0 and a in int_accts)
        t["O"] = [(a, v) for a, v in t["lines"] if v > 0 and a not in loan_accts and a not in int_accts]
    no_other = all(not r["other"] for r in pays)
    esc = None                       # escrow that a principal-and-interest schedule leaves out: the same extra in 3 payments or more
    if no_other:
        cnt = {}
        for p in [r for r in pays if ys <= r["date"] <= ye]:
            xs = {t["total"] - p["total"] for t in txs if -21 <= (t["date"] - p["date"]).days <= 21 and t["P"] > 0 and t["total"] > p["total"]}
            for x in xs: cnt[x] = cnt.get(x, 0) + 1
        best = sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))
        esc = best[0][0] if best and best[0][1] >= 3 else None
    used, items = set(), []
    for p in [r for r in pays if ys <= r["date"] <= ye + timedelta(days=10)]:
        win = lambda t: -21 <= (t["date"] - p["date"]).days <= 21 and t["i"] not in used
        c = [t for t in txs if win(t) and t["total"] == p["total"]]
        kind = None
        if not c and esc:            # a schedule of principal and interest only: the books' payment carries the escrow too
            c = [t for t in txs if win(t) and t["P"] > 0 and t["total"] - p["total"] == esc]; kind = "escrow" if c else None
        if not c: c = [t for t in txs if win(t) and t["P"] > 0]; kind = "amount differs"
        c.sort(key=lambda t: (abs((t["date"] - p["date"]).days), t["date"], t["i"]))
        t = c[0] if c else None
        if t: used.add(t["i"])
        if kind == "escrow": p = dict(p, other=t["total"] - p["principal"] - p["interest"], total=t["total"]); kind = None
        items.append({"p": p, "t": t, "kind": kind})
    out = []
    for n, it in enumerate(items):
        p, t, kind = it["p"], it["t"], it["kind"]
        in_year = p["date"] <= ye
        if t is None:
            if not in_year: continue
            k = "not in the books"
        elif t["date"] > ye:
            if not in_year: continue
            k = "recorded after year end"
        else:
            o = sum(v for _, v in t["O"])
            if kind: k = kind
            elif t["P"] == p["principal"] and t["I"] == p["interest"] and o == p["other"]: k = "agrees"
            elif t["P"] == 0 and t["I"] == 0: k = "booked all to " + ", ".join(sorted({a for a, _ in t["O"]}))
            elif t["I"] == 0 and t["P"] == p["total"]: k = "all to the loan"
            elif t["P"] == 0 and t["I"] == p["total"]: k = "all to interest"
            else: k = "split differs"
        it2 = {"id": f"p{n}", "kind": k, "p": p, "t": t, "transit": bool(t) and not in_year and t["date"] <= ye}
        it2["decision"] = decide.get(it2["id"], "undecided") if k in ("not in the books", "recorded after year end") else None
        out.append(it2)
    # books-only loan debits
    file_last = max(r["date"] for r in lender)
    loan_only = [t for t in txs if ys <= t["date"] <= ye and t["P"] > 0 and t["i"] not in used and t["date"] <= file_last + timedelta(days=5)]
    after_file = [t for t in txs if ys <= t["date"] <= ye and t["P"] > 0 and t["i"] not in used and t["date"] > file_last + timedelta(days=5)]
    # corrections
    corr = {}
    def add(a, v):
        if v: corr[a] = corr.get(a, 0) + v
    int_main = int_accts[0] if int_accts else "Interest expense"
    dP_tot = 0; record = []
    for it in out:
        p, t = it["p"], it["t"]
        if it["kind"] in ("not in the books", "recorded after year end"):
            if it["decision"] == "record": record.append(p)
            continue
        if it["kind"] in ("recorded after year end", "amount differs") or t is None or t["date"] > ye: continue
        dP, dI = p["principal"] - t["P"], p["interest"] - t["I"]
        add(loan, dP); add(int_main, dI); dP_tot += dP
        o = sum(v for _, v in t["O"])
        if o != p["other"]:
            for a, v in t["O"]: add(a, -v)
            add("Escrow and loan fees", p["other"])
    # proof
    bal = lambda: -sum(gl[a]["opening"] + sum(l["amount"] for l in gl[a]["lines"] if l["date"] <= ye) for a in loan_accts)
    books_end = bal()
    books_open = -sum(gl[a]["opening"] + sum(l["amount"] for l in gl[a]["lines"] if l["date"] < ys) for a in loan_accts)
    rec_p = sum(p["principal"] for p in record)
    adj_books = books_end - dP_tot - rec_p
    upto = [r for r in sorted(lender, key=lambda r: r["date"]) if r["date"] <= ye and r.get("balance") is not None]
    file_end = upto[-1]["balance"] if upto else None
    lender_end = typed_end if typed_end is not None else file_end
    transit_p = sum(it["p"]["principal"] for it in out if it["transit"])
    adj_lender = None if lender_end is None else lender_end - transit_p
    diff = None if adj_lender is None else adj_lender - adj_books
    before = [r for r in sorted(lender, key=lambda r: r["date"]) if r["date"] < ys and r.get("balance") is not None]
    in_yr = [r for r in sorted(lender, key=lambda r: r["date"]) if ys <= r["date"] <= ye]
    lender_open = before[-1]["balance"] if before else (in_yr[0]["balance"] + in_yr[0]["principal"] if in_yr and in_yr[0].get("balance") is not None else None)
    year_pays = [r for r in pays if ys <= r["date"] <= ye]
    lender_int = typed_interest if typed_interest is not None else sum(r["interest"] for r in year_pays)
    books_int = sum(it["p"]["interest"] for it in out if it["t"] and it["t"]["date"] <= ye and it["kind"] not in ("amount differs",)) + sum(p["interest"] for p in record)
    books_int_now = sum(it["t"]["I"] for it in out if it["t"] and it["t"]["date"] <= ye)
    # rate
    mp = typed_rate
    if mp is None and terms: mp = terms["mp"]
    if mp is None:
        cand = [r for r in year_pays if r["interest"] > 0 and r.get("balance") is not None]
        if cand:
            r = max(cand, key=lambda r: (r["balance"] + r["principal"], r["date"]))
            mp = rhu(r["interest"] * 1_200_000, r["balance"] + r["principal"])
    # current portion
    after = [r for r in pays if r["date"] > ye]
    if not computed and len(after) >= 12: cur = sum(r["principal"] for r in after[:12])
    elif computed: cur = sum(r["principal"] for r in after[:12])
    elif lender_end is not None and mp and year_pays:
        lp = year_pays[-1]; pay = lp["principal"] + lp["interest"]; b = lender_end; cur = 0
        for _ in range(12):
            if b <= 0: break
            i = rhu(b * mp, 1_200_000); pr = min(pay - i, b); b -= pr; cur += pr
    else: cur = None
    accrued = None
    if lender_end is not None and mp and year_pays:
        accrued = rhu(lender_end * mp * days360(year_pays[-1]["date"], ye), 36_000_000)
    adv_l = -sum(r["principal"] for r in lender if r["advance"] and ys <= r["date"] <= ye)
    adv_b = -sum(l["amount"] for a in loan_accts for l in gl[a]["lines"] if ys <= l["date"] <= ye and l["amount"] < 0)
    return {"ye": ye, "ys": ys, "loan": loan, "loanAccounts": loan_accts, "interestAccounts": int_accts, "computed": computed, "items": out,
            "booksOnly": loan_only, "afterFile": after_file, "corr": corr, "record": record, "booksEnd": books_end, "booksOpen": books_open, "adjBooks": adj_books,
            "lenderEnd": lender_end, "fileEnd": file_end, "transitP": transit_p, "adjLender": adj_lender, "diff": diff, "lenderOpen": lender_open,
            "lenderInterest": lender_int, "booksInterest": books_int, "booksInterestNow": books_int_now, "mp": mp, "current": cur, "accrued": accrued,
            "advLender": adv_l, "advBooks": adv_b, "fileInterest": sum(r["interest"] for r in year_pays)}
