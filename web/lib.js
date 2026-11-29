"use strict";
/* Shared helpers: safe DOM building, storage, API client with an offline outbox,
   and Hindi/English strings. No framework, no build step, no network fonts. */

// ---- DOM ------------------------------------------------------------------
// Everything shown on screen goes through textContent, never innerHTML:
// item names and supplier names are typed by users.
function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === "class") el.className = v;
    else if (k === "text") el.textContent = v;
    else if (k.startsWith("on") && typeof v === "function") el.addEventListener(k.slice(2), v);
    else if (v === true) el.setAttribute(k, "");
    else el.setAttribute(k, v);
  }
  for (const kid of kids.flat(Infinity)) {
    if (kid == null || kid === false) continue;
    el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  }
  return el;
}
const $ = (id) => document.getElementById(id);
const uid = () =>
  (crypto.randomUUID ? crypto.randomUUID() : Date.now().toString(36) + Math.random().toString(36).slice(2));
// Local calendar date. toISOString() is UTC, which is yesterday in India before 5:30 am.
const todayISO = () => {
  const d = new Date();
  return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
};

// ---- storage (every access guarded: private windows and blocked storage throw) ---
const store = {
  get(key, fallback) {
    try {
      const v = localStorage.getItem("mc." + key);
      return v === null ? fallback : JSON.parse(v);
    } catch (_) { return fallback; }
  },
  set(key, value) {
    try { localStorage.setItem("mc." + key, JSON.stringify(value)); } catch (_) { /* ignore */ }
  },
  del(key) { try { localStorage.removeItem("mc." + key); } catch (_) { /* ignore */ } },
};

// ---- API client -----------------------------------------------------------
class NetError extends Error {}
class ApiError extends Error {
  constructor(status, body) {
    super((body && body.error) || "Request failed");
    this.status = status;
    this.body = body || {};
  }
}

const Session = { actor: "", onLogin: null };
const RETRYABLE = new Set([502, 503, 504]);

async function api(path, { method = "GET", body, timeoutMs = 30000 } = {}) {
  const headers = {};
  // Header values must be Latin-1; the server decodes this.
  if (Session.actor) headers["X-Actor"] = encodeURIComponent(Session.actor);
  let payload;
  if (body !== undefined) {
    if (typeof body === "string") { headers["Content-Type"] = "text/csv"; payload = body; }
    else { headers["Content-Type"] = "application/json"; payload = JSON.stringify(body); }
  }
  let res;
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    res = await fetch(path, { method, headers, body: payload, signal: ctrl.signal });
  } catch (e) {
    throw new NetError(e && e.message);           // offline, DNS, or timed out
  } finally {
    clearTimeout(timer);
  }
  // A host that is waking up or restarting answers 502/503/504. Treat that like
  // being offline so the spoken line is queued and retried, not lost.
  if (RETRYABLE.has(res.status)) throw new NetError("HTTP " + res.status);
  const text = await res.text();
  let data = null;
  try { data = text ? JSON.parse(text) : null; } catch (_) { data = { error: text.slice(0, 200) }; }
  if (res.status === 401 && data && data.login && Session.onLogin) Session.onLogin();
  if (!res.ok) {
    // FastAPI validation errors arrive as {detail: [...]}
    if (data && Array.isArray(data.detail)) {
      data = { error: data.detail.map((d) => (d.loc || []).slice(-1)[0] + ": " + d.msg).join("; ") };
    }
    throw new ApiError(res.status, data);
  }
  return data;
}

// ---- outbox: spoken lines that could not be sent wait here and are retried ---
// The server keys every line by client_id, so a retry after a lost response can
// never save a line twice.
const Outbox = {
  items() { return store.get("outbox", []); },
  add(item) { const a = this.items(); a.push(item); store.set("outbox", a); },
  remove(clientId) { store.set("outbox", this.items().filter((i) => i.body.client_id !== clientId)); },
  count() { return this.items().length; },
};

// ---- strings ---------------------------------------------------------------
const STR = {
  en: {
    app_name: "MaalCheck",
    tagline: "Speak what arrived. We ask only what is doubtful.",
    deliveries: "Deliveries", loading: "Loading…", none_yet: "No deliveries yet. Add one or import a CSV.",
    new_delivery: "New delivery", import_csv: "Import CSV", back: "Back", settings: "Settings",
    status_new: "Not started", status_open: "In progress", status_final: "Received",
    lines_n: "{n} items",
    start: "Start receiving", resume: "Continue", view: "View receipt",
    counted: "Counted", damaged: "Damaged", accepted: "Accepted", challan: "Challan", ordered: "Ordered",
    not_counted: "Not counted", clean: "Clean", asked: "Asked",
    speak: "Hold or tap to speak", listening: "Listening…",
    round_btn: "Say the delivery: 10 seconds", round_live: "Listening… {n} s left. Tap to stop.", round_done: "Round over: {n} heard.",
    round_help: "Say each item and its count, then pause. Everything heard in 10 seconds is saved or questioned.", type_instead: "Type instead",
    type_ph: 'e.g. "cement 98 bag, do phate hue"', send: "Send", heard: "Heard",
    samples: "Or tap a typed sample line:",
    trade_kirana: "Kirana store", trade_hardware: "Hardware and plumbing", trade_building: "Building materials",
    trade_general: "General goods", sign_inward: "Stock coming in", form_trade: "Type of shop", trade_auto: "Detect from the items",
    finish: "Finish", say_done: 'Say "ho gaya" to finish.',
    all_counted: "Everything is counted. Press Finish.",
    offline: "No connection. Lines wait here and are sent when you are back online.",
    queued: "Saved on this phone. It will send when you are online.",
    waiting: "{n} waiting to send",
    sent_queue: "Sent.",
    no_speech_api: "This browser cannot listen. Type each line, or use Chrome on Android.",
    insecure: "Voice needs a secure page (https or localhost).",
    mic_denied: "Microphone is blocked. Allow it in the browser, or type instead.",
    nothing_heard: "Nothing heard. Try again, closer to the phone.",
    speech_net: "Voice needs the internet. Type this line instead.",
    keypad_title: "Enter the number", done: "Done", cancel: "Cancel",
    q_which_item: "Which item did you mean?",
    q_already: "{label} is already counted.", o_fix_count: "Correct the count", o_leave: "Leave it",
    q_reading: "I heard it more than one way. Which is right?",
    q_unreadable: "{label}: how many {unit}? The count was not clear.",
    q_unit: "{label}: you said {said}, but the challan counts in {unit}. How many {unit}?",
    q_damage_count: "{label}: some are damaged. How many?",
    q_among: "{damaged} {unit} damaged. Are they among the {counted} you counted, or extra?",
    o_among: "Among the {counted}", o_extra: "Extra ({counted} + {damaged})",
    q_count: "{label}: the challan says {challan} {unit}. You counted {counted}. Is that right?",
    o_yes_n: "Yes, {n}", o_again: "Count again",
    q_part: "{label}: ordered {ordered}, but the challan lists {challan}. Is this a part shipment you agreed to, or is the supplier short?",
    o_part: "Part shipment, balance to follow", o_short: "Supplier is short",
    q_value: "{label}: {counted} {unit}, worth ₹{value}. Confirm this costly line?",
    uncounted_q: "{n} items were never counted: {names}. Mark them as not delivered?",
    o_mark_missing: "Mark not delivered and finish", o_keep_counting: "Keep counting",
    count_hint: "Counted", damaged_hint: "How many damaged? 0 if none.",
    reason_recount: "recounted by storekeeper", saved_fix: "Corrected.",
    learned: "Remembered that word for next time.",
    stamp_received: "RECEIVED", stamp_hi: "प्राप्त",
    receipt: "Receipt note", problems: "Problems found", all_ok: "Nothing wrong. Everything accepted.",
    kind_shortage: "Short", kind_excess: "Excess", kind_damage: "Damaged", kind_part_shipment: "Part shipment",
    due_by: "Payment due by {date}", due_nd: "Payment date: not determined",
    due_note: "Shown only for eligible small suppliers. Information, not legal advice.",
    objection: "Objection draft (not sent)", objection_why: "Why? For example: 5 bags short",
    draft_btn: "Write draft", sent_by_person: "A person must send this. The app never sends it.",
    share: "Share on WhatsApp", csv: "Download CSV", print: "Print", new_receipt: "New receipt",
    check_code: "Check code", chain_ok: "Record unchanged since it was saved",
    chain_bad: "This record has been altered",
    by: "Received by", vehicle: "Vehicle", delivered: "Delivered",
    numbers: "Numbers", numbers_title: "How it is doing",
    m_receipts: "Receipts finished", m_lines: "Lines saved", m_clean: "Saved without a question",
    m_questions: "Questions asked", m_qpr: "Questions per receipt", m_fixed: "Clean lines later corrected",
    m_ms_clean: "Average time, clean line", m_ms_asked: "Average time, asked line", m_none: "none yet",
    m_note: "Times include speaking. A clean line that was later corrected is the closest real sign of a wrong value saved without a question.",
    lang: "Language", blind: "Hide the challan quantity until counted",
    blind_help: "Counting first gives a real count, not a nod to the number on the paper.",
    speech_lang: "Speech language", read_aloud: "Read questions aloud", your_name: "Your name",
    your_name_help: "Saved with every change you make.",
    form_supplier: "Supplier", form_add_supplier: "Add a supplier", form_challan_no: "Challan number",
    form_date: "Delivery date", form_po: "Order number (optional)", form_vehicle: "Vehicle number (optional)",
    form_items: "Items", form_add_item: "Add item", form_item: "Item", form_unit: "Unit",
    form_ordered: "Ordered", form_in_challan: "On challan", form_price: "Price each (₹)",
    form_save: "Save delivery", form_remove: "Remove",
    sup_name: "Name", sup_size: "Size", sup_type: "Type", sup_udyam: "Udyam number (optional)",
    sup_reg: "Registered on (optional)", sup_save: "Save supplier",
    size_micro: "Micro", size_small: "Small", size_medium: "Medium", size_unknown: "Not known",
    type_manufacturer: "Manufacturer", type_service: "Service", type_trader_retail: "Retail trader",
    type_trader_wholesale: "Wholesale trader", type_unknown: "Not known",
    csv_help: "One row per item. Required columns: supplier, challan_no, delivery_date, item, unit, ordered_qty, challan_qty. Optional: unit_price, po_no, vehicle_no, trade (kirana, hardware, building or general).",
    csv_template: "Download a template", csv_pick: "Choose a CSV file", csv_done: "Imported {n} delivery.",
    csv_done_n: "Imported {n} deliveries.", error: "Something went wrong", retry: "Try again",
    login_title: "Enter the PIN", login_help: "This site is protected. Ask the owner for the PIN.",
    login_btn: "Open", login_wrong: "That PIN is not right.", logout: "Lock",
    q_all: "{label}: you counted {counted} {unit}. Is that right?",
    confirm_all: "Confirm every count", confirm_all_help: "Slower, but each number is read back once more before it is saved.",
    learned_title: "Words I learned", learned_help: "Taught by a tap on a question. Remove one if it is wrong.",
    verify_line: "Check this record", verify_title: "Check a receipt",
    verify_help: "Enter the check code printed on the receipt note you were sent.",
    verify_btn: "Check", verify_none: "No sealed record has that code. Check it and try again.",
    verify_found: "A sealed record exists.", verify_intact: "It is unchanged since it was sealed.",
    verify_altered: "It has been altered since it was sealed.", verify_code: "Check code",
  },
  hi: {
    tagline: "जो माल आया वो बोलिए। हम सिर्फ़ शक वाली बात पूछेंगे।",
    deliveries: "डिलीवरी", loading: "खुल रहा है…", none_yet: "अभी कोई डिलीवरी नहीं। नई जोड़ें या CSV लाएँ।",
    new_delivery: "नई डिलीवरी", import_csv: "CSV से लाएँ", back: "पीछे", settings: "सेटिंग",
    status_new: "शुरू नहीं हुआ", status_open: "जारी है", status_final: "प्राप्त",
    lines_n: "{n} सामान",
    start: "माल लेना शुरू करें", resume: "जारी रखें", view: "रसीद देखें",
    counted: "गिना", damaged: "खराब", accepted: "मंज़ूर", challan: "चालान", ordered: "ऑर्डर",
    not_counted: "गिना नहीं", clean: "सीधा", asked: "पूछा",
    speak: "बोलने के लिए दबाएँ", listening: "सुन रहा हूँ…",
    round_btn: "पूरा माल बोलें: 10 सेकंड", round_live: "सुन रहा हूँ… {n} सेकंड बाकी। रोकने के लिए दबाएँ।", round_done: "राउंड पूरा: {n} सुना।",
    round_help: "हर माल और उसकी गिनती बोलें, फिर रुकें। 10 सेकंड में जो सुना, वह सेव होगा या उसपर सवाल पूछा जाएगा।", type_instead: "लिखकर बताएँ",
    type_ph: 'जैसे "cement 98 bag, do phate hue"', send: "भेजें", heard: "सुना",
    samples: "या लिखी हुई नमूना लाइन दबाएँ:",
    trade_kirana: "किराना दुकान", trade_hardware: "हार्डवेयर और प्लंबिंग", trade_building: "निर्माण सामग्री",
    trade_general: "सामान्य माल", sign_inward: "माल आ रहा है", form_trade: "दुकान का प्रकार", trade_auto: "सामान से पहचानें",
    finish: "पूरा करें", say_done: '"हो गया" बोलकर पूरा करें।',
    all_counted: "सब गिना जा चुका है। पूरा करें दबाएँ।",
    offline: "नेट नहीं है। लाइनें यहीं रुकेंगी और नेट आते ही चली जाएँगी।",
    queued: "फ़ोन में सुरक्षित है। नेट आते ही जाएगा।",
    waiting: "{n} भेजने को रुकी हैं", sent_queue: "भेज दिया।",
    no_speech_api: "यह ब्राउज़र सुन नहीं सकता। लिखकर बताएँ, या Android पर Chrome चलाएँ।",
    insecure: "आवाज़ के लिए सुरक्षित पेज चाहिए (https या localhost)।",
    mic_denied: "माइक बंद है। ब्राउज़र में चालू करें, या लिखकर बताएँ।",
    nothing_heard: "कुछ सुनाई नहीं दिया। फ़ोन के पास बोलकर फिर देखें।",
    speech_net: "आवाज़ के लिए इंटरनेट चाहिए। यह लाइन लिखकर भेजें।",
    keypad_title: "संख्या डालें", done: "ठीक है", cancel: "रहने दें",
    q_which_item: "कौन सा सामान?",
    q_already: "{label} पहले ही गिना जा चुका है।", o_fix_count: "गिनती सुधारें", o_leave: "रहने दें",
    q_reading: "मैंने अलग-अलग तरह से सुना। कौन सा सही है?",
    q_unreadable: "{label}: कितने {unit}? गिनती समझ नहीं आई।",
    q_unit: "{label}: आपने {said} कहा, पर चालान {unit} में है। कितने {unit}?",
    q_damage_count: "{label}: कुछ खराब हैं। कितने?",
    q_among: "{damaged} {unit} खराब। ये गिने हुए {counted} में से हैं या अलग से?",
    o_among: "{counted} में से", o_extra: "अलग से ({counted} + {damaged})",
    q_count: "{label}: चालान में {challan} {unit} हैं। आपने {counted} गिने। सही है?",
    o_yes_n: "हाँ, {n}", o_again: "फिर गिनें",
    q_part: "{label}: ऑर्डर {ordered}, चालान में {challan}। क्या यह तय की हुई किस्त है, या सप्लायर ने कम भेजा?",
    o_part: "किस्त है, बाकी बाद में आएगा", o_short: "सप्लायर ने कम भेजा",
    q_value: "{label}: {counted} {unit}, कीमत ₹{value}। इस महँगी लाइन की पुष्टि करें?",
    uncounted_q: "{n} सामान गिना नहीं गया: {names}। इन्हें “नहीं आया” मान लें?",
    o_mark_missing: "नहीं आया मानकर पूरा करें", o_keep_counting: "गिनती जारी रखें",
    count_hint: "गिना", damaged_hint: "कितने खराब? नहीं तो 0।",
    reason_recount: "दोबारा गिनकर सुधारा", saved_fix: "सुधार दिया।",
    learned: "यह शब्द अगली बार के लिए याद रखा।",
    receipt: "रसीद", problems: "मिली गड़बड़ियाँ", all_ok: "सब ठीक है। पूरा माल मंज़ूर।",
    kind_shortage: "कम", kind_excess: "ज़्यादा", kind_damage: "खराब", kind_part_shipment: "किस्त",
    due_by: "भुगतान की तारीख़ {date}", due_nd: "भुगतान की तारीख़: तय नहीं",
    due_note: "सिर्फ़ योग्य छोटे सप्लायर के लिए। जानकारी है, कानूनी सलाह नहीं।",
    objection: "आपत्ति का मसौदा (भेजा नहीं गया)", objection_why: "कारण? जैसे: 5 बोरी कम",
    draft_btn: "मसौदा बनाएँ", sent_by_person: "इसे कोई व्यक्ति ही भेजेगा। ऐप खुद नहीं भेजता।",
    share: "WhatsApp पर भेजें", csv: "CSV डाउनलोड", print: "प्रिंट", new_receipt: "नई रसीद",
    check_code: "जाँच कोड", chain_ok: "सेव होने के बाद रिकॉर्ड में कोई बदलाव नहीं",
    chain_bad: "इस रिकॉर्ड में बदलाव हुआ है",
    by: "माल लेने वाले", vehicle: "गाड़ी", delivered: "पहुँचा",
    numbers: "आँकड़े", numbers_title: "कैसा चल रहा है",
    m_receipts: "पूरी हुई रसीदें", m_lines: "सेव की गई लाइनें", m_clean: "बिना सवाल के सेव",
    m_questions: "पूछे गए सवाल", m_qpr: "हर रसीद पर सवाल", m_fixed: "सीधी लाइनें जो बाद में सुधारी गईं",
    m_ms_clean: "औसत समय, सीधी लाइन", m_ms_asked: "औसत समय, पूछी गई लाइन", m_none: "अभी नहीं",
    m_note: "समय में बोलने का वक़्त भी शामिल है। बाद में सुधारी गई सीधी लाइन, गलत मान बिना सवाल सेव होने का सबसे असली संकेत है।",
    lang: "भाषा", blind: "गिनने तक चालान की संख्या छिपाएँ",
    blind_help: "पहले गिनने से असली गिनती मिलती है, कागज़ की संख्या पर हाँ नहीं।",
    speech_lang: "बोलने की भाषा", read_aloud: "सवाल बोलकर सुनाएँ", your_name: "आपका नाम",
    your_name_help: "आपके हर बदलाव के साथ सेव होता है।",
    form_supplier: "सप्लायर", form_add_supplier: "सप्लायर जोड़ें", form_challan_no: "चालान नंबर",
    form_date: "डिलीवरी की तारीख़", form_po: "ऑर्डर नंबर (ज़रूरी नहीं)", form_vehicle: "गाड़ी नंबर (ज़रूरी नहीं)",
    form_items: "सामान", form_add_item: "सामान जोड़ें", form_item: "सामान", form_unit: "इकाई",
    form_ordered: "ऑर्डर", form_in_challan: "चालान में", form_price: "भाव (₹)",
    form_save: "डिलीवरी सेव करें", form_remove: "हटाएँ",
    sup_name: "नाम", sup_size: "आकार", sup_type: "प्रकार", sup_udyam: "उद्यम नंबर (ज़रूरी नहीं)",
    sup_reg: "पंजीकरण की तारीख़ (ज़रूरी नहीं)", sup_save: "सप्लायर सेव करें",
    size_micro: "सूक्ष्म", size_small: "छोटा", size_medium: "मध्यम", size_unknown: "पता नहीं",
    type_manufacturer: "निर्माता", type_service: "सेवा", type_trader_retail: "खुदरा व्यापारी",
    type_trader_wholesale: "थोक व्यापारी", type_unknown: "पता नहीं",
    csv_template: "टेम्पलेट डाउनलोड करें", csv_pick: "CSV फ़ाइल चुनें",
    error: "कुछ गड़बड़ हुई", retry: "फिर कोशिश करें",
    login_title: "पिन डालें", login_help: "यह साइट सुरक्षित है। पिन मालिक से पूछें।",
    login_btn: "खोलें", login_wrong: "पिन सही नहीं है।", logout: "बंद करें",
    q_all: "{label}: आपने {counted} {unit} गिने। सही है?",
    confirm_all: "हर गिनती की पुष्टि करें", confirm_all_help: "धीमा है, पर हर संख्या सेव होने से पहले एक बार और दोहराई जाती है।",
    learned_title: "सीखे हुए शब्द", learned_help: "सवाल पर दबाने से सिखाए गए। गलत हो तो हटा दें।",
    verify_line: "इस रिकॉर्ड को जाँचें", verify_title: "रसीद जाँचें",
    verify_help: "आपको भेजे गए नोट पर छपा जाँच कोड डालें।",
    verify_btn: "जाँचें", verify_none: "इस कोड का कोई सील रिकॉर्ड नहीं मिला। कोड देखकर फिर कोशिश करें।",
    verify_found: "सील किया हुआ रिकॉर्ड मौजूद है।", verify_intact: "सील होने के बाद कोई बदलाव नहीं हुआ।",
    verify_altered: "सील होने के बाद इसमें बदलाव हुआ है।", verify_code: "जाँच कोड",
  },
};

const I18n = {
  lang: "en",
  detect() {
    const saved = store.get("lang", null);
    if (saved === "hi" || saved === "en") return saved;
    return (navigator.language || "en").toLowerCase().startsWith("hi") ? "hi" : "en";
  },
  set(lang) {
    this.lang = lang;
    store.set("lang", lang);
    document.documentElement.lang = lang === "hi" ? "hi" : "en";
  },
};

// Missing Hindi strings fall back to English, never to a blank.
function t(key, vars) {
  let s = (STR[I18n.lang] && STR[I18n.lang][key]) || STR.en[key] || key;
  if (vars) for (const [k, v] of Object.entries(vars)) s = s.split("{" + k + "}").join(v);
  return s;
}
