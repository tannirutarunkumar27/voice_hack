/* Records the demo: drives the real app in a headless browser while synthetic voice clips set the pace.
   The app is pressed through its real controls ("Hold or tap to speak", the ten-second round). A headless
   machine has no microphone and Chrome's engine needs Google's servers, so a SCRIPTED STAND-IN plays the
   browser speech engine: it reveals the words of each clip while that clip's audio plays, then reports the
   final transcript. Everything after the transcript is the app's real code. The video says this on screen
   and in the narration. Output: a silent webm plus timeline.json for make_video.py to mix. */
const { chromium } = require("playwright");
const fs = require("fs");
const BASE = process.env.BASE || "http://127.0.0.1:8023";
const OUT = process.env.OUT;
const D = JSON.parse(fs.readFileSync(process.env.DURS, "utf8"));
const HUMAN = true;
const TXT = JSON.parse(fs.readFileSync(__dirname + "/captions_user.json", "utf8"));
const ROUND = JSON.parse(fs.readFileSync(__dirname + "/voice/round.json", "utf8"));

const CSS = `
#vo-cap{position:fixed;left:36px;top:110px;width:400px;z-index:99999;background:rgba(12,30,44,.94);color:#fff;font:600 21px/1.45 Inter,system-ui,sans-serif;padding:14px 16px;border-radius:12px;border-left:6px solid #f2b705;box-shadow:0 8px 24px rgba(0,0,0,.35)}
#vo-badge{position:fixed;right:36px;top:110px;width:360px;z-index:99999;background:#fff3d4;color:#3b2300;font:700 19px/1.4 Inter,system-ui,sans-serif;padding:12px 14px;border-radius:12px;border:3px solid #c62828;box-shadow:0 8px 24px rgba(0,0,0,.3)}
#vo-dot{position:fixed;width:22px;height:22px;margin:-11px 0 0 -11px;border-radius:50%;background:rgba(230,57,70,.55);border:3px solid #fff;z-index:100000;pointer-events:none;transition:transform .12s}
#vo-dot.down{transform:scale(1.7)}
#vo-end{position:fixed;inset:0;z-index:100001;background:#0c1e2c;color:#fff;font:600 36px/1.5 Inter,system-ui,sans-serif;display:flex;flex-direction:column;justify-content:center;padding:0 160px}
#vo-end b{color:#f2b705} #vo-end small{font-size:25px;font-weight:500;color:#cfe3f3;display:block;margin-top:18px}`;

const standIn = () => {
  let active = null;
  class R {
    start() { active = this; this._on = true; }
    stop() { if (!this._on) return; this._on = false; if (active === this) active = null; setTimeout(() => this.onend && this.onend(), 40); }
    abort() { this.stop(); }
  }
  window.SpeechRecognition = R;
  // Emit the words of a phrase over `ms`, then the final transcript, to whichever recogniser the app has started.
  window.__say = (text, ms) => new Promise((resolve, reject) => {
    const giveUp = Date.now() + 8000;
    const go = () => {
      const r = active; if (!r) { if (Date.now() > giveUp) reject(new Error("the app never started listening")); else setTimeout(go, 40); return; }
      const words = text.split(/\s+/); let i = 0;
      const emit = (txt, fin) => { const alt = [{ transcript: txt }]; alt.isFinal = fin; r.onresult && r.onresult({ results: [alt] }); };
      const tick = () => {
        if (i < words.length) { i++; emit(words.slice(0, i).join(" "), false); setTimeout(tick, ms / words.length); }
        else { emit(text, true); r._on = false; if (active === r) active = null; setTimeout(() => { r.onend && r.onend(); resolve(); }, 250); }
      };
      tick();
    };
    go();
  });
};

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1600, height: 900 }, recordVideo: { dir: OUT, size: { width: 1600, height: 900 } }, bypassCSP: true, colorScheme: "light" });
  await ctx.addInitScript(standIn);
  const page = await ctx.newPage();
  const t0 = Date.now();
  const now = () => (Date.now() - t0) / 1000;
  const timeline = [];
  const problems = [];
  page.on("console", (m) => { if (m.type() === "error") problems.push(m.text()); });
  page.on("pageerror", (e) => problems.push(String(e)));

  const overlay = async () => {
    await page.evaluate((css) => {
      if (document.getElementById("vo-cap")) return;
      const s = document.createElement("style"); s.textContent = css; document.head.appendChild(s);
      for (const [id, tag] of [["vo-cap", "div"], ["vo-badge", "div"], ["vo-dot", "div"]]) { const e = document.createElement(tag); e.id = id; document.body.appendChild(e); }
      document.getElementById("vo-badge").style.display = "none";
      document.getElementById("vo-dot").style.display = "none";
      document.addEventListener("mousemove", (ev) => { const d = document.getElementById("vo-dot"); d.style.display = "block"; d.style.left = ev.clientX + "px"; d.style.top = ev.clientY + "px"; });
      document.addEventListener("mousedown", () => document.getElementById("vo-dot").classList.add("down"));
      document.addEventListener("mouseup", () => document.getElementById("vo-dot").classList.remove("down"));
    }, CSS);
  };
  let badge = ""; let curCap = "";
  const showCap = () => page.evaluate((t) => { const c = document.getElementById("vo-cap"); if (c) c.textContent = t; }, curCap);
  const setBadge = async (t) => { badge = t || ""; await page.evaluate((t) => { const b = document.getElementById("vo-badge"); if (!b) return; b.style.display = t ? "block" : "none"; b.textContent = t; }, badge); };
  const go = async (url) => { await page.goto(url); await overlay(); if (badge) await setBadge(badge); await showCap(); };
  const mouse = { x: 800, y: 450 };
  const tap = async (loc, fast) => {
    await loc.evaluate((e) => { if (getComputedStyle(e).position !== 'fixed' && !e.closest('.dock,.sheet')) e.scrollIntoView({ block: 'center' }); });
    await wait(fast ? 0.05 : 0.25);
    const b = await loc.boundingBox();
    const x = b.x + b.width / 2, y = b.y + b.height / 2;
    await page.mouse.move(x, y, { steps: fast ? 5 : 14 });
    await page.waitForTimeout(fast ? 60 : 180);
    await page.mouse.down(); await page.waitForTimeout(fast ? 50 : 90); await page.mouse.up();
    mouse.x = x; mouse.y = y;
  };
  const wait = (s) => page.waitForTimeout(s * 1000);
  // Play a clip: its caption shows, its start is logged, the actions run alongside, and we hold until it ends.
  const N = async (id, actions) => {
    const start = now(); timeline.push({ id, start });
    curCap = TXT[id]; await showCap();
    try { if (actions) await actions(start); } catch (e) { await page.screenshot({ path: OUT + "/fail_" + id + ".png" }).catch(() => {}); throw e; }
    const rest = start + D[id] + 0.45 - now();
    if (rest > 0) await wait(rest);
  };
  const waitUntil = async (start, id, frac) => { const r = start + D[id] * frac - now(); if (r > 0) await wait(r); };
  const sheet = page.locator(".sheet");
  const say = async (text) => {
    if (!(await page.locator("#typed").isVisible())) await tap(page.locator("details.type summary"));
    await tap(page.locator("#typed"));
    await page.locator("#typed").pressSequentially(text, { delay: 85 });
    await wait(0.4);
    await tap(page.locator("form.typed button"));
  };

  await go(BASE + "/");
  await page.waitForSelector(".delivery");
  await wait(0.6);

  const BADGE = "Recorded human voice (the presenter's own), with a scripted stand-in for the speech engine: no microphone in this recording. The app's code after the transcript is real.";
  await setBadge(BADGE);
  const SAY = async (text, ms) => { await page.evaluate(([t, d]) => window.__say(t, d), [text, ms]); };

  await N("h1", async () => { await page.mouse.move(800, 380, { steps: 24 }); await wait(5); await page.mouse.move(800, 520, { steps: 24 }); });
  await N("o0", async () => { await wait(0.2); await tap(page.locator('.delivery:has-text("0533")')); await page.waitForSelector(".ledger .line"); });
  await N("o1", async () => { await page.mouse.move(800, 430, { steps: 30 }); });

  // The ten-second round: tap, then the presenter's three spoken lines (their audio, one second apart).
  await tap(page.locator("#round"));
  const tapped = now();
  await wait(0.25);
  const rStart = now(); timeline.push({ id: "r0", start: rStart });
  curCap = TXT.r0; await showCap();
  const HI = ["आटा बीस बोरी", "साबुन छह डिब्बे", "तेल दस कार्टन दो फटे हुए"];
  for (let i = 0; i < 3; i++) {
    const r = rStart + ROUND.lines[i].at - now(); if (r > 0) await wait(r);
    await SAY(HI[i], ROUND.lines[i].dur * 1000 - 300);
  }
  await sheet.waitFor();
  const rest = tapped + 10.6 - now(); if (rest > 0) await wait(rest);

  await N("d2", async (s0) => { await waitUntil(s0, "d2", 0.9); await tap(page.locator('.sheet .opt:has-text("Among")')); await sheet.waitFor({ state: "detached" }); });

  // Hold to speak: the real button, held down while the presenter says the biscuit line.
  const sb = await page.locator("#speak").boundingBox();
  await page.mouse.move(sb.x + sb.width / 2, sb.y + sb.height / 2, { steps: 18 });
  await page.mouse.down();
  await wait(0.4);
  const pStart = now(); timeline.push({ id: "p4", start: pStart });
  curCap = TXT.p4; await showCap();
  await SAY("बिस्कुट दस कार्टन", D.p4 * 1000 - 350);
  await wait(0.3);
  await page.mouse.up();
  await sheet.waitFor();

  await N("s5", async (s0) => { await waitUntil(s0, "s5", 0.9); await tap(page.locator('.sheet .opt:has-text("Supplier is short")')); await sheet.waitFor({ state: "detached" }); });

  await N("f1", async () => {
    await tap(page.locator(".ledger li", { hasText: "Atta" }).locator("button.line"));
    await sheet.waitFor(); await wait(0.3);
    await tap(page.locator('.keypad button:text-is("⌫")'), true); await tap(page.locator('.keypad button:text-is("⌫")'), true);
    await tap(page.locator('.keypad button:text-is("1")'), true); await tap(page.locator('.keypad button:text-is("9")'), true);
    await tap(page.locator(".keypad .go"), true);
    await page.waitForSelector(".sheet .keypad"); await wait(0.2);
    await tap(page.locator(".keypad .go"), true);
    await sheet.waitFor({ state: "detached" });
  });

  await setBadge("");
  await N("r1", async (s0) => {
    await tap(page.locator("#finish")); await page.waitForSelector(".slip.result"); await wait(1.0);
    const reason = page.locator("#reason");
    if (await reason.count()) { await tap(reason, true); await reason.pressSequentially("2 cartons of biscuits short of the 12 ordered", { delay: 20 }); await wait(0.2); await tap(page.locator('.objection button[type="submit"]'), true); await page.waitForSelector("pre.draft"); }
    await waitUntil(s0, "r1", 0.5);
    await page.locator(".due").scrollIntoViewIfNeeded();
  });
  const code = (await page.locator(".result .code").textContent()).trim();
  await N("v1", async () => { await go(`${BASE}/verify.html?c=${code}`); await page.waitForSelector("text=A sealed record exists"); });

  await page.evaluate(() => {
    const e = document.createElement("div"); e.id = "vo-end";
    e.innerHTML = "<div><b>MaalCheck</b> · voice receiving check</div><small>The voice is the presenter's own, recorded separately. A scripted stand-in plays the browser's speech engine (no microphone in this recording); everything after the transcript is the app's real code.</small><small>Measured on 74 typed, synthetic lines: 0 saved wrong without a question (95% upper bound 4.9%). Not tested on real speech yet. Savings not measured.</small><small>github.com/tannirutarunkumar27/voice_hack</small>";
    document.body.appendChild(e);
  });
  await wait(5.5);

  const total = now();
  await page.close();
  const video = await page.video().path();
  await ctx.close(); await browser.close();
  fs.writeFileSync(OUT + "/timeline.json", JSON.stringify({ total, video, timeline }, null, 1));
  console.log("recorded", total.toFixed(1), "s; page errors:", problems.length ? problems.join(" | ") : "none");
})().catch((e) => { console.error("RECORD FAILED:", e.message); process.exit(1); });
