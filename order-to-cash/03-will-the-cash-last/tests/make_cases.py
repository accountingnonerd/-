#!/usr/bin/env python3
"""Builds the acceptance test for Order-to-Cash 03, "Will the cash last?".

Each case is three files for one invented business: the bank's download for the last few months, the
A/R aging detail and the A/P aging detail, as of the bank's last day, in the layouts of QuickBooks
Online, QuickBooks Desktop or Xero. They are written from a model of the business: customers who pay
on time or late, vendors, payroll every two weeks, rent, a loan, card deposits. What was paid by the
last day is in the bank; what was not is open in the agings. The answer key is worked out from the
model's records with rules.py, never by reading the files back. Money is integer cents.

Run:  python3 make_cases.py      writes cases/* and answer-key.json
"""
import calendar, csv, json, os, random
from datetime import date, datetime, timedelta
from openpyxl import Workbook
from rules import forecast

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cases"); os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT): os.remove(os.path.join(OUT, f))
P = lambda n: os.path.join(OUT, n)
D = date
def ds(d): return d.strftime("%m/%d/%Y")
def money(c, dollar=False, paren=False):
    s = f"{abs(c) // 100:,}.{abs(c) % 100:02d}"
    if dollar: s = "$" + s
    return (f"({s})" if paren else "-" + s) if c < 0 else s
def long_date(d): return d.strftime("%B ") + str(d.day) + d.strftime(", %Y")

# ------------------------------------------------------------------ the model of a business
class Biz:
    def __init__(self, seed, asof=D(2026, 11, 30), hist_from=D(2026, 8, 3), begin=6_500_000):
        self.r = random.Random(seed); self.asof = asof; self.hist_from = hist_from; self.begin = begin
        self.bank = []; self.ar = []; self.ap = []; self.n_inv = 4001; self.n_bill = 0; self.n_chk = 2101; self.n_dep = 500100
    def deposit(self, d, a, desc=None):
        if self.hist_from <= d <= self.asof:
            self.bank.append(dict(date=d, desc=desc or f"DEPOSIT ID {self.n_dep}", amount=a, check="")); self.n_dep += 7
    def debit(self, d, a, desc, check=""):
        if self.hist_from <= d <= self.asof: self.bank.append(dict(date=d, desc=desc, amount=-a, check=check))
    def customer(self, name, late, every=14, lo=180_000, hi=650_000, terms=30, first=None):
        """Invoices every `every` days; each paid `late` days after its due date (plus 0-3 days)."""
        d = first or self.hist_from - timedelta(days=75 + self.r.randint(0, 10))
        while d <= self.asof:
            a = self.r.randint(lo, hi); due = d + timedelta(days=terms); paid = due + timedelta(days=late + self.r.randint(0, 3))
            num = str(self.n_inv); self.n_inv += 1
            if paid <= self.asof: self.deposit(paid, a)
            else: self.ar.append(dict(party=name, type="Invoice", num=num, date=d, due=due, amount=a, open=a, terms=terms))
            d += timedelta(days=every + self.r.randint(-2, 2))
    def vendor(self, name, late=0, every=30, lo=60_000, hi=240_000, terms=30, by_check=True):
        d = self.hist_from - timedelta(days=40 + self.r.randint(0, 9))
        while d <= self.asof:
            a = self.r.randint(lo, hi); due = d + timedelta(days=terms); paid = due + timedelta(days=late)
            self.n_bill += 1; num = f"B-{self.n_bill:04d}"
            if paid <= self.asof:
                if by_check: self.debit(paid, a, f"CHECK {self.n_chk}", str(self.n_chk)); self.n_chk += 1
                else: self.debit(paid, a, f"ACH DEBIT {name.upper()}")
            else: self.ap.append(dict(party=name, type="Bill", num=num, date=d, due=due, amount=a, open=a, terms=terms))
            d += timedelta(days=every + self.r.randint(-3, 3))
    def every(self, first, step_days, a, desc, inflow=False, vary=0):
        d = first
        while d <= self.asof:
            amt = a + (self.r.randint(-vary, vary) if vary else 0)
            (self.deposit(d, amt, desc) if inflow else self.debit(d, amt, desc)); d += timedelta(days=step_days)
    def semimonthly(self, a, desc):
        y, m = self.hist_from.year, self.hist_from.month
        while True:
            for day in (15, calendar.monthrange(y, m)[1]):
                d = date(y, m, day); d = d - timedelta(days=d.weekday() - 4) if d.weekday() >= 5 else d
                if d > self.asof: return
                self.debit(d, a, desc)
            m += 1
            if m > 12: y, m = y + 1, 1
    def monthly(self, day, a, desc):
        y, m = self.hist_from.year, self.hist_from.month
        while True:
            d = D(y, m, day)
            if d > self.asof: break
            self.debit(d, a, desc); m += 1
            if m > 12: y, m = y + 1, 1
    def standard(self, payroll=1_200_000, rent=420_000):
        if payroll:
            self.every(D(2026, 8, 7), 14, payroll, "GUSTO PAYROLL")
            self.every(D(2026, 8, 7), 14, payroll * 23 // 100, "GUSTO TAX")
        self.monthly(1, rent, "ACH DEBIT OAKRIDGE PROPERTIES")
        self.monthly(15, 186_400, "SBA LOAN PMT")
        self.monthly(20, 74_250, "HARTWELL INSURANCE")
        self.every(D(2026, 8, 3), 7, 310_000, "MERCHANT BANKCARD DEPOSIT", inflow=True, vary=60_000)
        for d in (D(2026, 8, 12), D(2026, 9, 3), D(2026, 9, 29), D(2026, 10, 22), D(2026, 11, 9)):
            self.debit(d, self.r.randint(8_000, 90_000), "DEBIT CARD HOME DEPOT 4471")
    def lines(self):
        self.bank.sort(key=lambda b: (b["date"], -b["amount"]))
        end = self.begin + sum(b["amount"] for b in self.bank)
        return self.bank, end

# ------------------------------------------------------------------ writers: the bank's download (as in Record-to-Report 02)
def bank_generic(path, bank, begin):
    bal = begin
    with open(path, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Date", "Description", "Amount", "Balance"])
        for b in bank: bal += b["amount"]; w.writerow([ds(b["date"]), b["desc"], money(b["amount"]), money(bal)])
def bank_newest_first(path, bank, begin):
    rows, bal = [], begin
    for b in bank:
        bal += b["amount"]
        rows.append(["CHECK" if b["check"] else ("DEBIT" if b["amount"] < 0 else "CREDIT"), ds(b["date"]), b["desc"], f"{b['amount'] / 100:.2f}", "", f"{bal / 100:.2f}", b["check"] or ""])
    with open(path, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Details", "Posting Date", "Description", "Amount", "Type", "Balance", "Check or Slip #"])
        for r_ in reversed(rows): w.writerow(r_)
def bank_headerless(path, bank):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        for b in bank: w.writerow([ds(b["date"]), f"{b['amount'] / 100:.2f}", "*", b["check"] or "", b["desc"]])
def bank_debit_credit(path, bank, begin):
    wb = Workbook(); ws = wb.active; ws.title = "Transactions"
    ws.append(["Account activity"]); ws.append([]); ws.append(["Date", "Transaction", "Check No.", "Withdrawals", "Deposits", "Balance"])
    bal = begin
    for b in bank:
        bal += b["amount"]
        ws.append([datetime(b["date"].year, b["date"].month, b["date"].day), b["desc"], b["check"] or None,
                   -b["amount"] / 100 if b["amount"] < 0 else None, b["amount"] / 100 if b["amount"] > 0 else None, bal / 100])
    for row in ws.iter_rows(min_row=4):
        if isinstance(row[0].value, datetime): row[0].number_format = "mm/dd/yyyy"
    wb.save(path)

# ------------------------------------------------------------------ writers: the agings (as in Order-to-Cash 02, both sides)
def dpd(it, asof): return (asof - it["due"]).days
def qsec(it, asof):
    d = dpd(it, asof)
    return "current" if d <= 0 else "d1_30" if d <= 30 else "d31_60" if d <= 60 else "d61_90" if d <= 90 else "91+"
QBO_SECTIONS = [("current", "Current"), ("d1_30", "1 - 30 days past due"), ("d31_60", "31 - 60 days past due"), ("d61_90", "61 - 90 days past due"), ("91+", "91 or more days past due")]
def write_qbo(path, company, items, asof, side, csv_out=False):
    party = "Customer" if side == "ar" else "Vendor"
    title = "A/R Aging Detail" if side == "ar" else "A/P Aging Detail"
    rows = [[company], [title], [f"As of {long_date(asof)}"], [], ["", "Date", "Transaction Type", "Num", party, "Due Date", "Amount", "Open Balance"]]
    grand = 0
    for key, label in QBO_SECTIONS:
        sec = sorted([i for i in items if qsec(i, asof) == key], key=lambda i: (i["date"], i["num"]))
        if not sec: continue
        rows.append([label]); st = 0
        for i in sec:
            rows.append(["", ds(i["date"]), i["type"], i["num"], i["party"], ds(i["due"]), i["amount"] / 100, i["open"] / 100]); st += i["open"]
        rows.append([f"Total for {label}", "", "", "", "", "", "", st / 100]); grand += st
    rows.append(["TOTAL", "", "", "", "", "", "", grand / 100])
    rows += [[], [], ["Accrual Basis Tuesday, December 1, 2026 08:40 AM GMT-05:00"]]
    if csv_out:
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, quoting=csv.QUOTE_ALL)
            for r in rows: w.writerow([money(round(v * 100), True) if isinstance(v, float) else ("" if v is None else v) for v in r])
        return
    wb = Workbook(); ws = wb.active; ws.title = title.replace("/", "")
    for r in rows: ws.append(r)
    wb.save(path)
DESK_SECTIONS = [("current", "Current"), ("d1_30", "1 - 30"), ("d31_60", "31 - 60"), ("d61_90", "61 - 90"), ("91+", "> 90")]
def write_desktop(path, items, asof, side):
    wb = Workbook(); ws = wb.active; ws.title = "Sheet1"
    ws.append(["", "Type", "Date", "Num", "P. O. #", "Name", "Terms", "Due Date", "Class", "Aging", "Open Balance"] if side == "ar" else
              ["", "Type", "Date", "Num", "Name", "Terms", "Due Date", "Aging", "Open Balance"])
    grand = 0
    for key, label in DESK_SECTIONS:
        sec = sorted([i for i in items if qsec(i, asof) == key], key=lambda i: (i["date"], i["num"]))
        if not sec: continue
        ws.append([label]); st = 0
        for i in sec:
            d = dpd(i, asof); dt = lambda x: datetime(x.year, x.month, x.day)
            typ = {"Invoice": "Invoice", "Credit Memo": "Credit Memo", "Payment": "Payment", "Bill": "Bill", "Vendor Credit": "Credit", "Bill Payment (Check)": "Bill Pmt -Check"}[i["type"]]
            terms = f"Net {i['terms']}" if i["type"] in ("Invoice", "Bill") else ""
            if side == "ar": ws.append(["", typ, dt(i["date"]), i["num"], "", i["party"], terms, dt(i["due"]), "", d if d > 0 else None, i["open"] / 100])
            else: ws.append(["", typ, dt(i["date"]), i["num"], i["party"], terms, dt(i["due"]), d if d > 0 else None, i["open"] / 100])
            st += i["open"]
        ws.append([f"Total {label}"] + [""] * (9 if side == "ar" else 7) + [st / 100]); grand += st
    ws.append(["TOTAL"] + [""] * (9 if side == "ar" else 7) + [grand / 100])
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            if isinstance(cell.value, datetime): cell.number_format = "mm/dd/yyyy"
    wb.save(path)
XERO_COLS = ["Current", "1 Month", "2 Months", "3 Months", "Older"]
def write_xero(path, company, items, asof, side):
    title = "Aged Receivables Detail" if side == "ar" else "Aged Payables Detail"
    wb = Workbook(); ws = wb.active; ws.title = title
    for r in [[title], [company], [f"As at {asof.day} {asof.strftime('%B %Y')}"], ["Ageing by due date"], [], ["Invoice Date", "Invoice Number", "Reference", "Due Date"] + XERO_COLS + ["Total"]]:
        ws.append(r)
    grand = 0
    for c in sorted(set(i["party"] for i in items)):
        ws.append([c]); st = 0
        for i in sorted([i for i in items if i["party"] == c], key=lambda i: (i["date"], i["num"])):
            d = dpd(i, asof); col = "Current" if d <= 0 else "1 Month" if d <= 30 else "2 Months" if d <= 60 else "3 Months" if d <= 90 else "Older"
            ref = {"Invoice": "", "Bill": "", "Payment": "Overpayment", "Bill Payment (Check)": "Overpayment", "Credit Memo": "Credit Note", "Vendor Credit": "Credit Note"}[i["type"]]
            ws.append([i["date"].strftime("%d %b %Y"), i["num"], ref, i["due"].strftime("%d %b %Y")] + [i["open"] / 100 if x == col else None for x in XERO_COLS] + [i["open"] / 100])
            st += i["open"]
        ws.append([f"Total {c}"] + [""] * 8 + [st / 100]); grand += st
    ws.append(["Total"] + [""] * 8 + [grand / 100])
    wb.save(path)
def write_ar_summary(path, company, items, asof):
    wb = Workbook(); ws = wb.active
    for r in [[company], ["A/R Aging Summary"], [f"As of {long_date(asof)}"], [], ["", "Current", "1 - 30", "31 - 60", "61 - 90", "91 and over", "Total"]]: ws.append(r)
    for c in sorted(set(i["party"] for i in items)):
        ws.append([c, "", "", "", "", "", sum(i["open"] for i in items if i["party"] == c) / 100])
    wb.save(path)

# ------------------------------------------------------------------ the key
KEY = {}
def iso(d): return d.isoformat() if d else None
def key_for(bank, bank_end, ar, ap, **kw):
    r = forecast(bank, bank_end, ar, ap, **kw)
    d = lambda c: c / 100
    k = {"status": "COMPUTED", "start": iso(r["start"]), "end": iso(r["end"]), "opening": d(r["opening"]),
         "weeks": [{"start": iso(r["start"] + timedelta(days=7 * w)), **{f: d(r["weeks"][f][w]) for f in r["weeks"]}, "net": d(r["net"][w]), "closing": d(r["closing"][w])} for w in range(13)],
         "low": d(r["low"]), "lowWeek": r["lowWeek"], "shortNow": r["shortNow"], "shortWeek": r["shortWeek"], "belowWeek": r["belowWeek"], "gap": d(r["gap"]),
         "customers": [{"name": c["name"], "lateness": c["lateness"], "doubtful": d(c["doubtful"]), "unusedCredit": d(c["unusedCredit"])} for c in r["customers"].values()],
         "vendors": [{"name": c["name"], "lateness": c["lateness"], "unusedCredit": d(c["unusedCredit"])} for c in r["vendors"].values()],
         "recurring": [{"id": x["id"], "key": x["key"], "inflow": x["inflow"], "cadence": x["cadence"], "amount": d(x["amount"]), "count": x["count"],
                        "dates": [iso(y) for y in x["dates"]], "inBills": x["inBills"], "included": x["included"], "stopped": x["stopped"], "customer": x["customer"]} for x in r["recurring"]],
         "repeating": [{"key": x["key"], "count": x["count"], "total": d(-x["total"])} for x in r["repeating"]], "daysToCollect": r["dso"], "daysToPay": r["dpo"],
         "doubtful": d(sum(c["doubtful"] for c in r["customers"].values())), "afterIn": d(r["afterIn"]), "afterOut": d(r["afterOut"]),
         "chase": [{"party": c["party"], "num": c["num"], "amount": d(c["amount"]), "week": c["week"]} for c in r["chase"]],
         "wait": [{"party": c["party"], "num": c["num"], "amount": d(c["amount"]), "week": c["week"]} for c in r["wait"]]}
    ex = []
    if r["spendsMore"]: ex.append("SPENDS_MORE")
    if r["shortNow"]: ex.append("SHORT_NOW")
    elif r["shortWeek"]: ex.append("RUNS_SHORT")
    if r["belowWeek"] and not (r["shortWeek"] and r["shortWeek"] == r["belowWeek"]): ex.append("BELOW_CUSHION")
    if not r["payrollFound"]: ex.append("NO_PAYROLL_FOUND")
    if r["repeating"]: ex.append("REPEATING_NOT_FORECAST")
    if any(x["stopped"] for x in r["recurring"]): ex.append("STOPPED")
    if any(x["customer"] for x in r["recurring"]): ex.append("CUSTOMER_DEPOSITS")
    if r["financing"]: ex.append("FINANCING_SEEN")
    if r["concentration"]: ex.append("CONCENTRATION")
    if k["doubtful"]: ex.append("DOUBTFUL_LEFT_OUT")
    if any(c["unusedCredit"] for c in r["customers"].values()): ex.append("CUSTOMER_CREDITS")
    if any(c["unusedCredit"] for c in r["vendors"].values()): ex.append("VENDOR_CREDITS")
    if r["recurring"]: ex.append("RECURRING_FOUND")
    if any(x["inBills"] for x in r["recurring"]): ex.append("ALREADY_IN_BILLS")
    if r["afterIn"] or r["afterOut"] or any((o["date"] - r["start"]).days // 7 + 1 > 13 for o in kw.get("others", ())): ex.append("AFTER_HORIZON")
    if (max(b["date"] for b in bank) - min(b["date"] for b in bank)).days < 60: ex.append("SHORT_HISTORY")
    k["exceptions"] = sorted(ex)
    return k, r
def case(cid, title, kind, files, k, extra=None):
    e = {"title": title, "kind": kind, "bankFile": files[0], "arFile": files[1], "apFile": files[2]}; e.update(k)
    if extra: e.update(extra)
    KEY[cid] = e

def biz_a(seed, payroll=1_200_000, **kw):
    b = Biz(seed, **kw); b.standard(payroll=payroll)
    b.customer("Alder Builders", 0); b.customer("Birch Dental Group", 12, every=21); b.customer("Cedar Apartments", 34, lo=250_000, hi=900_000)
    b.customer("Delta Fitness", 5, every=28); b.customer("Ember Hotel", 21, every=10, lo=90_000, hi=300_000)
    b.vendor("Harbor Supply Co"); b.vendor("Riverside Electric", every=20); b.vendor("Valley Fuel", every=14, lo=30_000, hi=90_000); b.vendor("Summit Office Systems", every=45)
    return b
def write_all(prefix, b, layout="qbo", bank_layout="generic", company="Copperline Plumbing Supply"):
    bank, end = b.lines()
    bf = f"{prefix}-bank." + ("xlsx" if bank_layout == "debit-credit" else "csv")
    {"generic": lambda: bank_generic(P(bf), bank, b.begin), "newest-first": lambda: bank_newest_first(P(bf), bank, b.begin),
     "headerless": lambda: bank_headerless(P(bf), bank), "debit-credit": lambda: bank_debit_credit(P(bf), bank, b.begin)}[bank_layout]()
    af, pf = f"{prefix}-ar-aging.xlsx", f"{prefix}-ap-aging.xlsx"
    if layout == "qbo": write_qbo(P(af), company, b.ar, b.asof, "ar"); write_qbo(P(pf), company, b.ap, b.asof, "ap")
    elif layout == "desktop": write_desktop(P(af), b.ar, b.asof, "ar"); write_desktop(P(pf), b.ap, b.asof, "ap")
    else: write_xero(P(af), company, b.ar, b.asof, "ar"); write_xero(P(pf), company, b.ap, b.asof, "ap")
    return (bf, af, pf), bank, end

# ---- 01 a normal business: the cash lasts
b = biz_a(1); files, bank, end = write_all("01", b)
k, r = key_for(bank, end, b.ar, b.ap)
assert not r["shortWeek"] and len(r["recurring"]) >= 5, ([x["key"] for x in r["recurring"]], r["closing"])
case("01", "A normal quarter ahead: QuickBooks Online agings, a generic bank download; payroll, rent, loan, insurance and card deposits found in the bank", "clean", files, k)

# ---- 02 the same business with less cash and a slower big customer: it runs short
b = biz_a(2, payroll=1_950_000, begin=4_500_000); b.customer("Falcon Contracting", 40, every=30, lo=900_000, hi=1_400_000, first=D(2026, 9, 1))
files, bank, end = write_all("02", b)
k, r = key_for(bank, end, b.ar, b.ap)
assert r["shortWeek"] and not r["shortNow"] and (r["chase"] or r["wait"]), (r["closing"], r["shortWeek"])
case("02", "Planted: less cash and a big customer running 40 days late: payroll week runs short, with what to chase and what could wait", "planted", files, k)

# ---- 03 a customer more than 90 days late: left out; 04 the accountant counts it
b = biz_a(3); b.customer("Granite Schools", 130, every=30, lo=400_000, hi=500_000)
files, bank, end = write_all("03", b)
k, r = key_for(bank, end, b.ar, b.ap)
assert r["customers"]["Granite Schools"]["doubtful"] > 0, r["customers"]["Granite Schools"]
case("03", "Planted: a customer more than 90 days late: its old invoices are not counted, and the page says how much", "planted", files, k)
k4, r4 = key_for(bank, end, b.ar, b.ap, include={"Granite Schools": True})
assert r4["customers"]["Granite Schools"]["doubtful"] == 0 and sum(r4["weeks"]["receipts"]) > sum(r["weeks"]["receipts"])
case("04", "Same files as 03; the accountant counts the old invoices: they fall in week 1", "planted", files, k4, {"include": ["Granite Schools"]})

# ---- 05 credits: an unapplied customer payment and a credit memo; a vendor credit
b = biz_a(5)
b.ar.append(dict(party="Birch Dental Group", type="Payment", num="", date=D(2026, 11, 20), due=D(2026, 11, 20), amount=-150_000, open=-150_000, terms=0))
b.ar.append(dict(party="Juniper Bakery", type="Credit Memo", num="CM-12", date=D(2026, 11, 3), due=D(2026, 11, 3), amount=-42_500, open=-42_500, terms=0))
b.ar.append(dict(party="Cedar Apartments:Building B", type="Invoice", num="4990", date=D(2026, 11, 20), due=D(2026, 12, 20), amount=330_000, open=330_000, terms=30))   # a job: pays like Cedar
b.ar.append(dict(party="Ironwood Development", type="Invoice", num="4991", date=D(2026, 11, 20), due=D(2026, 12, 20), amount=9_500_000, open=9_500_000, terms=30))   # one big job
b.ap.append(dict(party="Harbor Supply Co", type="Vendor Credit", num="VC-88", date=D(2026, 11, 18), due=D(2026, 11, 18), amount=-38_000, open=-38_000, terms=0))
files, bank, end = write_all("05", b)
k, r = key_for(bank, end, b.ar, b.ap)
assert r["customers"]["Juniper Bakery"]["unusedCredit"] == 42_500 and r["customers"]["Birch Dental Group"]["unusedCredit"] == 0
case("05", "Planted: an unapplied payment, a credit memo and a vendor credit; a job under Cedar Apartments that pays like Cedar; one $95,000 invoice that is most of the money coming in", "planted", files, k)

# ---- 06 December rent is already in the A/P aging: not counted twice
b = biz_a(6)
b.ap.append(dict(party="Oakridge Properties", type="Bill", num="DEC-RENT", date=D(2026, 11, 25), due=D(2026, 12, 1), amount=420_000, open=420_000, terms=6))
files, bank, end = write_all("06", b)
k, r = key_for(bank, end, b.ar, b.ap)
assert any(x["inBills"] == 1 for x in r["recurring"] if "oakridge" in x["key"]), [(x["key"], x["inBills"]) for x in r["recurring"]]
case("06", "Planted: December's rent is already a bill in the A/P aging: the rent the bank shows recurring is not counted twice", "planted", files, k)

# ---- 07 the accountant types lateness: a customer that now pays on time, a vendor the client pays 15 days late
b = biz_a(7)
for x in b.bank:
    if x["desc"] == "ACH DEBIT OAKRIDGE PROPERTIES" and x["date"] == D(2026, 11, 1): x["amount"] = -441_000      # rent went up 5% in November
files, bank, end = write_all("07", b)
k, r = key_for(bank, end, b.ar, b.ap, ar_late={"Cedar Apartments": 10}, ap_late={"Harbor Supply Co": 15})
assert r["customers"]["Cedar Apartments"]["lateness"] == 10 and r["vendors"]["Harbor Supply Co"]["lateness"] == 15
case("07", "The accountant types how late a customer and a vendor run: 10 days for Cedar Apartments, 15 for Harbor Supply Co; rent went up in November", "ugly", files, k,
     {"late": [["ar", "Cedar Apartments", 10], ["ap", "Harbor Supply Co", 15]]})

# ---- 08 QuickBooks Desktop agings; the bank's download newest first
b = biz_a(8); b.bank = [x for x in b.bank if not (x["desc"] == "HARTWELL INSURANCE" and x["date"] == D(2026, 11, 20))]
files, bank, end = write_all("08", b, layout="desktop", bank_layout="newest-first")
k, r = key_for(bank, end, b.ar, b.ap)
case("08", "QuickBooks Desktop agings (no title or date in the cells); the bank's download newest first; November's insurance not yet paid, so it falls in week 1", "ugly", files, k)

# ---- 09 Xero agings; withdrawals and deposits columns
b = biz_a(9)
for d, a in ((D(2026, 9, 8), 28_000), (D(2026, 10, 8), 34_500), (D(2026, 11, 9), 30_100)): b.debit(d, a, "CITY OF HARBORVIEW UTILITIES")   # varies 15-20%: not forecast
for x in b.bank:
    if x["desc"] == "MERCHANT BANKCARD DEPOSIT" and x["date"] == D(2026, 11, 23): x["date"] = D(2026, 11, 21)        # Thanksgiving week: 5 and 9 days apart
files, bank, end = write_all("09", b, layout="xero", bank_layout="debit-credit")
k, r = key_for(bank, end, b.ar, b.ap)
case("09", "Xero's Aged Receivables and Aged Payables Detail; withdrawals and deposits columns; utilities that vary too much to forecast; card deposits moved around Thanksgiving", "ugly", files, k)

# ---- 10 typed: checks not yet cleared, a cushion, and two items she knows about
b = biz_a(10); files, bank, end = write_all("10", b)
others = [{"date": D(2027, 1, 15), "desc": "Q4 estimated tax", "amount": -1_800_000}, {"date": D(2026, 12, 18), "desc": "Owner loan", "amount": 500_000}]
k, r = key_for(bank, end, b.ar, b.ap, uncleared=1_265_000, cushion=9_000_000, others=others)
assert r["belowWeek"] and not r["shortWeek"] and r["gap"] > 0 and (r["chase"] or r["wait"]), (r["low"], r["closing"])
case("10", "Typed: $12,650 of checks not yet cleared, a $90,000 cushion, a tax payment and an owner loan: it dips below the cushion", "ugly", files, k,
     {"typed": {"uncleared": 12_650.00, "cushion": 90_000.00}, "others": [[o["date"].isoformat(), o["desc"], o["amount"] / 100] for o in others]})

# ---- 11 the loan was paid off last month: the accountant leaves it out
b = biz_a(11)
for i, d in enumerate([D(2026, 10, 27) + timedelta(days=7 * j) for j in range(5)]): b.deposit(d, 250_000 + 20_000 * (i % 3), "MOBILE DEPOSIT")
b.ap.append(dict(party="Hartwell Insurance", type="Bill", num="RENEW-27", date=D(2026, 11, 25), due=D(2027, 1, 5), amount=74_250, open=74_250, terms=41))   # 15 days from the next payment: both count
files, bank, end = write_all("11", b)
k0, r0 = key_for(bank, end, b.ar, b.ap)
loan = next(x["id"] for x in r0["recurring"] if "sba" in x["key"])
k, r = key_for(bank, end, b.ar, b.ap, leave_out={loan})
case("11", "The loan was paid off: the accountant leaves it out; weekly mobile deposits of customer checks (already in the aging); an insurance renewal bill", "ugly", files, k, {"leaveOut": [loan]})

# ---- 12 the A/R aging summary instead of the detail: stop
b = biz_a(12); files, bank, end = write_all("12", b)
write_ar_summary(P("12-ar-aging-summary.xlsx"), "Copperline Plumbing Supply", b.ar, b.asof)
KEY["12"] = {"title": "The A/R aging summary instead of the detail: it has no invoices, so the page stops and says which report to export", "kind": "ugly",
             "bankFile": files[0], "arFile": "12-ar-aging-summary.xlsx", "apFile": files[2], "status": "NOT_RECOGNIZED", "stopOnly": True, "exceptions": ["SUMMARY_ONLY"]}

# ---- 13 the two agings in each other's boxes: read the right way round
b = biz_a(13); files, bank, end = write_all("13", b)
k, r = key_for(bank, end, b.ar, b.ap); k["exceptions"] = sorted(k["exceptions"] + ["AGINGS_SWAPPED"])
case("13", "The A/P aging dropped in the A/R box and the other way round: the page reads them the right way round and says so", "ugly", (files[0], files[2], files[1]), k)

# ---- 14 the same A/R aging in both boxes: stop
KEY["14"] = {"title": "The A/R aging in both boxes: the page stops and asks for the A/P aging", "kind": "ugly", "bankFile": files[0], "arFile": files[1], "apFile": files[1],
             "status": "NOT_RECOGNIZED", "stopOnly": True, "exceptions": ["NOT_RECOGNIZED"]}

# ---- 15 no balances in the bank's download: the accountant types the ending balance
b = biz_a(15); files, bank, end = write_all("15", b, bank_layout="headerless")
k, r = key_for(bank, end, b.ar, b.ap)
case("15", "No heading row and no balances in the bank's download: the accountant types the ending balance from the statement", "ugly", files, k, {"typed": {"bankEnd": end / 100}})
KEY["16"] = {"title": "Same files as 15 with no balance typed: the page lays out the weeks but cannot give the cash, and asks for the balance", "kind": "ugly",
             "bankFile": files[0], "arFile": files[1], "apFile": files[2], "status": "COMPUTED", "noCash": True, "exceptions": sorted(set(k["exceptions"]) - {"RUNS_SHORT", "BELOW_CUSHION"} | {"NEED_BALANCES"}),
             "start": k["start"]}

# ---- 17 a short bank history: 40 days
b = biz_a(17, hist_from=D(2026, 10, 21)); files, bank, end = write_all("17", b)
k, r = key_for(bank, end, b.ar, b.ap)
assert "SHORT_HISTORY" in k["exceptions"]
case("17", "Only 40 days of bank history: monthly payments cannot be seen recurring, and the page says so", "ugly", files, k)

# ---- 18 the agings are two weeks older than the bank's last day
b = biz_a(18); files, bank, end = write_all("18", b)
for f_, side in ((files[1], "ar"), (files[2], "ap")): write_qbo(P(f_), "Copperline Plumbing Supply", b.ar if side == "ar" else b.ap, D(2026, 11, 16), side)
k, r = key_for(bank, end, b.ar, b.ap); k["exceptions"] = sorted(k["exceptions"] + ["AGING_DATE_DIFFERS"])
case("18", "The agings say as of November 16 while the bank runs to November 30: the page warns that they should be the same day", "ugly", files, k)

# ---- 19 a big receipt expected in the crunch week itself is not a lever; later ones are
b = biz_a(19, payroll=1_950_000, begin=5_500_000); b.customer("Falcon Contracting", 40, every=30, lo=900_000, hi=1_400_000, first=D(2026, 9, 1))
b.ar.append(dict(party="Alder Builders", type="Invoice", num="4995", date=D(2026, 11, 9), due=D(2026, 12, 9), amount=2_400_000, open=2_400_000, terms=30))
files, bank, end = write_all("19", b)
others19 = [{"date": D(2026, 12, 10), "desc": "Truck down payment", "amount": -7_000_000}]
k, r = key_for(bank, end, b.ar, b.ap, others=others19)
cw = r["belowWeek"]; big = [c for c in r["receipts"] if c["week"] == cw and c["amount"] == 2_400_000]
assert cw and big and all(c["week"] > cw for c in r["chase"]), (cw, [(c["party"], c["week"]) for c in r["chase"]])
case("19", "Planted: a $24,000 invoice due in the week cash runs short does not close that week's gap; later receipts do", "planted", files, k,
     {"others": [[o["date"].isoformat(), o["desc"], o["amount"] / 100] for o in others19]})

# ------------------------------------------------------------------ cases from the accounting review
# ---- 20 payroll on the 15th and the last day (the Friday before when on a weekend); a card autopay that varies
b = biz_a(20, payroll=0); b.semimonthly(1_450_000, "ADP PAYROLL"); b.semimonthly(330_000, "ADP TAX")
for d, a_ in ((D(2026, 8, 12), 640_000), (D(2026, 9, 11), 910_000), (D(2026, 10, 13), 720_000), (D(2026, 11, 12), 950_000)): b.debit(d, a_, "AMEX EPAYMENT ACH PMT")
for d in (D(2026, 8, 18), D(2026, 10, 30)): b.debit(d, 230_000, "WESTERN EQUIPMENT FINANCE")      # two payments, no pattern
for d in (D(2026, 10, 14), D(2026, 10, 30), D(2026, 11, 13)): b.debit(d, 125_000, "CINTAS UNIFORMS")   # three near the 15th and month end: too few to call twice a month
files, bank, end = write_all("20", b)
k, r = key_for(bank, end, b.ar, b.ap)
assert any(x["cadence"] == "twice a month" and x["key"] == "adp payroll" for x in r["recurring"]) and r["repeating"], [(x["key"], x["cadence"]) for x in r["recurring"]]
case("20", "Payroll on the 15th and the last day (moved to Friday before a weekend): found twice a month; an Amex autopay that varies (forecast monthly); two equipment finance payments with no pattern, listed", "planted", files, k)

# ---- 21 payroll went up 15% in October, and one bonus run off the cycle
b = biz_a(21)
for x in b.bank:
    if x["desc"] in ("GUSTO PAYROLL", "GUSTO TAX") and x["date"] >= D(2026, 10, 1): x["amount"] = x["amount"] * 115 // 100
b.debit(D(2026, 11, 20), 500_000, "GUSTO PAYROLL")
files, bank, end = write_all("21", b)
k, r = key_for(bank, end, b.ar, b.ap)
pr = next(x for x in r["recurring"] if x["key"] == "gusto payroll")
assert pr["cadence"] == "every two weeks" and pr["amount"] == -1_380_000, (pr["cadence"], pr["amount"])
case("21", "Payroll went up 15% in October and there was one bonus run: still found every two weeks, at the new amount; the bonus is left aside", "planted", files, k)

# ---- 22 a weekly equipment rental that ended in October: not forecast unless ticked; 28 the accountant ticks it back
b = biz_a(22)
for d in [D(2026, 8, 4) + timedelta(days=7 * j) for j in range(10)]: b.debit(d, 95_000, "SUNBELT RENTALS")
files, bank, end = write_all("22", b)
k, r = key_for(bank, end, b.ar, b.ap)
st = next(x for x in r["recurring"] if "sunbelt" in x["key"])
assert st["stopped"] and not st["included"] and len(st["dates"]) == 14, (st["stopped"], len(st["dates"]))
case("22", "Planted: a weekly equipment rental that ended in October: it seems to have stopped, so it is not forecast (and never piles up in week 1)", "planted", files, k)
k28, r28 = key_for(bank, end, b.ar, b.ap, put_back={st["id"]}, uncleared=250_000, in_transit=180_000, new_in=900_000, new_out=650_000, cushion=2_000_000)
case("28", "Same files as 22: the accountant ticks the rental back, types deposits in transit, checks not cleared, a cushion, and weekly new sales and purchases", "ugly", files, k28,
     {"putBack": [st["id"]], "typed": {"uncleared": 2_500.00, "inTransit": 1_800.00, "newIn": 9_000.00, "newOut": 6_500.00, "cushion": 20_000.00}})

# ---- 23 line of credit advances, transfers from savings and a weekly sweep: financing, not operating cash
b = biz_a(23)
for d in [D(2026, 8, 10) + timedelta(days=14 * j) for j in range(8)]: b.deposit(d, 1_000_000, "LOAN ADVANCE LOC 88812")
for d in (D(2026, 8, 25), D(2026, 9, 25), D(2026, 10, 26), D(2026, 11, 25)): b.deposit(d, 500_000, "ONLINE TRANSFER FROM SAVINGS 4471")
for d in [D(2026, 8, 7) + timedelta(days=7 * j) for j in range(17)]: b.debit(d, 150_000, "SWEEP TO SAVINGS 4471")
files, bank, end = write_all("23", b)
k, r = key_for(bank, end, b.ar, b.ap)
assert r["financing"] == 29 and not any("loc" in x["key"] or "savings" in x["key"] for x in r["recurring"]), (r["financing"], [x["key"] for x in r["recurring"]])
case("23", "Planted: line of credit advances, transfers from savings and a weekly sweep to savings: financing, listed but not forecast", "planted", files, k)

# ---- 24 a customer that pays by ACH every month: its deposits recur, but its invoices are already counted
b = biz_a(24)
for d, a_ in ((D(2026, 8, 14), 1_480_000), (D(2026, 9, 15), 1_520_000), (D(2026, 10, 15), 1_390_000), (D(2026, 11, 16), 1_477_100)): b.deposit(d, a_, "ACH CREDIT MERCY HOSPITAL")
b.ar += [dict(party="Mercy Hospital", type="Invoice", num=n, date=dd, due=dd + timedelta(days=30), amount=a_, open=a_, terms=30) for n, dd, a_ in (("4980", D(2026, 11, 2), 1_569_000), ("4981", D(2026, 11, 23), 640_000))]
files, bank, end = write_all("24", b)
k, r = key_for(bank, end, b.ar, b.ap)
assert any(x["customer"] and not x["included"] for x in r["recurring"])
case("24", "Planted: a hospital that pays by ACH every month: its deposits recur in the bank, but its open invoices are already counted, so the deposits are left out", "planted", files, k)

# ---- 25 bills from American Express and the SBA under other names: the recurring payments are not counted twice
b = biz_a(25)
for d in (D(2026, 8, 10), D(2026, 9, 10), D(2026, 10, 9), D(2026, 11, 10)): b.debit(d, 800_000, "AMEX EPAYMENT ACH PMT")
b.ap += [dict(party="American Express", type="Bill", num="AMEX-1126", date=D(2026, 11, 26), due=D(2026, 12, 10), amount=824_000, open=824_000, terms=14),   # 3% off: only the name links them
         dict(party="U.S. Small Business Administration", type="Bill", num="SBA-DEC", date=D(2026, 11, 25), due=D(2026, 12, 21), amount=186_400, open=186_400, terms=26)]   # 6 days off: only the name links them
files, bank, end = write_all("25", b)
k, r = key_for(bank, end, b.ar, b.ap)
assert all(x["inBills"] == 1 for x in r["recurring"] if x["key"] in ("amex", "sba loan")), [(x["key"], x["inBills"]) for x in r["recurring"]]
case("25", "Planted: an American Express bill and an SBA loan bill in the A/P aging, while the bank shows \"AMEX EPAYMENT\" and \"SBA LOAN PMT\": counted once", "planted", files, k)

# ---- 26 a small disputed invoice does not make a good customer late; an old invoice and an unapplied payment cancel out
b = biz_a(26)
b.ar += [dict(party="Alder Builders", type="Invoice", num="3907", date=D(2026, 8, 7), due=D(2026, 9, 6), amount=48_000, open=48_000, terms=30),
         dict(party="Harbor Restaurants", type="Invoice", num="3811", date=D(2026, 6, 20), due=D(2026, 7, 20), amount=900_000, open=900_000, terms=30),
         dict(party="Harbor Restaurants", type="Payment", num="", date=D(2026, 11, 18), due=D(2026, 11, 18), amount=-900_000, open=-900_000, terms=0)]
files, bank, end = write_all("26", b)
k, r = key_for(bank, end, b.ar, b.ap)
assert r["customers"]["Alder Builders"]["lateness"] == 0 and r["customers"]["Harbor Restaurants"]["doubtful"] == 0 and r["customers"]["Harbor Restaurants"]["unusedCredit"] == 0
case("26", "Planted: a $480 disputed invoice 85 days old does not make a customer who pays on time late; an invoice over 90 days and an unapplied payment of the same amount cancel out", "planted", files, k)

# ---- 27 the account is already overdrawn
b = biz_a(27, payroll=1_950_000, begin=1_100_000); files, bank, end = write_all("27", b)
k, r = key_for(bank, end, b.ar, b.ap)
assert r["shortNow"], r["opening"]
case("27", "Planted: the account is already overdrawn: the page says short now, not in some later week", "planted", files, k)

# ---- 30 no payroll in the bank (paid from another account, or a new client): the page says so
b = biz_a(30, payroll=0); files, bank, end = write_all("30", b)
k, r = key_for(bank, end, b.ar, b.ap)
assert "NO_PAYROLL_FOUND" in k["exceptions"]
case("30", "No payroll in the bank's history (paid from another account): the page says no payroll was found, so the forecast is not trusted blindly", "ugly", files, k)

# ---- 29 the sample for readers: Mapleton Landscaping going into winter (also in ../sample/), with the reader's decisions
b = Biz(29, begin=5_000_000)
b.every(D(2026, 8, 7), 14, 1_350_000, "GUSTO PAYROLL"); b.every(D(2026, 8, 7), 14, 310_500, "GUSTO TAX")
b.monthly(1, 285_000, "ACH DEBIT HILLSIDE YARD LEASE"); b.monthly(12, 96_850, "FORD CREDIT LOAN PMT"); b.monthly(20, 61_400, "HARTWELL INSURANCE")
b.every(D(2026, 8, 3), 7, 260_000, "MERCHANT BANKCARD DEPOSIT", inflow=True, vary=50_000)
b.customer("Pinecrest HOA", 0, every=30, lo=520_000, hi=640_000); b.customer("Riverbend Apartments", 38, every=30, lo=780_000, hi=980_000)
b.customer("Oak Hollow Golf Club", 9, every=14, lo=260_000, hi=420_000); b.customer("City of Maple Falls", 22, every=30, lo=600_000, hi=760_000)
b.customer("Lakeview Builders", 125, every=45, lo=410_000, hi=520_000)
b.vendor("Greenfield Tools", every=30); b.vendor("Valley Fuel", every=14, lo=40_000, hi=95_000); b.vendor("Clearwater Irrigation", late=10, every=30, lo=90_000, hi=210_000)
for d in (D(2026, 8, 19), D(2026, 9, 22), D(2026, 10, 15), D(2026, 11, 5)): b.debit(d, b.r.randint(12_000, 60_000), "DEBIT CARD SITEONE LANDSCAPE")
bank, end = b.lines()
SAMPLE = os.path.join(HERE, "..", "sample"); os.makedirs(SAMPLE, exist_ok=True)
bank_generic(os.path.join(SAMPLE, "mapleton-bank-download.csv"), bank, b.begin)
write_qbo(os.path.join(SAMPLE, "mapleton-ar-aging-detail.xlsx"), "Mapleton Landscaping LLC", b.ar, b.asof, "ar")
write_qbo(os.path.join(SAMPLE, "mapleton-ap-aging-detail.xlsx"), "Mapleton Landscaping LLC", b.ap, b.asof, "ap")
others29 = [{"date": D(2027, 1, 15), "desc": "Q4 estimated tax", "amount": -950_000}]
k0, r0 = key_for(bank, end, b.ar, b.ap)
k, r = key_for(bank, end, b.ar, b.ap, cushion=2_500_000, others=others29)
json.dump({"before": {f: k0[f] for f in ("opening", "low", "lowWeek", "belowWeek", "shortWeek")}, "after": k}, open(os.path.join(HERE, "sample-expected.json"), "w"), indent=1, default=str)
case("29", "The readers' sample: Mapleton Landscaping going into winter, with a $25,000 cushion and the January estimated tax typed", "planted",
     ("../../sample/mapleton-bank-download.csv", "../../sample/mapleton-ar-aging-detail.xlsx", "../../sample/mapleton-ap-aging-detail.xlsx"), k,
     {"typed": {"cushion": 25_000.00}, "others": [[o["date"].isoformat(), o["desc"], o["amount"] / 100] for o in others29]})

json.dump(KEY, open(os.path.join(HERE, "answer-key.json"), "w"), indent=1, default=str)
print(len(KEY), "cases;", {c: (v["exceptions"], v.get("lowWeek"), v.get("low")) for c, v in KEY.items()})
