G.fireStep = +(new URLSearchParams(location.search).get("step") || 1); G.sunStep = +(new URLSearchParams(location.search).get("sun") || 1); G.sunFirst = 3000;
(() => { const { M, W, H } = G, { bar, P } = G.path, D = bar(11), k = M.prog, dec = (t, a, r) => t < a ? 0 : Math.exp(-(t - a) * r); G.bar = bar;
G.DUR = P.end + .3385;
G.build = { y0: .40, die: 16.133, out: 16.42, draw: 18.95, strike: { a: .10, b: .40 }, li: E => .50 * E ** .6,
  lines: [ { t: 0, L: "", R: "" }, { t: .42, L: "summoning", R: "the demon", src: "Elon Musk on AI, 2014" }, { t: bar(2) + .40, L: "too dangerous", R: "to release", src: "The Guardian on GPT-2, 2019" },
    { t: bar(4) + .45, L: "shut it", R: "all down", src: "TIME, 2023" }, { t: bar(6) + .5, L: "if anyone\nbuilds it,", R: "everyone\ndies", src: "Yudkowsky and Soares, 2025" }, { t: 16.5, L: "", R: "" } ],
  ember: t => t < 15.6 ? 0 : k(t, 15.6, 16.4) * (.22 + .95 * dec(t, 16.4, 1.1)) * (t < D - .13 ? 1 : 0) * (1 + .16 * Math.sin(t * 9.1) * Math.sin(t * 5.3)) + (t < 18.95 || t >= D - .13 ? 0 : 3.6 * M.smooth(k(t, 18.95, D - .16)) ** 1.6),
  smoke: t => k(t, 16.3, 17.0) * (.55 + 1.2 * k(t, 19.2, D - .2)) * (t < D - .13 ? 1 : 0),
  sparks: [ { t: .10, follow: 1, n: 260, span: .30, v: 1.5, spread: 2.2, dir: [1, .35], grav: 2.2, drag: 5, life: .30, w: .0009, k: 60, seed: 3 }, { t: .38, y: 0, n: 220, v: 1.1, spread: 6.28, grav: 1.2, drag: 4.5, life: .55, w: .0009, k: 46, seed: 5, rise: .1 },
    ...[[bar(2) + .62, 40, .5], [bar(4) + .68, 90, .75], [bar(6) + .74, 190, 1.0]].map(([t, n, v], i) => ({ t, y: .05, n, span: .5, v, spread: 1.5, dir: [.35, 1], grav: -.10, drag: 2.2, life: 1.3, w: .0009, k: 26, seed: 11 + i, rise: .22, wob: .012, area: [.05, .03] })) ] };

/* what they'd have blown out: [shape, first bar, setup, verdict, verdict beat, brightness, tall zoom, layer extras] */
const H0 = bar(12.25), BT = bar(.25), WINS = [
  ["scroll", 13, "burned in 79 AD.", "read again.", 2, 1.5, .375],
  ["voice", 14, "18 years silent.", "her voice, again.", 1, 1.4, .60],
  ["walker", 15, "paralysed.", "walking.", 1, 1.35, .86, { z: .93, off: [0, .02] }],
  ["ribbon", 16, "29% more", "cancers found.", 1, 1.25, .77, { z: .87, off: [0, .045] }],
  ["protein", 16.5, "260 million", "protein shapes.", 1, 2.7, .72, { from: 14, rate: 1.25, off: [0, .02] }],
  ["helix", 17, "a gene editor.", "designed by AI.", 1, 1.5, .62],
  ["pill", 17.5, "an AI-found drug.", "phase 3.", 1, 1.35, .70, { z: .9, off: [0, .03] }],
  ["storm", 18, "a hurricane.", "seen 5 days early.", 1, 1.6, .66],
  ["hole", 18.5, "a black hole.", "twice as sharp.", 1, 1.6, .84],
  ["whale", 19, "whale clicks.", "an alphabet.", 1, 1.35, .47],
  ["rover", 19.5, "a drive on Mars.", "planned by AI.", 1, 1.4, .56],
  ["runner", 20, "a half marathon.", "won by a robot.", 1, 1.35, .86, { z: .93, off: [0, .02] }],
  ["plasma", 20.5, "plasma.", "held by AI.", 1, 1, 1],
  ["go", 21, "move 37.", "1 in 10,000.", 1, 1.5, .72, { z: .96, off: [0, .02] }],
  ["maths", 21.5, "Erdős, 80 years.", "broken.", 2, 1.8, .60, { z: .9, off: [0, .045], red: 1.1, gam: 1.25 }],
  ["zeta", 22.5, "Riemann, 167 years.", "proved.", 2, 1.45, .58],
  ["twist", 23.5, "Navier–Stokes.", "claimed.", 1, 1.6, .82, { z: .92, off: [0, .03] }],
  ["pnp", 24, "P vs NP.", "next?", 1, 1.0, .48] ].map(([id, b, a, v, vb, g, tz, x], i, all) => ({ id, a, v, g, tz, x: x || {}, i, t0: bar(b), t1: bar(all[i + 1]?.[1] ?? 24.5), tv: bar(b + vb / 4) }));
const REW = bar(24.5), QUIET = P.quiet, tail = .034, last = WINS.at(-1), S = Object.fromEntries(WINS.map(w => [w.id, w.t0])); Object.assign(S, { rewind: REW, quiet: QUIET });
const layer = w => { const d = w.t1 - w.t0, v = w.tv - w.t0, X = w.x, z0 = X.z || 1; return { id: w.id, tz: w.tz, t0: w.t0, t1: w.t1 + (w === last ? 0 : tail), from: X.from, rate: X.rate, at: t => { const o = k(t, d - .135, d + tail), q = w === last ? 0 : o * o; return { ...X, z: z0 * (1 - .42 * Math.exp(-t * 19)) * (1 + .055 * t / d) * (1 + .075 * dec(t, v, 11)) * (1 + 2.6 * q), k: w.g * (1 + 1.5 * Math.exp(-t * 12) + 1.0 * dec(t, v, 10)) * (1 - q) }; } }; };
/* the rewind: every win again, backwards, falling into the one small flame */
const RW = WINS.filter(w => w.id !== "plasma").reverse(), wt = RW.map((_, i) => 1 - .62 * i / RW.length), sum = wt.reduce((a, b) => a + b), rz = T => { const u = k(T, REW, QUIET); return 1.12 * (1 - u ** 1.6) + .02; }; let acc = 0;
const rewind = RW.map((w, i) => { const t0 = REW + (QUIET - REW) * acc / sum; acc += wt[i]; const t1 = REW + (QUIET - REW) * acc / sum, n = Math.round((w.t1 - w.t0) * 60) - 4; return { id: w.id, tz: w.tz, t0, t1, from: n, rate: -3, at: (t, T) => ({ ...w.x, from: undefined, rate: undefined, z: (w.x.z || 1) * rz(T), k: w.g * (1.25 + .8 * k(T, REW, QUIET)) }) }; });
const HITS = [[D, 1], ...WINS.flatMap(w => [[w.t0, .62, w.i % 2 ? -1 : 1], [w.tv, w.id === "zeta" || w.id === "maths" ? .8 : .46, w.i % 2 ? 1 : -1]])], O = [16 / 18, .5];
const spot = { scroll: [[16 / 18, .53], [1.3, .05]], go: [[16 / 18 + .24, .55], [.03, .03]], twist: [[16 / 18, .52], [.02, .02]], zeta: [[16 / 18, .51], [1.4, .02]], walker: [[16 / 18, .45], [.2, .5]], voice: [[16 / 18, .5], [1.5, .05]], pnp: [[16 / 18 + .42, .5], [.1, .2]] };
G.WINS = WINS; G.blaze = { t0: D, layers: [
  { id: "boom", t0: D, t1: H0 + .1, lum: 60, tz: 1.12, at: t => { const e = k(t, H0 - D - .62, H0 - D + .05) ** 2.4; return { z: 1 + .13 * t + 3.4 * e, k: (.30 + 1.7 * Math.exp(-t * 9)) * (1 - M.smooth(k(t, H0 - D - .42, H0 - D + .02))), red: .62, gam: 2.7, ref: 1.25 + 7 * Math.exp(-.62 * t) }; } },
  ...WINS.filter(w => w.id !== "plasma").map(layer), ...rewind ], plasma: [S.plasma, S.go],
  sparks: [ { t: D, o: [16 / 18, .42], n: 900, v: 3.4, spread: 6.28, grav: .5, drag: 2.6, life: 1.6, w: .0012, k: 60, seed: 21, wob: .01, dof: .8 }, { t: D + .2, o: [16 / 18, .1], area: [2, .5], n: 700, span: 3.2, v: .25, spread: 1.4, grav: -.05, drag: .6, life: 2.6, w: .0011, k: 34, seed: 22, rise: .16, wob: .03, dof: 1 },
    ...WINS.flatMap(w => [ { t: w.t0, o: O, area: [.7, .5], n: 260, v: 2.6, spread: 6.28, grav: .4, drag: 4.5, life: .55, w: .0009, k: 52, seed: 50 + w.i, wob: .01, dof: .5 }, { t: w.tv, o: (spot[w.id] || [O])[0], area: (spot[w.id] || [0, [.06, .06]])[1], tz: w.tz, n: 420, v: 3.1, spread: 6.28, grav: .7, drag: 4.2, life: .7, w: .0009, k: 64, seed: 90 + w.i, wob: .01, rise: .1 } ]),
    { t: bar(13), o: [16 / 18, .1], area: [2, .5], n: 1500, span: bar(11), v: .3, spread: 1.4, grav: -.05, drag: .6, life: 1.6, w: .001, k: 26, seed: 31, rise: .24, wob: .03, dof: .8 } ],
  captions: [ { t: H0, end: bar(13), words: ["everything", "they'd have", "blown out"] }, ...WINS.map(w => ({ t: w.t0, end: w.t1, a: w.a, v: w.v, tv: w.tv })) ],
  hits: HITS };
/* one line of small type that counts: back to the match, then forward to the sun */
const Y0 = P.go + .0, STEP = BT, yr = T => T < REW || T >= P.end ? 0 : T < QUIET ? 2026 - Math.floor(12.99 * k(T, REW, QUIET - .02) ** .8) : 2014 + Math.max(0, Math.min(12, Math.floor((T - Y0) / STEP + 1e-6)));
G.year = { at: yr, dark: T => T < P.go + 3 * STEP ? 0 : H > W ? 1 - k(T, P.go + 6.0, P.go + 6.2) : T < P.go + 10 * STEP ? 1 : 0, t0: REW, pulse: T => T < P.go ? dec(T, QUIET, 6) : Math.exp(-((T - Y0) % STEP) * 9) * (T < Y0 + 12.9 * STEP ? 1 : 0) };
G.S = S; const push = (t, a, b, z) => 1 + (z - 1) * M.smooth(k(t, a, b)), about = z => ({ zoom: z, shake: [0, (.40 - .5) * (1 - 1 / z)] });
const near = T => { let q = 0, r = 0, x = 0; for (const h of HITS) { if (T < h[0] - 1e-4) continue; const e = h[1] * Math.exp(-(T - h[0]) * (h[1] < 1 ? 9 : 6)); if (e > q) q = e; r += (h[2] || 0) * h[1] * Math.exp(-(T - h[0]) * 7) * .045; } for (const w of WINS) x = Math.max(x, Math.exp(-(((T - w.t0) / .055) ** 2))); return { q, r, x }; };
G.edit = [
  { id: "build", sc: "build", t0: 0, t1: D, n: 4, sh: .5, px: t => ({ bloom: .17, hal: .06, vig: .3, grain: .05, ca: .002, ...about(t < 16.42 ? 1 + .055 * t / 16.42 : push(t, 16.42, 19, 1.02) * 1.055 * (1 + .16 * M.inCubic(k(t, 18.95, D - .1)))) }) },
  { id: "blaze", sc: "blaze", t0: D, t1: QUIET, n: T => T > bar(13) - .1 && (near(T).x > .02 || T > REW) ? 12 : 5, sh: .5, px: t => { const T = D + t, { q, r, x } = near(T), n = f => Math.sin(t * f) * Math.sin(t * f * 1.7 + 1), rw = k(T, REW, REW + .1); return { bloom: .2, hal: .08, vig: .28, grain: .045, ca: .003 + .022 * q + .05 * rw * (1 - k(T, REW, QUIET)), shake: [.012 * q * n(61), .012 * q * n(53)], expo: 1 + .5 * (q < .7 ? q : 0), ang: r, rad: .10 * x + .16 * rw }; } },
  { id: "field", sc: "field", t0: QUIET, t1: P.end, n: 6, sh: .5, px: t => ({ bloom: .2, hal: .06, vig: .25, grain: .045, ca: .002 }) },
  { id: "black", sc: "black", t0: P.end, t1: G.DUR, n: 1 } ];
G.need = T => G.edit.filter(e => T >= e.t0 && T < e.t1).flatMap(e => G.scenes[e.sc].need ? G.scenes[e.sc].need(T, e) : []);
G.scenes.black = { draw() { G.clear(); } };
G.LAST = P.land + 1.75; G.end = { t: P.land - .017, L: "try blowing", R: "this out.", tr: P.land + BT };
})();
