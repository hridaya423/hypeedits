(() => { const { gl, texFrom } = G;
const cache = new Map(), pend = new Map();
G.black = texFrom(Object.assign(document.createElement("canvas"), { width: 2, height: 2 }));
G.load = u => { const srgb = !/\/(fire|sun)\//.test(u); if (cache.has(u)) { const v = cache.get(u); cache.delete(u); cache.set(u, v); return Promise.resolve(); } if (pend.has(u)) return pend.get(u); const p = (async () => { const r = await fetch(u); if (!r.ok) throw new Error("404 " + u); const b = await createImageBitmap(await r.blob(), { colorSpaceConversion: "none" }); cache.set(u, texFrom(b, { srgb, mip: srgb })); b.close(); pend.delete(u); for (const k of cache.keys()) { if (cache.size <= 40) break; gl.deleteTexture(cache.get(k).tex); cache.delete(k); } })().catch(e => { pend.delete(u); console.log("LOAD", e.message); }); pend.set(u, p); return p; };
G.cached = u => cache.get(u);
G.feet = {}; const url = (id, k) => `assets/foot/${id}/${String(k).padStart(4, "0")}.jpg`;
/** Footage frame for local time t: { id, rate, from, hold }. */
G.footUrl = (a, t) => { const F = G.feet[a.id] || { n: 1, fps: 30 }, k = (a.from || 1) + Math.floor(Math.max(0, t) * F.fps * (a.rate || 1) + 1e-3); return url(a.id, Math.max(1, Math.min(F.n, k))); };
G.prep = async T => { const f = Math.floor(Math.max(0, T) * 60 + 1e-4) / 60; const u = new Set(); if (G.need) for (const d of [.05, .5, .95]) G.need(f + d / 60).forEach(x => u.add(x)); await Promise.all([...u].map(G.load)); };
})();
