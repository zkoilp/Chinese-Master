const FILES=["ARPHICPL.TXT","CCMatrix-LICENSE.txt","CCMatrix-README.txt","COPYING","Inter-OFL.txt","Inter.ttf","LGPL","TED2020-LICENSE.txt","TED2020-README.txt","Tatoeba-LICENSE.txt","Tatoeba-README.txt","ThirdParty.txt","app.webmanifest","book2.json","books17.json","course.gz","icon-180.png","icon-192.png","icon-512.png","import-example.json","index-CsyzTpMR.css","index-DTbxfo6A.js","index.html","sql-wasm-Bu87Kycj.wasm","sql-wasm-browser-BmdGa4RR.js","yi.json"], VERSION="f78c8aec7db158a90259bc211b2ac1c94c7c06bb123b7bdc57351fd49214bcf1";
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
