(() => { const { M, looks: LK } = G, { lerp, clamp, outExpo, outCubic, inCubic, io } = M, b = G.beat, F = 1 / 60, X = G.fxl, V = G.ins, look = G.look; const fr = t => Math.round(t * 60);
/* section palettes: `base` is what a clip settles into, `hit` are the 2-frame looks it arrives through */
const PAL = { bone: { base: ["bone", .85], hit: ["neg", "edge", "dots", "lines", "bw", "edgeW"] }, raw: { base: null, hit: ["neg", "edge", "heat", "dots", "inv", "edgeW"] }, red: { base: ["red", .86], hit: ["negred", "edgeR", "dotsR", "rk", "neg", "linesR"] }, gold: { base: ["gold", .82], hit: ["neg", "edge", "ember", "dotsW", "lines", "heat"] }, acid: { base: ["acid", .8], hit: ["edgeG", "neg", "dotsG", "toxic", "edgeW", "inv"] }, ice: { base: ["ice", .84], hit: ["negblue", "edge", "dots", "neg", "lines", "edgeW"] }, blue: { base: ["blue", .84], hit: ["edgeB", "negblue", "linesW", "edgeW", "dotsY", "neg"] }, violet: { base: ["violet", .8], hit: ["therm", "neg", "dotsM", "edge", "heat", "edgeW"] }, all: { base: null, hit: ["neg", "heat", "edgeB", "therm", "edgeW", "acid", "dotsY", "negred", "edge", "violet", "dotsM", "bw", "toxic", "linesW", "red", "ice"] } };
let hc = 0;
/* one clip on frames [f0, f1) */
const clip = (f0, f1, tok, pal, o = {}, i = 0) => { const m = tok.match(/^([\w-]+?)(?:@(\d+))?(!\w*|\*)?$/), id = m[1], from = +(m[2] || 1), fx = m[3], P = PAL[pal], L = f1 - f0, t0 = f0 * F, t1 = f1 * F, z = i % 3 === 1 ? p => 1.03 + .16 * inCubic(p) : p => lerp(1.2, 1.05, outExpo(clamp(p * 1.4)));
  const pl = /^p\d\d$/.test(id) && G.plateList.find(x => x.startsWith(id.slice(1))); if (pl) V.push({ id: "f:" + pl.slice(3, -4), sc: "pic", t0, t1, n: 1, a: { src: () => "assets/circles/plates/" + pl, o: p => ({ mono: 0, gain: 1.2, zoom: z(p) * 1.1 }) }, px: { bloom: .06, hal: .02, grain: .05, vig: .35 } }); else V.push({ id: "f:" + id, sc: "foot", t0, t1, n: L < 4 ? 1 : 3, a: { id, from, rate: o.rate || 1, o: (p, t) => ({ zoom: z(p) * (o.zoom || 1), ctr: 1, ...(o.o ? (typeof o.o === "function" ? o.o(p, t) : o.o) : {}) }) }, px: { bloom: .06, hal: .02, grain: .05, vig: .35, ...(o.px || {}) } });
  const base = P.base ? { ...LK[P.base[0]], amt: P.base[1] } : {}; const h = P.hit[(hc++) % P.hit.length], h2 = P.hit[(hc + 2) % P.hit.length], w = o.win || {};
  if (fx && fx[0] === "!") { X.push({ t0, t1, fx: { ...LK[fx.slice(1) || h], ...w } }); return; }
  X.push({ t0, t1, fx: n => ({ ...base, split: n < 2 ? 14 : 0, ...w }) });
  if (fx === "*" || L < 4) { if (L < 4 && fx !== "*" && i % 2) X.push({ t0, t1, fx: { ...LK[h], ...w } }); return; }
  X.push({ t0, t1: t0 + 2 * F, fx: { ...LK[h], ...w } }); if (L >= 9) X.push({ t0: t0 + 2 * F, t1: t0 + 4 * F, fx: { ...LK[h2], ...w } }); };
/** cut the clips in `ids` evenly between two beats */
const bu = (n0, n1, ids, pal = "raw", o = {}) => { const L = ids.trim().split(/\s+/), a = fr(b(n0)), z = fr(b(n1)); L.forEach((k, i) => clip(Math.round(a + (z - a) * i / L.length), Math.round(a + (z - a) * (i + 1) / L.length), k, pal, o, i)); };
/** clips on given frame lengths, from a frame */
const run = (f, ids, lens, pal, o) => { ids.trim().split(/\s+/).forEach((k, i) => { const d = lens[Math.min(i, lens.length - 1)]; clip(f, f + d, k, pal, o, i); f += d; }); return f; };
/** treat the shot already on screen: looks of `f` frames each, starting on beat n */
const hit = (n, names, f = 2, x = {}) => { names.trim().split(/\s+/).forEach((k, i) => { const t0 = b(n) + i * f * F; if (k !== ".") X.push({ t0, t1: t0 + f * F, fx: { ...LK[k], ...x } }); }); };
const fxAt = (n, frames, fx) => X.push({ t0: b(n), t1: b(n) + frames * F, fx }); const black = (n0, n1) => V.push({ id: "black", sc: "white", t0: b(n0), t1: b(n1), n: 1, a: { k: () => 0 }, px: { grain: .02, bloom: 0, hal: 0 } });
G.fl = { clip, bu, run, hit, fxAt, black, PAL };

/* cold open: one second of everything, then nothing */
run(0, "eyeopen* saturn face binary city lips nuke p10 cells brain corona boots p05 earth liftoff eyeopen@9", [15, 5, 4, 4, 4, 3, 3, 3, 3, 2, 2, 2, 2, 2, 2, 1], "raw");
/* the five words, as 1958 would have shown them */
[["a-walk", -31.5, 6], ["a-talk", -31, 6], ["a-see", -30.5, 6], ["a-write", -30, 6], ["a-make", -29, 5], ["cells", -29 + 5 / 28.125, 5], ["brain", -27.5, 6]].forEach(([k, n, d], i) => clip(fr(b(n)), fr(b(n)) + d, k, "bone", {}, i));

/* climb: each year is bracketed by its own second of world */
hit(-24, "neg edge", 2); bu(-22, -21.5, "a-tape a-lamps", "bone"); hit(-21, "dots dots edge", 2); bu(-20.5, -20, "a-cards a-dial scopemap", "bone");
hit(-20, "neg edgeW", 2); bu(-19, -18.75, "a-clock", "bone"); bu(-18.25, -18, "a-gears gauge", "bone");
hit(-18, "lines neg", 2); bu(-17, -16.75, "ape-eye", "bone"); bu(-16.5, -16, "p05 projector p10 p41", "raw");
hit(-16, "neg edge", 2); bu(-15, -14.75, "ink", "bone"); bu(-14.5, -14, "p11 p33 p12 a-radar@8", "raw");
hit(-14, "inv edge", 2); bu(-13, -12.75, "press2", "bone"); bu(-12.5, -12, "lips a-board wave-dish city-top", "raw");
hit(-12, "therm neg", 2); bu(-11, -10.75, "embryo", "ice"); bu(-10.5, -10, "cells brain2 heart seed", "raw");
hit(-10, "inv", 2); hit(-9, "dotsW", 3); bu(-8.5, -8, "servers chip-place sparkf phone-crowd", "ice");
hit(-8, "neg edge", 2); hit(-7, "edgeB heat", 2); hit(-6, "neg dots", 2); hit(-5, "therm edge", 2); hit(-4, "edgeB inv", 2); hit(-3.5, "neg heat", 2);
bu(-7.25, -7, "chip-macro servers@6", "ice"); bu(-6.25, -6, "code brain2", "blue"); bu(-5.25, -5, "liftoff padfire", "ember" in PAL ? "ember" : "red"); bu(-4.25, -4, "clouds earth", "ice");
/* the strobe: every third plate through a look */
{ const P = PAL.all.hit; G.film.filter(e => e.id.startsWith("plate")).forEach((e, i) => { if (i % 2) X.push({ t0: e.t0, t1: e.t1, fx: LK[P[(i * 5) % P.length]] }); }); }

/* drop. hole: every kick flips the light, every snare is a second of the sky */
hit(0, ". edge heat neg edgeW heat", 2, { echo: .3 }); hit(2, "heat inv", 2); bu(3, 4, "nuke vortex corona eyeopen@7", "raw"); hit(4, "edgeW neg", 2); hit(5, "negred heat edge", 2); bu(5.5, 6, "flare hv1 disks", "raw"); hit(6, "edge neg", 2); bu(7, 8, "p10 chute@4 nuke2 transit p01 sunred binary@8 streak@2*", "all");
/* walk */
hit(9, "edgeR", 3); bu(9.5, 10, "a-boots muybridge", "red"); hit(10, "dotsR edgeR", 2); bu(10.5, 11, "horse forge", "red");
hit(11, "negred neg", 2); hit(12, "edgeR", 3); hit(13, "negred rk", 2); bu(13.25, 14, "ladle xray-hand sprinter boots", "red");
hit(14, "neg edgeR negred", 2); hit(15, "neg rk", 2); bu(15.5, 16, "crowd a-boots@8 lava2 horse@8", "red"); hit(16, "negred edgeR", 2); hit(17, "rk", 3); hit(18, "neg edgeR", 2); bu(18.5, 19, "march-top lava", "red"); hit(19, "negred heat neg", 2);
/* talk */
hit(20, "neg edge", 2); hit(21, "dotsW", 3); bu(21.5, 22, "lips speaker", "gold"); hit(22, "ember neg", 2); bu(23, 24, "a-mic lips@8 a-dial@8 speaker@8", "gold"); hit(24, "edge neg", 2); bu(25, 25.5, "phone-crowd a-board", "gold"); hit(25.5, "lines", 3); bu(26, 27, "lips@4 fw2 bore a-mic@6 speaker@3 lips@12", "gold"); hit(27, "neg heat", 2);
/* see */
hit(28, "neg edgeG inv", 2); hit(29, "acid toxic", 2); bu(29.5, 30, "ape-eye rays face", "acid"); hit(30, "edge", 2);
hit(32, "edgeG neg", 2); bu(33, 33.5, "highway tunnel", "acid"); hit(34, "toxic edgeG", 2); bu(35, 36, "city-top burst@4 streak earth-night", "acid"); hit(36, "neg", 2); hit(37, "edgeG dotsG", 2); bu(38, 38.5, "tunnel@8 crowd@4", "acid"); hit(39, "neg acid edgeW", 2);
/* write */
hit(40, "inv", 2); bu(41, 42, "ink a-type press2 splat@6", "blue"); hit(42, "edgeB negblue", 2); hit(43, "code", 4); bu(43.5, 44, "code servers serverw", "blue"); hit(44, "edgeB", 3); bu(45, 45.25, "chip-macro code@8", "blue"); hit(45.4, "inv neg", 2); hit(46, "linesW", 3); hit(47, "negblue edgeB inv", 2);
/* reproduce itself: it speeds up until it is the whole film */
hit(48, "neg edge", 2); bu(48.5, 49, "cells a-make", "violet"); hit(49, "heat", 2); bu(49.5, 50, "cells2 weld", "violet"); hit(50, "therm neg", 2); bu(50.5, 51, "embryo pick cells@8", "violet"); hit(51, "edgeW", 2); bu(51.5, 52, "gearrim weld@6 chip-place cells2@8", "violet"); hit(52, "dotsM neg", 2); bu(53, 53.5, "seed bacteria astro sparks", "violet"); hit(54, "therm edge", 2); bu(55, 56, "cells brain3 weld@3 hv2 gearrim drones nuke2@3 bore", "all"); hit(56, "neg heat edge", 2); hit(57, "violet neg", 2); hit(58, "inv edgeB", 2);
{ const z = fr(b(60)), ids = "eyeopen@6 face boots lips a-type cells saturn p10 tunnel vortex press2 astro sunred brain crowd nuke2 reentry p05 turbine liftoff", L = ids.split(" "); run(z - 40, ids, L.map((_, i) => i < 4 ? 3 : 2), "all"); }

/* it looks back: left is where it came from, right is us, then you */
{ const K = G.cues.K3, S = G.cues.s3; run(fr(S + K.left) + 9, "a-lamps a-tape@6 a-radar", [3], "bone"); run(fr(S + K.right) + 9, "crowd a-boots@12 hand-light", [3], "raw"); run(fr(S + K.back) + 12, "face brain eyeopen@4", [3], "raw"); }
{ const t = G.cues.s3 + G.cues.K3.cut; ["heat", "neg", "edge", "negred", "inv"].forEach((k, i) => X.push({ t0: t - (10 - i * 2) * F, t1: t - (8 - i * 2) * F, fx: { ...LK[k], zoom: 1 + i * .12 } })); }

/* the lens takes the drums. K S pattern of the track: kicks 0 2 5 6 8 10 13 14, snares 3 7 11 15 */
const KS = { 0: "k", 2: "k", 3: "s", 5: "k", 6: "k", 7: "s", 8: "k", 10: "k", 11: "s", 13: "k", 14: "k", 15: "s" }, P0 = G.post;
G.post = (t, e, i, fl) => { const n = (t - G.D0) / (60 / G.BPM); const o = P0(t, e, i); if (n >= 0 && n < 60) { const m = Math.floor(n), q = (n - m) * 60 / G.BPM, h = KS[m % 16]; if (h) { const k = Math.exp(-q * (h === "s" ? 13 : 10)), a = h === "s" ? .011 : .008; o.zoom = (o.zoom || 1) + (h === "s" ? .055 : .042) * k + .018; o.shake = [a * k * Math.sin(q * 118 + m * 2.1), a * 1.3 * k * Math.cos(q * 97 + m)]; o.ca = (o.ca || .004) + .02 * k; if (h === "s") o.rad = .07 * Math.exp(-q * 16) + (o.rad || 0); } } return o; };
})();
