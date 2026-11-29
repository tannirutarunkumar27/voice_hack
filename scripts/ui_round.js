/* Browser test of the ten-second round. A headless browser has no microphone, so a TEST-ONLY stand-in
   for the speech recogniser plays scripted phrases. This proves the app's loop (listen, save each phrase,
   listen again, stop at ten seconds). It says nothing about real speech accuracy, and it is never used
   for the demo video.

     MAALCHECK_DB=/tmp/round.db uvicorn app.main:app --port 8021 &
     BASE=http://127.0.0.1:8021 node scripts/ui_round.js */
const { chromium } = require("playwright");
const assert = require("assert");
const BASE = process.env.BASE || "http://127.0.0.1:8021";

const fake = () => {
  const script = window.__phrases = ["atta bees bori, sabun chhe dabbe", "tel das carton do phate hue"];
  window.SpeechRecognition = class {
    start() {
      setTimeout(() => {
        const text = script.shift();
        if (text) {
          const alt = [{ transcript: text }]; alt.isFinal = true;
          this.onresult && this.onresult({ results: [alt] });
        } else this.onerror && this.onerror({ error: "no-speech" });
        setTimeout(() => this.onend && this.onend(), 150);
      }, 700);
    }
    stop() { setTimeout(() => this.onend && this.onend(), 30); }
  };
};

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } });
  const page = await ctx.newPage();
  const problems = [];
  page.on("pageerror", (e) => problems.push(String(e)));
  await page.addInitScript(fake);
  await page.goto(BASE + "/");
  if (process.env.PIN) { await page.fill("#pin", process.env.PIN); await page.click('button[type="submit"]'); }
  await page.waitForSelector(".delivery");
  await page.click('.delivery:has-text("0533")');
  await page.waitForSelector("#round");

  await page.click("#round");
  assert.match(await page.locator("#round").textContent(), /Listening… \d+ s left/, "countdown shown");
  assert.ok(await page.locator(".roundbar.go").count(), "progress bar running");

  // one phrase with a comma is two lines; the oil line with damage asks one question
  await page.locator(".ledger li", { hasText: "Atta" }).locator(".mark.clean").waitFor({ timeout: 5000 });
  await page.locator(".ledger li", { hasText: "soap" }).locator(".mark.clean").waitFor({ timeout: 5000 });
  await page.waitForSelector(".sheet .q:has-text(\"damaged\")", { timeout: 6000 });
  assert.match(await page.locator(".sheet .q").textContent(), /among the 10/i);

  // the round ends by itself after ten seconds
  await page.waitForFunction(() => /Say the delivery/.test(document.querySelector("#round").textContent), null, { timeout: 12000 });
  assert.strictEqual(await page.locator(".roundbar.go").count(), 0, "progress bar reset");
  await browser.close();
  assert.deepStrictEqual(problems, [], "no page errors: " + problems.join(" | "));
  console.log("Round test passed");
})().catch((e) => { console.error("ROUND TEST FAILED:", e.message); process.exit(1); });
