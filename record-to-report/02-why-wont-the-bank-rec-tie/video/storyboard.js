/* The tutorial video for "Why won't the bank rec tie?": node tools/video/make-video.js record-to-report/02-why-wont-the-bank-rec-tie/video/storyboard.js
   One idea per scene. Each scene: the narration (also the caption), the headline, where the camera looks, and what the cursor does.
   Times in actions are seconds from the start of the scene. The sample client is Mapleton Landscaping (sample/). */
const EP = "record-to-report/02-why-wont-the-bank-rec-tie";
module.exports = {
  tool: EP + "/agent/why-wont-the-bank-rec-tie.html",
  url: "why-wont-the-bank-rec-tie.html",
  kicker: "One Painful Problem · Series 2 · Agent 1",
  voice: "af_heart", speed: 0.95, posterAt: 1.2, toolWidth: 500,
  scenes: [
    { card: `<div class="k">One Painful Problem · Series 2 · Agent 1</div><h1>Why won’t the bank rec tie?</h1><p>A free tool for accountants. Two files in. A reconciliation out.</p>`,
      vo: "Your bank rec won't tie. The answer is buried somewhere in two long lists.", headline: "" },
    { headline: "Drop in two files.", camera: { target: ".drops", maxScale: 1.9, pad: 20 },
      vo: "Drop in the bank's download, and the books' ledger, from QuickBooks or Xero.",
      actions: [ { at: 1.6, type: "drop", box: 'label.drop[for="bank-file"]', input: "#bank-file", file: EP + "/sample/mapleton-checking-bank-download-q1-2026.csv", label: "Bank download.csv", ext: "CSV", color: "#2e7d63" },
                 { at: 3.6, type: "drop", box: 'label.drop[for="books-file"]', input: "#books-file", file: EP + "/sample/mapleton-general-ledger.xlsx", label: "General ledger.xlsx", ext: "XLSX", color: "#1d6f42", wait: true } ] },
    { headline: "Every line, matched.", camera: { target: "#verdict", maxScale: 1.9, pad: 20 },
      vo: "In a second, every line is matched, and it tells you exactly what's left." },
    { headline: "You check what it read.", camera: { target: "#read", maxScale: 1.9, pad: 16, fit: "width" }, cursor: true,
      vo: "You check what it read. The dates, and the balances from the statement.",
      actions: [ { at: 3.0, type: "camera", target: ".typed", maxScale: 1.9, pad: 20, dur: 1.0 }, { at: 4.4, type: "click", sel: "#read-ok", wait: false, dx: 140 } ] },
    { headline: "It finds. You decide.", camera: { target: "#errors tbody tr:nth-child(1)", maxScale: 1.9, pad: 20 }, cursor: true,
      vo: "It finds the check entered for the wrong amount, and the deposit entered twice. Nothing is decided for you.",
      actions: [ { at: 2.9, type: "click", sel: 'input.dec[data-id="n0"][value="fix"]' }, { at: 3.6, type: "camera", target: "#errors tbody tr:nth-child(2)", maxScale: 1.9, pad: 20, dur: 1.0 },
                 { at: 5.7, type: "click", sel: 'input.dec[data-id="u0"][value="fix"]' } ] },
    { headline: "Nothing slips through.", camera: { target: "#outstanding tbody tr:first-child", maxScale: 1.9, pad: 24 }, cursor: true,
      vo: "It flags the old check nobody ever cashed.",
      actions: [ { at: 2.0, type: "click", sel: 'input.dec[data-id="o0"][value="keep"]' } ] },
    { headline: "Proved. To the penny.", camera: { target: "#proof", maxScale: 1.9, pad: 16 },
      vo: "Then it proves it. Bank and books, to the penny. Ready to print for the file." },
    { card: `<h1>Free. Private.<br>Yours to rebuild.</h1><p>It runs in your browser. Your files never leave your computer.</p>`,
      vo: "It's free. It runs in your browser, and nothing is ever uploaded.", headline: "" },
    { card: `<div class="k">Get it in three steps</div><div class="steps"><div><span>1</span>Open the link in the post.</div><div><span>2</span>Download the tool, or copy the prompt.</div><div><span>3</span>Try the sample client first.</div></div><div class="path">github.com/accountingnonerd/-<br>› record-to-report › 02-why-wont-the-bank-rec-tie</div>`,
      vo: "Open the link in the post. Download the tool, or copy the prompt to build your own. Then try the sample first.", headline: "", tail: 1.6 },
  ],
};
