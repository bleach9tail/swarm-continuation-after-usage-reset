// Saves every game file on the device. A new version downloads quietly and is used the next time the app opens.
const V = 'sunny-__VERSION__', FILES = __FILES__;
self.addEventListener('install', e => e.waitUntil((async () => {
  const c = await caches.open(V), all = await self.clients.matchAll({ includeUncontrolled: true }), say = m => all.forEach(k => k.postMessage(m)); let n = 0; const q = [...FILES];
  await Promise.all([0, 1, 2, 3].map(async () => { while (q.length) { const f = q.shift(), r = await fetch(f, { cache: 'reload' }); if (!r.ok) throw Error(f); await c.put(f, r); say({ n: ++n, of: FILES.length }); } })); say({ ok: 1 });
})()));
self.addEventListener('activate', e => e.waitUntil((async () => { for (const k of await caches.keys()) if (k.startsWith('sunny-') && k !== V) await caches.delete(k); await self.clients.claim(); })()));
self.addEventListener('fetch', e => { if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return; e.respondWith((async () => (await (await caches.open(V)).match(e.request.mode === 'navigate' ? './' : e.request, { ignoreSearch: true })) || fetch(e.request))()); });
