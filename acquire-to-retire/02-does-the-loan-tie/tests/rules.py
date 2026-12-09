"""
The rules of "Does the loan tie to the lender?" (version 2), written out. make_cases.py uses tie() to
work out the answer key from the model's own records (never by reading the test files back). Money is
whole cents; dates are datetime.date. In the ledger, debits are positive: a loan's balance owed is minus
its balance. "Loan-like" means a name with loan, note(s) payable, N/P, mortgage, SBA, financing, line of
credit, LOC or credit line, and none of receivable, due from, fee, escrow, interest, expense, cost,
origination, deferred, discount or prepaid.

1. The year. The year end is the date typed; else, when the ledger's heading gives its period, the
   period's end when it is a year or less, or the day before the period's first anniversary when it is
   longer ("the ledger runs past the year end"); else December 31 of the year with the most ledger
   lines (the earlier on a tie: "year end assumed"). The year runs from the day after the same date a
   year earlier to the year end.
2. The accounts. Every account, and every parent seen only through its sub-accounts ("Notes
   Payable:Truck Loan"), after the others. The loan is the account chosen; else, among the accounts
   that are not sub-accounts, whose names are loan-like and have none of receivable, due from,
   officer, shareholder, owner, member, partner, related, fee, escrow, interest, expense, cost,
   origination, deferred, discount or prepaid, and that are owed (a credit balance) at the start or the
   end of the year: the one whose debits match the most lender payments of the year (a transaction
   with a debit to it, its total equal to the payment's, within 21 days), the first on a tie. Its
   sub-accounts are part of it. Interest accounts: names with interest and none of income, receivable,
   earned, payable, accrued, prepaid, deferred or capitalized. Interest corrections go to the interest
   account with the most debits in the year's matched payments (else the first interest account, else
   "Interest Expense").
3. The lender's side, one of:
   - the lender's file. Each row with a date and a principal, interest or total amount. Other = total -
     principal - interest when there is a total column, else the escrow and fee columns. A row is:
     returned when its principal or interest is not 0 and its description says reversal, returned, NSF,
     bounced or insufficient, or when its principal and interest are both negative; other activity
     (a fee assessed, escrow paid out or refunded: listed, never matched) when principal and interest
     are 0; an advance when its description says advance, disbursement, draw or funding, or its
     principal is negative; other activity when its total is negative; else a payment. A returned row
     cancels the latest earlier payment with the same principal and interest (a
     lender may show the reversal with either sign): both are left out.
   - the loan terms she types (no file): the rate, the monthly payment (principal and interest), the
     day it is due, and the balance owed at the start of the year if she has it. Payments are due that
     day (the month's last day if shorter) each month of the year and the next 12 months; interest =
     balance x rate / 12, rounded half up; principal = payment - interest (the balance at most). With
     no balance typed the schedule starts from the books' own opening: the split is checked, but the
     balance is not proven and nothing is corrected.
4. The ledger's transactions: lines grouped by date, type, number and name; a transaction's total is
   its debits, P its debits to the loan accounts, I to interest accounts, O to any other account. A
   group with no number in which an account has two lines or more, and with a loan debit, holds
   several payments ("no reference"): each loan debit is its own transaction, with the first unused
   interest debit that brings it to a lender payment's total within 21 days, else the first unused
   interest debit; the rest of the group is one transaction more. A transaction in the year crediting
   both the loan and interest is a returned payment in the books: it cancels the latest earlier unused
   transaction (60 days at most) whose P + I equals those credits; both are left out.
5. Matching the lender's payments from the start of the year to 21 days after its end, to unused
   transactions dated within 21 days of the lender's date (the nearest, then the earliest, then the
   first):
   a) every payment, in date order, to a transaction with the same total;
   b) when no payment in the file has other (a principal-and-interest schedule) and the same extra E
      appears in 3 payments of the year or more (the books' total - the lender's, over transactions
      with a loan debit, O in one account that is not loan-like, and a larger total; each E once per
      payment; the most frequent, then the smallest): a transaction with a loan debit and O in one
      such account or none, total = the lender's + E. E becomes the lender's other (escrow);
   c) each open transaction dated in the year with a loan debit, in order: two (else three) open
      payments in a row, each within 45 days of it, whose totals add up to its total: paid together;
   d) a transaction with a loan debit whose total is within $100 or 10% of the payment, whichever is
      more: amount differs.
6. What each payment is. In the year and matched in the year: paid together, amount differs, or by
   comparing P, I and O with the lender's principal, interest and other: agrees; booked to another
   loan (O has a loan-like account); booked all to [accounts] (P and I are 0); all to the loan (I is 0,
   P is the whole payment); all to interest; else split differs. After the year end and matched in the
   year: in transit (checked the same way). In the year, matched after the year end: recorded after the
   year end; not matched: not in the books; for both she decides: record it in the year, or leave it.
   Transactions in the year with a loan debit, matched to nothing: in the books, not at the lender;
   those more than 5 days after the file's last row: after the file ends.
7. Corrections, for payments matched in the year (not amount differs, not another loan; paid together
   once for the group): the loan account the transaction debited most (else the loan) gets lender
   principal - P; the interest account lender interest - I; when O is not the lender's other: if O is
   one account, it gets other - O; else the O lines are reversed and "Escrow and loan fees" gets other.
   None when the balance is not proven from typed terms, or when no payment matched in a) or b).
   A payment decided "record": debit the loan, interest and escrow and fees; credit the bank account
   it was paid from (for one recorded after the year end, the account its transaction credited; else
   the account most often credited in the year's matched payments).
8. The proof, as balances owed. Books = minus the loan accounts' balance at the year end. Adjusted
   books = books - loan corrections - principal of payments to record. Lender = the balance typed; else
   the file's last balance up to the year end, when the file reaches within 31 days of the year end;
   else (terms with a starting balance) the schedule's. Adjusted lender = lender - principal in transit.
   Difference = adjusted lender - adjusted books. Its items (books over the lender): the opening
   difference; advances in the books - at the lender; for amount differs and another loan, lender
   principal - P; payments not recorded, their principal; in the books not at the lender, - P (and after
   the file ends, when the lender's balance is the file's). What is left is not explained.
9. The verdict: not proven (no lender balance); not finished (a payment to decide); does not tie
   (difference not 0); left out (payments left out by her decision); ties after the entry (an entry or
   a payment to record); else ties.
10. The opening: the lender's balance on its last row before the year; else, when the books owed
   nothing at the start, 0 (a new loan: unless the file has an advance, the first payment's balance +
   its principal was financed in the year); else the first row's balance + its principal.
11. Interest paid in the year: the lender's (typed, else its payments' interest in the year) against
   the books' interest on this loan's payment transactions in the year, now and after the entry
   (+ the interest correction + payments to record).
12. The rate: typed, else the terms', else from the latest payment of the year with interest and a
   balance: interest x 12 / (balance + principal), to the thousandth of a percent.
13. The current portion, of the adjusted lender balance (else the adjusted books): all of it when the
   maturity date typed is within a year of the year end; when no payment of the year had principal
   (interest only), 0 if a later maturity is typed, else not known ("type the maturity date"); else
   the principal of the next 12 payments after the year end (not in transit) when the file or the
   terms have them, at most the balance; else projected at the rate with the payment of the year seen
   most often (the latest on a tie).
14. Accrued interest at the year end, from the date interest is paid to: the lender's date of its
   last payment of the year with interest, plus a month for each later payment with interest the books
   recorded in the year (in transit, or after the file ends). When a later payment with interest is
   known (not in transit), its interest x days to the year end / days in its period; else the balance
   x rate x days / 360. Days 30/360; none when interest is paid past the year end.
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
def add_month(d):
    y, m = (d.year + 1, 1) if d.month == 12 else (d.year, d.month + 1)
    return date(y, m, min(d.day, last_day(y, m)))
def add_year(d, n=1):
    return date(d.year + n, 3, 1) if (d.month == 2 and d.day == 29) else date(d.year + n, d.month, d.day)

LOAN_RE = re.compile(r"loan|notes? payable|\bn/p\b|mortgage|\bsba\b|financing|line of credit|\bloc\b|credit line", re.I)
NOT_LOAN_RE = re.compile(r"receivable|due from|officer|shareholder|owner|member|partner|related|fee|escrow|interest|expense|cost|origination|deferred|discount|prepaid", re.I)
INT_RE = re.compile(r"interest", re.I)
NOT_INT_RE = re.compile(r"income|receivable|earned|payable|accrued|prepaid|deferred|capitalized", re.I)
ADV_RE = re.compile(r"advance|disbursement|draw|funding", re.I)
RET_RE = re.compile(r"revers|return|nsf|bounced|insufficient", re.I)

NOT_DEBT_RE = re.compile(r"receivable|due from|fee|escrow|interest|expense|cost|origination|deferred|discount|prepaid", re.I)
def loan_like(a): return bool(LOAN_RE.search(a)) and not NOT_DEBT_RE.search(a)
def candidates(names): return [a for a in names if ":" not in a and LOAN_RE.search(a) and not NOT_LOAN_RE.search(a)]

def schedule_from_terms(start_bal, mp, payment, day, year_start, months):
    rows, bal = [], start_bal
    y, m = year_start.year, year_start.month
    for _ in range(months):
        d = date(y, m, min(day, last_day(y, m)))
        if d >= year_start:
            i = rhu(bal * mp, 1_200_000); p = min(payment - i, bal); bal -= p
            rows.append({"date": d, "desc": "Scheduled payment", "total": p + i, "principal": p, "interest": i, "other": 0, "balance": bal})
        m += 1
        if m > 12: y, m = y + 1, 1
    return rows

def row_kind(r):
    P, I = r["principal"], r["interest"]
    if ((P or I) and RET_RE.search(r.get("desc") or "")) or (P < 0 and I < 0): return "returned"
    if P == 0 and I == 0: return "other"
    if ADV_RE.search(r.get("desc") or "") or P < 0: return "advance"
    if r["total"] < 0: return "other"
    return "payment"

def build_txs(gl, names, loan_accts, int_accts, lend_pays):
    W = lambda d, p: -21 <= (d - p).days <= 21
    tx = {}
    for a in names:
        for l in gl[a]["lines"]:
            tx.setdefault((l["date"], l["type"], l["num"], l["name"]), []).append((a, l["amount"]))
    out, noref = [], False
    for k in sorted(tx):
        ls = tx[k]; per = {}
        for a, _ in ls: per[a] = per.get(a, 0) + 1
        loan_j = [j for j, (a, v) in enumerate(ls) if a in loan_accts and v > 0]
        if k[2] == "" and max(per.values()) >= 2 and loan_j:
            noref = True
            ints = [j for j, (a, v) in enumerate(ls) if a in int_accts and v > 0]; usedj = set(loan_j)
            for j in loan_j:
                v = ls[j][1]
                pick = next((q for q in ints if q not in usedj and any(W(k[0], p["date"]) and v + ls[q][1] == p["total"] for p in lend_pays)), None)
                if pick is None: pick = next((q for q in ints if q not in usedj), None)
                if pick is not None: usedj.add(pick)
                out.append({"date": k[0], "k": k, "lines": [ls[j]] + ([ls[pick]] if pick is not None else [])})
            rest = [ls[j] for j in range(len(ls)) if j not in usedj]
            if rest: out.append({"date": k[0], "k": k, "lines": rest})
        else: out.append({"date": k[0], "k": k, "lines": ls})
    for i, t in enumerate(out):
        t["i"] = i
        t["total"] = sum(v for _, v in t["lines"] if v > 0)
        t["P"] = sum(v for a, v in t["lines"] if v > 0 and a in loan_accts)
        t["I"] = sum(v for a, v in t["lines"] if v > 0 and a in int_accts)
        t["O"] = [(a, v) for a, v in t["lines"] if v > 0 and a not in loan_accts and a not in int_accts]
        t["Pc"] = -sum(v for a, v in t["lines"] if v < 0 and a in loan_accts)
        t["Ic"] = -sum(v for a, v in t["lines"] if v < 0 and a in int_accts)
    return out, noref

def tie(gl, loan=None, lender=None, terms=None, period=None, year_end=None, typed_end=None, typed_interest=None, typed_rate=None, maturity=None, decide=None):
    decide = decide or {}; ex = []
    gl = dict(gl)
    for n in list(gl):
        parts = n.split(":")
        for j in range(1, len(parts)):
            gl.setdefault(":".join(parts[:j]), {"opening": 0, "lines": []})
    names = list(gl)
    # 1. the year
    if year_end: ye, ye_from = year_end, "typed"
    elif period:
        f, t = period
        if t <= add_year(f) - timedelta(days=1): ye, ye_from = t, "heading"
        else: ye, ye_from = add_year(f) - timedelta(days=1), "heading"; ex.append("LEDGER_PAST_YEAR_END")
    else:
        cnt = {}
        for a in gl.values():
            for l in a["lines"]: cnt[l["date"].year] = cnt.get(l["date"].year, 0) + 1
        ye, ye_from = date(sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[0][0], 12, 31), "assumed"; ex.append("YEAR_END_ASSUMED")
    ys = add_year(ye, -1) + timedelta(days=1)
    W = lambda d, p: -21 <= (d - p).days <= 21
    owed = lambda accts, test: -sum(gl[a]["opening"] + sum(l["amount"] for l in gl[a]["lines"] if test(l["date"])) for a in accts)
    subs = lambda L: [a for a in names if a == L or a.startswith(L + ":")]
    int_accts = [a for a in names if INT_RE.search(a) and not NOT_INT_RE.search(a)]
    computed = lender is None
    split_only = computed and terms.get("start") is None
    # 3. the lender's rows
    rows = [] if computed else [dict(r, kind=row_kind(r)) for r in sorted(lender, key=lambda r: r["date"])]
    returned_l = []
    for r in rows:
        if r["kind"] != "returned": continue
        prev = [q for q in rows if q["kind"] == "payment" and q["date"] <= r["date"] and q["principal"] == abs(r["principal"]) and q["interest"] == abs(r["interest"]) and not q.get("cancelled")]
        if prev: prev[-1]["cancelled"] = True; returned_l.append((prev[-1], r))
        else: returned_l.append((None, r))
    lend_pays = [r for r in rows if r["kind"] == "payment" and not r.get("cancelled")]
    # 2. the loan account
    cands = [a for a in candidates(names) if owed(subs(a), lambda d: d < ys) > 0 or owed(subs(a), lambda d: d <= ye) > 0]
    if not loan:
        if len(cands) > 1 and not computed:
            score = {}
            for a in cands:
                txs_a, _ = build_txs(gl, names, subs(a), int_accts, lend_pays)
                score[a] = sum(1 for p in lend_pays if ys <= p["date"] <= ye and any(t["total"] == p["total"] and W(t["date"], p["date"]) and t["P"] > 0 for t in txs_a))
            loan = sorted(cands, key=lambda a: (-score[a], cands.index(a)))[0]
        elif cands: loan = cands[0]
    R = {"ye": ye, "ys": ys, "yearEndFrom": ye_from, "loan": loan, "computed": computed, "candidates": cands}
    if not loan:
        ex.append("NO_LOAN_ACCOUNT"); R.update(verdict="no loan account", exceptions=sorted(set(ex))); return R
    if len(cands) > 1: ex.append("LOAN_ACCOUNT_CHOSEN")
    loan_accts = subs(loan)
    books_open = owed(loan_accts, lambda d: d < ys)
    if computed:
        rows = [dict(r, kind="payment") for r in schedule_from_terms(books_open if split_only else terms["start"], terms["mp"], terms["payment"], terms["day"], ys, 24)]
        lend_pays = rows
    txs, noref = build_txs(gl, names, loan_accts, int_accts, lend_pays)
    if noref: ex.append("NO_REFERENCE")
    # returned payments in the books
    used, returned_b = set(), []
    for t in txs:
        if t["Pc"] > 0 and t["Ic"] > 0 and ys <= t["date"] <= ye:
            used.add(t["i"])
            prev = [u for u in txs if u["i"] not in used and 0 <= (t["date"] - u["date"]).days <= 60 and u["P"] > 0 and u["P"] + u["I"] == t["Pc"] + t["Ic"]]
            if prev: u = max(prev, key=lambda u: (u["date"], u["i"])); used.add(u["i"]); returned_b.append((u, t))
            else: returned_b.append((None, t))
    if returned_l or returned_b: ex.append("RETURNED_PAYMENT")
    other_rows = [r for r in rows if r["kind"] == "other" and ys <= r["date"] <= ye]
    if other_rows: ex.append("LENDER_OTHER_ACTIVITY")
    # 5. matching
    scope = [p for p in lend_pays if ys <= p["date"] <= ye + timedelta(days=21)]
    match = {}
    near = lambda p: (lambda t: (abs((t["date"] - p["date"]).days), t["date"], t["i"]))
    free = lambda t: t["i"] not in used
    def take(p, c, kind):
        t = min(c, key=near(p)); used.add(t["i"]); match[id(p)] = (t, kind)
    for p in scope:
        c = [t for t in txs if free(t) and W(t["date"], p["date"]) and t["total"] == p["total"]]
        if c: take(p, c, None)
    one_acct = lambda t: bool(t["O"]) and len({a for a, _ in t["O"]}) == 1 and not loan_like(t["O"][0][0])
    esc = None
    if all(not r["other"] for r in lend_pays):
        cnt = {}
        for p in [p for p in scope if p["date"] <= ye]:
            for x in {t["total"] - p["total"] for t in txs if W(t["date"], p["date"]) and t["P"] > 0 and one_acct(t) and t["total"] > p["total"]}: cnt[x] = cnt.get(x, 0) + 1
        best = sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))
        esc = best[0][0] if best and best[0][1] >= 3 else None
    adj_p = {}
    if esc:
        for p in scope:
            if id(p) in match: continue
            c = [t for t in txs if free(t) and W(t["date"], p["date"]) and t["P"] > 0 and (not t["O"] or one_acct(t)) and t["total"] - p["total"] == esc]
            if c: take(p, c, None); adj_p[id(p)] = dict(p, other=esc, total=p["total"] + esc)
    exact = len(match)
    groups = []
    for t in [t for t in txs if free(t) and t["P"] > 0 and ys <= t["date"] <= ye]:
        openp = [p for p in scope if id(p) not in match]
        g = next((openp[s:s + n] for n in (2, 3) for s in range(len(openp) - n + 1)
                  if all(abs((p["date"] - t["date"]).days) <= 45 for p in openp[s:s + n]) and sum(p["total"] for p in openp[s:s + n]) == t["total"]), None)
        if g:
            used.add(t["i"]); groups.append((g, t))
            for p in g: match[id(p)] = (t, "paid together")
    for p in scope:
        if id(p) in match: continue
        c = [t for t in txs if free(t) and W(t["date"], p["date"]) and t["P"] > 0 and abs(t["total"] - p["total"]) <= max(10_000, p["total"] // 10)]
        if c: take(p, c, "amount differs")
    # 6. what each payment is
    items = []
    for p0 in scope:
        p = adj_p.get(id(p0), p0)
        t, kind = match.get(id(p0), (None, None))
        in_year = p["date"] <= ye
        if t is None:
            if not in_year: continue
            k = "not in the books"
        elif t["date"] > ye:
            if not in_year: continue
            k = "recorded after year end"
        elif t["date"] < ys: continue
        else:
            o = sum(v for _, v in t["O"])
            others = sorted({a for a, _ in t["O"] if loan_like(a)})
            if kind: k = kind
            elif t["P"] == p["principal"] and t["I"] == p["interest"] and o == p["other"]: k = "agrees"
            elif others: k = "booked to another loan: " + ", ".join(others)
            elif t["P"] == 0 and t["I"] == 0: k = "booked all to " + ", ".join(sorted({a for a, _ in t["O"]}))
            elif t["I"] == 0 and t["P"] == p["total"]: k = "all to the loan"
            elif t["P"] == 0 and t["I"] == p["total"]: k = "all to interest"
            else: k = "split differs"
        it = {"id": f"p{len(items)}", "kind": k, "p": p, "p0": p0, "t": t, "transit": bool(t) and not in_year and t["date"] <= ye}
        it["decision"] = decide.get(it["id"], "undecided") if k in ("not in the books", "recorded after year end") else None
        items.append(it)
    file_last = max(r["date"] for r in rows) if rows else ye
    loose = [t for t in txs if ys <= t["date"] <= ye and t["P"] > 0 and free(t)]
    books_only = [t for t in loose if t["date"] <= file_last + timedelta(days=5)]
    after_file = [t for t in loose if t["date"] > file_last + timedelta(days=5)]
    # 7. corrections
    corr = {}
    def add(a, v):
        if v: corr[a] = corr.get(a, 0) + v
    isum = {}
    for it in items:
        if it["t"] and ys <= it["t"]["date"] <= ye:
            for a, v in it["t"]["lines"]:
                if v > 0 and a in int_accts: isum[a] = isum.get(a, 0) + v
    int_main = sorted(isum, key=lambda a: (-isum[a], int_accts.index(a)))[0] if isum else (int_accts[0] if int_accts else "Interest Expense")
    if not computed and exact == 0: ex.append("NO_MATCHES")
    no_corr = split_only or (not computed and exact == 0)
    dP_tot, record, seen = 0, [], set()
    for it in items:
        p, t = it["p"], it["t"]
        if it["kind"] in ("not in the books", "recorded after year end"):
            if it["decision"] == "record": record.append(it)
            continue
        if no_corr or t is None or t["date"] > ye or it["kind"] == "amount differs" or it["kind"].startswith("booked to another loan"): continue
        if it["kind"] == "paid together":
            if t["i"] in seen: continue
            seen.add(t["i"]); g = next(g for g, u in groups if u is t)
            pp, pi, po = (sum(q[f] for q in g) for f in ("principal", "interest", "other"))
        else: pp, pi, po = p["principal"], p["interest"], p["other"]
        la = [(a, v) for a, v in t["lines"] if v > 0 and a in loan_accts]
        lacct = max(la, key=lambda x: x[1])[0] if la else loan
        dP = pp - t["P"]; add(lacct, dP); add(int_main, pi - t["I"]); dP_tot += dP
        o = sum(v for _, v in t["O"])
        if o != po:
            accts = sorted({a for a, _ in t["O"]})
            if len(accts) == 1: add(accts[0], po - o)
            else:
                for a, v in t["O"]: add(a, -v)
                add("Escrow and loan fees", po)
    assert sum(corr.values()) == 0, corr
    bank = {}
    for it in items:
        if it["t"] and ys <= it["t"]["date"] <= ye:
            for a, v in it["t"]["lines"]:
                if v < 0: bank[a] = bank.get(a, 0) + 1
    pay_from = sorted(bank, key=lambda a: (-bank[a], names.index(a)))[0] if bank else None
    # 8. the proof
    books_end = owed(loan_accts, lambda d: d <= ye)
    adj_books = books_end - dP_tot - sum(it["p"]["principal"] for it in record)
    with_bal = [r for r in rows if r.get("balance") is not None and r["kind"] in ("payment", "advance")]
    upto = [r for r in with_bal if r["date"] <= ye]
    reaches = bool(rows) and max(r["date"] for r in rows) >= ye - timedelta(days=31)
    file_end = upto[-1]["balance"] if upto and reaches and not split_only else None
    lender_end = typed_end if typed_end is not None else file_end
    end_from = "typed" if typed_end is not None else ("terms" if computed else "file") if file_end is not None else None
    transit_p = sum(it["p"]["principal"] for it in items if it["transit"])
    adj_lender = None if lender_end is None else lender_end - transit_p
    diff = None if adj_lender is None else adj_lender - adj_books
    # 10. the opening and advances
    before = [r for r in with_bal if r["date"] < ys]
    in_yr = [r for r in with_bal if ys <= r["date"] <= ye]
    adv_rows = [r for r in rows if r["kind"] == "advance" and ys <= r["date"] <= ye]
    adv_l = -sum(r["principal"] for r in adv_rows)
    if split_only: lender_open = None
    elif before: lender_open = before[-1]["balance"]
    elif books_open == 0 and in_yr:
        lender_open = 0
        if not adv_rows: adv_l += in_yr[0]["balance"] + in_yr[0]["principal"]; ex.append("NEW_LOAN")
    elif in_yr and in_yr[0]["kind"] == "payment": lender_open = in_yr[0]["balance"] + in_yr[0]["principal"]
    else: lender_open = None
    rev_ids = {t["i"] for _, t in returned_b}
    adv_b = sum(t["Pc"] for t in txs if ys <= t["date"] <= ye and t["i"] not in rev_ids)
    expl = []
    if lender_open is not None and lender_open != books_open: expl.append(("opening", books_open - lender_open))
    if adv_b != adv_l: expl.append(("advances", adv_b - adv_l))
    for it in items:
        if it["kind"] == "amount differs" or it["kind"].startswith("booked to another loan"): expl.append((it["id"], it["p"]["principal"] - it["t"]["P"]))
        if it["kind"] in ("not in the books", "recorded after year end") and it["decision"] != "record": expl.append((it["id"], it["p"]["principal"]))
    for t in books_only: expl.append(("books only", -t["P"]))
    if end_from == "file":
        for t in after_file: expl.append(("after file", -t["P"]))
    unexplained = None if diff is None else -diff - sum(v for _, v in expl)
    # 11. interest
    year_pays = [r for r in lend_pays if ys <= r["date"] <= ye]
    file_int = sum(r["interest"] for r in year_pays)
    lender_int = typed_interest if typed_interest is not None else (None if split_only else file_int)
    pay_tx = {it["t"]["i"]: it["t"] for it in items if it["t"] and ys <= it["t"]["date"] <= ye}
    for t in books_only + after_file: pay_tx[t["i"]] = t
    books_int_now = sum(t["I"] for t in pay_tx.values())
    books_int = books_int_now + corr.get(int_main, 0) + sum(it["p"]["interest"] for it in record)
    # 12. the rate
    mp, rate_from = (typed_rate, "typed") if typed_rate is not None else (None, None)
    if mp is None and computed: mp, rate_from = terms["mp"], "terms"
    if mp is None:
        cand = [r for r in year_pays if r["interest"] > 0 and r.get("balance") is not None]
        if cand:
            r = cand[-1]; mp, rate_from = rhu(r["interest"] * 1_200_000, r["balance"] + r["principal"]), "estimated"; ex.append("RATE_ESTIMATED")
    # 13. the current portion
    base = adj_lender if adj_lender is not None else adj_books
    transit_src = {id(it["p0"]) for it in items if it["transit"]}
    after = [r for r in lend_pays if r["date"] > ye and id(r) not in transit_src]
    interest_only = bool(year_pays) and all(r["principal"] == 0 for r in year_pays)
    cur, cur_from = None, None
    if maturity is not None and maturity <= add_year(ye): cur, cur_from = base, "maturity"
    elif interest_only:
        if maturity is not None: cur, cur_from = 0, "maturity"
        else: ex.append("INTEREST_ONLY")
    elif len(after) >= 12: cur, cur_from = min(base, sum(r["principal"] for r in after[:12])), "schedule"
    elif mp and year_pays:
        cnt = {}
        for n, r in enumerate(year_pays): x = r["principal"] + r["interest"]; cnt[x] = (cnt.get(x, (0, 0))[0] + 1, n)
        pay = sorted(cnt, key=lambda x: (-cnt[x][0], -cnt[x][1]))[0]
        b, cur = base, 0
        for _ in range(12):
            if b <= 0: break
            i = rhu(b * mp, 1_200_000); pr = min(pay - i, b)
            if pr <= 0: break
            b -= pr; cur += pr
        cur_from = "projected"
    # 14. accrued interest
    accrued = None
    paid = [r["date"] for r in year_pays if r["interest"] > 0]
    if paid:
        s = max(paid)
        for _ in [1 for it in items if it["transit"] and it["p"]["interest"] > 0] + [1 for t in after_file if t["I"] > 0]: s = add_month(s)
        nxt = [r for r in after if r["interest"] > 0 and r["date"] > s]
        if nxt and days360(s, nxt[0]["date"]) > 0: accrued = rhu(nxt[0]["interest"] * max(0, days360(s, ye)), days360(s, nxt[0]["date"]))
        elif mp: accrued = rhu(base * mp * max(0, days360(s, ye)), 36_000_000)
    # exceptions and the verdict
    kinds = [it["kind"] for it in items]
    if "split differs" in kinds: ex.append("SPLIT_DIFFERS")
    if any(k.startswith("booked all to") for k in kinds): ex.append("BOOKED_ELSEWHERE")
    if any(k.startswith("booked to another loan") for k in kinds): ex.append("OTHER_LOAN")
    if "all to the loan" in kinds: ex.append("ALL_TO_LOAN")
    if "all to interest" in kinds: ex.append("ALL_TO_INTEREST")
    if "amount differs" in kinds: ex.append("AMOUNT_DIFFERS")
    if "paid together" in kinds: ex.append("PAID_TOGETHER")
    if "not in the books" in kinds: ex.append("NOT_IN_BOOKS")
    if "recorded after year end" in kinds: ex.append("RECORDED_AFTER_YEAR_END")
    if any(it["transit"] for it in items): ex.append("IN_TRANSIT")
    if books_only: ex.append("NOT_AT_LENDER")
    if after_file: ex.append("AFTER_LENDER_FILE")
    if any(r["other"] for r in year_pays) or any(it["p"]["other"] for it in items): ex.append("ESCROW_OR_FEES")
    if lender_open is not None and lender_open != books_open: ex.append("OPENING_DIFFERS")
    if adv_l != adv_b: ex.append("ADVANCES_DIFFER")
    if not computed and ((typed_end is not None and upto and typed_end != upto[-1]["balance"]) or (typed_interest is not None and typed_interest != file_int)): ex.append("LENDER_FIGURES_DIFFER")
    if diff is not None and diff != 0: ex.append("DOES_NOT_TIE")
    if lender_end is None: ex.append("NEED_LENDER_BALANCE")
    if computed: ex.append("COMPUTED_FROM_TERMS")
    undecided = sum(1 for it in items if it["decision"] == "undecided")
    left = sum(1 for it in items if it["decision"] == "leave")
    if lender_end is None: verdict = "not proven"
    elif undecided: verdict = "not finished"
    elif diff != 0: verdict = "does not tie"
    elif left: verdict = "left out"
    elif corr or record: verdict = "ties after the entry"
    else: verdict = "ties"
    R.update({"loanAccounts": loan_accts, "interestAccounts": int_accts, "interestAccount": int_main, "items": items, "booksOnly": books_only, "afterFile": after_file,
              "corr": corr, "record": record, "payFrom": pay_from, "booksEnd": books_end, "booksOpen": books_open, "adjBooks": adj_books, "lenderEnd": lender_end,
              "lenderEndFrom": end_from, "fileEnd": upto[-1]["balance"] if upto else None, "transitP": transit_p, "adjLender": adj_lender, "diff": diff, "lenderOpen": lender_open,
              "lenderInterest": lender_int, "booksInterest": books_int, "booksInterestNow": books_int_now, "mp": mp, "rateFrom": rate_from, "current": cur, "currentFrom": cur_from,
              "base": base, "accrued": accrued, "advLender": adv_l, "advBooks": adv_b, "fileInterest": file_int, "explained": expl, "unexplained": unexplained,
              "returnedLender": returned_l, "returnedBooks": returned_b, "otherRows": other_rows, "undecided": undecided, "left": left, "verdict": verdict,
              "ties": verdict in ("ties", "ties after the entry"), "splitOnly": split_only, "exact": exact, "exceptions": sorted(set(ex))})
    return R
