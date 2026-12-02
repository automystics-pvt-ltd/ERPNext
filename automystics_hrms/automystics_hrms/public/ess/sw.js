/* Minimal offline shell for ESS — network-first for API, cache-first for static assets. */
const CACHE = "automystics-ess-v1";
const PRECACHE = [
	"/ess",
	"/assets/automystics_hrms/ess/ess.css",
	"/assets/automystics_hrms/ess/ess.js",
	"/assets/automystics_hrms/images/automystics-logo.svg",
];

self.addEventListener("install", (event) => {
	event.waitUntil(caches.open(CACHE).then((c) => c.addAll(PRECACHE)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
	event.waitUntil(
		caches.keys().then((keys) =>
			Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))
		)
	);
	self.clients.claim();
});

self.addEventListener("fetch", (event) => {
	const url = new URL(event.request.url);
	if (event.request.method !== "GET") return;
	if (url.pathname.startsWith("/api/")) return;
	event.respondWith(
		fetch(event.request)
			.then((res) => {
				const copy = res.clone();
				caches.open(CACHE).then((c) => c.put(event.request, copy));
				return res;
			})
			.catch(() => caches.match(event.request))
	);
});
