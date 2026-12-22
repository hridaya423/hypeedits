window.TESTS = {
 write: [{ id: "a", sc: "write", t0: 0, t1: 4, n: 2, a: { f: p => ({ ez: 9.35 * (1 - p), typed: p < .1 ? 6 : 1e6, wave: 1e5, flood: p > .9 ? 1 : 0, cursor: p < .1 ? 6 : null }) } }],
 circ: [{ id: "a", sc: "percep", t0: 0, t1: 1, n: 2, a: {} }, { id: "b", sc: "attend", t0: 1, t1: 2, n: 2, a: {} }, { id: "c", sc: "protein", t0: 2, t1: 3, n: 2, a: { f: p => ({ yaw: .5 * (1 - p), grow: p * 1.4 }) } }],
 talk: [{ id: "a", sc: "talk", t0: 0, t1: 1, n: 2, a: { f: p => ({ from: 0, to: 2, mix: p, eye: [0, 1.0, 1.75], fov: .85, wave: p * 1.6 }) } }, { id: "b", sc: "talk", t0: 1, t1: 2, n: 2, a: { f: p => ({ from: 4, to: 5, mix: p, eye: [.3, .34, .95], at: [0, -.02, .1], fov: .7, wave: 0 }) } }, { id: "c", sc: "talk", t0: 2, t1: 3, n: 2, a: { f: p => ({ from: 5, to: 6, mix: p, eye: [.01, 2.3, .01], fov: .92, wave: 0, aper: 2 }) } }],
 city: [{ id: "a", sc: "city", t0: 0, t1: 2, n: 2, a: { f: p => ({ eye: [0, 2.1, 6 + 40 * p], at: [0, 2.6, 40 + 40 * p], scan: 200 * p }) } }],
 iris: [{ id: "a", sc: "iris", t0: 0, t1: 2, n: 2, a: { f: p => ({ pup: .28 + .2 * p, rad: .62 + .5 * p }) } }],
 cell: [{ id: "a", sc: "cell", t0: 0, t1: 1, n: 2, a: { f: p => ({ level: 0, s: p, dist: 5.2, yaw: .5 + p * .5, pit: .25 }) } }, { id: "b", sc: "cell", t0: 1, t1: 2, n: 2, a: { f: p => ({ level: 2, s: p, dist: 6.4, yaw: .8 + p * .5, pit: .3 }) } }],
 colony: [{ id: "a", sc: "colony", t0: 0, t1: 1, n: 2, a: { f: p => ({ count: 64, birth: p, eye: [6, 5, 14], near: 12 }) } }, { id: "b", sc: "colony", t0: 1, t1: 2, n: 2, a: { f: p => ({ count: 8192, birth: p, eye: [20, 14, 46], near: 40, white: p }) } }],
};
if (new URLSearchParams(location.search).get("e") === "film") TESTS.film = G.film;

if (new URLSearchParams(location.search).get("e") === "fx") { const N = Object.keys(G.looks).concat(["split","slice","mos","streak","echo","rects","hole"]); const X = { split: { split: 26 }, slice: { slice: .5, split: 10 }, mos: { mos: 48 }, streak: { streak: 1, sy: .5 }, echo: { echo: .5 }, rects: { ...G.looks.heat, r0: [.1,.2,.35,.5], r1: [.6,.1,.2,.8] }, hole: { ...G.looks.red, rin: 380, outk: 1 } };
 G.fxl = N.map((n, i) => ({ t0: i * .1, t1: i * .1 + .1, fx: G.looks[n] || X[n] })); TESTS.fx = [{ id: "a", sc: new URLSearchParams(location.search).get("s") || "iris", t0: 0, t1: 9, n: 1, a: { f: p => ({ pup: .3, rad: .66, eye: [0, 2.1, 30], at: [0, 2.8, 70], scan: 200 }) } }]; console.log(N.join(" ")); }
