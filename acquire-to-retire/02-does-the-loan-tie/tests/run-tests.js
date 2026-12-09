#!/usr/bin/env node
/*
 * Acceptance test for Acquire-to-Retire 02, "Does the loan tie to the lender?".
 *
 *   node run-tests.js [path/to/agent.html] [--md results.md]
 *
 * Opens the agent in a real browser with the network blocked, gives it each case's general ledger through
 * input#books-file and the lender's file through input#lender-file (or presses button#no-lender), and where
 * the case says so chooses the loan in select#account, types into input#year-end, input#lender-end,
 * input#lender-interest, input#rate, input#maturity, input#t-start, input#t-payment and input#t-day, presses button#apply,
 * and makes the decisions in input.dec[data-id][value]. It then reads window.__report and compares it with
 * answer-key.json (worked out in make_cases.py with rules.py). Any build that passes is "the same agent".
 */
const fs = require("fs"), path = require("path"), { chromium } = require("playwright");
const HERE = __dirname, args = process.argv.slice(2), mdAt = args.indexOf("--md"), mdOut = mdAt >= 0 ? args[mdAt + 1] : null;
const positional = args.filter((a, i) => !a.startsWith("--") && !(mdAt >= 0 && i === mdAt + 1));
const agentPath = path.resolve(positional[0] || path.join(HERE, "../agent/does-the-loan-tie.html"));
if (!fs.existsSync(agentPath)) { console.error("No such agent file: " + agentPath); process.exit(2); }
console.log("Testing: " + agentPath + "\n");
const KEY = JSON.parse(fs.readFileSync(path.join(HERE, "answer-key.json"), "utf8"));
const XLSX_LOCAL = path.join(HERE, "../../../tools/node_modules/xlsx/dist/xlsx.full.min.js");
const near = (a, b) => (a === null && b === null) || (typeof a === "number" && typeof b === "number" && Math.abs(a - b) < 0.005);
const m2 = (v) => (typeof v === "number" ? v.toFixed(2) : String(v));
const list = (l, f) => (l || []).map(f).join(" | ");

function compare(key, rep) {
  const out = [], check = (what, expected, got, ok) => out.push({ what, expected, got, ok: ok === undefined ? expected === got : ok });
  if (!rep) { check("produces a report", "a report", "nothing"); return out; }
  check("status", key.status, rep.status);
  const codes = [...new Set((rep.exceptions || []).map((e) => e.code))];
  for (const c of key.exceptions) check("raises " + c, "raised", codes.includes(c) ? "raised" : "missing");
  const extra = codes.filter((c) => !key.exceptions.includes(c));
  check("raises nothing else", "none", extra.length ? extra.join(",") : "none");
  if (key.stopOnly) return out;
  for (const f of ["loan", "yearEnd", "yearEndFrom", "computed", "verdict", "toRecord", "undecided", "left", "ties", "afterFile", "returned", "otherRows", "interestAccount", "payFrom"]) check(f, key[f], rep[f]);
  check("loan accounts", (key.loanAccounts || []).join(","), (rep.loanAccounts || []).join(","));
  check("interest accounts", (key.interestAccounts || []).join(","), (rep.interestAccounts || []).join(","));
  for (const f of ["booksEnd", "adjBooks", "lenderEnd", "adjLender", "difference", "transit", "lenderOpen", "booksOpen", "lenderInterest", "booksInterest", "booksInterestNow", "unexplained", "rate", "current", "accrued", "advancesLender", "advancesBooks"])
    check(f, key[f], rep[f], near(key[f], rep[f]));
  const pk = (p) => `${p.id} ${p.kind} ${p.lenderDate} ${m2(p.total)} = ${m2(p.principal)}+${m2(p.interest)}+${m2(p.other)} books ${p.booksDate} ${m2(p.booksPrincipal)}/${m2(p.booksInterest)}${p.transit ? " transit" : ""}${p.decision ? " " + p.decision : ""}`;
  (key.payments || []).forEach((p, i) => check(`payment ${p.id}`, pk(p), (rep.payments || [])[i] ? pk(rep.payments[i]) : "missing"));
  check("payments count", (key.payments || []).length, (rep.payments || []).length);
  check("in the books, not at the lender", list(key.booksOnly, (b) => `${b.date} ${m2(b.amount)}`), list(rep.booksOnly, (b) => `${b.date} ${m2(b.amount)}`));
  const ek = (e) => Object.keys(e || {}).sort().map((a) => `${a} ${m2(e[a])}`).join(" | ");
  check("entry", ek(key.entry), ek(rep.entry));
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
    // After each action, wait for the report to be redone; an action that changes no figure (a maturity more than a year out) may leave it as it was, so this never fails a case by itself.
    const wait = (b) => page.waitForFunction((x) => JSON.stringify(window.__report === undefined ? null : window.__report) !== x, b, { timeout: 3000 }).catch(() => page.waitForTimeout(300));
    try {
      await page.setInputFiles("input#books-file", path.join(HERE, "cases", key.booksFile));
      if (key.lenderFile) await page.setInputFiles("input#lender-file", path.join(HERE, "cases", key.lenderFile)); else await page.click("button#no-lender");
      await page.waitForFunction(() => window.__report !== undefined && window.__report !== null, null, { timeout: 20000 });
      if (key.chooseAccount) { const b = await snap(); await page.selectOption("select#account", key.chooseAccount); await wait(b); }
      const t = key.typed || {}, tm = key.terms, v = {};
      if (t.yearEnd) { const [y, m, d] = t.yearEnd.split("-"); v["year-end"] = `${+m}/${+d}/${y}`; }
      if (t.maturity) { const [y, m, d] = t.maturity.split("-"); v["maturity"] = `${+m}/${+d}/${y}`; }
      if (t.lenderEnd != null) v["lender-end"] = t.lenderEnd.toFixed(2);
      if (t.lenderInterest != null) v["lender-interest"] = t.lenderInterest.toFixed(2);
      if (t.rate != null) v["rate"] = String(t.rate);
      if (tm) { v["rate"] = String(tm.rate); if (tm.start != null) v["t-start"] = tm.start.toFixed(2); v["t-payment"] = tm.payment.toFixed(2); v["t-day"] = String(tm.day); }
      if (Object.keys(v).length) {
        const b = await snap();
        await page.evaluate((v) => { for (const id in v) document.getElementById(id).value = v[id]; }, v);   // the boxes, as a person types them
        await page.click("button#apply"); await wait(b);
      }
      for (const [pid, choice] of key.decide || []) { const b = await snap(); await page.check(`input.dec[data-id="${pid}"][value="${choice}"]`); await wait(b); }
      rep = await page.evaluate(() => JSON.parse(JSON.stringify(window.__report)));
      shown = await page.evaluate(() => { const vis = (el) => !!el && !el.hidden && el.offsetParent !== null && el.innerText.trim().length > 0;
        return { stop: vis(document.getElementById("stop-banner")) || vis(document.getElementById("problem")) }; });
    } catch (e) { errors.push(String(e).split("\n")[0]); }
    const ms = Date.now() - t0, checks = compare(key, rep);
    const wantStop = key.exceptions.some((c) => ["NOT_RECOGNIZED", "UNREAD_ROWS", "BOOKS_DO_NOT_ADD_UP"].includes(c));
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
