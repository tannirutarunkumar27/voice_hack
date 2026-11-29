"use strict";
/* Motion for the dock scene and the slips. It only sets CSS variables (--sy, --px,
   --rx, --ry), which a strict Content-Security-Policy allows, and it does nothing
   at all when the person asked for reduced motion.

   Phones get a gentle scroll parallax. Mouse users also get layers that follow the
   pointer and slips that tilt a few degrees toward it. */
(function () {
  const root = document.documentElement;
  const conn = navigator.connection;
  if (conn && conn.saveData) root.classList.add("lite");          // data saver: drop the heavy layers
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  let sy = 0, px = 0, queued = false;
  function paint() {
    root.style.setProperty("--sy", String(sy));
    root.style.setProperty("--px", px.toFixed(3));
    queued = false;
  }
  function queue() { if (!queued) { queued = true; requestAnimationFrame(paint); } }

  window.addEventListener("scroll", () => { sy = Math.min(window.scrollY, 1200); queue(); }, { passive: true });

  const fine = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  if (!fine) return;

  let tilted = null;
  const MAX = 3;                                                  // degrees
  function reset(el) { el.style.setProperty("--rx", "0deg"); el.style.setProperty("--ry", "0deg"); }
  window.addEventListener("pointermove", (e) => {
    px = e.clientX / window.innerWidth - 0.5;
    queue();
    const el = e.target.closest ? e.target.closest(".tilt") : null;
    if (tilted && tilted !== el) { reset(tilted); tilted = null; }
    if (!el) return;
    const r = el.getBoundingClientRect();
    const x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
    el.style.setProperty("--ry", (x * MAX * 2).toFixed(2) + "deg");
    el.style.setProperty("--rx", (-y * MAX * 2).toFixed(2) + "deg");
    tilted = el;
  }, { passive: true });
})();
