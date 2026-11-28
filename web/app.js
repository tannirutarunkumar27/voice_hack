"use strict";

// --- state -----------------------------------------------------------------
let receiptId = null;
let challan = null;          // { challan, supplier, lines }
let savedLines = {};         // line_id -> saved payload
let talkStartedAt = 0;

const $ = (id) => document.getElementById(id);

// --- load deliveries -------------------------------------------------------
async function loadDeliveries() {
  const res = await fetch("/api/deliveries");
  const items = await res.json();
  const box = $("deliveries");
  box.innerHTML = "";
  if (!items.length) { box.textContent = "No deliveries seeded."; return; }
  for (const d of items) {
    const el = document.createElement("div");
    el.className = "delivery";
    el.innerHTML = `<div><strong>${d.challan_no}</strong>
        <div class="sub">${d.supplier_name} · delivered ${d.delivery_date}</div></div>
        <div>›</div>`;
    el.onclick = () => startReceipt(d.id);
    box.appendChild(el);
  }
}

async function startReceipt(challanId) {
  const res = await fetch("/api/receipt/start", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ challan_id: challanId }),
  });
  const data = await res.json();
  receiptId = data.receipt_id;
  challan = data.challan;
  savedLines = {};
  $("pick").classList.add("hidden");
  $("receive").classList.remove("hidden");
  $("result").classList.add("hidden");
  $("challan-title").textContent =
    `Receiving ${challan.challan.challan_no} — ${challan.supplier.name}`;
  renderLines();
}

function renderLines() {
  const body = $("lines-body");
  body.innerHTML = "";
  for (const l of challan.lines) {
    const s = savedLines[l.id];
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${l.item_label}</td>
      <td>${l.ordered_qty}</td>
      <td>${l.challan_qty} ${l.unit}</td>
      <td>${s ? s.counted_qty : "—"}</td>
      <td>${s ? s.damaged_qty : "—"}</td>
      <td>${s ? s.accepted_qty : "—"}</td>
      <td>${s ? pill(s.asked) : ""}</td>`;
    body.appendChild(tr);
  }
}
const pill = (asked) =>
  asked ? '<span class="pill ask">asked</span>' : '<span class="pill ok">clean</span>';

// --- sending a spoken/typed line ------------------------------------------
async function sendLine(transcript) {
  if (!transcript || !transcript.trim()) return;
  $("transcript").textContent = transcript;
  const ms = talkStartedAt ? Date.now() - talkStartedAt : null;
  talkStartedAt = 0;
  const res = await fetch(`/api/receipt/${receiptId}/line`, {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ transcript, ms_to_save: ms }),
  });
  const data = await res.json();
  handleResponse(data);
}

function handleResponse(data) {
  if (data.status === "saved") {
    savedLines[data.line.line_id] = data.line;
    clearQuestion();
    renderLines();
  } else if (data.status === "question") {
    renderQuestion(data);
  } else if (data.status === "done") {
    finalize();
  }
}

// --- questions -------------------------------------------------------------
function clearQuestion() { const q = $("question"); q.classList.add("hidden"); q.innerHTML = ""; }

function renderQuestion(q) {
  const box = $("question");
  box.classList.remove("hidden");
  box.innerHTML = `<div class="q">❓ ${escapeHtml(q.prompt)}</div>`;
  const opts = document.createElement("div");
  opts.className = "qopts";

  const draft = q.draft || {};
  const lineId = q.line_id;

  if (q.kind === "among_or_extra") {
    addBtn(opts, q.options[0], () =>
      resolveLine(lineId, draft.counted, draft.damaged));         // among
    addBtn(opts, q.options[1], () =>
      resolveLine(lineId, draft.counted + draft.damaged, draft.damaged)); // extra
  } else if (q.kind === "confirm_count" || q.kind === "confirm_value") {
    addBtn(opts, q.options[0], () =>
      resolveLine(lineId, draft.counted, draft.damaged || 0));    // yes
    addBtn(opts, "re-count", () => showKeypad(box, lineId, draft.damaged || 0));
  } else if (q.kind === "confirm_part_ship") {
    addBtn(opts, q.options[0], () =>
      resolveLine(lineId, draft.counted, draft.damaged || 0));    // part shipment
    addBtn(opts, q.options[1], () =>
      resolveLine(lineId, draft.counted, draft.damaged || 0));    // acknowledged short
  } else if (q.kind === "unreadable_count") {
    box.appendChild(opts);
    showKeypad(box, lineId, 0);
    return;
  } else if (q.kind === "which_item") {
    for (const token of q.options) {
      const line = (challan.lines || []).find((l) => l.item === token);
      const label = line ? line.item_label : token;
      addBtn(opts, label, () => {
        if (line) showKeypad(box, line.id, 0, label);
      });
    }
  }
  box.appendChild(opts);
}

function addBtn(parent, text, fn) {
  const b = document.createElement("button");
  b.textContent = text; b.onclick = fn; parent.appendChild(b);
}

// numeric keypad for repair / entry
function showKeypad(box, lineId, damaged, label) {
  let val = "";
  const wrap = document.createElement("div");
  wrap.innerHTML = `<div class="keyval" id="kv">0</div>`;
  const pad = document.createElement("div");
  pad.className = "keypad";
  const keys = ["1","2","3","4","5","6","7","8","9","⌫","0","✓"];
  for (const k of keys) {
    const b = document.createElement("button");
    b.textContent = k;
    b.onclick = () => {
      if (k === "⌫") val = val.slice(0, -1);
      else if (k === "✓") { resolveLine(lineId, parseInt(val || "0", 10), damaged); return; }
      else val = (val + k).slice(0, 5);
      $("kv").textContent = val || "0";
    };
    pad.appendChild(b);
  }
  wrap.appendChild(pad);
  box.appendChild(wrap);
}

async function resolveLine(lineId, counted, damaged) {
  const ms = talkStartedAt ? Date.now() - talkStartedAt : null;
  const res = await fetch(`/api/receipt/${receiptId}/resolve`, {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ line_id: lineId, counted, damaged: damaged || 0, ms_to_save: ms }),
  });
  const data = await res.json();
  handleResponse(data);
}

// --- finalize --------------------------------------------------------------
async function finalize(reason) {
  const res = await fetch(`/api/receipt/${receiptId}/finalize`, {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ reason: reason || null }),
  });
  const data = await res.json();
  renderResult(data);
}

function renderResult(r) {
  $("receive").classList.add("hidden");
  $("result").classList.remove("hidden");
  const b = $("result-body");

  const linesHtml = r.receipt_lines.map((l) =>
    `<tr><td>${l.item_label}</td><td>${l.counted_qty}</td>
     <td>${l.damaged_qty}</td><td>${l.accepted_qty}</td>
     <td>${pill(l.asked)}</td></tr>`).join("");

  const discHtml = r.discrepancies.length
    ? r.discrepancies.map((d) =>
        `<div class="disc ${d.kind}"><strong>${d.kind}</strong> — ${d.item}: ${d.detail}</div>`).join("")
    : `<p>No discrepancies. Full quantity accepted.</p>`;

  const due = r.due_date;
  const dueHtml = due.status === "determined"
    ? `<div class="due determined"><strong>Payment due by ${due.date}</strong>
         <div class="sub">${due.basis}</div></div>`
    : `<div class="due not_determined"><strong>MSMED due date: not determined</strong>
         <div class="sub">${due.basis}</div>
         <ul>${(due.reasons||[]).map(x=>`<li>${x}</li>`).join("")}</ul></div>`;

  let objHtml = "";
  if (r.objection.draftable) {
    objHtml = `<h3>Objection draft (unsent)</h3><pre class="draft">${escapeHtml(r.objection.body_text)}</pre>`;
  } else if (r.discrepancies.some(d => ["shortage","excess","damage"].includes(d.kind))) {
    objHtml = `<h3>Objection draft</h3>
      <p>${escapeHtml(r.objection.note)}</p>
      <form id="reason-form" class="typed">
        <input id="reason-input" placeholder="State the reason to draft an objection" />
        <button type="submit">Draft</button></form>`;
  } else {
    objHtml = `<h3>Objection draft</h3><p>${escapeHtml(r.objection.note)}</p>`;
  }

  b.innerHTML = `
    <p><strong>${r.challan_no}</strong> · ${r.supplier.name}
       · ${r.supplier.category}/${r.supplier.activity} · delivered ${r.delivery_date}</p>
    <p class="sub">${r.lines_total} lines recorded, ${r.lines_asked} needed a question.</p>
    <table class="lines"><thead><tr><th>Item</th><th>Counted</th><th>Damaged</th>
      <th>Accepted</th><th></th></tr></thead><tbody>${linesHtml}</tbody></table>
    <h3>Discrepancies</h3>${discHtml}
    ${dueHtml}
    ${objHtml}
    <p><button class="ghost" onclick="location.reload()">New receipt</button></p>`;

  const rf = $("reason-form");
  if (rf) rf.onsubmit = (e) => { e.preventDefault(); finalize($("reason-input").value); };
}

// --- speech ----------------------------------------------------------------
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
let recog = null, listening = false;

function setupSpeech() {
  if (!SR) { $("support-warn").classList.remove("hidden"); return; }
  recog = new SR();
  recog.lang = "hi-IN";
  recog.interimResults = true;
  recog.maxAlternatives = 5;
  recog.continuous = false;

  recog.onresult = (e) => {
    let text = "";
    for (let i = e.resultIndex; i < e.results.length; i++) text += e.results[i][0].transcript;
    $("transcript").textContent = text;
    if (e.results[e.results.length - 1].isFinal) sendLine(text);
  };
  recog.onend = () => { listening = false; $("talk").classList.remove("live"); };
  recog.onerror = () => { listening = false; $("talk").classList.remove("live"); };
}

function startTalk() {
  if (!recog || listening) return;
  listening = true; talkStartedAt = Date.now();
  $("talk").classList.add("live");
  $("transcript").textContent = "listening…";
  try { recog.start(); } catch (_) {}
}
function stopTalk() { if (recog && listening) { try { recog.stop(); } catch (_) {} } }

// --- wire up ---------------------------------------------------------------
function escapeHtml(s) {
  return (s || "").replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

window.addEventListener("DOMContentLoaded", () => {
  loadDeliveries();
  setupSpeech();
  const talk = $("talk");
  // press-and-hold (mouse + touch)
  talk.addEventListener("mousedown", startTalk);
  talk.addEventListener("mouseup", stopTalk);
  talk.addEventListener("mouseleave", stopTalk);
  talk.addEventListener("touchstart", (e) => { e.preventDefault(); startTalk(); });
  talk.addEventListener("touchend", (e) => { e.preventDefault(); stopTalk(); });

  $("typed-form").addEventListener("submit", (e) => {
    e.preventDefault();
    const v = $("typed-input").value;
    $("typed-input").value = "";
    sendLine(v);
  });
  $("finish-btn").addEventListener("click", () => finalize());
});
