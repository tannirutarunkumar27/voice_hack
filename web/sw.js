/* Service worker: lets the app shell open without a connection.
   - The shell (page, styles, scripts) is network-first, so a deploy shows up at
     once, and falls back to the cached copy when offline.
   - /api is never cached: a stale receipt is worse than an error message. */
const CACHE = "maalcheck-shell-v4";
const SHELL = ["/", "/style.css", "/lib.js", "/speech.js", "/scene.js", "/app.js", "/manifest.webmanifest", "/icon.svg",
  "/img/skyline.svg", "/img/containers.svg", "/img/crates.svg", "/img/truck.svg", "/img/grain.svg",
  "/img/crate-marigold.svg", "/img/crate-peacock.svg", "/img/crate-vermilion.svg",
  "/img/kirana-far.svg", "/img/kirana-mid.svg", "/img/kirana-near.svg",
  "/img/hardware-far.svg", "/img/hardware-mid.svg", "/img/hardware-near.svg"];

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim()));
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  const url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== location.origin || url.pathname.startsWith("/api/")) return;
  event.respondWith(
    fetch(req)
      .then((res) => {
        if (res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); }
        return res;
      })
      .catch(() => caches.match(req).then((hit) => hit || caches.match("/"))));
});
