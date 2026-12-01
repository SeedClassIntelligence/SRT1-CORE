const SRT1_SHELL_CACHE = 'srt1-guided-shell-v1';
const SHELL_FILES = [
  '/experience.html',
  '/manifest.json',
  '/pwa-install.js'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(SRT1_SHELL_CACHE)
      .then(cache => cache.addAll(SHELL_FILES))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(key => key !== SRT1_SHELL_CACHE).map(key => caches.delete(key))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  const requestUrl = new URL(event.request.url);
  if (event.request.method !== 'GET' || requestUrl.origin !== self.location.origin) return;

  // Repository state and governed actions must always come from the live local engine.
  if (requestUrl.pathname.startsWith('/api/') || requestUrl.pathname === '/dashboard-summary') {
    event.respondWith(fetch(event.request));
    return;
  }

  if (event.request.mode === 'navigate') {
    event.respondWith(
      fetch(event.request)
        .then(response => {
          const copy = response.clone();
          caches.open(SRT1_SHELL_CACHE).then(cache => cache.put(event.request, copy));
          return response;
        })
        .catch(() => caches.match(event.request).then(match => match || caches.match('/experience.html')))
    );
    return;
  }

  event.respondWith(
    caches.match(event.request).then(match => match || fetch(event.request))
  );
});
