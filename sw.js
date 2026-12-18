const FILES=["ARPHICPL.TXT","CCMatrix-LICENSE.txt","CCMatrix-README.txt","COPYING","Inter-OFL.txt","Inter.ttf","LGPL","TED2020-LICENSE.txt","TED2020-README.txt","Tatoeba-LICENSE.txt","Tatoeba-README.txt","ThirdParty.txt","app.webmanifest","book2.json","books17.json","course.gz","icon-180.png","icon-192.png","icon-512.png","import-example.json","index-CZH-tddp.css","index-h1D0BUXg.js","index.html","sql-wasm-Bu87Kycj.wasm","sql-wasm-browser-Bfa2KYPB.js","yi.json"], VERSION="293b3bbb54cddee18d06bf1803e72c266f5e19abf5a8312568b58826cce68586";
const prefix = "cm:" + self.registration.scope + ":",
  cacheName = prefix + VERSION;
const abs = (file) => new URL(file, self.registration.scope).href;
const urls = new Set(FILES.map(abs));
self.addEventListener("install", (event) =>
  event.waitUntil(
    (async () => {
      const cache = await caches.open(cacheName);
      await cache.addAll(
        [...urls].map((url) => new Request(url, { cache: "reload" })),
      );
      await self.skipWaiting();
    })(),
  ),
);
// Activate only after a complete download. Open lessons keep their current UI until reloaded.
self.addEventListener("activate", (event) =>
  event.waitUntil(
    (async () => {
      for (const key of await caches.keys())
        if (key.startsWith(prefix) && key !== cacheName)
          await caches.delete(key);
      await self.clients.claim();
    })(),
  ),
);
self.addEventListener("fetch", (event) => {
  if (event.request.method !== "GET") return;
  const target =
    event.request.mode === "navigate" ? abs("index.html") : event.request.url;
  if (!urls.has(target)) return;
  event.respondWith(
    (async () => {
      const cache = await caches.open(cacheName);
      const hit = await cache.match(target);
      if (hit) return hit;
      const response = await fetch(target);
      if (response.ok) await cache.put(target, response.clone());
      return response;
    })(),
  );
});
