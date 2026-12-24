const C = 'mylove-store-v3';
const IMG_CACHE = C + '-img';
const PRECACHE = ['./', 'index.html', 'assets/app.js', 'assets/icon-styles.js', 'assets/styles.css',
  'assets/reviews.js', 'data/catalog.json', 'data/categories.json'];
const MAX_IMG = 120; // 图片缓存限量，超出删最旧
self.addEventListener('install', (e) => {
  // precache 绕过 HTTP 缓存（Pages 给 index 设 max-age=600，走缓存会装到旧版）
  e.waitUntil(caches.open(C)
    .then((c) => c.addAll(PRECACHE.map((u) => new Request(u, { cache: 'reload' }))))
    .then(() => self.skipWaiting()));
});
self.addEventListener('activate', (e) => {
  e.waitUntil((async () => {
    const ks = await caches.keys();
    const hadOld = ks.some((k) => k.startsWith('mylove-store-') && k !== C && k !== IMG_CACHE);
    await Promise.all(ks.filter((k) => k !== C && k !== IMG_CACHE).map((k) => caches.delete(k)));
    await self.clients.claim();
    const cs = await self.clients.matchAll({ type: 'window' });
    cs.forEach((c) => c.postMessage({ type: 'sw-updated' }));
    // 有旧版缓存说明是更新（非首次安装）：直接把打开的页面导航到新版，
    // 旧页面里的旧代码不用手动刷新也能换新；新 SW 只 activate 一次，不会循环
    if (hadOld) await Promise.all(cs.map((c) => c.navigate(c.url).catch(() => {})));
  })());
});
async function trimCache(name, max) {
  const cache = await caches.open(name);
  const keys = await cache.keys();
  for (let i = 0; i < keys.length - max; i++) await cache.delete(keys[i]);
}
self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return; // 只代理 GET
  const url = new URL(req.url);
  if (url.origin !== location.origin) return; // 跨域不拦截（头像等直连，opaque 不进缓存）
  // 大索引/分片不落盘：按需拉取，浏览器 HTTP 缓存足够
  if (/data\/(search-index|catalog-full)\.json$/.test(url.pathname) ||
      url.pathname.includes('/data/shards/')) return;
  if (req.destination === 'image') { // 同源图片缓存优先 + 限量清理
    e.respondWith(caches.open(IMG_CACHE).then(async (cache) => {
      const hit = await cache.match(req);
      if (hit) return hit;
      const r = await fetch(req);
      if (r.ok) { cache.put(req, r.clone()).then(() => trimCache(IMG_CACHE, MAX_IMG)); }
      return r;
    }));
    return;
  }
  // 数据文件 stale-while-revalidate：先给缓存，后台更新
  if (url.pathname.includes('/data/')) {
    e.respondWith(caches.open(C).then(async (cache) => {
      const hit = await cache.match(req);
      const net = fetch(req).then((r) => {
        if (r.ok) cache.put(req, r.clone());
        return r;
      }).catch(() => hit);
      return hit || net;
    }));
    return;
  }
  // 页面与静态资源 network-first 且绕过 HTTP 缓存（否则 10 分钟内拿到旧 index/旧样式），失败回缓存
  e.respondWith(fetch(req, { cache: 'no-cache' }).then((r) => {
    if (r.ok) { const x = r.clone(); caches.open(C).then((c) => c.put(req, x)); }
    return r;
  }).catch(() => caches.match(req)));
});
