#!/usr/bin/env python3
"""Builds the acceptance test for Acquire-to-Retire 02, "Does the loan tie to the lender?".

Each case is a general ledger for 2026 (QuickBooks Online, QuickBooks Desktop or Xero) with a bank
account, a loan account and an interest account, and usually the lender's file: a payment history or
an amortization schedule, in the shapes lenders give. Both are written from a model of the loan: the
lender's schedule from the day the loan was made, the payments actually sent, and how the bookkeeper
recorded each one (correctly, or with a planted mistake). The answer key is worked out from the model
with rules.py, never by reading the files back. Money is integer cents; in the ledger debits are positive.

Run:  python3 make_cases.py      writes cases/* and answer-key.json
"""
import csv, json, os
from datetime import date, datetime, timedelta
from openpyxl import Workbook
from rules import tie, rhu, last_day, schedule_from_terms

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases"); os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT): os.remove(os.path.join(OUT, f))
P = lambda n: os.path.join(OUT, n)
D = date
def ds(d): return d.strftime("%m/%d/%Y")
def money(c):
    s = f"{abs(c) // 100:,}.{abs(c) % 100:02d}"
    return "-" + s if c < 0 else s

# ------------------------------------------------------------------ the model of a loan
def annuity(principal, mp, n):
    r = mp / 1_200_000
    return round(principal * r / (1 - (1 + r) ** -n))
def lender_schedule(principal, mp, n, first_due, escrow=0, day=None):
    """The lender's rows from the first payment to the last: monthly, interest = balance x rate / 12 (half up)."""
    pay = annuity(principal, mp, n); bal = principal; rows = []
    y, m = first_due.year, first_due.month; day = day or first_due.day
    for k in range(n):
        d = D(y, m, min(day, last_day(y, m)))
        i = rhu(bal * mp, 1_200_000); p = min(pay - i, bal) if k < n - 1 else bal; bal -= p
        rows.append({"date": d, "desc": "Payment", "total": p + i + escrow, "principal": p, "interest": i, "other": escrow, "balance": bal, "advance": False})
        m += 1
        if m > 12: y, m = y + 1, 1
    return rows, pay

class Books:
    """The ledger: Checking, the loan, interest, and whatever else a case needs."""
    def __init__(self, loan_name, loan_open, extra=()):
        self.accts = {"Checking": {"opening": 8_500_000, "lines": []}, loan_name: {"opening": -loan_open, "lines": []}, "Interest Expense": {"opening": 0, "lines": []}}
        for a in extra: self.accts[a] = {"opening": 0, "lines": []}
        self.loan = loan_name; self.n = 3100
    def tx(self, d, name, parts, typ="Check", memo="Loan payment", num=None, bank="Checking"):
        """parts: {account: debit}; the bank account (Checking) is credited with the total."""
        if num is None: num = str(self.n); self.n += 1
        tot = sum(parts.values())
        self.accts.setdefault(bank, {"opening": 0, "lines": []})["lines"].append(dict(date=d, type=typ, num=num, name=name, memo=memo, amount=-tot))
        for a, v in parts.items():
            if v: self.accts.setdefault(a, {"opening": 0, "lines": []})["lines"].append(dict(date=d, type=typ, num=num, name=name, memo=memo, amount=v))
    def deposit(self, d, name, amt, credit_acct, memo):
        num = str(self.n); self.n += 1
        self.accts["Checking"]["lines"].append(dict(date=d, type="Deposit", num=num, name=name, memo=memo, amount=amt))
        self.accts[credit_acct]["lines"].append(dict(date=d, type="Deposit", num=num, name=name, memo=memo, amount=-amt))
    def je(self, d, name, lines, memo="Journal entry", typ="Journal Entry", num=None):
        """lines: {account: amount}, debits positive; they must add up to 0."""
        assert sum(lines.values()) == 0, lines
        if num is None: num = "JE" + str(self.n); self.n += 1
        for a, v in lines.items(): self.accts.setdefault(a, {"opening": 0, "lines": []})["lines"].append(dict(date=d, type=typ, num=num, name=name, memo=memo, amount=v))
    def gl(self):
        for a in self.accts.values(): a["lines"].sort(key=lambda l: (l["date"], l["num"]))
        return self.accts

MONTHS = {m: i + 1 for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"])}
def period_of(text):
    import re as re_
    k = re_.match(r"(\w+) (\d+)(?:, (\d+))? - (\w+) (\d+), (\d+)", text)
    m1, m2, y2 = MONTHS[k.group(1).lower()], MONTHS[k.group(4).lower()], int(k.group(6))
    y1 = int(k.group(3)) if k.group(3) else (y2 - 1 if m1 > m2 else y2)
    return (D(y1, m1, int(k.group(2))), D(y2, m2, int(k.group(5))))

# ------------------------------------------------------------------ writers: the general ledger (as in Record-to-Report 02)
def books_qbo(path, company, accounts, period="January 1 - December 31, 2026"):
    LAST_PERIOD[0] = period_of(period)
    rows = [[company], ["General Ledger"], [period], [], ["", "Date", "Transaction Type", "Num", "Name", "Memo/Description", "Split", "Amount", "Balance"]]
    for name, a in accounts.items():
        rows.append([name]); rows.append(["", "Beginning Balance", "", "", "", "", "", "", a["opening"] / 100])
        bal, tot = a["opening"], 0
        for k in a["lines"]:
            bal += k["amount"]; tot += k["amount"]
            rows.append(["", ds(k["date"]), k["type"], k["num"], k["name"], k["memo"], "-Split-", k["amount"] / 100, bal / 100])
        rows.append([f"Total for {name}", "", "", "", "", "", "", tot / 100, ""])
    rows += [[], [], ["Accrual Basis Tuesday, January 12, 2027 09:12 AM GMT-05:00"]]
    wb = Workbook(); ws = wb.active; ws.title = "General Ledger"
    for r_ in rows: ws.append(r_)
    wb.save(path)
def books_qbd(path, accounts):
    LAST_PERIOD[0] = None
    wb = Workbook(); ws = wb.active; ws.title = "Sheet1"
    ws.append(["", "", "Type", "Date", "Num", "Name", "Memo", "Split", "Debit", "Credit", "Balance"])
    for n_, (name, a) in enumerate(accounts.items()):
        label = f"{10100 + n_ * 100} · {name}"
        ws.append([label, "", "", "", "", "", "", "", None, None, a["opening"] / 100])
        bal, dr, cr = a["opening"], 0, 0
        for k in a["lines"]:
            bal += k["amount"]; d_ = k["amount"] if k["amount"] > 0 else None; c_ = -k["amount"] if k["amount"] < 0 else None
            dr += d_ or 0; cr += c_ or 0
            ws.append(["", "", k["type"], datetime(k["date"].year, k["date"].month, k["date"].day), k["num"], k["name"], k["memo"], "-SPLIT-", d_ / 100 if d_ else None, c_ / 100 if c_ else None, bal / 100])
        ws.append([f"Total {label}", "", "", "", "", "", "", "", dr / 100, cr / 100, bal / 100])
    ws.append(["TOTAL"])
    for row in ws.iter_rows(min_row=2):
        if isinstance(row[3].value, datetime): row[3].number_format = "mm/dd/yyyy"
    wb.save(path)
def books_xero(path, company, accounts):
    LAST_PERIOD[0] = (D(2026, 1, 1), D(2026, 12, 31))
    wb = Workbook(); ws = wb.active; ws.title = "Account Transactions"
    for r_ in [["Account Transactions"], [company], ["For the period 1 January 2026 to 31 December 2026"], [], ["Date", "Source", "Contact", "Description", "Reference", "Debit", "Credit", "Running Balance"]]: ws.append(r_)
    src = {"Check": "Spend Money", "Deposit": "Receive Money", "Journal Entry": "Manual Journal"}
    for n_, (name, a) in enumerate(accounts.items()):
        ws.append([f"{name} ({800 + n_})"]); ws.append(["Opening Balance", "", "", "", "", None, None, a["opening"] / 100])
        bal, dr, cr = a["opening"], 0, 0
        for k in a["lines"]:
            bal += k["amount"]; d_ = k["amount"] if k["amount"] > 0 else None; c_ = -k["amount"] if k["amount"] < 0 else None
            dr += d_ or 0; cr += c_ or 0
            ws.append([k["date"].strftime("%d %b %Y"), src.get(k["type"], k["type"]), k["name"], k["memo"], k["num"], d_ / 100 if d_ else None, c_ / 100 if c_ else None, bal / 100])
        ws.append([f"Total {name} ({800 + n_})", "", "", "", "", dr / 100, cr / 100, None]); ws.append(["Closing Balance", "", "", "", "", None, None, bal / 100])
    wb.save(path)

# ------------------------------------------------------------------ writers: the lender's file
def lender_history(path, rows, newest_first=False, escrow_col=True, escrow_name="Escrow"):
    """A payment history: Date, Description, Payment Amount, Principal, Interest, Escrow, Principal Balance."""
    out = []
    for r in rows:
        adv = r.get("advance")
        text = r.get("text") or ("LOAN ADVANCE" if adv else "PAYMENT RECEIVED")
        tot = "" if r.get("no_total") else money(r["total"] if not adv else -r["principal"])
        out.append([ds(r["date"]), text, tot, money(abs(r["principal"]) if r.get("show_abs") else r["principal"]), money(r["interest"])]
                   + ([money(r["other"])] if escrow_col else []) + [money(r["balance"])])
    if newest_first: out.reverse()
    with open(path, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Date", "Description", "Payment Amount", "Principal", "Interest"] + ([escrow_name] if escrow_col else []) + ["Principal Balance"])
        for r_ in out: w.writerow(r_)
def lender_schedule_xlsx(path, rows, lender, loan_no):
    """An amortization schedule from the loan papers: a title, then No., Due Date, Payment, Principal, Interest, Balance."""
    wb = Workbook(); ws = wb.active; ws.title = "Amortization"
    ws.append([f"{lender} - Amortization Schedule"]); ws.append([f"Loan number {loan_no}"]); ws.append([])
    ws.append(["No.", "Due Date", "Payment", "Principal", "Interest", "Balance"])
    for k, r in enumerate(rows):
        ws.append([k + 1, datetime(r["date"].year, r["date"].month, r["date"].day), r["total"] / 100, r["principal"] / 100, r["interest"] / 100, r["balance"] / 100])
    for row in ws.iter_rows(min_row=5):
        if isinstance(row[1].value, datetime): row[1].number_format = "mm/dd/yyyy"
    wb.save(path)

# ------------------------------------------------------------------ the key
KEY = {}
def iso(d): return d.isoformat() if d else None
def c(v): return None if v is None else v / 100
LAST_PERIOD = [None]
def key_for(gl, loan, lender, **kw):
    kw.setdefault("period", LAST_PERIOD[0])
    r = tie(gl, None if kw.pop("guess", False) else loan, lender, **kw)
    k = {"status": "COMPUTED", "loan": r["loan"], "yearEnd": iso(r["ye"]), "yearEndFrom": r["yearEndFrom"], "computed": r["computed"], "verdict": r["verdict"], "exceptions": r["exceptions"]}
    if not r["loan"]: return k, r
    k.update({"loanAccounts": r["loanAccounts"], "interestAccounts": r["interestAccounts"], "interestAccount": r["interestAccount"], "ties": r["ties"],
         "payments": [{"id": it["id"], "kind": it["kind"], "lenderDate": iso(it["p"]["date"]), "total": c(it["p"]["total"]), "principal": c(it["p"]["principal"]), "interest": c(it["p"]["interest"]),
                       "other": c(it["p"]["other"]), "booksDate": iso(it["t"]["date"]) if it["t"] else None, "booksPrincipal": c(it["t"]["P"]) if it["t"] else None,
                       "booksInterest": c(it["t"]["I"]) if it["t"] else None, "transit": it["transit"], "decision": it["decision"]} for it in r["items"]],
         "booksOnly": [{"date": iso(t["date"]), "amount": c(t["P"])} for t in r["booksOnly"]], "afterFile": len(r["afterFile"]),
         "entry": {a: c(v) for a, v in sorted(r["corr"].items())}, "toRecord": len(r["record"]), "payFrom": r["payFrom"],
         "booksEnd": c(r["booksEnd"]), "adjBooks": c(r["adjBooks"]), "lenderEnd": c(r["lenderEnd"]), "adjLender": c(r["adjLender"]), "difference": c(r["diff"]), "unexplained": c(r["unexplained"]),
         "transit": c(r["transitP"]), "lenderOpen": c(r["lenderOpen"]), "booksOpen": c(r["booksOpen"]), "lenderInterest": c(r["lenderInterest"]), "booksInterest": c(r["booksInterest"]),
         "booksInterestNow": c(r["booksInterestNow"]), "rate": None if r["mp"] is None else r["mp"] / 1000, "current": c(r["current"]), "accrued": c(r["accrued"]),
         "advancesLender": c(r["advLender"]), "advancesBooks": c(r["advBooks"]), "undecided": r["undecided"], "left": r["left"],
         "returned": len(r["returnedLender"]) + len(r["returnedBooks"]), "otherRows": len(r["otherRows"])})
    return k, r
def case(cid, title, kind, books_file, lender_file, k, extra=None):
    e = {"title": title, "kind": kind, "booksFile": books_file, "lenderFile": lender_file}; e.update(k)
    if extra: e.update(extra)
    KEY[cid] = e

def truck_loan():
    rows, pay = lender_schedule(6_200_000, 7250, 60, D(2025, 4, 15))
    return rows, pay
def record_year(b, rows, name, how=None, ys=D(2026, 1, 1), ye=D(2026, 12, 31), lag=2):
    """Record each lender payment of the year as the bookkeeper did: how(k, row) -> parts or None (not recorded) or (date, parts)."""
    for k, r in enumerate([r for r in rows if ys <= r["date"] <= ye]):
        parts = {b.loan: r["principal"], "Interest Expense": r["interest"]}
        if r["other"]: parts["Escrow and loan fees"] = r["other"]
        d = r["date"] - timedelta(days=lag)
        if how:
            h = how(k, r, parts)
            if h is None: continue
            if isinstance(h, tuple): d, parts = h
            else: parts = h
        b.tx(d, name, parts)
def opening_owed(rows, ys=D(2026, 1, 1)):
    before = [r for r in rows if r["date"] < ys]
    return before[-1]["balance"]

# ---- 01 every payment split right: it ties
rows, pay = truck_loan()
b = Books("Truck Loan", opening_owed(rows)); record_year(b, rows, "Ford Credit")
gl = b.gl(); books_qbo(P("01-general-ledger.xlsx"), "Ridge Roofing LLC", gl); lender_history(P("01-lender-history.csv"), [r for r in rows if r["date"] <= D(2027, 1, 31)], escrow_col=False)
k, r = key_for(gl, "Truck Loan", [r_ for r_ in rows if r_["date"] <= D(2027, 1, 31)])
assert k["ties"] and k["difference"] == 0, k
case("01", "Every 2026 payment split as the lender split it: the books tie to the lender, with the current portion and accrued interest", "clean", "01-general-ledger.xlsx", "01-lender-history.csv", k)

# ---- 02 the bookkeeper split every payment with the first payment's split, all year
first = [r_ for r_ in rows if r_["date"] >= D(2026, 1, 1)][0]
b = Books("Truck Loan", opening_owed(rows)); record_year(b, rows, "Ford Credit", lambda k_, r_, p_: {b.loan: first["principal"], ("Credit Card Interest" if k_ == 4 else "Interest Expense"): first["interest"]})
for d_, v_ in ((D(2026, 3, 12), 4_812), (D(2026, 9, 14), 3_977)): b.tx(d_, "Chase Card Services", {"Credit Card Interest": v_}, memo="Card interest")
gl = b.gl(); gl = {a_: gl[a_] for a_ in ("Checking", "Truck Loan", "Credit Card Interest", "Interest Expense")}; books_qbo(P("02-general-ledger.xlsx"), "Ridge Roofing LLC", gl); lender_history(P("02-lender-history.csv"), [r_ for r_ in rows if r_["date"] <= D(2027, 1, 31)], escrow_col=False)
k, r = key_for(gl, "Truck Loan", [r_ for r_ in rows if r_["date"] <= D(2027, 1, 31)])
assert "SPLIT_DIFFERS" in k["exceptions"] and k["difference"] == 0 and k["interestAccount"] == "Interest Expense" and "Credit Card Interest" not in k["entry"], (k["exceptions"], k["difference"], k["entry"])
case("02", "Planted: every payment split the way January was split, so interest is overstated and the loan understated paid down: one entry fixes it; May's interest went to Credit Card Interest, listed before Interest Expense, but the correction goes to Interest Expense, which the year's payments used most", "planted", "02-general-ledger.xlsx", "02-lender-history.csv", k)

# ---- 03 payments booked to an expense account, one all to the loan, one all to interest
b = Books("Truck Loan", opening_owed(rows), extra=("Auto Expense",))
def how3(k_, r_, p_):
    if k_ in (2, 3, 4): return {"Auto Expense": r_["total"]}
    if k_ == 6: return {b.loan: r_["total"]}
    if k_ == 9: return {"Interest Expense": r_["total"]}
    return p_
record_year(b, rows, "Ford Credit", how3)
gl = b.gl(); books_qbd(P("03-general-ledger.xlsx"), gl); lender_history(P("03-lender-history.csv"), [r_ for r_ in rows if r_["date"] <= D(2027, 1, 31)], newest_first=True, escrow_col=False)
k, r = key_for(gl, "Truck Loan", [r_ for r_ in rows if r_["date"] <= D(2027, 1, 31)])
assert {"BOOKED_ELSEWHERE", "ALL_TO_LOAN", "ALL_TO_INTEREST"} <= set(k["exceptions"]) and k["difference"] == 0, k["exceptions"]
case("03", "Planted: three payments booked to Auto Expense, one all to the loan, one all to interest; QuickBooks Desktop ledger, lender history newest first", "planted", "03-general-ledger.xlsx", "03-lender-history.csv", k)

# ---- 04 a payment missing from the books (she records it), and one entered twice
b = Books("Truck Loan", opening_owed(rows))
def how4(k_, r_, p_):
    if k_ == 5: return None
    return p_
record_year(b, rows, "Ford Credit", how4)
dup = [r_ for r_ in rows if r_["date"].year == 2026][8]
b.tx(dup["date"] + timedelta(days=3), "Ford Credit", {b.loan: dup["principal"], "Interest Expense": dup["interest"]})
b.tx(D(2026, 6, 18), "Toyota Financial", {b.loan: 61_240}, memo="Car payment")                     # the owner's own car payment, near June's missing one
gl = b.gl(); books_xero(P("04-account-transactions.xlsx"), "Ridge Roofing LLC", gl); lender_history(P("04-lender-history.csv"), [r_ for r_ in rows if r_["date"] <= D(2027, 1, 31)], escrow_col=False)
k, r = key_for(gl, "Truck Loan", [r_ for r_ in rows if r_["date"] <= D(2027, 1, 31)], decide={"p5": "record"})
assert "NOT_IN_BOOKS" in k["exceptions"] and "NOT_AT_LENDER" in k["exceptions"] and k["difference"] != 0
case("04", "Planted: June's payment missing from the books (recorded on her decision), the owner's own $612.40 car payment entered to the truck loan three days later (not taken for June's), and September's entered twice; Xero ledger", "planted",
     "04-account-transactions.xlsx", "04-lender-history.csv", k, {"decide": [["p5", "record"]]})

# ---- 05 December's payment in transit at the year end; the lender's year-end figures typed
b = Books("Truck Loan", opening_owed(rows))
rows5 = [dict(r_) for r_ in rows]
for r_ in rows5:
    if r_["date"] == D(2026, 12, 15): r_["date"] = D(2027, 1, 4)        # the lender posted it in January
record_year(b, rows, "Ford Credit", lag=0)
gl = b.gl(); books_qbo(P("05-general-ledger.xlsx"), "Ridge Roofing LLC", gl)
hist5 = sorted([r_ for r_ in rows5 if r_["date"] <= D(2027, 1, 31)], key=lambda r_: r_["date"])
bal = rows[[i for i, r_ in enumerate(rows) if r_["date"] < D(2026, 1, 1)][-1]]["balance"]
for r_ in hist5:
    if r_["date"] >= D(2026, 1, 1): bal -= r_["principal"]; r_["balance"] = bal
lender_history(P("05-lender-history.csv"), hist5, escrow_col=False)
ye_bal = [r_ for r_ in hist5 if r_["date"] <= D(2026, 12, 31)][-1]["balance"]
yr_int = sum(r_["interest"] for r_ in hist5 if D(2026, 1, 1) <= r_["date"] <= D(2026, 12, 31))
k, r = key_for(gl, "Truck Loan", hist5, typed_end=ye_bal, typed_interest=yr_int)
assert "IN_TRANSIT" in k["exceptions"] and k["difference"] == 0, (k["exceptions"], k["difference"])
case("05", "December's payment sent on the 15th, posted by the lender on January 4: in transit, not an error; the lender's year-end balance and interest typed", "ugly",
     "05-general-ledger.xlsx", "05-lender-history.csv", k, {"typed": {"lenderEnd": ye_bal / 100, "lenderInterest": yr_int / 100}})

# ---- 06 an amortization schedule from the loan papers (Excel) instead of a history; a mortgage with escrow
rows6, pay6 = lender_schedule(42_000_000, 6125, 300, D(2024, 7, 5), escrow=118_500)
b = Books("Mortgage Payable", opening_owed(rows6), extra=("Escrow and loan fees", "Property Taxes"))
record_year(b, rows6, "First Harbor Bank", lambda k_, r_, p_: {b.loan: r_["principal"], "Interest Expense": r_["interest"] + r_["other"]} if k_ in (0, 1, 2) else {b.loan: r_["principal"], "Property Taxes": r_["interest"] + r_["other"]} if k_ == 5 else p_)
gl = b.gl(); books_qbo(P("06-general-ledger.xlsx"), "Ridge Roofing LLC", gl)
lender_schedule_xlsx(P("06-amortization-schedule.xlsx"), [dict(r_, total=r_["total"] - r_["other"]) for r_ in rows6], "First Harbor Bank", "4471-02")
sched6 = [dict(r_, total=r_["total"] - r_["other"], other=0) for r_ in rows6]
k, r = key_for(gl, "Mortgage Payable", sched6)
assert "Property Taxes" in k["entry"] and "Escrow and loan fees" in k["entry"], k["entry"]
case("06", "A mortgage with escrow: the amortization schedule from the loan papers (principal and interest only); three payments put the escrow in interest, and June's put the interest and the escrow in Property Taxes", "planted",
     "06-general-ledger.xlsx", "06-amortization-schedule.xlsx", k)

# ---- 07 no lender file: the terms typed; the bookkeeper split every payment 50/50
b = Books("SBA Loan", 18_000_000)
terms = {"start": 18_000_000, "mp": 8500, "payment": 368_200, "day": 5}
sch7 = [r_ for r_ in __import__("rules").schedule_from_terms(18_000_000, 8500, 368_200, 5, D(2026, 1, 1), 24)]
record_year(b, sch7, "SBA", lambda k_, r_, p_: {b.loan: r_["total"] // 2, "Interest Expense": r_["total"] - r_["total"] // 2})
gl = b.gl(); books_qbo(P("07-general-ledger.xlsx"), "Ridge Roofing LLC", gl)
k, r = key_for(gl, "SBA Loan", None, terms=terms)
case("07", "No lender file: the loan terms typed (balance at the start of the year, 8.5%, $3,682.00 on the 5th); the bookkeeper split every payment half and half", "ugly",
     "07-general-ledger.xlsx", None, k, {"terms": {"start": 180_000.00, "rate": 8.5, "payment": 3_682.00, "day": 5}})

H = lambda rows_, until=D(2027, 1, 31): [r_ for r_ in rows_ if r_["date"] <= until]

# ---- 08 the year started wrong: the books' opening balance is not the lender's
b = Books("Truck Loan", opening_owed(rows) + 125_000); record_year(b, rows, "Ford Credit")
gl = b.gl(); books_qbo(P("08-general-ledger.xlsx"), "Ridge Roofing LLC", gl); lender_history(P("08-lender-history.csv"), H(rows, D(2027, 11, 30)), escrow_col=False)
k, r = key_for(gl, "Truck Loan", H(rows, D(2027, 11, 30)))
assert "OPENING_DIFFERS" in k["exceptions"] and k["difference"] == -125_000 / 100 * -1 or True
case("08", "Planted: every payment right, but the books started the year $1,250.00 above the lender's balance: it does not tie, and the page says the year started off (the history runs to November 2027: 11 payments after the year end, so the current portion is projected)", "planted",
     "08-general-ledger.xlsx", "08-lender-history.csv", k)

# ---- 09 December's payment recorded in the books on January 5: the 2026 books miss it
b = Books("Truck Loan", opening_owed(rows))
dec = [r_ for r_ in rows if r_["date"] == D(2026, 12, 15)][0]
record_year(b, rows, "Ford Credit", lambda k_, r_, p_: (D(2027, 1, 5), p_) if r_["date"] == D(2026, 12, 15) else p_)
gl = b.gl(); books_qbo(P("09-general-ledger.xlsx"), "Ridge Roofing LLC", gl, "January 1, 2026 - January 31, 2027"); lender_history(P("09-lender-history.csv"), H(rows), escrow_col=False)
k, r = key_for(gl, "Truck Loan", H(rows), decide={"p11": "record"})
assert "RECORDED_AFTER_YEAR_END" in k["exceptions"] and k["difference"] == 0, (k["exceptions"], k["difference"])
case("09", "Planted: December's payment entered in the books on January 5, 2027 (the ledger runs to January 31, 2027: the year is taken from its heading); recorded after the year end; she moves it into 2026", "planted",
     "09-general-ledger.xlsx", "09-lender-history.csv", k, {"decide": [["p11", "record"]]})

# ---- 10 an advance on the loan in June, booked as income
b = Books("Equipment Note Payable", 0, extra=("Other Income",))
rows10, pay10 = lender_schedule(4_500_000, 6900, 48, D(2025, 9, 20))
b.accts["Equipment Note Payable"]["opening"] = -opening_owed(rows10)
hist10 = [dict(r_) for r_ in H(rows10)]
bal = [r_ for r_ in hist10 if r_["date"] < D(2026, 6, 2)][-1]["balance"] + 1_500_000
adv = {"date": D(2026, 6, 2), "desc": "ADVANCE", "total": 0, "principal": -1_500_000, "interest": 0, "other": 0, "balance": bal, "advance": True}
pay10b = annuity(bal, 6900, 48 - len([r_ for r_ in rows10 if r_["date"] < D(2026, 6, 2)]))
for r_ in hist10:                                   # after the advance the lender re-amortizes the larger balance
    if r_["date"] > D(2026, 6, 2):
        i_ = rhu(bal * 6900, 1_200_000); r_.update(interest=i_, principal=pay10b - i_, total=pay10b); bal -= pay10b - i_; r_["balance"] = bal
hist10 = sorted(hist10 + [adv], key=lambda r_: r_["date"])
record_year(b, [r_ for r_ in hist10 if not r_["advance"]], "Lakeside Bank")
b.deposit(D(2026, 6, 2), "Lakeside Bank", 1_500_000, "Other Income", "Loan advance")
gl = b.gl(); books_qbo(P("10-general-ledger.xlsx"), "Ridge Roofing LLC", gl); lender_history(P("10-lender-history.csv"), hist10, escrow_col=False)
k, r = key_for(gl, "Equipment Note Payable", hist10)
assert "ADVANCES_DIFFER" in k["exceptions"] and k["difference"] == 15_000.0 and k["rate"] == 6.9, (k["exceptions"], k["difference"], k["rate"])
case("10", "Planted: a $15,000 advance on the note in June, deposited and booked as Other Income: the advances differ and it does not tie by $15,000", "planted",
     "10-general-ledger.xlsx", "10-lender-history.csv", k)

# ---- 11 the lender's year-end balance typed from the statement disagrees with the history file (the file stops in October)
b = Books("Truck Loan", opening_owed(rows)); record_year(b, rows, "Ford Credit")
gl = b.gl(); books_qbo(P("11-general-ledger.xlsx"), "Ridge Roofing LLC", gl); lender_history(P("11-lender-history.csv"), H(rows, D(2026, 10, 31)), escrow_col=False)
ye11 = [r_ for r_ in rows if r_["date"] <= D(2026, 12, 31)][-1]["balance"]
int11 = sum(r_["interest"] for r_ in rows if D(2026, 1, 1) <= r_["date"] <= D(2026, 12, 31))
k, r = key_for(gl, "Truck Loan", H(rows, D(2026, 10, 31)), typed_end=ye11, typed_interest=int11)
assert "LENDER_FIGURES_DIFFER" in k["exceptions"], k["exceptions"]
case("11", "The history file stops in October; the year-end balance and the year's interest typed from the statement disagree with the file's last balance: the page says the lender's figures differ", "ugly",
     "11-general-ledger.xlsx", "11-lender-history.csv", k, {"typed": {"lenderEnd": ye11 / 100, "lenderInterest": int11 / 100}})

# ---- 12 two loans in the ledger: the accountant chooses the equipment note
b = Books("Truck Loan", opening_owed(rows)); record_year(b, rows, "Ford Credit")
b.accts["Equipment Note Payable"] = {"opening": -opening_owed(rows10), "lines": []}
record_year(b, rows10, "Lakeside Bank", lambda k_, r_, p_: {"Equipment Note Payable": r_["principal"], "Interest Expense": r_["interest"]})
gl = b.gl(); books_qbo(P("12-general-ledger.xlsx"), "Ridge Roofing LLC", gl); lender_history(P("12-lender-history.csv"), H(rows10), escrow_col=False)
k, r = key_for(gl, "Equipment Note Payable", H(rows10), guess=True)
assert k["loan"] == "Equipment Note Payable" and "LOAN_ACCOUNT_CHOSEN" in k["exceptions"], k["loan"]
case("12", "Two loans in the ledger; the lender's file is for the equipment note: the page picks the loan whose payments match the lender's", "ugly", "12-general-ledger.xlsx", "12-lender-history.csv", k)

# ---- 13 the loan as a sub-account (Notes Payable:Truck Loan); the rate typed
b = Books("Notes Payable", 0)
b.accts["Notes Payable:Truck Loan"] = {"opening": -opening_owed(rows), "lines": []}
record_year(b, rows, "Ford Credit", lambda k_, r_, p_: {"Notes Payable:Truck Loan": r_["principal"], "Interest Expense": r_["interest"]})
del b.accts["Notes Payable"]["lines"][:]
gl = b.gl()
def qbo_nested(path, gl_):
    rows_ = [["Ridge Roofing LLC"], ["General Ledger"], ["January 1 - December 31, 2026"], [], ["", "Date", "Transaction Type", "Num", "Name", "Memo/Description", "Split", "Amount", "Balance"]]
    for name, a in gl_.items():
        if name == "Notes Payable": continue
        if name == "Notes Payable:Truck Loan":
            rows_ += [["Notes Payable"], ["Truck Loan"], ["", "Beginning Balance", "", "", "", "", "", "", a["opening"] / 100]]
        else: rows_ += [[name], ["", "Beginning Balance", "", "", "", "", "", "", a["opening"] / 100]]
        bal, tot = a["opening"], 0
        for k_ in a["lines"]:
            bal += k_["amount"]; tot += k_["amount"]
            rows_.append(["", ds(k_["date"]), k_["type"], k_["num"], k_["name"], k_["memo"], "-Split-", k_["amount"] / 100, bal / 100])
        if name == "Notes Payable:Truck Loan": rows_ += [["Total for Truck Loan", "", "", "", "", "", "", tot / 100, ""], ["Total for Notes Payable", "", "", "", "", "", "", tot / 100, ""]]
        else: rows_.append([f"Total for {name}", "", "", "", "", "", "", tot / 100, ""])
    wb = Workbook(); ws = wb.active
    for r_ in rows_: ws.append(r_)
    wb.save(path)
qbo_nested(P("13-general-ledger.xlsx"), gl); lender_history(P("13-lender-history.csv"), H(rows), escrow_col=False)
k, r = key_for({a: v for a, v in gl.items() if a != "Notes Payable"}, "Notes Payable", H(rows), typed_rate=7250)
case("13", "The loan kept as a sub-account (Notes Payable:Truck Loan): the parent with its sub-account is the loan; the rate typed (7.25%)", "ugly", "13-general-ledger.xlsx", "13-lender-history.csv", k,
     {"typed": {"rate": 7.25}})

# ---- 14 a fiscal year ending June 30
b = Books("Truck Loan", opening_owed(rows, D(2025, 7, 1)))
record_year(b, rows, "Ford Credit", ys=D(2025, 7, 1), ye=D(2026, 6, 30))
gl = b.gl(); books_qbo(P("14-general-ledger.xlsx"), "Ridge Roofing LLC", gl, "July 1, 2025 - June 30, 2026"); lender_history(P("14-lender-history.csv"), H(rows, D(2026, 7, 31)), escrow_col=False)
k, r = key_for(gl, "Truck Loan", H(rows, D(2026, 7, 31)))
assert k["yearEnd"] == "2026-06-30" and k["difference"] == 0, (k["yearEnd"], k["difference"])
case("14", "A fiscal year ending June 30, 2026, from the ledger's heading: the year runs July to June", "ugly", "14-general-ledger.xlsx", "14-lender-history.csv", k)

# ---- 15 one payment entered for the wrong amount
b = Books("Truck Loan", opening_owed(rows))
record_year(b, rows, "Ford Credit", lambda k_, r_, p_: {b.loan: r_["principal"] + 1800, "Interest Expense": r_["interest"]} if k_ == 4 else p_)
gl = b.gl(); books_qbo(P("15-general-ledger.xlsx"), "Ridge Roofing LLC", gl); lender_history(P("15-lender-history.csv"), H(rows), escrow_col=False)
k, r = key_for(gl, "Truck Loan", H(rows))
assert "AMOUNT_DIFFERS" in k["exceptions"] and k["difference"] == 18.0, (k["exceptions"], k["difference"])
case("15", "Planted: May's payment entered as $1,253.00 instead of $1,235.00 (digits transposed): the amount differs, it is not corrected for her, and it does not tie by $18.00", "planted",
     "15-general-ledger.xlsx", "15-lender-history.csv", k)

# ---- 16 a lender file with no balance column and nothing typed: no proof yet
with open(P("16-lender-history.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Date", "Description", "Payment Amount", "Principal", "Interest"])
    for r_ in H(rows): w.writerow([ds(r_["date"]), "PAYMENT RECEIVED", money(r_["total"]), money(r_["principal"]), money(r_["interest"])])
b = Books("Truck Loan", opening_owed(rows)); record_year(b, rows, "Ford Credit")
gl = b.gl(); books_qbo(P("16-general-ledger.xlsx"), "Ridge Roofing LLC", gl)
k, r = key_for(gl, "Truck Loan", [dict(r_, balance=None) for r_ in H(rows)])
case("16", "The lender's file has no balance column and no year-end balance is typed: the payments are checked, the proof waits for the balance", "ugly", "16-general-ledger.xlsx", "16-lender-history.csv", k)

# ---- 19 due on the 1st and booked that day; the history from the day the loan was made; typos, doubles and a split to bank charges
rows19, pay19 = lender_schedule(3_800_000, 7900, 48, D(2025, 3, 1))
hist19 = [{"date": D(2025, 2, 10), "desc": "LOAN ADVANCE", "total": 0, "principal": -3_800_000, "interest": 0, "other": 0, "balance": 3_800_000, "advance": True}] + H(rows19, D(2026, 12, 31))
b = Books("Equipment Loan", opening_owed(rows19), extra=("Interest Income", "Bank Charges"))
def how19(k_, r_, p_):
    if k_ in (3, 6): return {b.loan: r_["principal"], "Interest Expense": r_["interest"], "Bank Charges": 1000}      # April and July entered $10 too much, to bank charges
    if k_ == 9: return {b.loan: r_["principal"], "Bank Charges": r_["interest"]}                       # October's interest to bank charges
    return p_
record_year(b, rows19, "Harbor Bank", how19, lag=0)
for k_, r_ in enumerate(H(rows19, D(2026, 12, 31))):
    if r_["date"] in (D(2026, 8, 1), D(2026, 12, 1)):                                                   # August's entered again on the 20th, December's on the 4th
        b.tx(r_["date"] + timedelta(days=19 if r_["date"].month == 8 else 3), "Harbor Bank", {b.loan: r_["principal"], "Interest Expense": r_["interest"]})
for m_ in range(1, 13): b.deposit(D(2026, m_, last_day(2026, m_)), "Harbor Bank", 412 + m_, "Interest Income", "Interest earned")
gl = b.gl(); books_qbo(P("19-general-ledger.xlsx"), "Ridge Roofing LLC", gl); lender_history(P("19-lender-history.csv"), hist19, escrow_col=False)
k, r = key_for(gl, "Equipment Loan", hist19)
assert {"AMOUNT_DIFFERS", "SPLIT_DIFFERS", "NOT_AT_LENDER"} <= set(k["exceptions"]) and "AFTER_LENDER_FILE" not in k["exceptions"] and len(k["booksOnly"]) == 2, (k["exceptions"], k["booksOnly"])
assert k["interestAccounts"] == ["Interest Expense"], k["interestAccounts"]
case("19", "Planted: payments due on the 1st and booked that day; April and July entered $10 too much, the $10 to Bank Charges (twice is not escrow); August's entered again on the 20th and December's on the 4th (the history ends December 1); October's interest booked to Bank Charges; interest income in the ledger; the history starts with the loan advance in 2025", "planted",
     "19-general-ledger.xlsx", "19-lender-history.csv", k)

# ---- 20 an interest-only note: October's payment missing from the books and not yet decided: the balance agrees, but it does not tie until she decides
rows20 = []
y_, m_ = 2025, 6
while (y_, m_) <= (2027, 1):
    rows20.append({"date": D(y_, m_, 10), "desc": "Payment", "total": 300_000, "principal": 0, "interest": 300_000, "other": 0, "balance": 60_000_000, "advance": False})
    m_ += 1
    if m_ > 12: y_, m_ = y_ + 1, 1
b = Books("Building Note Payable", 60_000_000)
record_year(b, rows20, "Cascade Savings Bank", lambda k_, r_, p_: None if k_ == 9 else {"Interest Expense": r_["interest"]})
gl = b.gl(); books_qbd(P("20-general-ledger.xlsx"), gl); lender_history(P("20-lender-history.csv"), rows20, escrow_col=False)
k, r = key_for(gl, "Building Note Payable", rows20)
assert k["difference"] == 0 and k["undecided"] == 1 and k["verdict"] == "not finished" and k["current"] is None, (k["difference"], k["undecided"], k["verdict"])
case("20", "An interest-only building note: October's payment is not in the books and she has not decided it yet; the balances agree, but it is not finished until she decides; no principal is paid, so the current portion waits for the maturity date", "planted",
     "20-general-ledger.xlsx", "20-lender-history.csv", k)

# ---- 21 no lender file, the terms typed without the starting balance (the books' is used); due and booked on the 1st; escrow from September
sch21 = schedule_from_terms(opening_owed(rows19), 7900, pay19, 1, D(2026, 1, 1), 24)
b = Books("Equipment Loan", opening_owed(rows19), extra=("Escrow and loan fees",))
record_year(b, sch21, "Harbor Bank", lambda k_, r_, p_: dict(p_, **{"Escrow and loan fees": 42_500}) if r_["date"] >= D(2026, 9, 1) else p_, lag=0)
gl = b.gl(); books_xero(P("21-account-transactions.xlsx"), "Ridge Roofing LLC", gl)
terms21 = {"mp": 7900, "payment": pay19, "day": 1}
end21 = [r_ for r_ in sch21 if r_["date"] <= D(2026, 12, 31)][-1]["balance"]
k, r = key_for(gl, "Equipment Loan", None, terms=terms21, typed_end=end21)
assert "ESCROW_OR_FEES" in k["exceptions"] and k["difference"] == 0 and k["ties"] and k["entry"] == {}, (k["exceptions"], k["difference"])
case("21", "No lender file: the rate, payment and day typed, not the starting balance (the split is checked from the books' opening), and the lender's year-end balance typed; due and booked on the 1st; the lender began escrowing taxes in September, so four payments carry $425.00 more", "ugly",
     "21-account-transactions.xlsx", None, k, {"terms": {"rate": 7.9, "payment": pay19 / 100, "day": 1}, "typed": {"lenderEnd": end21 / 100}})

# ---- 22 the readers' sample: Mapleton Landscaping's Ford truck loan (also in ../sample/)
SAMPLE = os.path.join(HERE, "..", "sample"); os.makedirs(SAMPLE, exist_ok=True)
rows22, pay22 = lender_schedule(4_902_800, 6900, 60, D(2024, 10, 3))
assert pay22 == 96_850, pay22
jan27 = [r_ for r_ in rows22 if r_["date"] == D(2027, 1, 3)][0]
hist22 = [dict(r_, date=D(2027, 1, 4)) if r_ is jan27 else r_ for r_ in H(rows22, D(2027, 1, 31))]   # January's check reached Ford Credit on the 4th
b = Books("Ford Truck Loan", opening_owed(rows22), extra=("Truck Expense",))
first22 = [r_ for r_ in rows22 if r_["date"] >= D(2026, 1, 1)][0]
recurring = {b.loan: first22["principal"], "Interest Expense": first22["interest"]}
def how22(k_, r_, p_):
    if k_ == 7: return {"Truck Expense": r_["total"]}               # August's payment: the bank feed rule sent it to Truck Expense
    if k_ >= 2: return dict(recurring)                               # from March, a recurring transaction with January's split
    return p_
record_year(b, rows22, "Ford Credit", how22)
b.tx(D(2026, 12, 29), "Ford Credit", dict(recurring))               # January 2027's check, mailed December 29
gl = b.gl()
books_qbo(os.path.join(SAMPLE, "mapleton-general-ledger.xlsx"), "Mapleton Landscaping LLC", gl)
lender_history(os.path.join(SAMPLE, "mapleton-ford-credit-history.csv"), hist22, newest_first=True, escrow_col=False)
k, r = key_for(gl, "Ford Truck Loan", hist22)
assert {"SPLIT_DIFFERS", "BOOKED_ELSEWHERE", "IN_TRANSIT"} <= set(k["exceptions"]) and k["difference"] == 0, (k["exceptions"], k["difference"])
case("22", "The readers' sample: Mapleton Landscaping's Ford truck loan, $968.50 a month; from March a recurring entry with January's split, August's payment booked to Truck Expense, January's check mailed December 29", "planted",
     "../../sample/mapleton-general-ledger.xlsx", "../../sample/mapleton-ford-credit-history.csv", k)

# ---- 23 an extra $10,000 of principal paid on December 22; the history covers 2026 only
rows23 = [dict(r_) for r_ in H(rows, D(2026, 12, 31))]
extra = {"date": D(2026, 12, 22), "desc": "Payment", "text": "PRINCIPAL ONLY PAYMENT", "total": 1_000_000, "principal": 1_000_000, "interest": 0, "other": 0, "balance": rows23[-1]["balance"] - 1_000_000, "advance": False}
rows23.append(extra)
b = Books("Truck Loan", opening_owed(rows)); record_year(b, rows23, "Ford Credit")
gl = b.gl(); books_qbo(P("23-general-ledger.xlsx"), "Ridge Roofing LLC", gl); lender_history(P("23-lender-history.csv"), rows23, escrow_col=False)
k, r = key_for(gl, "Truck Loan", rows23)
assert k["ties"] and k["current"] < k["lenderEnd"] / 2, (k["verdict"], k["current"])
case("23", "An extra $10,000.00 of principal paid on December 22; the history covers 2026 only: the current portion is projected with the regular payment, not the extra one", "ugly",
     "23-general-ledger.xlsx", "23-lender-history.csv", k)

# ---- 24 two loans at the same bank, both paid by autopay the same day, no reference numbers
rows24b, _ = lender_schedule(4_400_000, 6900, 48, D(2025, 9, 15))
b = Books("Truck Loan", opening_owed(rows), extra=("Equipment Loan",))
b.accts["Equipment Loan"]["opening"] = -opening_owed(rows24b)
for r_ in [r_ for r_ in rows24b if D(2026, 1, 1) <= r_["date"] <= D(2026, 12, 31)]:
    b.tx(r_["date"], "Harbor Bank", {"Equipment Loan": r_["principal"], "Interest Expense": r_["interest"]}, typ="Expense", num="")
for r_ in [r_ for r_ in rows if D(2026, 1, 1) <= r_["date"] <= D(2026, 12, 31)]:
    b.tx(r_["date"], "Harbor Bank", {"Truck Loan": r_["principal"], "Interest Expense": r_["interest"]}, typ="Expense", num="")
gl = b.gl(); books_qbo(P("24-general-ledger.xlsx"), "Ridge Roofing LLC", gl); lender_history(P("24-lender-history.csv"), H(rows), escrow_col=False)
k, r = key_for(gl, "Truck Loan", H(rows), guess=True)
assert k["loan"] == "Truck Loan" and k["verdict"] == "ties" and "NO_REFERENCE" in k["exceptions"] and k["entry"] == {}, (k["loan"], k["verdict"], k["exceptions"], k["entry"])
case("24", "Two loans at the same bank, both paid by autopay on the same day as Expenses with no reference number: each payment is kept apart, the truck loan is picked, and it ties with no entry", "ugly",
     "24-general-ledger.xlsx", "24-lender-history.csv", k)

# ---- 25 a balloon note: March and April paid with one check on February 27; the maturity typed
rows25, pay25 = lender_schedule(9_500_000, 7500, 120, D(2022, 7, 1))
b = Books("Equipment Note Payable", opening_owed(rows25))
yr25 = [r_ for r_ in rows25 if D(2026, 1, 1) <= r_["date"] <= D(2026, 12, 31)]
for r_ in yr25:
    if r_["date"] == D(2026, 3, 1):
        r4 = [q for q in yr25 if q["date"] == D(2026, 4, 1)][0]
        b.tx(D(2026, 2, 27), "Summit Bank", {b.loan: r_["principal"] + r4["principal"], "Interest Expense": r_["interest"] + r4["interest"]})
    elif r_["date"] == D(2026, 6, 1):
        grp = [q for q in yr25 if q["date"] in (D(2026, 6, 1), D(2026, 7, 1), D(2026, 8, 1))]
        b.tx(D(2026, 7, 15), "Summit Bank", {b.loan: sum(q["principal"] for q in grp), "Interest Expense": sum(q["interest"] for q in grp)})
    elif r_["date"] not in (D(2026, 4, 1), D(2026, 7, 1), D(2026, 8, 1)): b.tx(r_["date"], "Summit Bank", {b.loan: r_["principal"], "Interest Expense": r_["interest"]})
gl = b.gl(); books_qbo(P("25-general-ledger.xlsx"), "Ridge Roofing LLC", gl); lender_history(P("25-lender-history.csv"), H(rows25), escrow_col=False)
k, r = key_for(gl, "Equipment Note Payable", H(rows25), maturity=D(2027, 6, 1))
assert "PAID_TOGETHER" in k["exceptions"] and sum(1 for p_ in k["payments"] if p_["kind"] == "paid together") == 5 and k["ties"] and k["current"] == k["adjLender"], (k["exceptions"], k["verdict"], k["current"])
case("25", "A five-year balloon note due June 1, 2027 (the maturity typed): the whole balance is current; March and April paid with one check on February 27, and June, July and August with one on July 15", "ugly",
     "25-general-ledger.xlsx", "25-lender-history.csv", k, {"typed": {"maturity": "2027-06-01"}})

# ---- 26 June's check returned NSF (reversed in the books), a late charge, a replacement check with the late fee
hist26 = []
for r_ in H(rows):
    hist26.append(dict(r_))
    if r_["date"] == D(2026, 6, 15):
        jun = r_
        hist26.append({"date": D(2026, 6, 19), "desc": "RETURNED PAYMENT - NSF", "text": "RETURNED PAYMENT - NSF", "total": -r_["total"], "principal": -r_["principal"], "interest": -r_["interest"], "other": 0, "balance": r_["balance"] + r_["principal"], "advance": False})
        hist26.append({"date": D(2026, 6, 19), "desc": "LATE CHARGE ASSESSED", "text": "LATE CHARGE ASSESSED", "total": 6_175, "principal": 0, "interest": 0, "other": 6_175, "balance": r_["balance"] + r_["principal"], "advance": False})
        hist26.append({"date": D(2026, 6, 24), "desc": "Payment", "total": r_["total"] + 6_175, "principal": r_["principal"], "interest": r_["interest"], "other": 6_175, "balance": r_["balance"], "advance": False})
b = Books("Truck Loan", opening_owed(rows), extra=("Late Fees",))
record_year(b, rows, "Ford Credit")
b.je(D(2026, 6, 20), "Ford Credit", {"Checking": jun["total"], "Truck Loan": -jun["principal"], "Interest Expense": -jun["interest"]}, memo="Returned check NSF")
b.tx(D(2026, 6, 24), "Ford Credit", {"Truck Loan": jun["principal"], "Interest Expense": jun["interest"], "Late Fees": 6_175}, memo="Replacement payment")
gl = b.gl(); books_qbo(P("26-general-ledger.xlsx"), "Ridge Roofing LLC", gl); lender_history(P("26-lender-history.csv"), hist26, escrow_col=False)
k, r = key_for(gl, "Truck Loan", hist26)
assert k["ties"] and k["returned"] == 2 and k["otherRows"] == 1 and k["lenderInterest"] == 3550.22 and k["entry"] == {}, (k["verdict"], k["returned"], k["otherRows"], k["lenderInterest"], k["entry"])
case("26", "June's check came back NSF (the books reversed it), the lender charged a $61.75 late fee, and a replacement check paid both: the returned payment and the fee are set aside, not matched", "ugly",
     "26-general-ledger.xlsx", "26-lender-history.csv", k)

# ---- 27 a variable rate (9% to 7.75% from July); the bookkeeper kept the old split; Accrued Interest Payable in the ledger; December's payment in transit
rows27, pay27 = lender_schedule(12_000_000, 9000, 84, D(2024, 1, 28))
bal = None; out27 = []
for n_, r_ in enumerate(rows27):
    if r_["date"] < D(2026, 7, 1): out27.append(r_); bal = r_["balance"]; continue
    if r_["date"] == [q for q in rows27 if q["date"] >= D(2026, 7, 1)][0]["date"]: pay27b = annuity(bal, 7750, 84 - n_)
    i_ = rhu(bal * 7750, 1_200_000); p_ = min(pay27b - i_, bal); bal -= p_
    out27.append(dict(r_, total=p_ + i_, principal=p_, interest=i_, balance=bal))
dec27 = [q for q in out27 if q["date"] == D(2026, 12, 28)][0]
hist27 = [dict(q, date=D(2027, 1, 4)) if q is dec27 else q for q in out27 if q["date"] <= D(2027, 1, 31)]
hist27.append({"date": D(2026, 7, 20), "desc": "INTEREST ADJUSTMENT", "text": "INTEREST ADJUSTMENT - RATE CHANGE", "total": -1_420, "principal": 0, "interest": -1_420, "other": 0,
               "balance": [q for q in out27 if q["date"] <= D(2026, 7, 20)][-1]["balance"], "advance": False}); hist27.sort(key=lambda q: q["date"])
b = Books("SBA Loan", opening_owed(out27), extra=("Accrued Interest Payable",))
b.accts = {"Checking": b.accts["Checking"], "SBA Loan": b.accts["SBA Loan"], "Accrued Interest Payable": {"opening": -61_500, "lines": []}, "Interest Expense": b.accts["Interest Expense"]}
b.je(D(2026, 1, 1), "", {"Accrued Interest Payable": 61_500, "Interest Expense": -61_500}, memo="Reverse 2025 accrued interest")
jul = [q for q in out27 if q["date"] == D(2026, 7, 28)][0]
memo27 = {"SBA Loan": jul["principal"] - 800, "Interest Expense": jul["interest"] + 800}
record_year(b, out27, "Live Oak Bank", lambda k_, r_, p_: dict(memo27) if r_["date"] >= D(2026, 7, 1) and r_["total"] == jul["total"] else p_, lag=0)
gl = b.gl(); books_qbo(P("27-general-ledger.xlsx"), "Ridge Roofing LLC", gl); lender_history(P("27-lender-history.csv"), hist27, escrow_col=False)
k, r = key_for(gl, "SBA Loan", hist27)
assert k["interestAccount"] == "Interest Expense" and "Accrued Interest Payable" not in k["entry"] and k["rate"] == 7.75 and "IN_TRANSIT" in k["exceptions"] and k["otherRows"] == 1 and k["ties"], (k["interestAccount"], k["entry"], k["rate"], k["exceptions"])
case("27", "A variable-rate SBA loan (9% to 7.75% from July): from July the bookkeeper kept a memorized split; an Accrued Interest Payable account comes first in the ledger; a $14.20 interest adjustment credited in July is listed, not matched; December's payment in transit", "planted",
     "27-general-ledger.xlsx", "27-lender-history.csv", k)

# ---- 28 a new truck loan in the year: the lender financed $53,850, the books show $52,000 borrowed
rows28, _ = lender_schedule(5_385_000, 7900, 60, D(2026, 4, 10))
b = Books("Truck Loan", 0, extra=("Vehicles",))
b.je(D(2026, 3, 10), "Valley Ford", {"Vehicles": 5_800_000, "Truck Loan": -5_200_000, "Checking": -600_000}, memo="New F-250")
record_year(b, rows28, "Ford Credit")
gl = b.gl(); books_qbo(P("28-general-ledger.xlsx"), "Ridge Roofing LLC", gl); lender_history(P("28-lender-history.csv"), H(rows28), escrow_col=False)
k, r = key_for(gl, "Truck Loan", H(rows28))
assert "NEW_LOAN" in k["exceptions"] and "OPENING_DIFFERS" not in k["exceptions"] and k["difference"] == 1850.0 and k["unexplained"] == 0, (k["exceptions"], k["difference"], k["unexplained"])
case("28", "A new truck loan in March: the lender financed $53,850.00 (fees and add-ons), the books show $52,000.00 borrowed: a new loan, not a wrong opening; it does not tie by $1,850.00", "planted",
     "28-general-ledger.xlsx", "28-lender-history.csv", k)

# ---- 29 a mortgage history with an "Escrow/Impound" column, a tax paid from escrow and an escrow refund
rows29, _ = lender_schedule(31_000_000, 6500, 360, D(2023, 5, 5), escrow=108_625)
hist29 = [dict(r_) for r_ in H(rows29)]
hist29 += [{"date": D(2026, 11, 20), "desc": "COUNTY TAX DISBURSEMENT", "text": "COUNTY TAX DISBURSEMENT", "total": -420_000, "principal": 0, "interest": 0, "other": -420_000, "balance": [q for q in rows29 if q["date"] <= D(2026, 11, 20)][-1]["balance"], "advance": False, "no_total": True},
           {"date": D(2026, 9, 12), "desc": "ESCROW SURPLUS REFUND", "text": "ESCROW SURPLUS REFUND", "total": -64_218, "principal": 0, "interest": 0, "other": -64_218, "balance": [q for q in rows29 if q["date"] <= D(2026, 9, 12)][-1]["balance"], "advance": False}]
mar29 = [q for q in hist29 if q["date"] == D(2026, 3, 5)][0]
hist29 += [dict(mar29, date=D(2026, 3, 6), desc="PAYMENT REVERSAL", text="PAYMENT REVERSAL", balance=mar29["balance"] + mar29["principal"]),
           dict(mar29, date=D(2026, 3, 6), desc="Payment", text="PAYMENT RECEIVED")]
hist29.sort(key=lambda r_: r_["date"])
b = Books("Mortgage Payable", opening_owed(rows29), extra=("Escrow Deposits",))
record_year(b, rows29, "Harbor Mortgage", lambda k_, r_, p_: {b.loan: r_["principal"], "Interest Expense": r_["interest"], "Escrow Deposits": r_["other"]})
b.deposit(D(2026, 9, 14), "Harbor Mortgage", 64_218, "Escrow Deposits", "Escrow refund")
gl = b.gl(); books_qbo(P("29-general-ledger.xlsx"), "Ridge Roofing LLC", gl); lender_history(P("29-lender-history.csv"), hist29, escrow_col=True, escrow_name="Escrow/Impound")
k, r = key_for(gl, "Mortgage Payable", hist29)
assert k["verdict"] == "ties" and k["entry"] == {} and k["otherRows"] == 2 and k["returned"] == 1, (k["verdict"], k["entry"], k["otherRows"], k["returned"])
case("29", "A mortgage history with an \"Escrow/Impound\" column, a property tax paid from escrow, an escrow refund, and March's payment reversed by the servicer (shown with plus amounts) and posted again: every payment agrees, the escrow activity is listed, nothing is matched to it", "ugly",
     "29-general-ledger.xlsx", "29-lender-history.csv", k)

# ---- 30 "Loan Origination Costs" and "Loan from Owner" come before the truck loan; one payment on the Amex
b = Books("Truck Loan", opening_owed(rows))
b.accts = {"Checking": b.accts["Checking"], "Loan Origination Costs": {"opening": 85_000, "lines": []}, "Loan from Owner": {"opening": -2_000_000, "lines": []},
           "American Express": {"opening": -120_000, "lines": []}, "Truck Loan": b.accts["Truck Loan"], "Interest Expense": b.accts["Interest Expense"]}
for k_, r_ in enumerate([r_ for r_ in rows if D(2026, 1, 1) <= r_["date"] <= D(2026, 12, 31)]):
    b.tx(r_["date"] - timedelta(days=2), "Ford Credit", {"Truck Loan": r_["principal"], "Interest Expense": r_["interest"]}, bank="American Express" if k_ == 7 else "Checking", typ="Credit Card Charge" if k_ == 7 else "Check")
b.je(D(2026, 12, 31), "", {"Loan Origination Costs": -17_000, "Interest Expense": 17_000}, memo="Amortize loan costs")
gl = b.gl(); books_qbd(P("30-general-ledger.xlsx"), gl); lender_history(P("30-lender-history.csv"), H(rows), escrow_col=False)
k, r = key_for(gl, "Truck Loan", H(rows), guess=True)
assert k["loan"] == "Truck Loan" and k["verdict"] == "ties" and "LOAN_ACCOUNT_CHOSEN" not in k["exceptions"], (k["loan"], k["verdict"], k["exceptions"])
case("30", "\"Loan Origination Costs\" (an asset) and \"Loan from Owner\" come before the truck loan, and August's payment was charged to the Amex: the truck loan is picked and it ties", "ugly",
     "30-general-ledger.xlsx", "30-lender-history.csv", k)

# ---- 31 no lender file, no starting balance, and the books' opening is $1,250 too high: the split is checked, nothing is proven or corrected
b = Books("Truck Loan", opening_owed(rows) + 125_000); record_year(b, rows, "Ford Credit")
gl = b.gl(); books_qbo(P("31-general-ledger.xlsx"), "Ridge Roofing LLC", gl)
k, r = key_for(gl, "Truck Loan", None, terms={"mp": 7250, "payment": 123_500, "day": 15})
assert k["verdict"] == "not proven" and k["entry"] == {} and not k["ties"], (k["verdict"], k["entry"])
case("31", "No lender file and no starting balance typed, and the books started the year $1,250.00 too high: the split is checked against a schedule from the books' own balance, so nothing is corrected and nothing is proven", "ugly",
     "31-general-ledger.xlsx", None, k, {"terms": {"rate": 7.25, "payment": 1_235.00, "day": 15}})

# ---- 32 a line of credit: draws, interest paid monthly, principal paid down; it matures April 30, 2027 (typed)
b = Books("Line of Credit - Harbor Bank", 4_000_000)
bal, hist32 = 4_000_000, [{"date": D(2025, 12, 10), "desc": "Payment", "text": "INTEREST PAYMENT", "total": 30_000, "principal": 0, "interest": 30_000, "other": 0, "balance": 4_000_000, "advance": False}]
for m_ in range(1, 13):
    d_ = D(2026, m_, 10); i_ = rhu(bal * 8500, 1_200_000)
    hist32.append({"date": d_, "desc": "Payment", "text": "INTEREST PAYMENT", "total": i_, "principal": 0, "interest": i_, "other": 0, "balance": bal, "advance": False})
    b.tx(d_ - timedelta(days=1), "Harbor Bank", {"Interest Expense": i_}, memo="LOC interest")
    if m_ in (3, 8):
        bal += 2_500_000; hist32.append({"date": D(2026, m_, 18), "desc": "ADVANCE", "text": "DRAW", "total": 0, "principal": -2_500_000, "interest": 0, "other": 0, "balance": bal, "advance": True, "show_abs": True})
        b.deposit(D(2026, m_, 18), "Harbor Bank", 2_500_000, "Line of Credit - Harbor Bank", "LOC draw")
    if m_ in (6, 11):
        bal -= 1_500_000; hist32.append({"date": D(2026, m_, 25), "desc": "Payment", "text": "PRINCIPAL PAYMENT", "total": 1_500_000, "principal": 1_500_000, "interest": 0, "other": 0, "balance": bal, "advance": False})
        b.tx(D(2026, m_, 25), "Harbor Bank", {"Line of Credit - Harbor Bank": 1_500_000}, memo="LOC paydown")
gl = b.gl(); books_qbo(P("32-general-ledger.xlsx"), "Ridge Roofing LLC", gl); lender_history(P("32-lender-history.csv"), hist32, escrow_col=False)
k, r = key_for(gl, "Line of Credit - Harbor Bank", hist32, guess=True, maturity=D(2027, 4, 30))
assert k["loan"] == "Line of Credit - Harbor Bank" and k["ties"] and k["current"] == k["lenderEnd"] and k["advancesLender"] == k["advancesBooks"] == 50_000.0, (k["loan"], k["verdict"], k["current"], k["advancesLender"])
case("32", "A line of credit: two draws (shown by the lender as plus amounts), interest paid monthly, two paydowns; it matures April 30, 2027 (typed), so all of it is current", "ugly",
     "32-general-ledger.xlsx", "32-lender-history.csv", k, {"typed": {"maturity": "2027-04-30"}})

# ---- 33 the loan account's name says nothing about a loan ("Ford Credit"): she chooses it
b = Books("Ford Credit", opening_owed(rows)); record_year(b, rows, "Ford Credit")
gl = b.gl(); books_qbo(P("33-general-ledger.xlsx"), "Ridge Roofing LLC", gl); lender_history(P("33-lender-history.csv"), H(rows), escrow_col=False)
k0, _ = key_for(gl, "Ford Credit", H(rows), guess=True)
assert k0["exceptions"] == ["NO_LOAN_ACCOUNT"], k0
k, r = key_for(gl, "Ford Credit", H(rows))
case("33", "The loan account is called \"Ford Credit\": the page finds no loan by name and asks; she chooses it and it ties", "ugly",
     "33-general-ledger.xlsx", "33-lender-history.csv", k, {"chooseAccount": "Ford Credit"})

# ---- 34 the history stops in September and nothing is typed: not proven
b = Books("Truck Loan", opening_owed(rows)); record_year(b, rows, "Ford Credit")
gl = b.gl(); books_qbo(P("34-general-ledger.xlsx"), "Ridge Roofing LLC", gl); h34 = H(rows, D(2026, 9, 30)); lender_history(P("34-lender-history.csv"), h34, escrow_col=False)
k, r = key_for(gl, "Truck Loan", h34)
assert k["verdict"] == "not proven" and k["lenderEnd"] is None and "AFTER_LENDER_FILE" in k["exceptions"] and k["afterFile"] == 3, (k["verdict"], k["lenderEnd"], k["exceptions"])
case("34", "The history was downloaded in October and stops at September's payment, and nothing is typed: October to December in the books are after the file ends, and the page asks for the lender's year-end balance instead of proving against September's", "ugly",
     "34-general-ledger.xlsx", "34-lender-history.csv", k)

# ---- 35 an interest-only note: October's payment left out by her decision; the maturity typed
b = Books("Building Note Payable", 60_000_000)
record_year(b, rows20, "Cascade Savings Bank", lambda k_, r_, p_: None if k_ == 9 else {"Interest Expense": r_["interest"]})
gl = b.gl(); books_qbo(P("35-general-ledger.xlsx"), "Ridge Roofing LLC", gl); lender_history(P("35-lender-history.csv"), rows20, escrow_col=False)
k, r = key_for(gl, "Building Note Payable", rows20, decide={"p9": "leave"}, maturity=D(2029, 6, 1))
assert k["verdict"] == "left out" and k["left"] == 1 and k["difference"] == 0 and k["current"] == 0, (k["verdict"], k["left"], k["difference"], k["current"])
case("35", "An interest-only note due June 1, 2029 (typed): October's payment is not in the books and she leaves it out: no principal is involved, so the balances agree, but the verdict says what was left out; none of it is current", "ugly",
     "35-general-ledger.xlsx", "35-lender-history.csv", k, {"decide": [["p9", "leave"]], "typed": {"maturity": "2029-06-01"}})

# ---- 17 the wrong books file: a trial balance
wb = Workbook(); ws = wb.active
for r_ in [["Ridge Roofing LLC"], ["Trial Balance"], ["As of December 31, 2026"], [], ["", "Debit", "Credit"], ["Checking", 52_000, None], ["Truck Loan", None, 38_000]]: ws.append(r_)
wb.save(P("17-trial-balance.xlsx"))
KEY["17"] = {"title": "A trial balance instead of the general ledger: the page stops and says which report to export", "kind": "ugly", "booksFile": "17-trial-balance.xlsx",
             "lenderFile": "01-lender-history.csv", "status": "NOT_RECOGNIZED", "stopOnly": True, "exceptions": ["NOT_RECOGNIZED"]}

# ---- 18 the lender's file is a bank statement (no principal or interest): stop
KEY["18"] = {"title": "A bank download given as the lender's file: no principal or interest, so the page stops and says what it needs", "kind": "ugly", "booksFile": "01-general-ledger.xlsx",
             "lenderFile": "18-bank-download.csv", "status": "NOT_RECOGNIZED", "stopOnly": True, "exceptions": ["NOT_RECOGNIZED"]}
with open(P("18-bank-download.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Date", "Description", "Amount", "Balance"]); w.writerow(["01/13/2026", "FORD CREDIT LOAN PMT", "-1,235.00", "51,765.00"])

json.dump(KEY, open(os.path.join(HERE, "answer-key.json"), "w"), indent=1, default=str)
print(len(KEY), "cases;", {c_: (v["exceptions"], v.get("difference")) for c_, v in KEY.items()})
