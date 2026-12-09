#!/usr/bin/env node
/* Renders the article's images: node render.js
   images/00-cover.png (1920 x 1080), images/02-four-steps.png, and screenshots of the real tool on the sample client (sample/):
   Mapleton Landscaping's Ford truck loan, with step 2 confirmed as the sample README says. */
const path = require("path"), fs = require("fs"), { chromium } = require("playwright");
const HERE = __dirname, EP = path.join(HERE, ".."), IMG = path.join(HERE, "images");
fs.mkdirSync(IMG, { recursive: true });
(async () => {
  const b = await chromium.launch();
  const v = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  await v.goto("file://" + path.join(HERE, "visuals.html")); await v.evaluate(() => document.fonts.ready);
  await (await v.$("#cover")).screenshot({ path: path.join(IMG, "00-cover.png") });
  await (await v.$("#steps")).screenshot({ path: path.join(IMG, "02-four-steps.png") });
  const p = await b.newPage({ viewport: { width: 1180, height: 900 }, deviceScaleFactor: 2 });
  await p.goto("file://" + path.join(EP, "agent/does-the-loan-tie.html"));
  await p.setInputFiles("#books-file", path.join(EP, "sample/mapleton-general-ledger.xlsx"));
  await p.setInputFiles("#lender-file", path.join(EP, "sample/mapleton-ford-credit-history.csv"));
  await p.waitForFunction(() => window.__report);
  await p.fill("#preparedBy", "J. Rivera, CPA");
  const s = await p.evaluate(() => JSON.stringify(window.__report));
  await p.click("#read-ok"); await p.waitForTimeout(300);
  await p.addStyleTag({ content: "#steps{position:static!important} *:focus{outline:none!important}" });
  await p.evaluate(() => { document.activeElement && document.activeElement.blur(); window.scrollTo(0, 0); });
  const clip = async (fromSel, toSel, file, withHead = true) => {
    const box = await p.evaluate(([a, z, wh]) => { let e = document.querySelector(a), h = (e.closest(".scroll") || e).previousElementSibling;
      for (let i = 0; wh && h && i < 4 && !/^H[1-4]$/.test(h.tagName); i++) h = h.previousElementSibling;
      if (wh && h && /^H[1-4]$/.test(h.tagName)) e = h; const A = e.getBoundingClientRect(), Z = document.querySelector(z).getBoundingClientRect();
      return { x: 0, y: A.top + scrollY - 16, width: document.documentElement.clientWidth, height: Z.bottom - A.top + 32 }; }, [fromSel, toSel, withHead]);
    await p.screenshot({ path: path.join(IMG, file), clip: box, fullPage: true });
  };
  await clip("#verdict", "#verdict", "01-verdict.png", false);
  await clip("#payments", "#payments", "03-payments.png");
  await clip("#proof", "#proof", "04-proof.png", false);
  await clip("#entries", "#entries", "05-entry.png");
  console.log("images written"); await b.close();
})();
