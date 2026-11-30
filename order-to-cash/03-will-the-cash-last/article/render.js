#!/usr/bin/env node
/* Renders the article's images: node render.js
   images/00-cover.png (1920 x 1080), images/02-four-steps.png, and screenshots of the real tool on the sample client (sample/),
   with the reader's two entries from sample/README.md (a $25,000 cushion and the January estimated tax). */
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
  await p.goto("file://" + path.join(EP, "agent/will-the-cash-last.html"));
  await p.setInputFiles("#bank-file", path.join(EP, "sample/mapleton-bank-download.csv"));
  await p.setInputFiles("#ar-file", path.join(EP, "sample/mapleton-ar-aging-detail.xlsx"));
  await p.setInputFiles("#ap-file", path.join(EP, "sample/mapleton-ap-aging-detail.xlsx"));
  await p.waitForFunction(() => window.__report);
  const s = await p.evaluate(() => JSON.stringify(window.__report));
  await p.fill("#cushion", "25000"); await p.fill('.oth-date[data-i="0"]', "1/15/2027"); await p.fill('.oth-desc[data-i="0"]', "Q4 estimated tax"); await p.fill('.oth-amt[data-i="0"]', "-9500");
  await p.click("button.apply-3"); await p.waitForFunction((x) => JSON.stringify(window.__report) !== x, s);
  await p.fill("#preparedBy", "J. Rivera, CPA");
  await p.addStyleTag({ content: "#steps{position:static!important} *:focus{outline:none!important}" });
  await p.evaluate(() => { document.activeElement && document.activeElement.blur(); window.scrollTo(0, 0); });
  const clip = async (fromSel, toSel, file) => {
    const box = await p.evaluate(([a, z]) => { let e = document.querySelector(a), h = (e.closest(".scroll") || e).previousElementSibling;
      for (let i = 0; h && i < 4 && !/^H[1-4]$/.test(h.tagName); i++) h = h.previousElementSibling;
      if (h && /^H[1-4]$/.test(h.tagName)) e = h; const A = e.getBoundingClientRect(), Z = document.querySelector(z).getBoundingClientRect();
      return { x: 0, y: A.top + scrollY - 16, width: document.documentElement.clientWidth, height: Z.bottom - A.top + 32 }; }, [fromSel, toSel]);
    await p.screenshot({ path: path.join(IMG, file), clip: box, fullPage: true });
  };
  await clip("#verdict", "#verdict", "01-verdict.png");
  await clip(".chartbox", "#weeks", "01-forecast.png");
  await clip("#customers", "#customers", "03-customers.png");
  console.log("images written"); await b.close();
})();
