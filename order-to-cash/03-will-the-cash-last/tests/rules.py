"""
The rules of "Will the cash last?" (version 2, after the accounting review), written out. make_cases.py
uses forecast() to work out the answer key from the model's own records (never by reading the test
files back). Money is whole cents; dates are datetime.date.

1. The start. The forecast starts the day after the bank's last line, or on the date the accountant
   types. Week w (1 to 13) runs from start + 7(w-1) to start + 7w - 1; the horizon ends start + 90.
   "Today" for the agings is the day before the start.
2. Opening cash = the bank's ending balance (from the file, or typed) - checks written but not yet
   cleared + deposits made but not yet in the bank (both typed, default 0). Other money the owner can
   use (savings, an unused line of credit) can be typed: it is shown, never added to the weeks.
3. Bank lines are of three kinds:
   - financing and transfers: the description has transfer, xfer, sweep, savings, sav, loc, line of
     credit, advance, draw, proceeds, or owner or capital contribution (whole words). Listed, never
     forecast, left out of the recent rates;
   - recurring (rule 5);
   - everything else: ordinary receipts and payments, which set the recent rates (rule 6).
4. What customers owe (the A/R aging), grouped by customer (the name before any ":").
   - Days past due = today - due date.
   - How late a customer runs = the amount-weighted median days past due (the lower one when it falls
     between two) of its invoices 1 to 90 days past due, leaving out invoices under 10% of what the
     customer owes in all; 0 when none is left. The accountant can type another number.
   - An invoice more than 90 days past due is doubtful: not counted, unless "count it" is ticked.
   - Credits and unapplied payments (negative items) are set first against the doubtful invoices
     (oldest first), then against the counted ones (earliest expected first). What is left over is a
     customer credit: listed, not forecast.
   - Each counted invoice is expected on its due date + the customer's lateness, but no earlier than
     the start for invoices up to 30 days past due, the start + 7 days for 31 to 60, and the start + 14
     days for older ones.
5. What the client owes (the A/P aging): the same, by vendor, except that no bill is doubtful and no
   later-than-start floor applies (past-due bills beyond the vendor's lateness fall in week 1).
6. Recurring lines. Each description is reduced to a key: lower case, letters only, without the words
   in STOP, the first three words left. Lines with the same key and sign form a group (generic keys
   such as deposit or check are skipped). A chain is built back from the latest line: each step goes
   to the latest earlier line whose gap fits the cadence; lines in between are one-offs, ignored.
   Cadences, tried in this order: weekly (gaps 5 to 9), every two weeks (13 to 15), twice a month
   (gaps 11 to 20, and every line within 4 days before the 15th or the month's last day), monthly
   (26 to 35). A group recurs when its chain has 3 lines or more (4 for twice a month) and its last
   three amounts are within 25% (money out) or 50% (money in) of their median. The amount forecast:
   the latest (money out) or the median of the chain's last five, lower middle (money in).
   - Dates go on from the chain's last line: every 7 or 14 days; the 15th and last day of each month
     (moved back to Friday when on a weekend); or the same day of each following month (the month's
     last day if shorter). Dates already past at the start count once, in week 1.
   - Counted unless: its last line is older than 1.5 cadences before the start (it seems to have
     stopped); or it is money in from a name that shares a word with a customer in the A/R aging (its
     invoices are already counted); or the accountant leaves it out. The accountant can tick it back.
   - Already in the bills: a forecast payment is dropped when a counted bill falls within 10 days of it
     and within 10% of its amount, and either a vendor word (3 letters or more, not in STOP) is in the
     key or an alias pairs them (amex / american express, sba / small business administration,
     irs or eftps / internal revenue); or, with no name match, within 5 days and 2%. Each bill covers
     one payment.
   - Repeating, not forecast: money-out groups with 2 lines or more, each $1,000 or more, that are not
     recurring: listed for the accountant to add in 3d. They stay in the recent rate.
7. New business at the recent rate. Over the bank's history (first to last line, inclusive), ordinary
   money in from customers is the sum of money-in lines that are neither financing nor in a recurring
   group's chain; ordinary money out the same for payments. Days to collect = what the counted A/R
   comes to / the daily rate in (rounded, at most 90); new sales are collected from the start + that
   many days, at the daily rate (each week gets round(total in x days counted / history days)). The
   same for new purchases and the counted A/P. The accountant can type a weekly amount for either
   (0 leaves it out).
8. Other items she types (date, description, amount; money in positive) go in their week.
9. Each week: receipts (invoices), new sales, recurring receipts, other receipts, bills, new
   purchases, recurring payments, other payments, net, and closing cash = opening + the nets so far.
   Beyond week 13: listed as after the horizon.
10. The low point: the week with the lowest closing cash (the first if tied). It is short now when the
   opening cash is below zero; it runs short in the first week whose closing cash is below zero (week 1
   when short now); it is below the cushion (typed, default 0) from the first week below it (week 1
   when the opening cash is already below it): the crunch week. Gap = cushion - the lower of the crunch
   week's closing cash and, in week 1, the opening cash.
11. What would close the gap (only when there is a crunch week): counted receipts expected after the
   crunch week, largest first, until they add up to the gap or five are listed; and bills expected in
   or before the crunch week, largest first, the same way. Say what each list adds up to against the
   gap. If the 13 weeks' nets add up to less than zero, say that moving dates only delays the gap.
12. Concentration: with 3 customers or more expected to pay in the 13 weeks, flag one whose receipts
   are more than 40% of everything expected in (invoices, new sales, recurring and other receipts).
"""
from datetime import date, timedelta
import calendar, re

STOP = {"ach", "debit", "credit", "pos", "purchase", "payment", "pmt", "online", "transfer", "xfer", "id", "ref", "web", "ppd",
        "ccd", "co", "entry", "descr", "card", "des", "indn", "the", "recurring", "autopay", "inc", "llc", "epay", "bill"}
GENERIC = {"deposit", "check", "mobile deposit", "withdrawal", "atm withdrawal", "counter deposit", "remote deposit"}
FIN_RE = re.compile(r"\b(transfer|xfer|sweep|savings|sav|loc|line of credit|advance|draw|proceeds|owner contrib\w*|capital contrib\w*)\b", re.I)
ALIASES = [("amex", "american express"), ("sba", "small business administration"), ("irs", "internal revenue"), ("eftps", "internal revenue")]
PAYROLL_RE = re.compile(r"payroll|adp|gusto|paychex|wages|salar", re.I)

def key_of(desc):
    words = [w for w in re.sub(r"[^a-z ]", " ", desc.lower()).split() if len(w) > 1 and w not in STOP]
    return " ".join(words[:3])
def name_words(s): return {w for w in re.sub(r"[^a-z ]", " ", s.lower()).split() if len(w) >= 3 and w not in STOP}
def last_day(y, m): return calendar.monthrange(y, m)[1]
def add_months(d, k, day):
    y, m = d.year + (d.month - 1 + k) // 12, (d.month - 1 + k) % 12 + 1
    return date(y, m, min(day, last_day(y, m)))
def median_low(v):
    s = sorted(v); return s[(len(s) - 1) // 2]
def near_anchor(d):
    ld = last_day(d.year, d.month)
    return 11 <= d.day <= 15 or ld - 4 <= d.day <= ld
def friday_before(d):
    return d - timedelta(days=d.weekday() - 4) if d.weekday() >= 5 else d

CADENCES = [("weekly", 5, 9, 3, 7), ("every two weeks", 13, 15, 3, 14), ("twice a month", 11, 20, 4, 15), ("monthly", 26, 35, 3, 30)]

def chain_of(ls, lo, hi, semimonthly):
    ch = [ls[-1]]
    for b in reversed(ls[:-1]):
        g = (ch[-1]["date"] - b["date"]).days
        if lo <= g <= hi: ch.append(b)
        elif g > hi: break
    ch.reverse()
    if semimonthly and not all(near_anchor(b["date"]) for b in ch): return []
    return ch

def is_financing(desc): return bool(FIN_RE.search(desc))

def find_recurring(bank):
    groups, order = {}, []
    for b in bank:
        if is_financing(b["desc"]): continue
        k = key_of(b["desc"])
        if not k or k in GENERIC or k.startswith("check ") or k.startswith("deposit "): continue
        g = (k, b["amount"] > 0)
        if g not in groups: groups[g] = []; order.append(g)
        groups[g].append(b)
    out, repeating = [], []
    for g in order:
        k, inflow = g
        ls = sorted(groups[g], key=lambda b: (b["date"], b["amount"]))
        found = None
        for name, lo, hi, need, days in CADENCES:
            ch = chain_of(ls, lo, hi, name == "twice a month")
            if len(ch) < need: continue
            amts = [b["amount"] for b in ch[-3:]]; med = median_low(amts); tol = 0.5 if inflow else 0.25
            if any(abs(a - med) > abs(med) * tol for a in amts): continue
            found = {"key": k, "inflow": inflow, "cadence": name, "days": days, "chain": ch, "count": len(ch), "last": ch[-1]["date"],
                     "amount": median_low([b["amount"] for b in ch[-5:]]) if inflow else ch[-1]["amount"], "desc": ch[-1]["desc"]}
            break
        if found: out.append(found)
        elif not inflow and len(ls) >= 2 and all(-b["amount"] >= 100_000 for b in ls):
            repeating.append({"key": k, "count": len(ls), "total": sum(b["amount"] for b in ls), "last": ls[-1]["date"]})
    out.sort(key=lambda r: (r["inflow"], r["key"]))
    repeating.sort(key=lambda r: r["key"])
    return out, repeating

def schedule(r, start, end):
    dates, k, last = [], 1, r["last"]
    if r["cadence"] == "twice a month":
        y, m = last.year, last.month
        while True:
            for day in (15, last_day(y, m)):
                d = friday_before(date(y, m, day))
                if d > last:
                    if d > end: return collapse(dates, start)
                    dates.append(d)
            m += 1
            if m > 12: y, m = y + 1, 1
    while True:
        d = last + timedelta(days=7 * k) if r["cadence"] == "weekly" else last + timedelta(days=14 * k) if r["cadence"] == "every two weeks" else add_months(last, k, last.day)
        if d > end: return collapse(dates, start)
        dates.append(d); k += 1
def collapse(dates, start):
    past = [d for d in dates if d < start]
    return ([start] if past else []) + [d for d in dates if d >= start]

def side(items, today, start, late_typed, include, is_ar):
    parties = {}
    for it in items: parties.setdefault(it["party"].split(":")[0].strip(), []).append(it)
    expected, info = [], {}
    for p in sorted(parties):
        its = parties[p]; dpd = lambda it: (today - it["due"]).days
        owed = sum(i["open"] for i in its if i["open"] > 0)
        late_items = sorted([i for i in its if i["open"] > 0 and 1 <= dpd(i) <= 90 and i["open"] * 10 >= owed], key=lambda i: (dpd(i), i["num"]))
        est, half, run = 0, sum(i["open"] for i in late_items), 0
        for i in late_items:
            run += i["open"]
            if run * 2 >= half: est = dpd(i); break
        typed = late_typed.get(p); late = typed if typed is not None else est
        pos = sorted([i for i in its if i["open"] > 0], key=lambda i: (i["due"], i["num"]))
        doubtful = [dict(i, amount=i["open"]) for i in pos if is_ar and dpd(i) > 90 and not include.get(p)]
        counted = []
        for i in pos:
            if is_ar and dpd(i) > 90 and not include.get(p): continue
            floor = 0 if not is_ar or dpd(i) <= 30 else 7 if dpd(i) <= 60 else 14
            counted.append({"party": p, "num": i["num"], "due": i["due"], "open": i["open"], "amount": i["open"], "expected": max(i["due"] + timedelta(days=late), start + timedelta(days=floor))})
        credit = -sum(i["open"] for i in its if i["open"] < 0)
        for c in doubtful:
            take = min(c["amount"], credit); c["amount"] -= take; credit -= take
        for c in sorted(counted, key=lambda c: (c["expected"], c["due"], c["num"])):
            take = min(c["amount"], credit); c["amount"] -= take; credit -= take
        expected += [c for c in counted if c["amount"] > 0]
        info[p] = {"name": p, "lateness": late, "estimated": est, "typed": typed is not None, "doubtful": sum(c["amount"] for c in doubtful),
                   "unusedCredit": credit, "owed": owed}
    return expected, info

def forecast(bank, bank_end, ar, ap, start=None, uncleared=0, in_transit=0, cushion=0, ar_late=None, ap_late=None, include=None,
             leave_out=(), put_back=(), others=(), new_in=None, new_out=None):
    start = start or (max(b["date"] for b in bank) + timedelta(days=1))
    today, end = start - timedelta(days=1), start + timedelta(days=90)
    week = lambda d: (d - start).days // 7 + 1
    opening = bank_end - uncleared + in_transit
    rec, cust = side(ar, today, start, ar_late or {}, include or {}, True)
    pay, vend = side(ap, today, start, ap_late or {}, {}, False)
    recs, repeating = find_recurring(bank)
    cust_words = set().union(*[name_words(c) for c in cust]) if cust else set()
    used = set()
    for i, r in enumerate(recs):
        r["id"] = f"r{i}"
        r["stopped"] = (start - r["last"]).days > 1.5 * r["days"]
        r["customer"] = r["inflow"] and bool(set(r["key"].split()) & cust_words)
        default = not r["stopped"] and not r["customer"]
        r["included"] = (default and r["id"] not in leave_out) or r["id"] in put_back
        r["inBills"] = 0; keep = []; kw = set(r["key"].split())
        for d in schedule(r, start, end):
            hit = None
            if not r["inflow"]:
                for j, b in enumerate(pay):
                    if j in used: continue
                    vw = name_words(b["party"]); vl = b["party"].lower()
                    named = bool(vw & kw) or any(a in kw and v in vl for a, v in ALIASES)
                    dd, da = abs((b["expected"] - d).days), abs(b["open"] + r["amount"])
                    if (named and dd <= 10 and da <= b["open"] * 0.1) or (dd <= 5 and da <= b["open"] * 0.02): hit = j; break
            if hit is not None: used.add(hit); r["inBills"] += 1
            else: keep.append(d)
        r["dates"] = keep
    # recent rates
    in_chain = {id(b) for r in recs for b in r["chain"]}
    first, last = min(b["date"] for b in bank), max(b["date"] for b in bank); H = (last - first).days + 1
    ordinary = [b for b in bank if not is_financing(b["desc"]) and id(b) not in in_chain]
    tot_in = sum(b["amount"] for b in ordinary if b["amount"] > 0); tot_out = -sum(b["amount"] for b in ordinary if b["amount"] < 0)
    ar_c, ap_c = sum(c["amount"] for c in rec), sum(c["amount"] for c in pay)
    dso = min(90, int(ar_c * H / tot_in + 0.5)) if tot_in else None
    dpo = min(90, int(ap_c * H / tot_out + 0.5)) if tot_out else None
    W = lambda: [0] * 13
    wk = {k: W() for k in ("receipts", "newIn", "recurringIn", "otherIn", "bills", "newOut", "recurringOut", "otherOut")}
    for w in range(13):
        ws = start + timedelta(days=7 * w)
        if new_in is not None: wk["newIn"][w] = new_in
        elif dso is not None:
            days = sum(1 for j in range(7) if (ws + timedelta(days=j) - start).days >= dso)
            wk["newIn"][w] = int(tot_in * days / H + 0.5)
        if new_out is not None: wk["newOut"][w] = -new_out
        elif dpo is not None:
            days = sum(1 for j in range(7) if (ws + timedelta(days=j) - start).days >= dpo)
            wk["newOut"][w] = -int(tot_out * days / H + 0.5)
    after_in = after_out = 0
    for c in rec:
        w = week(c["expected"]); c["week"] = w
        if w <= 13: wk["receipts"][w - 1] += c["amount"]
        else: after_in += c["amount"]
    for b in pay:
        w = week(b["expected"]); b["week"] = w
        if w <= 13: wk["bills"][w - 1] -= b["amount"]
        else: after_out -= b["amount"]
    for r in recs:
        if not r["included"]: continue
        for d in r["dates"]: wk["recurringIn" if r["inflow"] else "recurringOut"][week(d) - 1] += r["amount"]
    for o in others:
        w = week(max(o["date"], start))
        if w <= 13: wk["otherIn" if o["amount"] > 0 else "otherOut"][w - 1] += o["amount"]
    net = [sum(wk[k][w] for k in wk) for w in range(13)]
    closing, c = [], opening
    for n in net: c += n; closing.append(c)
    low = min(closing); low_week = closing.index(low) + 1
    short_now = opening < 0
    short = 1 if short_now else next((w + 1 for w, x in enumerate(closing) if x < 0), None)
    below = 1 if opening < cushion else next((w + 1 for w, x in enumerate(closing) if x < cushion), None)
    gap = cushion - (min(opening, closing[0]) if below == 1 else closing[below - 1]) if below else 0
    chase, wait = [], []
    if below:
        s = 0
        for c_ in sorted([c_ for c_ in rec if c_["week"] > below], key=lambda c_: (-c_["amount"], c_["expected"], c_["party"], c_["num"])):
            if s >= gap or len(chase) == 5: break
            chase.append(c_); s += c_["amount"]
        s = 0
        for b in sorted([b for b in pay if b["week"] <= below], key=lambda b: (-b["amount"], b["expected"], b["party"], b["num"])):
            if s >= gap or len(wait) == 5: break
            wait.append(b); s += b["amount"]
    in13 = {}
    for c_ in rec:
        if c_["week"] <= 13: in13[c_["party"]] = in13.get(c_["party"], 0) + c_["amount"]
    tot13 = sum(sum(wk[k]) for k in ("receipts", "newIn", "recurringIn", "otherIn"))
    concentration = next((p for p, a in sorted(in13.items()) if len(in13) >= 3 and a * 10 > tot13 * 4), None)
    fin = [b for b in bank if is_financing(b["desc"])]
    payroll = any(r["included"] and not r["inflow"] and PAYROLL_RE.search(r["key"]) for r in recs)
    return {"start": start, "end": end, "opening": opening, "weeks": wk, "net": net, "closing": closing, "low": low, "lowWeek": low_week,
            "shortNow": short_now, "shortWeek": short, "belowWeek": below, "gap": gap, "receipts": rec, "payments": pay, "customers": cust,
            "vendors": vend, "recurring": recs, "repeating": repeating, "afterIn": after_in, "afterOut": after_out, "chase": chase, "wait": wait,
            "spendsMore": bool(below) and sum(net) < 0, "dso": dso, "dpo": dpo, "rateIn": tot_in, "rateOut": tot_out, "historyDays": H,
            "concentration": concentration, "financing": len(fin), "payrollFound": payroll}
