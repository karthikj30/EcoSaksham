/**
 * EcoSaksham Service Worker
 * Caches static assets for offline support (PWA)
 */

const CACHE_NAME    = 'ecosaksham-v1';
const OFFLINE_URL   = '/login';

const STATIC_ASSETS = [
  '/',
  '/login',
  '/dashboard',
  '/static/css/style.css',
  '/static/js/script.js',
  '/static/manifest.json',
  'https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css',
  'https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css',
  'https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js',
  'https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js',
];

// ── Install ──
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      return cache.addAll(STATIC_ASSETS).catch(() => {});
    })
  );
  self.skipWaiting();
});

// ── Activate ──
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys.filter(k => k !== CACHE_NAME).map(k => caches.delete(k))
      )
    )
  );
  self.clients.claim();
});

// ── Fetch — Network First, Cache Fallback ──
self.addEventListener('fetch', (event) => {
  // Skip non-GET or cross-origin upload requests
  if (event.request.method !== 'GET') return;
  if (event.request.url.includes('/uploads/')) return;

  event.respondWith(
    fetch(event.request)
      .then((response) => {
        // Cache a copy
        if (response && response.status === 200 && response.type !== 'opaque') {
          const clone = response.clone();
          caches.open(CACHE_NAME).then(cache => cache.put(event.request, clone));
        }
        return response;
      })
      .catch(() => {
        return caches.match(event.request).then(cached => {
          return cached || caches.match(OFFLINE_URL);
        });
      })
  );
});

// ── Push Notifications ──
self.addEventListener('push', (event) => {
  const data = event.data ? event.data.json() : { title: 'EcoSaksham', body: 'New update!' };
  event.waitUntil(
    self.registration.showNotification(data.title || 'EcoSaksham', {
      body: data.body || 'You have a new notification.',
      icon: '/static/icons/icon-192.png',
      badge: '/static/icons/icon-72.png',
      tag: 'ecosaksham-notif',
      renotify: true,
      data: { url: data.url || '/' }
    })
  );
});

self.addEventListener('notificationclick', (event) => {
  event.notification.close();
  event.waitUntil(
    clients.openWindow(event.notification.data.url || '/')
  );
});
