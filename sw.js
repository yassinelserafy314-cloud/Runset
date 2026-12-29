// Runset service worker: shows push notifications and opens the right screen.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('push', e => {
  let d = {}; try { d = e.data ? e.data.json() : {} } catch (x) { d = { title: 'Runset', body: e.data && e.data.text() } }
  e.waitUntil(self.registration.showNotification(d.title || 'Runset', {
    body: d.body || '', tag: d.tag, renotify: !!d.tag, icon: 'icon-192.png', badge: 'icon-192.png', data: { url: d.url || './' }
  }));
});
self.addEventListener('notificationclick', e => {
  e.notification.close();
  const url = (e.notification.data && e.notification.data.url) || './';
  e.waitUntil((async () => {
    const all = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
    // an open Runset window just switches screens (no reload); only a different page is navigated to
    const want = new URL(url, self.registration.scope);
    for (const c of all) { if ('focus' in c) { await c.focus(); const cur = new URL(c.url);
      if (cur.origin === want.origin && cur.pathname === want.pathname) { c.postMessage({ rsNav: want.hash || '#today' }) }
      else if ('navigate' in c) { try { await c.navigate(want.href) } catch (x) {} } return } }
    if (self.clients.openWindow) await self.clients.openWindow(url);
  })());
});
