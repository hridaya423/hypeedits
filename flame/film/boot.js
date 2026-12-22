(() => {
  window.FILM = { canvas: G.gl.canvas, renderAt: G.renderAt, ready: false };
  const boot = (async () => { const got = await Promise.all([400, 500, 600, 700].map(w => document.fonts.load(`${w} 80px Figtree`))); if (got.some(q => !q.length)) throw new Error(window.LOADERR = "a font is missing"); if (G.init) await G.init(); window.FILM.ready = true; })();
  boot.catch(e => { console.log("BOOT", e.stack || e); });
  let queue = boot; const seek = t => (queue = queue.then(() => { if (window.LOADERR) throw new Error(window.LOADERR); return G.prep(t); }).then(() => G.renderAt(t)));
  window.addEventListener("hf-seek", e => { const p = seek(e.detail.time); if (e.detail.waitUntil) e.detail.waitUntil(p); });
  if (window.gsap) { window.__timelines = window.__timelines || {}; const tl = gsap.timeline({ paused: true }); tl.to({ f: 0 }, { f: 1, duration: G.DUR, ease: "none" }, 0); window.__timelines.main = tl; }
})();
