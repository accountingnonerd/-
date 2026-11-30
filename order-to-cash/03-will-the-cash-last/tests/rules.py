"""
The rules of "Will the cash last?", written out. make_cases.py uses forecast() to work out the answer key
from the model's own records (never by reading the test files back). Money is whole cents; dates are
datetime.date.

1. The start. The forecast starts the day after the bank's last line, or on the date the accountant
   types. Week w (1 to 13) runs from start + 7(w-1) to start + 7w - 1; the horizon ends start + 90.
   "Today" for the agings is the day before the start.
2. Opening cash = the bank's ending balance (from the file, or typed) - checks written but not yet
   cleared (typed, default 0).
3. What customers owe (the A/R aging). Items are grouped by customer (the name before any ":").
   - Days past due = today - due date.
   - How late a customer is running = the largest days past due among its open invoices that are 1 to
     90 days past due; 0 if it has none. The accountant can type another number of days for any
     customer.
   - An invoice more than 90 days past due is doubtful: not counted, unless the accountant ticks
     "count it" for that customer.
   - Each counted invoice is expected on its due date + the customer's lateness (customers pay their
     oldest invoices first, running that many days late); if that is before the start, in week 1.
   - Credits and unapplied payments (negative items) reduce that customer's counted receipts, earliest
     expected first. What is left over is a customer credit: listed, not forecast.
4. What the client owes (the A/P aging): the same, by vendor, except that no bill is doubtful and each
   vendor's lateness is 0 unless the accountant types one. Past-due bills fall in week 1. Vendor
   credits reduce that vendor's payments, earliest first; what is left over is listed.
5. What recurs in the bank's history. Each bank line's description is reduced to a key: lower case,
   letters only, without the words in STOP, the first three words left. Lines with the same key and
   the same sign form a group; generic keys (deposit, check ...) are skipped. A group recurs when it
   has 3 or more lines and every gap between them is 5 to 9 days (weekly), 12 to 16 (every two weeks)
   or 26 to 35 (monthly), and every amount is within 10% of the median (money out) or 50% (money in).
   The amount forecast: the latest (money out) or the median, lower middle (money in). Dates go on from
   the last one: every 7 or 14 days, or the same day of each following month (the month's last day if
   shorter). A date before the start goes in week 1.
   - Already in the bills: a forecast payment is dropped when a counted bill from a vendor whose name
     shares a word (3 letters or more, not in STOP) with the key falls within 10 days of it and within
     10% of its amount. Each bill covers one payment.
   - The accountant can leave any recurring item out (id "r" + its number).
6. Other items she types (date, description, amount; money in positive) go in their week.
7. Each week: receipts (invoices), recurring receipts, other receipts, bills, recurring payments, other
   payments, net, and closing cash = opening + the nets so far. Beyond week 13: listed as after the
   horizon.
8. The low point: the week with the lowest closing cash (the first if tied). It runs short in the
   first week whose closing cash is below zero; it is below the cushion (typed, default 0) in the first
   week below it: the crunch week. Gap = cushion - the crunch week's closing cash.
9. What would close the gap (only when there is a crunch week): counted receipts expected after the
   crunch week, largest first, until they add up to the gap or five are listed; and payments of bills
   expected in or before the crunch week, largest first, the same way. If the 13 weeks' nets add up
   to less than zero as well, the business is spending more than it brings in, and moving dates will
   not fix it: say so.
"""
from datetime import date, timedelta
import calendar, re

STOP = {"ach", "debit", "credit", "pos", "purchase", "payment", "pmt", "online", "transfer", "xfer", "id", "ref", "web", "ppd",
        "ccd", "co", "entry", "descr", "card", "des", "indn", "the", "recurring", "autopay", "inc", "llc", "epay", "bill"}
GENERIC = {"deposit", "check", "mobile deposit", "withdrawal", "atm withdrawal", "counter deposit", "remote deposit"}

def key_of(desc):
    words = [w for w in re.sub(r"[^a-z ]", " ", desc.lower()).split() if len(w) > 1 and w not in STOP]
    return " ".join(words[:3])

def add_months(d, k, day):
    y, m = d.year + (d.month - 1 + k) // 12, (d.month - 1 + k) % 12 + 1
    return date(y, m, min(day, calendar.monthrange(y, m)[1]))

def median_low(v):
    s = sorted(v); return s[(len(s) - 1) // 2]

def recurring(bank):
    groups = {}
    for b in bank:
        k = key_of(b["desc"])
        if not k or k in GENERIC or k.startswith("check ") or k.startswith("deposit "): continue
        groups.setdefault((k, b["amount"] > 0), []).append(b)
    out = []
    for (k, inflow), ls in groups.items():
        if len(ls) < 3: continue
        ls = sorted(ls, key=lambda b: b["date"])
        gaps = [(ls[i + 1]["date"] - ls[i]["date"]).days for i in range(len(ls) - 1)]
        cad = "weekly" if all(5 <= g <= 9 for g in gaps) else "every two weeks" if all(12 <= g <= 16 for g in gaps) else "monthly" if all(26 <= g <= 35 for g in gaps) else None
        if not cad: continue
        amts = [b["amount"] for b in ls]; med = median_low(amts); tol = 0.5 if inflow else 0.1
        if any(abs(a - med) > abs(med) * tol for a in amts): continue
        out.append({"key": k, "inflow": inflow, "cadence": cad, "amount": med if inflow else ls[-1]["amount"], "last": ls[-1]["date"], "count": len(ls)})
    out.sort(key=lambda r: (r["inflow"], r["key"]))      # money out first, then by key
    return out

def schedule(r, start, end):
    dates, k = [], 1
    while True:
        d = r["last"] + timedelta(days=7 * k) if r["cadence"] == "weekly" else r["last"] + timedelta(days=14 * k) if r["cadence"] == "every two weeks" else add_months(r["last"], k, r["last"].day)
        if d > end: return dates
        dates.append(max(d, start)); k += 1

def side(items, today, start, late_typed, include, doubtful_rule):
    """Expected receipts (or payments) per item. Returns (expected list, parties)."""
    parties = {}
    for it in items: parties.setdefault(it["party"].split(":")[0].strip(), []).append(it)
    expected, info = [], {}
    for p in sorted(parties):
        its = parties[p]
        dpd = lambda it: (today - it["due"]).days
        lat = max([dpd(i) for i in its if i["open"] > 0 and 1 <= dpd(i) <= 90], default=0) if doubtful_rule else 0
        typed = late_typed.get(p)
        late = typed if typed is not None else lat
        counted, doubtful = [], []
        for i in sorted([i for i in its if i["open"] > 0], key=lambda i: (i["due"], i["num"])):
            if doubtful_rule and dpd(i) > 90 and not include.get(p): doubtful.append(i); continue
            e = max(i["due"] + timedelta(days=late), start)
            counted.append({"party": p, "num": i["num"], "due": i["due"], "open": i["open"], "amount": i["open"], "expected": e})
        credit = -sum(i["open"] for i in its if i["open"] < 0)
        for c in sorted(counted, key=lambda c: (c["expected"], c["due"], c["num"])):
            take = min(c["amount"], credit); c["amount"] -= take; credit -= take
        expected += [c for c in counted if c["amount"] > 0]
        info[p] = {"name": p, "lateness": late, "estimated": lat, "typed": typed is not None, "doubtful": sum(i["open"] for i in doubtful),
                   "doubtfulCount": len(doubtful), "unusedCredit": credit}
    return expected, info

def forecast(bank, bank_end, ar, ap, start=None, uncleared=0, cushion=0, ar_late=None, ap_late=None, include=None, leave_out=(), others=()):
    start = start or (max(b["date"] for b in bank) + timedelta(days=1))
    today, end = start - timedelta(days=1), start + timedelta(days=90)
    week = lambda d: (d - start).days // 7 + 1
    opening = bank_end - uncleared
    rec, cust = side(ar, today, start, ar_late or {}, include or {}, True)
    pay, vend = side(ap, today, start, ap_late or {}, {}, False)
    recs = recurring(bank)
    used_bills = set()
    for i, r in enumerate(recs):
        r["id"] = f"r{i}"; r["included"] = r["id"] not in leave_out
        r["dates"] = schedule(r, start, end); r["inBills"] = 0; keep = []
        words = set(r["key"].split())
        for d in r["dates"]:
            hit = None
            if not r["inflow"]:
                for j, b in enumerate(pay):
                    vw = {w for w in re.sub(r"[^a-z ]", " ", b["party"].lower()).split() if len(w) >= 3 and w not in STOP}
                    if j not in used_bills and vw & words and abs((b["expected"] - d).days) <= 10 and abs(b["open"] + r["amount"]) <= b["open"] * 0.1:
                        hit = j; break
            if hit is not None: used_bills.add(hit); r["inBills"] += 1
            else: keep.append(d)
        r["dates"] = keep
    W = lambda: [0] * 13
    wk = {k: W() for k in ("receipts", "recurringIn", "otherIn", "bills", "recurringOut", "otherOut")}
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
        for d in r["dates"]:
            wk["recurringIn" if r["inflow"] else "recurringOut"][week(d) - 1] += r["amount"]
    for o in others:
        w = week(max(o["date"], start))
        if w > 13: continue
        wk["otherIn" if o["amount"] > 0 else "otherOut"][w - 1] += o["amount"]
    net = [sum(wk[k][w] for k in wk) for w in range(13)]
    closing, c = [], opening
    for n in net: c += n; closing.append(c)
    low = min(closing); low_week = closing.index(low) + 1
    short = next((w + 1 for w, x in enumerate(closing) if x < 0), None)
    below = next((w + 1 for w, x in enumerate(closing) if x < cushion), None)
    gap = cushion - closing[below - 1] if below else 0
    chase, wait = [], []
    if below:
        low_week_ = low_week; low_week = below
        s = 0
        for c_ in sorted([c_ for c_ in rec if c_["week"] > low_week], key=lambda c_: (-c_["amount"], c_["expected"], c_["party"], c_["num"])):
            if s >= gap or len(chase) == 5: break
            chase.append(c_); s += c_["amount"]
        s = 0
        for b in sorted([b for b in pay if b["week"] <= low_week], key=lambda b: (-b["amount"], b["expected"], b["party"], b["num"])):
            if s >= gap or len(wait) == 5: break
            wait.append(b); s += b["amount"]
        low_week = low_week_
    return {"spendsMore": bool(below) and sum(net) < 0, "start": start, "end": end, "opening": opening, "weeks": wk, "net": net, "closing": closing, "low": low, "lowWeek": low_week,
            "shortWeek": short, "belowWeek": below, "gap": gap, "receipts": rec, "payments": pay, "customers": cust, "vendors": vend,
            "recurring": recs, "afterIn": after_in, "afterOut": after_out, "chase": chase, "wait": wait}
