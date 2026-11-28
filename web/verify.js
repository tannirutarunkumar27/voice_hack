"use strict";
/* The other side's page: paste the check code from a receipt note and see whether
   a sealed record with that code exists and is unchanged. No login, no quantities,
   no names: it answers one question. */
(function () {
  I18n.set(I18n.detect());
  document.title = t("verify_title");
  $("vt").textContent = t("verify_title");

  const out = h("div", { class: "stack", "aria-live": "polite" });
  const code = h("input", { class: "input", id: "code", maxlength: "64", autocomplete: "off",
    autocapitalize: "off", spellcheck: "false", "aria-label": t("verify_code") });
  code.value = new URLSearchParams(location.search).get("c") || "";

  async function check() {
    const c = code.value.trim();
    if (!c) return;
    out.replaceChildren(h("p", { class: "muted" }, t("loading")));
    let r;
    try { r = await api("/api/verify/" + encodeURIComponent(c)); }
    catch (e) { out.replaceChildren(h("p", { class: "errlist", role: "alert" }, t("error"))); return; }
    if (!r.found) { out.replaceChildren(h("p", { class: "errlist", role: "alert" }, t("verify_none"))); return; }
    out.replaceChildren(
      h("p", {}, h("b", {}, r.grn_no), `  ${t("challan")} ${r.challan_no}`),
      h("p", { class: "muted" }, `${t("delivered")} ${r.delivery_date}`),
      h("p", {}, t("verify_found")),
      h("p", { class: r.intact ? "" : "errlist", role: r.intact ? null : "alert" },
        r.intact ? t("verify_intact") : t("verify_altered")));
  }

  $("app").replaceChildren(h("form", { class: "slip form", onsubmit: (e) => { e.preventDefault(); check(); } },
    h("h2", {}, t("verify_title")), h("p", { class: "muted" }, t("verify_help")),
    h("div", { class: "field" }, h("label", { for: "code" }, t("verify_code")), code),
    h("button", { class: "btn block", type: "submit" }, t("verify_btn")), out));
  if (code.value) check();
})();
