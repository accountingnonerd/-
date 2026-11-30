#!/usr/bin/env node
/*
 * Acceptance test for Order-to-Cash 03, "Will the cash last?".
 *
 *   node run-tests.js [path/to/agent.html] [--md results.md]
 *
 * Opens the agent in a real browser with the network blocked, gives it each case's three files through
 * input#bank-file, input#ar-file and input#ap-file, and where the case says so types into input#bank-end,
 * input#uncleared, input#in-transit, input#cushion,
 * input#new-in and input#new-out, into input.late[data-side][data-party] and the rows of 3d
 * (.oth-date, .oth-desc, .oth-amt with data-i), presses button#apply, ticks input.doubt[data-party]
 * unticks or ticks input.rec[data-id]. It then reads window.__report and compares it with answer-key.json
 * (worked out in make_cases.py with rules.py). Any build that passes is "the same agent".
 */
const fs = require("fs"), path = require("path"), { chromium } = require("playwright");
const HERE = __dirname, args = process.argv.slice(2), mdAt = args.indexOf("--md"), mdOut = mdAt >= 0 ? args[mdAt + 1] : null;
const positional = args.filter((a, i) => !a.startsWith("--") && !(mdAt >= 0 && i === mdAt + 1));
const agentPath = path.resolve(positional[0] || path.join(HERE, "../agent/will-the-cash-last.html"));
if (!fs.existsSync(agentPath)) { console.error("No such agent file: " + agentPath); process.exit(2); }
console.log("Testing: " + agentPath + "\n");
const KEY = JSON.parse(fs.readFileSync(path.join(HERE, "answer-key.json"), "utf8"));
const XLSX_LOCAL = path.join(HERE, "../../../tools/node_modules/xlsx/dist/xlsx.full.min.js");
const near = (a, b) => typeof a === "number" && typeof b === "number" && Math.abs(a - b) < 0.005;
const m2 = (v) => (typeof v === "number" ? v.toFixed(2) : String(v));
const list = (l, f) => (l || []).map(f).join(" | ");
const WF = ["receipts", "newIn", "recurringIn", "otherIn", "bills", "newOut", "recurringOut", "otherOut", "net", "closing"];

function compare(key, rep) {
  const out = [], check = (what, expected, got, ok) => out.push({ what, expected, got, ok: ok === undefined ? expected === got : ok });
  if (!rep) { check("produces a report", "a report", "nothing"); return out; }
  check("status", key.status, rep.status);
  const codes = [...new Set((rep.exceptions || []).map((e) => e.code))];
  for (const c of key.exceptions) check("raises " + c, "raised", codes.includes(c) ? "raised" : "missing");
  const extra = codes.filter((c) => !key.exceptions.includes(c));
  check("raises nothing else", "none", extra.length ? extra.join(",") : "none");
  if (key.stopOnly) return out;
  check("start", key.start, rep.start);
  if (key.noCash) { check("no cash without a balance", null, rep.opening); return out; }
  check("end", key.end, rep.end);
  for (const f of ["opening", "low", "gap", "doubtful", "afterIn", "afterOut"]) check(f, key[f], rep[f], near(key[f], rep[f]));
  for (const f of ["lowWeek", "shortWeek", "belowWeek"]) check(f, key[f], rep[f]);
  check("short now", !!key.shortNow, !!rep.shortNow);
  check("days to collect", key.daysToCollect, rep.rates && rep.rates.daysToCollect); check("days to pay", key.daysToPay, rep.rates && rep.rates.daysToPay);
  (key.weeks || []).forEach((w, i) => { const g = (rep.weeks || [])[i] || {};
    check(`week ${i + 1} starts`, w.start, g.start);
    for (const f of WF) check(`week ${i + 1} ${f}`, w[f], g[f], near(w[f], g[f])); });
  check("customers", list(key.customers, (c) => `${c.name} late ${c.lateness} doubtful ${m2(c.doubtful)} credit ${m2(c.unusedCredit)}`), list(rep.customers, (c) => `${c.name} late ${c.lateness} doubtful ${m2(c.doubtful)} credit ${m2(c.unusedCredit)}`));
  check("vendors", list(key.vendors, (c) => `${c.name} late ${c.lateness} credit ${m2(c.unusedCredit)}`), list(rep.vendors, (c) => `${c.name} late ${c.lateness} credit ${m2(c.unusedCredit)}`));
  const rk = (x) => `${x.id} ${x.key} ${x.inflow ? "in" : "out"} ${x.cadence} ${m2(x.amount)} seen ${x.count} dates ${x.dates.join(",")} in bills ${x.inBills} ${x.included ? "counted" : "left out"}${x.stopped ? " stopped" : ""}${x.customer ? " customer" : ""}`;
  check("repeating, not forecast", list(key.repeating, (x) => `${x.key} x${x.count} ${m2(x.total)}`), list(rep.repeating, (x) => `${x.key} x${x.count} ${m2(x.total)}`));
  check("recurring", list(key.recurring, rk), list(rep.recurring, rk));
  const pk = (x) => `${x.party} ${x.num} ${m2(x.amount)} wk ${x.week}`;
  check("collect sooner", list(key.chase, pk), list(rep.chase, pk));
  check("pay later", list(key.wait, pk), list(rep.wait, pk));
  return out;
}

(async () => {
  const browser = await chromium.launch(), results = [];
  for (const id of Object.keys(KEY).sort()) {
    const key = KEY[id], page = await browser.newPage(), errors = [];
    page.on("pageerror", (e) => errors.push(String(e)));
    await page.route(/^https?:/, (route) => (/xlsx/i.test(route.request().url()) ? route.fulfill({ path: XLSX_LOCAL, contentType: "application/javascript" }) : route.abort()));
    await page.goto("file://" + agentPath);
    const t0 = Date.now(); let rep = null, shown = {};
    const snap = () => page.evaluate(() => JSON.stringify(window.__report === undefined ? null : window.__report));
    const wait = (b) => page.waitForFunction((x) => JSON.stringify(window.__report === undefined ? null : window.__report) !== x, b, { timeout: 10000 });
    try {
      await page.setInputFiles("input#bank-file", path.join(HERE, "cases", key.bankFile));
      await page.setInputFiles("input#ar-file", path.join(HERE, "cases", key.arFile));
      await page.setInputFiles("input#ap-file", path.join(HERE, "cases", key.apFile));
      await page.waitForFunction(() => window.__report !== undefined && window.__report !== null, null, { timeout: 20000 });
      if (key.typed || key.late || key.others) {
        const b = await snap();
        for (const [f, sel] of [["bankEnd", "#bank-end"], ["uncleared", "#uncleared"], ["inTransit", "#in-transit"], ["cushion", "#cushion"], ["newIn", "#new-in"], ["newOut", "#new-out"]]) if (key.typed && key.typed[f] != null) await page.fill(sel, key.typed[f].toFixed(2));
        for (const [side, party, days] of key.late || []) await page.fill(`input.late[data-side="${side}"][data-party="${party}"]`, String(days));
        (key.others || []).forEach(() => {});
        for (let i = 0; i < (key.others || []).length; i++) { const [d, desc, a] = key.others[i]; const [y, m, dd] = d.split("-");
          await page.fill(`.oth-date[data-i="${i}"]`, `${+m}/${+dd}/${y}`); await page.fill(`.oth-desc[data-i="${i}"]`, desc); await page.fill(`.oth-amt[data-i="${i}"]`, a.toFixed(2)); }
        await page.click("button#apply"); await wait(b);
      }
      for (const party of key.include || []) { const b = await snap(); await page.check(`input.doubt[data-party="${party}"]`); await wait(b); }
      for (const rid of key.leaveOut || []) { const b = await snap(); await page.uncheck(`input.rec[data-id="${rid}"]`); await wait(b); }
      for (const rid of key.putBack || []) { const b = await snap(); await page.check(`input.rec[data-id="${rid}"]`); await wait(b); }
      rep = await page.evaluate(() => JSON.parse(JSON.stringify(window.__report)));
      shown = await page.evaluate(() => { const vis = (el) => !!el && !el.hidden && el.offsetParent !== null && el.innerText.trim().length > 0;
        return { stop: vis(document.getElementById("stop-banner")) || vis(document.getElementById("problem")) }; });
    } catch (e) { errors.push(String(e).split("\n")[0]); }
    const ms = Date.now() - t0, checks = compare(key, rep);
    const wantStop = key.exceptions.some((c) => ["NOT_RECOGNIZED", "SUMMARY_ONLY", "BANK_FILE_GAPS", "UNREAD_ROWS", "BALANCES_DISAGREE"].includes(c));
    checks.push({ what: wantStop ? "shows the stop message" : "shows no stop message", expected: wantStop, got: !!shown.stop, ok: wantStop === !!shown.stop });
    if (errors.length) checks.push({ what: "runs without errors", expected: "no errors", got: errors.join(" | "), ok: false });
    results.push({ id, key, checks, ms, pass: checks.every((c) => c.ok) });
    await page.close();
  }
  await browser.close();
  let passed = 0, total = 0, failed = 0; const lines = [];
  for (const r of results) {
    const fails = r.checks.filter((c) => !c.ok); total += r.checks.length; failed += fails.length; if (r.pass) passed++;
    console.log(`${r.pass ? "PASS" : "FAIL"}  ${r.id}  ${r.key.title}  (${r.checks.length - fails.length}/${r.checks.length} checks, ${r.ms} ms)`);
    for (const f of fails.slice(0, 8)) console.log(`        x ${f.what}: expected ${JSON.stringify(f.expected)}, got ${JSON.stringify(f.got)}`);
    lines.push(`| ${r.id} | ${r.key.title} | ${r.key.kind} | ${r.checks.length - fails.length}/${r.checks.length} | ${r.ms} | ${r.pass ? "PASS" : "**FAIL**"} |`);
    for (const f of fails) lines.push(`| | x ${f.what}: expected \`${JSON.stringify(f.expected)}\`, got \`${JSON.stringify(f.got)}\` | | | | |`);
  }
  console.log(`\n${passed}/${results.length} cases passed, ${total - failed}/${total} checks.`);
  if (mdOut) fs.writeFileSync(mdOut, [`Agent file: \`${path.basename(agentPath)}\``, "", `**${passed} of ${results.length} cases passed; ${total - failed} of ${total} individual checks.**`, "",
    "| Case | What it is | Type | Checks passed | Run time (ms) | Result |", "|---|---|---|---|---|---|", ...lines, ""].join("\n"));
  process.exit(passed === results.length ? 0 : 1);
})();
