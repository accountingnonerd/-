#!/usr/bin/env node
/*
 * Makes an episode's tutorial video from its storyboard:   node tools/video/make-video.js <episode>/video/storyboard.js
 *
 * The real tool runs in a browser window on the stage (director.html). Each frame is set from the timeline
 * (headline, caption, camera, cursor, file chips, title and end cards) and photographed, so the motion is
 * smooth and the same every time. Narration comes from tts.py (Kokoro, on this computer). Output, next to the
 * storyboard: tutorial.mp4 (1080 x 1350, 30 fps, H.264 + AAC), tutorial.srt (captions), poster.jpg.
 */
const fs = require("fs"), path = require("path"), http = require("http"), { execFileSync } = require("child_process");
const { chromium } = require("playwright");
const ROOT = path.resolve(__dirname, "../.."), FPS = 30, ORIGIN = { x: 60, y: 374 }, VIEW = { w: 960, h: 820 };
const sbPath = path.resolve(process.argv[2]), SB = require(sbPath), OUT = path.dirname(sbPath), TOOL_W = SB.toolWidth || 1180;
const FRAMES = path.join(OUT, "tutorial.frames"), VO = path.join(FRAMES, "vo");
const ease = (p) => (p <= 0 ? 0 : p >= 1 ? 1 : p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const mix = (a, b, p) => a + (b - a) * p;

// 1. narration
fs.rmSync(FRAMES, { recursive: true, force: true }); fs.mkdirSync(VO, { recursive: true });
fs.writeFileSync(path.join(VO, "lines.json"), JSON.stringify(SB.scenes.map((s) => s.vo)));
const tts = JSON.parse(execFileSync("python3", [path.join(__dirname, "tts.py"), path.join(VO, "lines.json"), VO, SB.voice || "af_heart", String(SB.speed || 0.95)], { encoding: "utf8" }).trim().split("\n").pop());

// 2. the timeline: each scene lasts lead + its narration + tail
let t0 = 0;
const scenes = SB.scenes.map((s, i) => { const lead = s.lead ?? 0.45, d = lead + tts.lengths[i] + (s.tail ?? 0.55) + (s.hold || 0);
  const sc = { ...s, i, start: t0, end: t0 + d, voAt: t0 + lead, voLen: tts.lengths[i] }; t0 += d; return sc; });
const TOTAL = t0, N = Math.ceil(TOTAL * FPS);
const actions = []; scenes.forEach((s) => (s.actions || []).forEach((a) => actions.push({ ...a, at: s.start + a.at, scene: s.i })));
actions.sort((a, b) => a.at - b.at);

// 3. a small web server, so the stage and the tool share an origin
const server = http.createServer((req, res) => { const f = path.join(ROOT, decodeURIComponent(req.url.split("?")[0]));
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "Content-Type": f.endsWith(".html") ? "text/html; charset=utf-8" : f.endsWith(".js") ? "application/javascript" : "application/octet-stream" }); fs.createReadStream(f).pipe(res); });

(async () => {
  await new Promise((r) => server.listen(0, r)); const BASE = "http://127.0.0.1:" + server.address().port;
  const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  await page.goto(BASE + "/tools/video/director.html"); await page.evaluate(() => document.fonts.ready);
  await page.evaluate(([src, url]) => new Promise((r) => { const f = document.getElementById("tool"); f.onload = r; f.src = src; document.getElementById("url").textContent = url; }), [BASE + "/" + SB.tool, SB.url]);
  const tool = page.frames().find((f) => f.url().includes(SB.tool.split("/").pop()));
  await page.evaluate((w) => window.setToolWidth(w), TOOL_W);
  await tool.addStyleTag({ content: "#steps{position:static!important} *:focus{outline:none!important} html{scroll-behavior:auto!important}" });
  const fit = async () => { await page.evaluate(() => window.fitTool()); return page.evaluate(() => document.getElementById("tool").offsetHeight); };
  let docH = await fit();
  const rectOf = (sel) => tool.evaluate((s) => { let e = document.querySelector(s); if (!e) return null; if (e.matches("input") && e.closest("label")) e = e.closest("label"); const r = e.getBoundingClientRect();
    return { x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: r.height }; }, sel);
  const camFor = (r, maxScale = 1.5, pad = 28, fit = "contain") => {
    const s = fit === "height" ? Math.min(VIEW.h / (r.h + 2 * pad), maxScale) : fit === "width" ? Math.min(VIEW.w / (r.w + 2 * pad), maxScale)
      : Math.min(VIEW.w / (r.w + 2 * pad), VIEW.h / (r.h + 2 * pad), maxScale);
    let tx = (r.w + 2 * pad) * s > VIEW.w ? pad * s - r.x * s : VIEW.w / 2 - (r.x + r.w / 2) * s;
    let ty = fit === "width" && (r.h + 2 * pad) * s > VIEW.h ? pad * s - r.y * s : VIEW.h / 2 - (r.y + r.h / 2) * s;
    tx = TOOL_W * s > VIEW.w ? clamp(tx, VIEW.w - TOOL_W * s, 0) : (VIEW.w - TOOL_W * s) / 2;
    ty = docH * s > VIEW.h ? clamp(ty, VIEW.h - docH * s, 0) : 0; return { s, tx, ty }; };
  const toScreen = (cam, x, y) => ({ x: ORIGIN.x + x * cam.s + cam.tx, y: ORIGIN.y + y * cam.s + cam.ty });

  let camA = { s: Math.min(1.25, VIEW.w / TOOL_W), tx: 0, ty: 0 }, camB = camA, camT = 0, camDur = 1;
  const retarget = async (t, target, maxScale, pad, dur = 1.1, fit) => { const r = await rectOf(target); if (!r) throw new Error("no element " + target);
    camA = camNow(t); camB = camFor(r, maxScale, pad, fit); camT = t; camDur = dur; };
  const camNow = (t) => { const p = ease((t - camT) / camDur); return { s: mix(camA.s, camB.s, p), tx: mix(camA.tx, camB.tx, p), ty: mix(camA.ty, camB.ty, p) }; };

  let cur = { x: 900, y: 1150 }, curFrom = cur, curT = -1, curDur = 0.8, curTarget = null, ripple = { x: 0, y: 0, t: -9 };
  const chips = []; const done = new Set(), applied = new Set();
  const report = () => tool.evaluate(() => JSON.stringify(window.__report === undefined ? null : window.__report));

  for (let f = 0; f < N; f++) {
    const t = f / FPS, sc = scenes.find((s) => t >= s.start && t < s.end) || scenes[scenes.length - 1];
    if (sc.camera && !applied.has(sc.i)) { applied.add(sc.i); await retarget(t, sc.camera.target, sc.camera.maxScale, sc.camera.pad, sc.camera.dur, sc.camera.fit); }
    for (const a of actions) {
      const key = actions.indexOf(a);
      // motions that lead up to an action start before it
      if (a.type === "click" && !done.has(key + "m") && t >= a.at - (a.move || 0.8)) { done.add(key + "m"); const r = await rectOf(a.sel);
        curFrom = { ...cur }; curT = t; curDur = a.move || 0.8; curTarget = { x: r.x + Math.min(r.w / 2, a.dx ?? 30), y: r.y + r.h / 2 }; }
      if (a.type === "type" && !done.has(key + "m") && t >= a.at - (a.move || 0.7)) { done.add(key + "m"); const r = await rectOf(a.sel);
        curFrom = { ...cur }; curT = t; curDur = a.move || 0.7; curTarget = { x: r.x + Math.min(r.w / 2, a.dx ?? 40), y: r.y + r.h / 2 }; }
      if (a.type === "type" && t >= a.at && !done.has(key)) {       // the text appears letter by letter
        const n = Math.min(a.text.length, Math.ceil(a.text.length * (t - a.at) / (a.dur || 1.0)));
        if (n !== a._n) { a._n = n; await tool.$eval(a.sel, (e, v) => { e.value = v; }, a.text.slice(0, n)); if (n === 1) ripple = { ...cur, t }; }
        if (n === a.text.length) done.add(key); }
      if (a.type === "drop" && !done.has(key + "m") && t >= a.at - 1.1) { done.add(key + "m"); const r = await rectOf(a.box);
        chips.push({ id: "chip" + key, html: `<b style="background:${a.color}">${a.ext}</b>${a.label}`, from: { x: 540, y: 1420 }, to: { x: r.x + r.w / 2, y: r.y + r.h * (a.landAt ?? 0.5) }, t: t, land: a.at }); }
      if (a.type === "camera" && !done.has(key) && t >= a.at) { done.add(key); await retarget(t, a.target, a.maxScale, a.pad, a.dur, a.fit); }
      if (a.type === "click" && !done.has(key) && t >= a.at) { done.add(key); ripple = { ...cur, t }; const before = await report();
        await tool.$eval(a.sel, (e) => e.click());
        const r2 = await rectOf(a.sel); if (r2) { curTarget = { x: r2.x + Math.min(r2.w / 2, a.dx ?? 30), y: r2.y + r2.h / 2 }; curT = -9; } if (a.wait !== false) await tool.waitForFunction((b) => JSON.stringify(window.__report === undefined ? null : window.__report) !== b, before, { timeout: 10000 }).catch(() => {});
        await tool.evaluate(() => window.scrollTo(0, 0)); docH = await fit(); }
      if (a.type === "drop" && !done.has(key) && t >= a.at) { done.add(key); const before = await report();
        await tool.setInputFiles(a.input, path.join(ROOT, a.file));
        if (a.wait) await tool.waitForFunction((b) => JSON.stringify(window.__report === undefined ? null : window.__report) !== b, before, { timeout: 15000 }); else await page.waitForTimeout(150);
        await tool.evaluate(() => window.scrollTo(0, 0)); docH = await fit(); }
    }
    const cam = camNow(t);
    if (curTarget) { const tgt = toScreen(cam, curTarget.x, curTarget.y), p = ease((t - curT) / curDur); cur = { x: mix(curFrom.x, tgt.x, p), y: mix(curFrom.y, tgt.y, p) }; }
    const prev = scenes[sc.i - 1], next = scenes[sc.i + 1];
    const fadeIn = (d) => clamp((t - sc.start) / d, 0, 1), fadeOut = (d) => clamp((sc.end - t) / d, 0, 1);
    const hOp = (prev && prev.headline === sc.headline ? 1 : fadeIn(0.4)) * (next && next.headline === sc.headline ? 1 : fadeOut(0.25));
    const sOp = Math.min(fadeIn(0.3), fadeOut(0.2));
    const cardOp = sc.card ? (!prev || prev.card === sc.card ? 1 : fadeIn(0.45)) * (next && next.card === sc.card ? 1 : (next ? fadeOut(0.35) : 1)) : 0;
    const cursorOp = sc.cursor ? Math.min(fadeIn(0.3), next && next.cursor ? 1 : fadeOut(0.3)) : 0;
    const chipState = chips.map((c) => { const p = ease((t - c.t) / (c.land - c.t)), op = t < c.land ? clamp((t - c.t) / 0.25, 0, 1) : clamp(1 - (t - c.land) / 0.12, 0, 1);
      const to = toScreen(cam, c.to.x, c.to.y); return { id: c.id, html: c.html, x: mix(c.from.x, to.x, p), y: mix(c.from.y, to.y, p) - Math.sin(Math.PI * p) * 120, op, s: t < c.land ? 1 : 1 - 0.2 * clamp((t - c.land) / 0.3, 0, 1) }; });
    await page.evaluate((st) => window.stage(st), { kicker: SB.kicker, headline: sc.headline, hOp, hY: (1 - hOp) * 16, sub: sc.vo, sOp, cam,
      cursor: { ...cur, op: cursorOp }, ripple: { x: ripple.x, y: ripple.y, p: (t - ripple.t) / 0.5 }, chips: chipState, card: { html: sc.card || "", op: cardOp } });
    await page.screenshot({ path: path.join(FRAMES, String(f).padStart(5, "0") + ".jpg"), type: "jpeg", quality: 92 });
    if (f === Math.round((SB.posterAt ?? 1) * FPS)) fs.copyFileSync(path.join(FRAMES, String(f).padStart(5, "0") + ".jpg"), path.join(OUT, "poster.jpg"));
    if (f % 150 === 0) process.stdout.write(`frame ${f}/${N}\n`);
  }
  await browser.close(); server.close();

  // 4. sound and encoding
  const ins = [], filt = [];
  scenes.forEach((s, i) => { ins.push("-i", path.join(VO, `vo-${String(i).padStart(2, "0")}.wav`)); const ms = Math.round(s.voAt * 1000); filt.push(`[${i + 1}:a]adelay=${ms}|${ms},aresample=48000[a${i}]`); });
  const amix = filt.join(";") + ";" + scenes.map((_, i) => `[a${i}]`).join("") + `amix=inputs=${scenes.length}:normalize=0,volume=0.85,alimiter=limit=0.7:level=false,apad[aout]`;
  execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-framerate", String(FPS), "-i", path.join(FRAMES, "%05d.jpg"), ...ins, "-filter_complex", amix, "-map", "0:v", "-map", "[aout]",
    "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", TOTAL.toFixed(2), "-movflags", "+faststart", path.join(OUT, "tutorial.mp4")]);
  const ts = (x) => { const ms = Math.round(x * 1000), h = Math.floor(ms / 3600000), m = Math.floor(ms / 60000) % 60, s = Math.floor(ms / 1000) % 60;
    return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")},${String(ms % 1000).padStart(3, "0")}`; };
  fs.writeFileSync(path.join(OUT, "tutorial.srt"), scenes.map((s, i) => `${i + 1}\n${ts(s.voAt)} --> ${ts(s.voAt + s.voLen)}\n${s.vo}\n`).join("\n"));
  fs.rmSync(FRAMES, { recursive: true, force: true });
  console.log(`tutorial.mp4: ${TOTAL.toFixed(1)} s, ${N} frames; scenes at ` + scenes.map((s) => s.start.toFixed(1)).join(", "));
})().catch((e) => { console.error(e); server.close(); process.exit(1); });
