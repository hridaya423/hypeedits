(() => { const q = new URLSearchParams(location.search).get("e"); if (!G.edit.length) G.edit = (window.TESTS && window.TESTS[q]) || G.film;
  window.FILM = { canvas: G.gl.canvas, renderAt: G.renderAt, ready: false };
  const boot = (async () => { await Promise.all([600, 700, 800].map(w => document.fonts.load(`${w} 80px Figtree`)).concat(document.fonts.load("500 40px JetBrains")));
    const use = new Set(G.edit.flatMap(e => [e.sc, ...(e.uses || [])])); await Promise.all([...use].map(k => G.scenes[k] && G.scenes[k].init && G.scenes[k].init(G))); window.FILM.ready = true; })();
  boot.catch(e => { console.log("BOOT", e.stack || e); });
  let queue = boot; const seek = t => (queue = queue.then(() => G.prep(t)).then(() => G.renderAt(t)));
  window.addEventListener("hf-seek", e => { const p = seek(e.detail.time); if (e.detail.waitUntil) e.detail.waitUntil(p); });
  if (window.gsap) { window.__timelines = window.__timelines || {}; const tl = gsap.timeline({ paused: true }); tl.to({ f: 0 }, { f: 1, duration: G.DUR, ease: "none" }, 0); window.__timelines.main = tl; }
})();
