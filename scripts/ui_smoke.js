/* Browser smoke test: drives the real web app end to end and fails loudly.

   Needs Playwright (node) and a running server on a FRESH database:

     MAALCHECK_DB=/tmp/smoke.db uvicorn app.main:app --port 8020 &
     BASE=http://127.0.0.1:8020 SHOTS=/tmp/shots node scripts/ui_smoke.js

   To test the PIN login too, start the server with MAALCHECK_PIN=4821 and run
   the script with PIN=4821.

   It types lines instead of speaking (a headless browser has no microphone);
   everything after the transcript is the real path. */
const { chromium } = require("playwright");
const assert = require("assert");

const BASE = process.env.BASE || "http://127.0.0.1:8020";
const SHOTS = process.env.SHOTS || "";
let step = 0;

/* Runs inside the page. Finds every visible piece of text, works out its real
   background by walking up to the first opaque one, and returns whatever is under
   WCAG AA (4.5:1, or 3:1 for large text). This is what catches a scoped CSS
   variable that overrides a token: the token tests cannot see what renders. */
function contrastAudit() {
  const parse = (c) => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(",").map(parseFloat); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; };
  const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
  const lum = (c) => 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b);
  const mix = (fg, bg, a) => ({ r: fg.r * a + bg.r * (1 - a), g: fg.g * a + bg.g * (1 - a), b: fg.b * a + bg.b * (1 - a) });
  const bgOf = (el) => { for (let e = el; e; e = e.parentElement) { const c = parse(getComputedStyle(e).backgroundColor); if (c && c.a >= 0.99) return c; } return { r: 255, g: 255, b: 255, a: 1 }; };
  const opacityOf = (el) => { let o = 1; for (let e = el; e; e = e.parentElement) o *= parseFloat(getComputedStyle(e).opacity); return o; };
  const bad = [];
  const roots = document.querySelectorAll("main, #top, .dock, .sheet, #banner, #toast");
  for (const root of roots) {
    for (const el of root.querySelectorAll("*")) {
      const own = [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
      if (!own || el.closest("svg") || el.matches(":disabled") || el.closest("[aria-busy='true']")) continue;
      const cs = getComputedStyle(el);
      if (cs.visibility === "hidden" || cs.display === "none" || !el.getClientRects().length) continue;
      const bg = bgOf(el);
      const fgc = parse(cs.color);
      const o = opacityOf(el);
      const fg = mix(fgc, bg, fgc.a * o);
      const hi = Math.max(lum(fg), lum(bg)), lo = Math.min(lum(fg), lum(bg));
      const ratio = (hi + 0.05) / (lo + 0.05);
      const size = parseFloat(cs.fontSize), bold = parseInt(cs.fontWeight, 10) >= 700;
      const need = size >= 24 || (size >= 18.66 && bold) ? 3 : 4.5;
      if (ratio < need) bad.push({ text: el.textContent.trim().slice(0, 30), ratio: +ratio.toFixed(2), need, tag: el.tagName.toLowerCase() + "." + el.className });
    }
  }
  return bad;
}

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, locale: "en-IN", colorScheme: process.env.SCHEME || "light" });
  const page = await ctx.newPage();
  const problems = [];
  page.on("console", (m) => {
    if (m.type() === "error" && !/409|Conflict|401|Unauthorized|ERR_INTERNET_DISCONNECTED/.test(m.text())) problems.push("console: " + m.text());
  });
  page.on("pageerror", (e) => problems.push("pageerror: " + e.message));

  const shot = async (name) => { if (SHOTS) await page.screenshot({ path: `${SHOTS}/${String(++step).padStart(2, "0")}_${name}.png` }); };
  const say = async (text) => {
    if (!(await page.locator("#typed").isVisible())) await page.click("details.type summary");
    await page.fill("#typed", text);
    await page.click("form.typed button");
  };
  const sheet = () => page.locator(".sheet");
  const sheetText = async () => (await page.locator(".sheet .q").textContent()).trim();
  const settle = () => page.waitForTimeout(350);
  const audit = async (label) => { const bad = await page.evaluate(contrastAudit); assert.deepStrictEqual(bad, [], `rendered contrast failed on ${label}: ` + JSON.stringify(bad.slice(0, 6))); };          // let the sheet finish rising
  const key = async (digits) => { for (const d of digits) await page.click(`.keypad button:text-is("${d}")`); await page.click(".keypad .go"); };

  // ---- login (only when the server was started with MAALCHECK_PIN; pass the same PIN here) ----
  await page.goto(BASE + "/");
  if (process.env.PIN) {
    await page.waitForSelector("#pin");
    await page.fill("#pin", "0000"); await page.click('button[type="submit"]');
    await page.waitForSelector('.errlist:has-text("not right")');
    await shot("login_wrong");
    await page.fill("#pin", process.env.PIN); await page.click('button[type="submit"]');
  }

  // ---- home ----
  await page.waitForSelector(".delivery");
  assert.strictEqual(await page.locator(".delivery").count(), 3, "three seeded deliveries");
  assert.ok(!(await page.locator("#top").textContent()).includes("null"), "no literal 'null' in the top bar");
  await shot("home");
  await audit("home");
  assert.strictEqual(await page.evaluate(() => document.body.dataset.trade || null), null, "home is the neutral dock");
  assert.match(await page.locator('.delivery:has-text("0533") .trade-tag').textContent(), /Kirana store/, "tag on a kirana delivery");
  assert.match(await page.locator('.delivery:has-text("0512") .trade-tag').textContent(), /Hardware and plumbing/);

  // ---- shop types: each delivery paints the screen for its shop, and passes the contrast audit ----
  for (const [no, trade, label] of [["0533", "kirana", "kirana"], ["0512", "hardware", "hardware"], ["0481", null, "building"]]) {
    await page.click(`.delivery:has-text("${no}")`);
    await page.waitForSelector(".ledger .line");
    assert.strictEqual(await page.evaluate(() => document.body.dataset.trade || null), trade, `${no} paints the screen for ${label}`);
    await audit(`receive (${label})`);
    await shot(`trade_${label}`);
    await page.click(".top .link:has-text('Back')");
    await page.waitForSelector(".delivery");
    assert.strictEqual(await page.evaluate(() => document.body.dataset.trade || null), null, "back at home the dock is neutral again");
  }

  // ---- receive: blind count, chained questions ----
  await page.click('.delivery:has-text("0481")');
  await page.waitForSelector(".ledger .line");
  assert.ok(!(await page.locator(".ledger").textContent()).includes("Challan"), "challan quantity hidden until counted");
  await page.click("details.type summary");
  assert.ok((await page.locator(".chip").count()) >= 3, "sample lines offered for a judge without a microphone");
  assert.match(await page.locator(".chip").first().textContent(), /^cement 98 bag$/, "built from the challan itself");
  await audit("receive");

  await say("cement 98 bag do phate hue");
  await sheet().waitFor(); await settle(); await shot("question_among");
  await audit("question sheet");
  assert.match(await sheetText(), /among the 98/i);
  await page.click('.sheet .opt:has-text("Among")');
  await page.waitForSelector('.sheet .q:has-text("part shipment")');
  await page.click('.sheet .opt:has-text("Part shipment")');
  await sheet().waitFor({ state: "detached" });
  const cement = page.locator(".ledger li", { hasText: "Cement" });
  await cement.locator(".count").waitFor();
  assert.match(await cement.textContent(), /98[\s\S]*Damaged\s*2[\s\S]*Accepted\s*96/, "cement 98, 2 damaged, 96 accepted");
  assert.match(await cement.textContent(), /Challan\s*98/, "challan quantity shown once counted");

  // ---- clean line, then correction with the keypad ----
  await say("steel 40 piece");
  const steel = page.locator(".ledger li", { hasText: "Steel" });
  await steel.locator(".mark.clean").waitFor();
  await steel.locator("button.line").click();
  await sheet().waitFor(); await settle();
  await page.click('.keypad button:text-is("⌫")'); await page.click('.keypad button:text-is("⌫")');
  await key("38");
  await page.waitForSelector('.sheet .keypad');            // damaged keypad
  await page.click(".keypad .go");                         // keeps 0 damaged
  await sheet().waitFor({ state: "detached" });
  assert.match(await steel.locator(".count").textContent(), /^38$/, "corrected to 38");

  // ---- damage word with no count: keypad, then among-or-extra ----
  await say("paint das box phate hue");
  await sheet().waitFor(); await settle();
  assert.match(await sheetText(), /How many/i, "asks how many are damaged");
  await key("1");
  await page.waitForSelector('.sheet .q:has-text("among")');
  await page.click('.sheet .opt:has-text("Among")');
  await sheet().waitFor({ state: "detached" });
  assert.match(await page.locator(".ledger li", { hasText: "Paint" }).textContent(), /Accepted\s*9/);

  // ---- finish, result slip ----
  await page.click("#finish");
  await page.waitForSelector(".slip.result");
  await page.waitForTimeout(600); await shot("result");
  await audit("result slip");
  assert.ok(await page.locator(".stamp svg").count(), "stamp shown");
  assert.match(await page.locator(".result h2").textContent(), /GRN-\d{5}/);
  assert.ok((await page.locator(".problem-strip").count()) >= 2, "problems listed");
  assert.match(await page.locator(".due").textContent(), /Payment due by 20\d\d-\d\d-\d\d/, "eligible supplier gets a due date");
  assert.ok((await page.locator('a[href$="export.csv"]').getAttribute("href")).includes("/api/receipt/"), "csv link");
  const checkCode = (await page.locator(".result .code").textContent()).trim();
  assert.match(checkCode, /^[0-9a-f]{12}$/, "a stable check code is shown");

  // ---- the other side checks the code: a fresh browser context, so no login cookie ----
  const outsider = await (await browser.newContext({ viewport: { width: 390, height: 700 } })).newPage();
  await outsider.goto(`${BASE}/verify.html?c=${checkCode}`);
  await outsider.waitForSelector("text=A sealed record exists");
  assert.ok(await outsider.locator("text=unchanged since it was sealed").count(), "intact record reported");
  await outsider.screenshot({ path: SHOTS ? `${SHOTS}/verify.png` : undefined });
  await outsider.fill("#code", "deadbeefdeadbeef"); await outsider.click('button[type="submit"]');
  await outsider.waitForSelector("text=No sealed record has that code");
  await outsider.context().close();

  // ---- offline queue: a line spoken with no connection is kept and sent later ----
  await page.click(".link:has-text('New receipt')");
  await page.waitForSelector(".delivery");
  await page.click('.delivery:has-text("0512")');
  await page.waitForSelector(".ledger .line");
  await say("plate das box");                                   // an unknown word for the tiles
  await sheet().waitFor(); await settle();
  await page.click('.sheet .opt:has-text("Floor tiles")');
  await page.waitForSelector('.toast:has-text("Remembered")');   // the app learned 'plate' (shown with the follow-up question)
  await page.waitForSelector('.sheet .q:has-text("challan says 60")');
  assert.strictEqual((await page.locator(".bignum .n").textContent()).trim(), "10", "heard number shown large");
  assert.ok((await page.locator(".bignum .w").textContent()).includes("दस"), "and as a Hindi word");
  await shot("big_number");
  await page.click('.sheet .opt:has-text("Yes, 10")');
  await sheet().waitFor({ state: "detached" });
  await ctx.setOffline(true);
  await say("pipe pachees piece");
  await page.waitForSelector('.banner:has-text("waiting")');
  await shot("offline_queued");
  await ctx.setOffline(false);
  await page.locator(".ledger li", { hasText: "PVC" }).locator(".mark.clean").waitFor({ timeout: 15000 });

  // ---- numbers ----
  await page.click(".top .link:has-text('Back')");
  await page.click(".link:has-text('Numbers')");
  await page.waitForSelector(".metrics");
  assert.match(await page.locator(".metrics").textContent(), /Clean lines later corrected\s*1/, "the corrected clean line is counted");
  await shot("numbers");
  await audit("numbers");

  // ---- new delivery + supplier ----
  await page.click(".top .link:has-text('Back')");
  await page.click('button:has-text("New delivery")');
  await page.waitForSelector("#f-sup");
  await page.selectOption("#f-trade", "hardware");                 // choosing the shop type previews its look
  assert.strictEqual(await page.evaluate(() => document.body.dataset.trade || null), "hardware");
  await audit("new delivery, hardware preview");
  await page.selectOption("#f-trade", "");
  await page.click('button:has-text("Add a supplier")');
  await page.fill("#s-name", "Ravi Traders");
  await page.selectOption("#s-size", "small");
  await page.selectOption("#s-type", "manufacturer");
  await page.click('button:has-text("Save supplier")');
  await page.fill("#f-no", "R-77");
  await page.locator(".item-row input").nth(0).fill("Cement");
  await page.locator(".item-row input").nth(1).fill("bag");
  await page.locator(".item-row input").nth(3).fill("20");
  await page.locator(".item-row input").nth(4).fill("20");
  await shot("new_delivery_form");
  await audit("new delivery form");
  await page.click('button:has-text("Save delivery")');
  await page.waitForSelector('.delivery:has-text("R-77")');

  // ---- CSV import ----
  await page.click('button:has-text("Import CSV")');
  await page.setInputFiles("#csv", { name: "d.csv", mimeType: "text/csv", buffer: Buffer.from(
    "supplier,challan_no,delivery_date,item,unit,ordered_qty,challan_qty\nImport Co,I-1,2026-12-02,Sand,bag,5,5\n") });
  await page.waitForSelector("text=Imported 1 delivery");

  // ---- opt-in "confirm every count": a clean line is read back once before it is saved ----
  await page.click(".top .link:has-text('Back')");                       // import -> home
  await page.click(".top .link:has-text('Settings')");
  await page.check("#confirmall");
  await page.click(".top .link:has-text('Back')");                       // settings -> home
  await page.click('.delivery:has-text("R-77")');
  await page.waitForSelector(".ledger .line");
  await say("cement bees bori");                                          // 20 = challan 20: normally silent
  await sheet().waitFor(); await settle();
  assert.match(await sheetText(), /Is that right\?/, "read back before saving");
  assert.strictEqual((await page.locator(".bignum .n").textContent()).trim(), "20");
  await audit("confirm-every-count sheet");
  await page.click('.sheet .opt:has-text("Yes, 20")');
  await sheet().waitFor({ state: "detached" });
  assert.ok(await page.locator(".ledger li", { hasText: "Cement" }).locator(".mark.asked").count(), "recorded as asked");

  // ---- Hindi ----
  await page.click(".top .link:has-text('Back')");                       // receive -> home
  await page.click(".top .link:has-text('Settings')");
  await page.waitForSelector('.alias:has-text("plate")');
  await audit("settings");
  await page.click('.alias:has-text("plate") button');
  await page.waitForSelector('.alias:has-text("plate")', { state: "detached" });
  await page.click('button:has-text("हिन्दी")');
  await page.click(".top .link >> nth=0");
  await page.waitForSelector(".delivery");
  assert.ok((await page.locator("#app").textContent()).includes("जो माल आया"), "Hindi tagline shown");
  await shot("home_hindi");

  await browser.close();
  assert.deepStrictEqual(problems, [], "no console or page errors: " + problems.join(" | "));
  console.log("UI smoke test passed");
})().catch((e) => { console.error("UI SMOKE FAILED:", e.message); process.exit(1); });
