const FILES=["ARPHICPL.TXT","CCMatrix-LICENSE.txt","CCMatrix-README.txt","COPYING","Inter-OFL.txt","Inter.ttf","LGPL","TED2020-LICENSE.txt","TED2020-README.txt","Tatoeba-LICENSE.txt","Tatoeba-README.txt","ThirdParty.txt","app.webmanifest","book2.json","course.gz","icon-180.png","icon-192.png","icon-512.png","import-example.json","index-CufPUP2w.css","index-Gt0wkq-B.js","index.html","sql-wasm-Bu87Kycj.wasm","sql-wasm-browser-Crn3SKY9.js","yi.json"], VERSION="77ea7649891dcbe6c7451d55d7787a5a892119e1e294ca7146349dd2bb2d54d9";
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
    })(),
  ),
);
// Wait for old clients to close before switching bundles.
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
