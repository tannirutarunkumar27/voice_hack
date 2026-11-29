"use strict";
/* MaalCheck web app. Screens: home, receive, result, new delivery, import,
   settings, numbers. The server decides when to ask; this file shows the
   question, collects the answer and sends it back. */

const S = {
  screen: "home",
  rid: null, st: null,          // open receipt: {receipt, challan, supplier, challan_lines, lines}
  result: null,
  heard: "", flashId: null, lineT0: 0, lastPressAt: 0,
  sheet: null, pending: [],
  blind: true, speechLang: "hi-IN", tts: false, confirmAll: false,
  online: navigator.onLine, finishing: false,
};
const R = {};                   // live DOM references for the receive screen

// ---- small helpers --------------------------------------------------------
function toast(msg) {
  const el = h("div", { class: "toast" }, msg);
  $("toast").append(el);
  setTimeout(() => el.remove(), 4200);
}

function updateBanner() {
  const kids = [];
  if (!Speech.secure) kids.push(h("div", { class: "banner" }, t("insecure")));
  if (!S.online) kids.push(h("div", { class: "banner" }, t("offline")));
  const n = Outbox.count();
  if (n) kids.push(h("div", { class: "banner" }, t("waiting", { n })));
  $("banner").replaceChildren(...kids);
}

// replaceChildren turns null into the text "null", so always go through here.
function fill(el, ...kids) { el.replaceChildren(...kids.flat(Infinity).filter((k) => k != null && k !== false)); }

function setTop({ title, back, noSettings }) {
  $("toast").replaceChildren();
  fill($("top"),
    back ? h("button", { class: "link", type: "button", onclick: back }, t("back"))
         : h("img", { class: "badge", src: "/img/crate-marigold.svg", alt: "" }),
    h("div", { class: "title" }, title),
    noSettings ? null : h("button", { class: "link", type: "button", onclick: showSettings }, t("settings")));
}

// Disable a button and mark it busy while its request runs, so a second tap cannot
// send the same thing twice and the person can see something is happening.
async function guard(button, fn) {
  if (!button || button.getAttribute("aria-busy") === "true") return;
  button.setAttribute("aria-busy", "true"); button.disabled = true;
  try { return await fn(); } finally { button.removeAttribute("aria-busy"); button.disabled = false; }
}

// ---- shop types: the screen is painted for the kind of shop the delivery is for ----
// A kirana and a hardware shop have their own palette and background art. Building
// materials and general goods use the default dock. Only the atmosphere changes.
const THEMED_TRADES = new Set(["kirana", "hardware"]);
const KNOWN_TRADES = new Set(["kirana", "hardware", "building", "general"]);
function setTrade(trade) {
  if (THEMED_TRADES.has(trade)) document.body.dataset.trade = trade;
  else delete document.body.dataset.trade;
}

function tradeIcon(trade) {
  const a = { fill: "currentColor" };
  const parts = {
    kirana: [svgEl("path", { ...a, d: "M3 4h18l2 6H1z" }), svgEl("rect", { ...a, x: 3, y: 12, width: 18, height: 9 }),
             svgEl("rect", { ...a, x: 10, y: 14, width: 4, height: 7, opacity: 0.35 })],
    hardware: [svgEl("path", { ...a, d: "M3 3h7v9h11v8H3z" }), svgEl("circle", { ...a, cx: 6.5, cy: 7, r: 1.4, opacity: 0.35 })],
    building: [svgEl("rect", { ...a, x: 2, y: 3, width: 9, height: 5 }), svgEl("rect", { ...a, x: 13, y: 3, width: 9, height: 5 }),
               svgEl("rect", { ...a, x: 2, y: 10, width: 5, height: 5 }), svgEl("rect", { ...a, x: 9, y: 10, width: 9, height: 5 }),
               svgEl("rect", { ...a, x: 2, y: 17, width: 9, height: 5 }), svgEl("rect", { ...a, x: 13, y: 17, width: 9, height: 5 })],
    general: [svgEl("path", { ...a, d: "M12 2l9 5v10l-9 5-9-5V7z" })],
  };
  return svgEl("svg", { viewBox: "0 0 24 24", "aria-hidden": "true" }, ...(parts[trade] || parts.general));
}

// The painted sign above a delivery: which kind of shop this stock is coming into.
function shopSign(trade) {
  if (!KNOWN_TRADES.has(trade)) return null;
  return h("div", { class: "shopsign", role: "img", "aria-label": t("trade_" + trade) },
    tradeIcon(trade),
    h("div", {}, h("div", { class: "kind" }, t("trade_" + trade)), h("div", { class: "sub" }, t("sign_inward"))));
}

function tradeTag(trade) {
  if (!KNOWN_TRADES.has(trade)) return null;
  return h("span", { class: "trade-tag" }, tradeIcon(trade), t("trade_" + trade));
}

function removeDock() { stopRound(); const d = $("dock"); if (d) d.remove(); }

function errorText(e) {
  if (e instanceof NetError) return t("offline");
  return (e && e.message) || t("error");
}
function showError(e) { toast(errorText(e)); }
function renderError(container, e, retry) {
  container.replaceChildren(h("div", { class: "slip pad stack" },
    h("p", { class: "errlist", role: "alert" }, errorText(e)),
    h("button", { class: "btn", type: "button", onclick: retry }, t("retry"))));
}

function lineInfo(id) { return S.st && S.st.challan_lines.find((l) => l.id === id); }
function labelOf(cl) { return cl ? (cl.item_label || cl.item) : ""; }
const span = (...kids) => h("span", {}, ...kids);

// ---- home -----------------------------------------------------------------
// The painted sign, the truck and the crates. The crates drop in once per visit.
function hero() {
  const crate = (c) => h("div", { class: `crate ${c}${S.heroPlayed ? "" : " drop"}` });
  const el = h("section", { class: "hero" },
    h("div", { class: "board" }, h("h1", { class: "wordmark" }, "MaalCheck"), h("p", {}, t("tagline"))),
    h("div", { class: "road", "aria-hidden": "true" },
      h("img", { class: "truck", src: "/img/truck.svg", alt: "", width: "300", height: "150" }),
      h("div", { class: "stack3" }, crate("c1"), crate("c2"), crate("c3"))));
  S.heroPlayed = true;
  return el;
}

async function showHome() {
  S.screen = "home"; S.rid = null; S.st = null; S.pending = []; S.sheet = null;
  store.del("rid"); removeDock(); $("sheet-root").replaceChildren(); setTrade(null);
  setTop({ title: t("deliveries") });
  const app = $("app");
  app.replaceChildren(h("div", { class: "board" }, t("loading")));
  let list;
  try { list = await api("/api/deliveries"); } catch (e) { return renderError(app, e, showHome); }

  const rows = list.map((c) => {
    const state = c.receipt_status === "final" ? "final" : c.receipt_status === "open" ? "open" : "new";
    return h("button", { class: "delivery", type: "button", onclick: () => openDelivery(c) },
      h("div", {},
        h("span", { class: "plate" }, c.challan_no),            // the challan number on a yellow plate
        h("div", { class: "muted small" }, c.supplier_name),
        h("div", { class: "muted small" }, c.delivery_date + "   " + t("lines_n", { n: c.line_count })),
        tradeTag(c.trade)),
      h("div", { class: "state " + state }, t("status_" + state)));
  });
  app.replaceChildren(h("div", { class: "stack" },
    hero(),
    rows.length ? h("div", { class: "deliveries tilt" }, rows) : h("p", { class: "slip pad" }, t("none_yet")),
    h("div", { class: "board row" },
      h("button", { class: "btn grow", type: "button", onclick: showNewDelivery }, t("new_delivery")),
      h("button", { class: "btn quiet grow", type: "button", onclick: showImport }, t("import_csv")),
      h("button", { class: "link", type: "button", onclick: showNumbers }, t("numbers")))));
}

function openDelivery(c) {
  if (c.receipt_status === "final") return showResult(c.receipt_id);
  startReceipt(c.id);
}

async function startReceipt(challanId) {
  try {
    const st = await api("/api/receipt/start", { method: "POST", body: { challan_id: challanId } });
    S.rid = st.receipt.id; S.st = st;
    store.set("rid", S.rid);
    showReceive();
  } catch (e) {
    if (e instanceof ApiError && e.status === 409 && e.body.receipt_id) return showResult(e.body.receipt_id);
    showError(e);
  }
}

// ---- receive --------------------------------------------------------------
function showReceive() {
  S.screen = "receive"; S.heard = "";
  const c = S.st.challan, sup = S.st.supplier;
  setTrade(c.trade);
  setTop({ title: c.challan_no, back: showHome });
  R.tally = h("span", { class: "tally" });
  R.ledger = h("ul", { class: "ledger" });
  R.heard = h("div", { class: "heard", "aria-live": "polite" });
  $("app").replaceChildren(h("div", { class: "stack" },
    shopSign(c.trade),
    h("div", { class: "slip" },
      h("div", { class: "who" },
        h("div", {}, h("div", { class: "name" }, sup.name), h("div", { class: "muted small" }, c.delivery_date), tradeTag(c.trade)),
        R.tally),
      R.ledger),
    R.heard,
    roundBox(),
    typedForm()));
  buildDock();
  renderLedger(); renderTally(); setHeardText("");
  if (!Speech.supported) $("banner").append(h("div", { class: "banner" }, t("no_speech_api")));
}

function typedForm() {
  const input = h("input", { class: "input", type: "text", id: "typed", autocomplete: "off",
    autocapitalize: "off", placeholder: t("type_ph"), "aria-label": t("type_instead"), maxlength: "300" });
  const form = h("form", { class: "typed", onsubmit: (e) => {
    e.preventDefault();
    const v = input.value; input.value = "";
    S.lineT0 = S.lineT0 || Date.now();
    submitLine(v, [], null);
  } }, input, h("button", { class: "btn", type: "submit" }, t("send")));
  R.chips = h("div", { class: "row chips", "aria-label": t("samples") });
  // Open by default when this browser cannot listen: the typed box is then the main way in.
  return h("details", { class: "type", open: !Speech.supported },
    h("summary", {}, t("type_instead")), form, h("p", { class: "muted small" }, t("samples")), R.chips);
}

// Typed sample lines built from the challan itself ("atta 20 bag"): a judge without a
// microphone, or a loud hall, can still run the demo. Honestly labelled as typed.
function renderChips() {
  if (!R.chips || !S.st) return;
  const done = new Set(S.st.lines.map((l) => l.line_id));
  const lines = S.st.challan_lines.filter((cl) => !done.has(cl.id)).slice(0, 3);
  R.chips.replaceChildren(...lines.map((cl) => {
    const text = `${cl.item.replace(/_/g, " ")} ${cl.challan_qty} ${cl.unit}`;
    return h("button", { class: "btn quiet chip", type: "button",
      onclick: () => { S.lineT0 = Date.now(); submitLine(text, [], null); } }, text);
  }));
}

function setHeardText(text) {
  S.heard = text || "";
  fill(R.heard,
    text ? h("span", { class: "k" }, t("heard")) : null,
    text || h("span", { class: "muted" }, t("say_done")));
}

function tallySvg(done, total) {
  const NS = "http://www.w3.org/2000/svg";
  const groups = Math.ceil(total / 5);
  const svg = document.createElementNS(NS, "svg");
  svg.setAttribute("viewBox", `0 0 ${groups * 30} 28`);
  svg.setAttribute("height", "28");
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", `${done} / ${total}`);
  for (let i = 0; i < total; i++) {
    const g = Math.floor(i / 5), p = i % 5;
    const ln = document.createElementNS(NS, "line");
    if (p < 4) {
      const x = g * 30 + 4 + p * 6;
      ln.setAttribute("x1", x); ln.setAttribute("y1", 4); ln.setAttribute("x2", x); ln.setAttribute("y2", 24);
    } else {
      ln.setAttribute("x1", g * 30); ln.setAttribute("y1", 22); ln.setAttribute("x2", g * 30 + 26); ln.setAttribute("y2", 6);
    }
    ln.setAttribute("stroke-width", "2.5");
    ln.setAttribute("stroke-linecap", "round");
    ln.setAttribute("class", i < done ? "on" : "off");
    svg.append(ln);
  }
  return svg;
}

function renderTally() {
  const total = S.st.challan_lines.length, done = S.st.lines.length;
  R.tally.replaceChildren(total <= 25 ? tallySvg(done, total) : h("span", { class: "muted" }, `${done}/${total}`));
  const all = total > 0 && done >= total;
  const fb = $("finish");
  if (fb) fb.classList.toggle("ready", all);
  if (all && !S.sheet) setHeardText("");
}

function renderLedger() {
  renderChips();
  const saved = new Map(S.st.lines.map((l) => [l.line_id, l]));
  R.ledger.replaceChildren(...S.st.challan_lines.map((cl) => {
    const s = saved.get(cl.id);
    const label = labelOf(cl);
    const problem = s && (s.counted_qty !== s.challan_qty || s.damaged_qty > 0 || s.part_ship === false);
    let detail = null;
    if (s) {
      detail = h("div", { class: "detail" },
        span(t("challan") + " ", h("b", {}, s.challan_qty)),
        s.damaged_qty ? span(t("damaged") + " ", h("b", {}, s.damaged_qty)) : null,
        span(t("accepted") + " ", h("b", {}, s.accepted_qty)),
        h("span", { class: "mark " + (s.asked ? "asked" : "clean") }, t(s.asked ? "asked" : "clean")));
    } else if (!S.blind) {
      detail = h("div", { class: "detail" },
        span(t("challan") + " ", h("b", {}, cl.challan_qty)),
        span(t("ordered") + " ", h("b", {}, cl.ordered_qty)));
    }
    const kids = [
      h("div", {}, h("div", { class: "label" }, label), h("div", { class: "unit" }, cl.unit)),
      h("div", { class: "count" + (s ? "" : " empty") }, s ? String(s.counted_qty) : "—"),
      detail];
    const cls = "line" + (problem ? " problem" : "") + (S.flashId === cl.id ? " flash" : "");
    return h("li", {}, s
      ? h("button", { class: cls, type: "button", onclick: () => { if (!S.sheet) correctFlow(cl.id); },
          "aria-label": `${label}: ${s.counted_qty}` }, kids)
      : h("div", { class: cls }, kids));
  }));
  S.flashId = null;
}

// ---- the speak button -----------------------------------------------------
function buildDock() {
  removeDock();
  const speak = h("button", { class: "speak", id: "speak", type: "button", "aria-pressed": "false" }, t("speak"));
  const finishBtn = h("button", { class: "btn finish", id: "finish", type: "button", onclick: () => finish(false) }, t("finish"));
  document.body.append(h("div", { class: "dock", id: "dock" }, h("div", { class: "inner" }, speak, finishBtn)));
  R.speak = speak;
  // Hold to speak, or tap to start and tap to stop. Pointer events cover mouse and touch.
  speak.addEventListener("pointerdown", (e) => {
    e.preventDefault();
    if (S.round) { stopRound(); return; }
    if (Speech.listening) { Speech.stop(); return; }
    S.lastPressAt = Date.now();
    startListening();
  });
  const release = () => { if (Speech.listening && Date.now() - S.lastPressAt > 700) Speech.stop(); };
  speak.addEventListener("pointerup", release);
  speak.addEventListener("pointercancel", release);
  // Keyboard users: Enter or Space fire click with detail 0.
  speak.addEventListener("click", (e) => {
    if (e.detail !== 0) return;
    if (Speech.listening) Speech.stop(); else { S.lastPressAt = Date.now(); startListening(); }
  });
}

function setSpeakState(live) {
  if (!R.speak) return;
  R.speak.classList.toggle("live", live);
  R.speak.setAttribute("aria-pressed", String(live));
  R.speak.textContent = live ? t("listening") : t("speak");
}

function startListening() {
  if (S.sheet && S.sheet.keypad) return;
  if (!Speech.supported) { toast(t("no_speech_api")); return; }
  if (!Speech.secure) { toast(t("insecure")); return; }
  S.lineT0 = Date.now();
  setHeardText(t("listening"));
  setSpeakState(true);
  const started = Speech.start({
    lang: S.speechLang,
    onInterim: (txt) => setHeardText(txt),
    onFinal: (txt, alts) => submitLine(txt, alts, null),
    onEnd: (gotFinal) => {
      setSpeakState(false);
      if (!gotFinal && S.heard === t("listening")) setHeardText("");
    },
    onError: (code) => {
      setSpeakState(false);
      if (code === "not-allowed" || code === "service-not-allowed") toast(t("mic_denied"));
      else if (code === "no-speech") toast(t("nothing_heard"));
      else if (code === "network") toast(t("speech_net"));
    },
  });
  if (!started) setSpeakState(false);
}

// ---- a ten-second round: say the goods and counts, pausing between items ---------
const ROUND_MS = 10000;
const ROUND_SPLIT = /[,।]|\b(?:phir|then|next|agla)\b|फिर/i;   // never "aur": it can open a damage clause

function roundBox() {
  R.roundBtn = h("button", { class: "btn block", id: "round", type: "button", onclick: () => { if (S.round) stopRound(); else startRound(); } }, t("round_btn"));
  R.roundBar = h("div", { class: "roundbar", "aria-hidden": "true" }, h("i", {}));
  return h("div", { class: "board roundbox stack" }, R.roundBtn, R.roundBar, h("p", { class: "muted small" }, t("round_help")));
}

function roundParts(text) {
  return (text || "").split(ROUND_SPLIT).map((x) => x.trim()).filter(Boolean);
}

function startRound() {
  if (S.round || (S.sheet && S.sheet.keypad)) return;
  if (!Speech.supported) { toast(t("no_speech_api")); return; }
  if (!Speech.secure) { toast(t("insecure")); return; }
  const round = { end: Date.now() + ROUND_MS, lines: 0, timer: null };
  S.round = round;
  R.roundBar.classList.remove("go"); void R.roundBar.offsetWidth; R.roundBar.classList.add("go");
  const tick = () => {
    const left = Math.max(0, Math.ceil((round.end - Date.now()) / 1000));
    R.roundBtn.textContent = t("round_live").replace("{n}", String(left));
    if (Date.now() >= round.end) { Speech.stop(); stopRound(); }
  };
  tick();
  round.timer = setInterval(tick, 250);
  listenOnce(round);
}

// One phrase at a time: the engine ends each recognition at a pause, we save it, and listen again until time is up.
function listenOnce(round) {
  if (S.round !== round) return;
  S.lineT0 = Date.now();
  setHeardText(t("listening"));
  setSpeakState(true);
  const started = Speech.start({
    lang: S.speechLang,
    onInterim: (txt) => setHeardText(txt),
    onFinal: (txt, alts) => {
      const parts = roundParts(txt);
      round.lines += parts.length;
      parts.forEach((part) => submitLine(part, parts.length === 1 ? alts : [], null));
    },
    onEnd: () => {
      setSpeakState(false);
      if (S.round === round && Date.now() < round.end - 400) setTimeout(() => listenOnce(round), 60);
    },
    onError: (code) => {
      if (code === "not-allowed" || code === "service-not-allowed") { toast(t("mic_denied")); stopRound(); }
      else if (code === "network") { toast(t("speech_net")); stopRound(); }
    },
  });
  if (!started) setTimeout(() => listenOnce(round), 120);
}

function stopRound() {
  const round = S.round;
  if (!round) return;
  S.round = null;
  clearInterval(round.timer);
  if (Speech.listening) Speech.stop();
  setSpeakState(false);
  if (R.roundBtn) R.roundBtn.textContent = t("round_btn");
  if (R.roundBar) R.roundBar.classList.remove("go");
  toast(t("round_done").replace("{n}", String(round.lines)));
}

// ---- sending lines --------------------------------------------------------
async function submitLine(transcript, alts, ms) {
  transcript = (transcript || "").trim();
  if (!transcript) return;
  setHeardText(transcript);
  const body = {
    transcript,
    alternatives: (alts || []).filter((a) => a && a !== transcript).slice(0, 4),
    ms_to_save: ms != null ? ms : (S.lineT0 ? Date.now() - S.lineT0 : null),
    client_id: uid(),
    speech_lang: S.speechLang,
    confirm_all: S.confirmAll,
  };
  await sendLine(body, S.rid);
}

async function sendLine(body, rid) {
  try {
    const resp = await api(`/api/receipt/${rid}/line`, { method: "POST", body });
    S.online = true; updateBanner();
    handle(resp, body);
  } catch (e) {
    if (e instanceof NetError) {
      S.online = false;
      Outbox.add({ rid, body });
      updateBanner(); toast(t("queued"));
    } else showError(e);
  }
}

let flushing = false;
async function flushOutbox() {
  if (flushing || !Outbox.count()) return;
  flushing = true;
  try {
    for (const item of Outbox.items()) {
      try {
        const resp = await api(`/api/receipt/${item.rid}/line`, { method: "POST", body: item.body });
        Outbox.remove(item.body.client_id);
        S.online = true;
        if (item.rid === S.rid && S.screen === "receive") handle(resp, item.body);
      } catch (e) {
        if (e instanceof NetError) { S.online = false; break; }
        Outbox.remove(item.body.client_id);              // a rejected line will not succeed on retry
        if (item.rid === S.rid) showError(e);
      }
    }
  } finally { flushing = false; updateBanner(); }
}

function handle(resp, origin) {
  if (resp.learned_alias) toast(t("learned"));   // whichever way the reply goes on (saved or a follow-up question)
  if (resp.status === "saved") {
    onSaved(resp.line, resp);
    if (resp.said_done) finish(false);           // "steel 40 piece ho gaya": save it, then finish
  }
  else if (resp.status === "question") openQuestion(resp, origin);
  else if (resp.status === "done") finish(false);
}

function onSaved(line, resp) {
  const i = S.st.lines.findIndex((l) => l.line_id === line.line_id);
  if (i >= 0) S.st.lines[i] = line; else S.st.lines.push(line);
  S.flashId = line.line_id; S.lineT0 = 0;
  closeSheetNow();
  renderLedger(); renderTally();
  if (S.st.lines.length >= S.st.challan_lines.length) setHeardText(t("all_counted"));
  nextPending();
}

// ---- the question sheet ---------------------------------------------------
function closeSheetNow() {
  S.sheet = null; $("sheet-root").replaceChildren();
  document.body.classList.remove("sheet-open");
}
function nextPending() {
  if (S.sheet) return;
  if (!S.pending.length) {                      // keyboard and screen-reader users land back on Speak
    if (S.screen === "receive" && R.speak) R.speak.focus({ preventScroll: true });
    return;
  }
  const q = S.pending.shift();
  S.sheet = { q }; renderSheet();
}

function openQuestion(q, origin) {
  q._qid = q._qid || uid();
  q._origin = origin;
  if (S.sheet) { S.pending.push(q); return; }
  S.sheet = { q };
  renderSheet();
  if (S.tts) Speech.say(describe(q).title, I18n.lang);
}

function keypadEl({ title, initial, onDone }) {
  let val = initial || "";
  const disp = h("div", { class: "keyval", "aria-live": "polite" }, val || "0");
  const set = (v) => { val = v.slice(0, 6); disp.textContent = val || "0"; };
  const keys = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "⌫", "0", "✓"];
  const pad = h("div", { class: "keypad" }, keys.map((k) => h("button", {
    type: "button", class: k === "✓" ? "go" : "",
    "aria-label": k === "⌫" ? "Backspace" : k === "✓" ? t("done") : k,
    onclick: () => {
      if (k === "⌫") set(val.slice(0, -1));
      else if (k === "✓") { if (val !== "") onDone(parseInt(val, 10)); }
      else set(val === "0" ? k : val + k);
    },
  }, k)));
  return h("div", { class: "stack" }, h("div", { class: "muted small" }, title), disp, pad);
}

function cancelSheet() {
  const sh = S.sheet;
  if (sh && sh.q && sh.keypad && sh.fromOptions) { sh.keypad = null; sh.fromOptions = false; renderSheet(); return; }
  closeSheetNow();
  nextPending();
}

function renderSheet() {
  const root = $("sheet-root");
  const sh = S.sheet;
  if (!sh) { root.replaceChildren(); document.body.classList.remove("sheet-open"); return; }
  document.body.classList.add("sheet-open");
  let title, options = [], keypad = sh.keypad;
  if (sh.custom) { title = sh.title; options = sh.options || []; }
  else {
    const d = describe(sh.q);
    title = d.title; options = d.options; keypad = sh.keypad || d.keypad;
  }
  const inner = h("div", { class: "inner" }, h("div", { class: "q", role: "alert" }, title));
  const big = !sh.custom && !keypad ? bigNumber(sh.q) : null;
  if (big) inner.append(big);
  if (keypad) inner.append(keypadEl(keypad));
  else inner.append(h("div", { class: "opts" }, options.map((o) =>
    h("button", { class: "opt" + (o.primary ? " primary" : ""), type: "button", onclick: o.run }, o.text))));
  if (sh.cancel || keypad || sh.q) {
    inner.append(h("button", { class: "link", type: "button", onclick: cancelSheet }, t("cancel")));
  }
  root.replaceChildren(h("div", { class: "sheet", role: "group" }, inner));
  const first = root.querySelector(".opt, .keypad button");
  if (first) first.focus({ preventScroll: true });
}

// The number we heard, large, with its Hindi word: checked by eye and ear at once.
const BIGNUM_KINDS = new Set(["confirm_count", "confirm_value", "confirm_all", "among_or_extra", "confirm_part_ship"]);
function bigNumber(q) {
  const d = (q && q.draft) || {};
  if (!BIGNUM_KINDS.has(q.kind) || d.counted == null) return null;
  const showWords = S.speechLang.startsWith("hi") || I18n.lang === "hi";
  return h("div", { class: "bignum", "aria-hidden": "true" },
    h("span", { class: "n" }, String(d.counted)),
    showWords && d.counted_words ? h("span", { class: "w" }, d.counted_words) : null);
}

function openKeypad(title, initial, onDone, fromOptions) {
  S.sheet.keypad = { title, initial: initial || "", onDone };
  S.sheet.fromOptions = !!fromOptions;
  renderSheet();
}

// What to ask, in the right language, and what each answer does.
function describe(q) {
  const d = q.draft || {};
  const cl = lineInfo(q.line_id != null ? q.line_id : d.line_id);
  const label = labelOf(cl), unit = cl ? cl.unit : "";
  const v = { label, unit, counted: d.counted, damaged: d.damaged, challan: cl && cl.challan_qty,
              ordered: cl && cl.ordered_qty, said: d.spoken_unit };
  const yes = (tag, over) => ({ text: t("o_yes_n", { n: d.counted }), primary: true, run: () => answer(q, over || {}, tag) });
  const again = () => ({ text: t("o_again"), run: () => openKeypad(t("keypad_title"), "",
    (n) => answer(q, { counted: n, recount: true }, "n" + n), true) });

  switch (q.kind) {
    case "which_item": {
      const ids = d.line_ids || [];
      return {
        title: I18n.lang === "en" ? q.prompt : t("q_which_item"),
        options: ids.map((id) => ({ text: labelOf(lineInfo(id)), primary: false, run: () => pickItem(q, id) })),
      };
    }
    case "already_counted":
      return { title: t("q_already", { label }), options: [
        { text: t("o_fix_count"), primary: true, run: () => correctFlow(q.line_id) },
        { text: t("o_leave"), run: () => { closeSheetNow(); nextPending(); } }] };
    case "which_reading":
      return { title: t("q_reading"), options: (d.readings || []).map((r, i) => ({
        text: q.options[i], primary: i === 0,
        run: () => answer(q, { counted: r.counted, damaged: r.damaged == null ? 0 : r.damaged,
          damage_ambiguous: !!r.damage_ambiguous, damage_unknown: r.damaged == null && !!d.damage_phrase }, "r" + i) })) };
    case "unreadable_count":
      return { title: t("q_unreadable", v), options: [], keypad: {
        title: t("keypad_title"), initial: "", onDone: (n) => answer(q, { counted: n }, "n" + n) } };
    case "unit_mismatch":
      return { title: t("q_unit", v), options: [
        // Typing the real number is the safe default; "same number, other unit" is a
        // guess (50 kg is not 50 bags), so it is offered but never pre-selected.
        { text: t("keypad_title"), primary: true, run: () => openKeypad(t("keypad_title"), "",
          (n) => answer(q, { counted: n, recount: true }, "n" + n), true) },
        { text: `${d.counted} ${unit}`, run: () => answer(q, {}, "same") }] };
    case "damage_count":
      return { title: t("q_damage_count", v), options: [], keypad: {
        title: t("keypad_title"), initial: "", onDone: (n) => answer(q, { damaged: n, damage_ambiguous: true }, "n" + n) } };
    case "among_or_extra": {
      const opts = [];
      if (d.among_possible !== false) opts.push({ text: t("o_among", v), primary: true,
        run: () => answer(q, { damage_ambiguous: false }, "among") });
      opts.push({ text: t("o_extra", v), primary: opts.length === 0,
        run: () => answer(q, { counted: d.counted + d.damaged, damage_ambiguous: false }, "extra") });
      return { title: t("q_among", v), options: opts };
    }
    case "confirm_count":
      return { title: t("q_count", v), options: [yes("yes"), again()] };
    case "confirm_all":
      return { title: t("q_all", v), options: [yes("yes"), again()] };
    case "confirm_value":
      return { title: t("q_value", { ...v, value: Math.round(d.counted * (cl ? cl.unit_price : 0)).toLocaleString("en-IN") }),
        options: [yes("yes"), again()] };
    case "confirm_part_ship":
      return { title: t("q_part", v), options: [
        { text: t("o_part"), primary: true, run: () => answer(q, { part_ship: true }, "p1") },
        { text: t("o_short"), run: () => answer(q, { part_ship: false }, "p0") }] };
    default:
      return { title: q.prompt, options: (q.options || []).map((o) => ({ text: o, run: () => answer(q, {}, "x") })) };
  }
}

async function pickItem(q, lineId) {
  const origin = q._origin || { transcript: q.transcript, alternatives: [], ms_to_save: null };
  closeSheetNow();
  await sendLine({ ...origin, forced_line_id: lineId, client_id: q._qid + ":" + lineId }, S.rid);
}

async function answer(q, over, tag) {
  const d = q.draft || {};
  const body = {
    line_id: q.line_id != null ? q.line_id : d.line_id,
    counted: d.counted != null ? d.counted : null,
    damaged: d.damaged != null ? d.damaged : 0,
    answered: [...(d.answered || []), q.kind],
    damage_ambiguous: !!d.damage_ambiguous, damage_unknown: !!d.damage_unknown, confirm_all: !!d.confirm_all,
    damage_phrase: d.damage_phrase || null,
    part_ship: d.part_ship != null ? d.part_ship : null,
    spoken_unit: d.spoken_unit || null,
    raw: (d.raw || q.transcript || "").slice(0, 300),
    ms_to_save: S.lineT0 ? Date.now() - S.lineT0 : null,
    // Same question + same answer = same id, so a retry after a lost reply is safe.
    client_id: q._qid + ":" + tag,
    ...over,
  };
  try {
    const resp = await api(`/api/receipt/${S.rid}/resolve`, { method: "POST", body });
    closeSheetNow();
    handle(resp, null);
    nextPending();
  } catch (e) { showError(e); }
}

// ---- correcting a counted line -------------------------------------------
function correctFlow(lineId) {
  const s = S.st.lines.find((l) => l.line_id === lineId);
  const cl = lineInfo(lineId);
  if (!s) return;
  closeSheetNow();
  const sh = { custom: true, cancel: true, title: labelOf(cl), options: [] };
  S.sheet = sh;
  sh.keypad = { title: t("count_hint"), initial: String(s.counted_qty), onDone: (n1) => {
    sh.keypad = { title: t("damaged_hint"), initial: String(s.damaged_qty), onDone: (n2) => submitCorrection(lineId, n1, n2) };
    renderSheet();
  } };
  renderSheet();
}

async function submitCorrection(lineId, counted, damaged) {
  try {
    const resp = await api(`/api/receipt/${S.rid}/correct`, { method: "POST",
      body: { line_id: lineId, counted, damaged, reason: t("reason_recount") } });
    toast(t("saved_fix"));
    onSaved(resp.line, resp);
  } catch (e) { showError(e); }
}

// ---- finishing -------------------------------------------------------------
async function finish(force) {
  if (S.finishing) return;
  if (Outbox.count()) { toast(t("waiting", { n: Outbox.count() })); return; }
  S.finishing = true;
  try {
    const r = await api(`/api/receipt/${S.rid}/finalize`, { method: "POST", body: force ? { uncounted: "not_delivered" } : {} });
    store.del("rid"); S.pending = []; closeSheetNow();
    showResult(r, true);
  } catch (e) {
    if (e instanceof ApiError && e.status === 409 && e.body.uncounted) confirmUncounted(e.body.uncounted);
    else showError(e);
  } finally { S.finishing = false; }
}

function confirmUncounted(list) {
  closeSheetNow();
  S.sheet = { custom: true, title: t("uncounted_q", { n: list.length, names: list.map((l) => l.label).join(", ") }),
    options: [
      { text: t("o_mark_missing"), primary: true, run: () => { closeSheetNow(); finish(true); } },
      { text: t("o_keep_counting"), run: () => closeSheetNow() }] };
  renderSheet();
}

// ---- result slip -----------------------------------------------------------
function svgEl(tag, attrs, ...kids) {
  const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs || {})) el.setAttribute(k, v);
  for (const kid of kids) el.append(typeof kid === "string" ? document.createTextNode(kid) : kid);
  return el;
}

const codeOf = (r) => (r.audit && r.audit.check_code ? r.audit.check_code.slice(0, 12) : "");

function stampEl(r, land) {
  const final = r.status === "final";
  const date = (r.finalized_at || "").slice(0, 10);
  const svg = svgEl("svg", { viewBox: "0 0 200 120", role: "img", "aria-label": t("stamp_received") },
    svgEl("defs", {}, svgEl("filter", { id: "rough", x: "-5%", y: "-5%", width: "110%", height: "110%" },
      svgEl("feTurbulence", { type: "fractalNoise", baseFrequency: "0.8", numOctaves: "2", seed: "3", result: "n" }),
      svgEl("feDisplacementMap", { in: "SourceGraphic", in2: "n", scale: "2.6" }))),
    svgEl("g", { filter: "url(#rough)", fill: "currentColor", stroke: "currentColor", "text-anchor": "middle" },
      svgEl("rect", { x: 4, y: 4, width: 192, height: 112, rx: 8, fill: "none", "stroke-width": 5 }),
      svgEl("rect", { x: 11, y: 11, width: 178, height: 98, rx: 4, fill: "none", "stroke-width": 1.5 }),
      svgEl("text", { x: 100, y: 46, "font-size": 28, "font-weight": 900, stroke: "none", "letter-spacing": 2 }, t("stamp_received")),
      svgEl("text", { x: 100, y: 68, "font-size": 17, "font-weight": 800, stroke: "none" }, t("stamp_hi")),
      svgEl("text", { x: 100, y: 88, "font-size": 12, "font-weight": 700, stroke: "none" }, date),
      svgEl("text", { x: 100, y: 102, "font-size": 11, "font-weight": 700, stroke: "none",
        "font-family": "ui-monospace, Menlo, Consolas, monospace" }, codeOf(r))));
  return h("div", { class: "stamp" + (land ? " land" : "") + (final ? "" : " open") }, svg);
}

async function showResult(src, justFinalized) {
  S.screen = "result"; removeDock(); closeSheetNow();
  setTop({ title: t("receipt"), back: showHome });
  const app = $("app");
  let r = src;
  if (typeof src === "number") {
    app.replaceChildren(h("div", { class: "board" }, t("loading")));
    try { r = await api(`/api/receipt/${src}/result`); } catch (e) { return renderError(app, e, () => showResult(src)); }
  }
  renderResult(r, !!justFinalized);
}

function renderResult(r, land) {
  S.result = r; S.screen = "result";
  setTrade(r.trade);
  const app = $("app");
  const flagged = new Set(r.discrepancies.filter((d) => d.kind !== "part_shipment").map((d) => d.line_id));
  const table = h("table", { class: "rtable" },
    h("thead", {}, h("tr", {}, h("th", {}, ""), h("th", {}, t("counted")),
      h("th", {}, t("damaged")), h("th", {}, t("accepted")))),
    h("tbody", {}, r.receipt_lines.map((l) => h("tr", { class: flagged.has(l.line_id) ? "problem" : "" },
      h("td", {}, h("div", { class: "item" }, l.label),
        h("div", { class: "muted small" }, `${t("challan")} ${l.challan_qty} ${l.unit}`)),
      h("td", { class: "n" }, l.counted_qty),
      h("td", {}, l.damaged_qty || "—"), h("td", { class: "n" }, l.accepted_qty)))));

  const problems = r.discrepancies.length
    ? h("div", {}, h("h3", {}, t("problems")), r.discrepancies.map((d) => h("div", { class: "problem-strip" + (d.kind === "part_shipment" ? " info" : "") },
        h("b", {}, t("kind_" + d.kind) + ": " + (d.label || d.item)), d.detail)))
    : h("p", {}, t("all_ok"));

  const due = r.due_date;
  const dueEl = due.status === "determined"
    ? h("div", { class: "due" }, h("b", {}, t("due_by", { date: due.date })),
        h("div", { class: "muted small" }, due.basis), h("div", { class: "muted small" }, t("due_note")))
    : h("div", { class: "due nd" }, h("b", {}, t("due_nd")), h("div", { class: "small" }, due.basis),
        h("ul", { class: "small" }, (due.reasons || []).map((x) => h("li", {}, x))),
        h("div", { class: "small" }, t("due_note")));

  let objection = null;
  if (r.objection.draftable) {
    objection = h("div", { class: "objection" }, h("h3", {}, t("objection")),
      h("pre", { class: "draft" }, r.objection.body_text), h("p", { class: "muted small" }, t("sent_by_person")));
  } else if (r.objection.needs_reason) {
    const reason = h("input", { class: "input", id: "reason", maxlength: "500", placeholder: t("objection_why"),
      "aria-label": t("objection_why") });
    objection = h("form", { class: "objection stack", onsubmit: (e) => {
      e.preventDefault();
      return guard(e.target.querySelector('button[type="submit"]'), async () => {
        try { renderResult(await api(`/api/receipt/${r.receipt_id}/objection`, { method: "POST", body: { reason: reason.value } }), false); }
        catch (err) { showError(err); }
      });
    } }, h("h3", {}, t("objection")), reason, h("button", { class: "btn", type: "submit" }, t("draft_btn")));
  }

  const meta = h("div", { class: "meta" },
    h("div", {}, r.supplier.name),
    h("div", {}, `${t("challan")} ${r.challan_no}`),
    h("div", {}, `${t("delivered")} ${r.delivery_date}`),
    tradeTag(r.trade),
    r.vehicle_no ? h("div", {}, `${t("vehicle")} ${r.vehicle_no}`) : null,
    r.received_by ? h("div", {}, `${t("by")} ${r.received_by}`) : null);

  app.replaceChildren(h("div", { class: "stack" },
    h("section", { class: "slip result tilt" }, stampEl(r, land), h("h2", {}, r.grn_no), meta, table,
      h("div", { class: "stack spaced" }, problems), dueEl, objection,
      h("p", { class: "small muted spaced" }, t("check_code") + " ",
        h("span", { class: "code" }, codeOf(r) || "-"), h("br"),
        h("span", { class: r.audit.chain_ok ? "" : "chain bad" }, r.audit.chain_ok ? t("chain_ok") : t("chain_bad")))),
    h("div", { class: "board row noprint" },
      h("button", { class: "btn grow", type: "button", onclick: () => shareNote(r) }, t("share")),
      h("a", { class: "btn quiet grow as-link", href: `/api/receipt/${r.receipt_id}/export.csv`, download: "" }, t("csv")),
      h("button", { class: "btn quiet grow", type: "button", onclick: () => window.print() }, t("print"))),
    h("div", { class: "board row noprint" }, h("button", { class: "link", type: "button", onclick: showHome }, t("new_receipt")))));
}

async function shareNote(r) {
  // The other side can check the code without any login.
  const text = r.note_text + (codeOf(r) ? `\n${t("verify_line")}: ${location.origin}/verify.html?c=${codeOf(r)}` : "");
  if (navigator.share) {
    try { await navigator.share({ title: r.grn_no, text }); return; }
    catch (e) { if (e && e.name === "AbortError") return; }
  }
  window.open("https://wa.me/?text=" + encodeURIComponent(text), "_blank", "noopener");
}

// ---- new delivery, import -------------------------------------------------
async function showNewDelivery() {
  S.screen = "new"; removeDock(); setTrade(null);
  setTop({ title: t("new_delivery"), back: showHome });
  const app = $("app");
  let suppliers;
  try { suppliers = await api("/api/suppliers"); } catch (e) { return renderError(app, e, showNewDelivery); }

  const err = h("div", { class: "errlist", role: "alert" });
  const supSel = h("select", { class: "input", id: "f-sup" }, suppliers.map((s) => h("option", { value: s.id }, s.name)));
  const supBox = h("div", { class: "stack", hidden: suppliers.length > 0 });
  const field = (label, input) => h("div", { class: "field" }, h("label", { for: input.id }, label), input);
  const opt = (map, prefix) => Object.keys(map).map((k) => h("option", { value: k }, t(prefix + k)));

  const sName = h("input", { class: "input", id: "s-name", maxlength: "120" });
  const sSize = h("select", { class: "input", id: "s-size" }, opt({ unknown: 1, micro: 1, small: 1, medium: 1 }, "size_"));
  const sType = h("select", { class: "input", id: "s-type" },
    opt({ unknown: 1, manufacturer: 1, service: 1, trader_retail: 1, trader_wholesale: 1 }, "type_"));
  const sUdyam = h("input", { class: "input", id: "s-udyam", maxlength: "40" });
  const sReg = h("input", { class: "input", id: "s-reg", type: "date" });
  const supErr = h("div", { class: "errlist", role: "alert" });
  supBox.append(
    field(t("sup_name"), sName), field(t("sup_size"), sSize), field(t("sup_type"), sType),
    field(t("sup_udyam"), sUdyam), field(t("sup_reg"), sReg), supErr,
    h("button", { class: "btn", type: "button", onclick: async () => {
      supErr.textContent = "";
      try {
        const s = await api("/api/suppliers", { method: "POST", body: {
          name: sName.value, category: sSize.value, activity: sType.value,
          udyam_no: sUdyam.value || null, reg_date: sReg.value || null } });
        supSel.append(h("option", { value: s.id }, s.name)); supSel.value = s.id; supBox.hidden = true;
      } catch (e) { supErr.textContent = errorText(e); }
    } }, t("sup_save")));

  const trade = h("select", { class: "input", id: "f-trade", onchange: () => setTrade(trade.value) },
    h("option", { value: "" }, t("trade_auto")),
    ...["kirana", "hardware", "building", "general"].map((k) => h("option", { value: k }, t("trade_" + k))));
  const no = h("input", { class: "input", id: "f-no", maxlength: "40" });
  const date = h("input", { class: "input", id: "f-date", type: "date", value: todayISO() });
  const po = h("input", { class: "input", id: "f-po", maxlength: "40" });
  const veh = h("input", { class: "input", id: "f-veh", maxlength: "20" });

  const rows = [];
  const itemsBox = h("div", {});
  const addRow = () => {
    const r = {
      item: h("input", { class: "input wide", maxlength: "60", "aria-label": t("form_item"), placeholder: t("form_item") }),
      unit: h("input", { class: "input", maxlength: "20", list: "units", "aria-label": t("form_unit"), placeholder: t("form_unit") }),
      price: h("input", { class: "input", type: "number", min: "0", step: "any", inputmode: "decimal", "aria-label": t("form_price"), placeholder: t("form_price") }),
      ordered: h("input", { class: "input", type: "number", min: "0", inputmode: "numeric", "aria-label": t("form_ordered"), placeholder: t("form_ordered") }),
      inch: h("input", { class: "input", type: "number", min: "0", inputmode: "numeric", "aria-label": t("form_in_challan"), placeholder: t("form_in_challan") }),
    };
    r.el = h("div", { class: "item-row" }, h("div", { class: "wide" }, r.item), r.unit, r.price, r.ordered, r.inch,
      h("button", { class: "link", type: "button", onclick: () => { rows.splice(rows.indexOf(r), 1); r.el.remove(); } }, t("form_remove")));
    rows.push(r); itemsBox.append(r.el);
  };
  addRow();

  const form = h("form", { class: "slip form", onsubmit: (e) => {
    e.preventDefault(); err.textContent = "";
    return guard(e.target.querySelector('button[type="submit"]'), async () => {
    try {
      const body = {
        supplier_id: parseInt(supSel.value, 10), challan_no: no.value, delivery_date: date.value,
        po_no: po.value || null, vehicle_no: veh.value || null, trade: trade.value || null,
        lines: rows.map((r) => ({ item: r.item.value, unit: r.unit.value,
          ordered_qty: parseInt(r.ordered.value || "0", 10), challan_qty: parseInt(r.inch.value || "0", 10),
          unit_price: parseFloat(r.price.value || "0") })),
      };
      if (!body.supplier_id) { err.textContent = t("form_supplier"); return; }
      await api("/api/deliveries", { method: "POST", body });
      showHome();
    } catch (ex) { err.textContent = errorText(ex); }
    });
  } },
    h("h2", {}, t("new_delivery")),
    h("div", { class: "field" }, h("label", { for: "f-sup" }, t("form_supplier")), supSel),
    h("button", { class: "link", type: "button", onclick: () => { supBox.hidden = !supBox.hidden; } }, t("form_add_supplier")),
    supBox, field(t("form_trade"), trade), field(t("form_challan_no"), no), field(t("form_date"), date), field(t("form_po"), po), field(t("form_vehicle"), veh),
    h("h2", {}, t("form_items")), itemsBox,
    h("datalist", { id: "units" }, ["bag", "box", "pc", "kg", "quintal", "ton", "m", "l", "bundle", "roll"].map((u) => h("option", { value: u }))),
    h("button", { class: "link", type: "button", onclick: addRow }, t("form_add_item")),
    err, h("button", { class: "btn block", type: "submit" }, t("form_save")));
  app.replaceChildren(form);
}

function showImport() {
  S.screen = "import"; removeDock(); setTrade(null);
  setTop({ title: t("import_csv"), back: showHome });
  const out = h("div", { class: "stack", "aria-live": "polite" });
  const sample = "supplier,challan_no,delivery_date,item,unit,ordered_qty,challan_qty,unit_price,po_no,vehicle_no\n" +
    "Shakti Cement,CH-100,2026-12-01,Cement,bag,100,98,360,PO-7,MH12AB1234\n";
  const url = URL.createObjectURL(new Blob([sample], { type: "text/csv" }));
  const pick = h("input", { class: "input", type: "file", accept: ".csv,text/csv", "aria-label": t("csv_pick"),
    onchange: async () => {
      const f = pick.files[0]; if (!f) return;
      out.replaceChildren(h("div", { class: "board" }, t("loading")));
      try {
        const r = await api("/api/deliveries/import", { method: "POST", body: await f.text() });
        const n = r.created.length;
        out.replaceChildren(h("p", {}, t(n === 1 ? "csv_done" : "csv_done_n", { n })),
          h("button", { class: "btn", type: "button", onclick: showHome }, t("deliveries")));
      } catch (e) {
        out.replaceChildren(h("p", { class: "errlist", role: "alert" }, errorText(e)),
          ...((e.body && e.body.errors) || []).map((x) => h("p", { class: "errlist small" }, `Row ${x.row}: ${x.error}`)));
      }
    } });
  $("app").replaceChildren(h("div", { class: "slip form" },
    h("h2", {}, t("import_csv")), h("p", { class: "muted" }, t("csv_help")),
    h("a", { class: "link", href: url, download: "maalcheck-template.csv" }, t("csv_template")),
    h("div", { class: "field" }, h("label", { for: "csv" }, t("csv_pick")), pick), out));
  pick.id = "csv";
}

// ---- numbers ---------------------------------------------------------------
async function showNumbers() {
  S.screen = "numbers"; removeDock(); setTrade(null);
  setTop({ title: t("numbers"), back: showHome });
  const app = $("app");
  let m;
  try { m = await api("/api/metrics"); } catch (e) { return renderError(app, e, showNumbers); }
  const none = t("m_none");
  const sec = (ms) => (ms == null ? none : (ms / 1000).toFixed(1) + " s");
  const row = (k, v) => h("div", {}, h("dt", {}, t(k)), h("dd", {}, v == null ? none : String(v)));
  app.replaceChildren(h("div", { class: "slip form tilt" }, h("h2", {}, t("numbers_title")),
    h("dl", { class: "metrics" },
      row("m_receipts", m.receipts_final), row("m_lines", m.lines_saved), row("m_clean", m.lines_saved_clean),
      row("m_questions", m.questions_raised), row("m_qpr", m.questions_per_receipt),
      row("m_fixed", m.corrections_of_clean_lines), row("m_ms_clean", sec(m.avg_ms_clean_line)),
      row("m_ms_asked", sec(m.avg_ms_asked_line))),
    h("p", { class: "muted small" }, t("m_note"))));
}

// ---- settings --------------------------------------------------------------
function showSettings() {
  const from = S.screen;
  const back = from === "receive" && S.st ? showReceive : from === "result" && S.result ? () => renderResult(S.result, false) : showHome;
  removeDock();
  setTop({ title: t("settings"), back, noSettings: true });
  const langBtn = (code, text) => h("button", { class: "btn grow" + (I18n.lang === code ? "" : " quiet"), type: "button",
    "aria-pressed": String(I18n.lang === code), onclick: () => { I18n.set(code); showSettings.call(null); } }, text);
  const name = h("input", { class: "input", id: "name", maxlength: "40", value: Session.actor,
    onchange: () => { Session.actor = name.value.trim(); store.set("actor", Session.actor); } });
  const blind = h("input", { type: "checkbox", id: "blind", checked: S.blind,
    onchange: () => { S.blind = blind.checked; store.set("blind", S.blind); } });
  const tts = h("input", { type: "checkbox", id: "tts", checked: S.tts,
    onchange: () => { S.tts = tts.checked; store.set("tts", S.tts); } });
  const confirmAll = h("input", { type: "checkbox", id: "confirmall", checked: S.confirmAll,
    onchange: () => { S.confirmAll = confirmAll.checked; store.set("confirmAll", S.confirmAll); } });
  const sl = h("select", { class: "input", id: "sl", onchange: () => { S.speechLang = sl.value; store.set("speechLang", S.speechLang); } },
    h("option", { value: "hi-IN" }, "हिन्दी (hi-IN)"), h("option", { value: "en-IN" }, "English (en-IN)"));
  sl.value = S.speechLang;
  const learned = h("div", { class: "stack" });
  $("app").replaceChildren(h("div", { class: "slip form" },
    h("h2", {}, t("settings")),
    h("div", { class: "field" }, h("label", {}, t("lang")), h("div", { class: "row" }, langBtn("hi", "हिन्दी"), langBtn("en", "English"))),
    h("div", { class: "field" }, h("label", { for: "name" }, t("your_name")), name, h("span", { class: "muted small" }, t("your_name_help"))),
    h("div", { class: "field" }, h("label", { for: "sl" }, t("speech_lang")), sl),
    h("div", { class: "checkrow" }, blind, h("div", {}, h("label", { for: "blind" }, t("blind")), h("div", { class: "muted small" }, t("blind_help")))),
    h("div", { class: "checkrow" }, tts, h("label", { for: "tts" }, t("read_aloud"))),
    h("div", { class: "checkrow" }, confirmAll, h("div", {}, h("label", { for: "confirmall" }, t("confirm_all")),
      h("div", { class: "muted small" }, t("confirm_all_help")))),
    learned));
  loadLearnedWords(learned);
}

// Words the app learned from a tap. One wrong tap would otherwise stick for ever.
async function loadLearnedWords(box) {
  let items;
  try { items = await api("/api/items"); } catch (_) { return; }
  const rows = [];
  for (const it of items) for (const a of it.aliases) if (a.source === "learned") rows.push({ alias: a.alias, label: it.label });
  if (!rows.length) { box.replaceChildren(); return; }     // the last word was removed: clear the list
  box.replaceChildren(h("h2", {}, t("learned_title")), h("p", { class: "muted small" }, t("learned_help")),
    ...rows.map((r) => h("div", { class: "alias" },
      h("span", {}, `${r.alias}  ->  ${r.label}`),
      h("button", { class: "link", type: "button", onclick: async (e) => {
        await guard(e.currentTarget, async () => {
          try { await api("/api/aliases/" + encodeURIComponent(r.alias), { method: "DELETE" }); loadLearnedWords(box); }
          catch (ex) { showError(ex); }
        });
      } }, t("form_remove")))));
}

// ---- login (only when the server has a PIN set) -----------------------------
let loginShown = false;
function showLogin() {
  if (loginShown) return;
  loginShown = true;
  removeDock(); closeSheetNow();
  setTop({ title: t("app_name"), noSettings: true });
  const err = h("div", { class: "errlist", role: "alert" });
  const pin = h("input", { class: "input", id: "pin", type: "password", inputmode: "numeric",
    autocomplete: "current-password", maxlength: "64", "aria-label": t("login_title") });
  $("app").replaceChildren(h("form", { class: "slip form", onsubmit: (e) => {
    e.preventDefault(); err.textContent = ""; pin.removeAttribute("aria-invalid");
    return guard(e.target.querySelector('button[type="submit"]'), async () => {
      try {
        await api("/api/login", { method: "POST", body: { pin: pin.value } });
        loginShown = false;
        boot();
      } catch (ex) {
        err.textContent = ex instanceof ApiError && ex.status === 401 ? t("login_wrong") : errorText(ex);
        pin.setAttribute("aria-invalid", "true"); pin.value = "";
      }
    });
  } },
    h("h2", {}, t("login_title")), h("p", { class: "muted" }, t("login_help")),
    h("div", { class: "field" }, h("label", { for: "pin" }, t("login_title")), pin),
    err, h("button", { class: "btn block", type: "submit" }, t("login_btn"))));
  pin.focus();
}

// ---- boot ------------------------------------------------------------------
function registerWorker() {
  if ("serviceWorker" in navigator && location.protocol !== "file:") {
    navigator.serviceWorker.register("/sw.js").catch(() => { /* optional */ });
  }
}

let bootedOnce = false;
async function boot() {
  I18n.set(I18n.detect());
  Session.actor = store.get("actor", "");
  S.blind = store.get("blind", true);
  S.speechLang = store.get("speechLang", "hi-IN");
  S.tts = store.get("tts", false);
  S.confirmAll = store.get("confirmAll", false);
  registerWorker();
  if (!bootedOnce) {
    window.addEventListener("online", () => { S.online = true; updateBanner(); flushOutbox(); });
    window.addEventListener("offline", () => { S.online = false; updateBanner(); });
  }
  if (!bootedOnce) { setInterval(flushOutbox, 6000); bootedOnce = true; }
  updateBanner();
  Session.onLogin = showLogin;

  try {
    const sess = await api("/api/session");
    if (sess.auth_required && !sess.authed) return showLogin();
  } catch (_) { /* offline: carry on, the shell and the outbox still work */ }

  const rid = store.get("rid", null);
  if (rid) {                                     // pick up an unfinished receipt after a reload
    try {
      const st = await api(`/api/receipt/${rid}`);
      if (st.receipt.status === "open") { S.rid = rid; S.st = st; showReceive(); flushOutbox(); return; }
    } catch (e) { if (e instanceof ApiError) store.del("rid"); }
  }
  showHome();
  flushOutbox();
}

window.addEventListener("DOMContentLoaded", boot);
