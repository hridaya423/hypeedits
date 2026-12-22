(() => { const { M } = G; const { lerp, clamp, prog, io, ioQuint, outExpo, outCubic, outQuint, inCubic, inQuint, smooth } = M;
const BPM = 128, B = 60 / BPM, D0 = 40 * B, f60 = t => Math.round(t * 60) / 60, b = n => f60(D0 + n * B); G.beat = b; G.BPM = BPM; G.D0 = D0;
const E = []; let at = 0; const cut = (to, sc, a = {}, o = {}) => { E.push({ id: o.id || sc, sc, t0: at, t1: to, a, ...o }); at = to; };
const seq = (dir, from = 1, n = 90, rate = 1, ext = "jpg") => t => `assets/${dir}/${String(clamp(Math.floor(from + t * 60 * rate + 1e-3), 1, n)).padStart(4, "0")}.${ext}`;
const lab = (y, w, o = {}) => ({ yr: y, w, ink: o.ink });

/* 0 a second of everything, then the promise. Beats count from the drop: the film starts on -40 */
const a0 = b(-24), KN = [[0, 0], [1 / 6, .125], [2 / 6, .262], [3 / 6, .385], [4 / 6, .535], [1, 1]], K0 = { on: b(-38) + .22, year: b(-37), head: b(-37) + .04, left: b(-36), right: b(-35), go: b(-34) + .1, l1: b(-33) - .02, d1: .5, l2: b(-32), d2: b(-29) - b(-32), l3: b(-28.5), d3: .8, end: a0, push: a0 - .62, w2: q => { for (let i = 1; i < KN.length; i++) if (q <= KN[i][0]) return lerp(KN[i - 1][1], KN[i][1], (q - KN[i - 1][0]) / (KN[i][0] - KN[i - 1][0])); return 1; } };
cut(a0, "act0", { K: K0 }, { n: 20, px: { bloom: .13, vig: .55 } }); G.K0 = K0;

/* 1 the climb: one circle, shots halving */
const c = (n, sc, a, o) => { const { over, ...r } = a, L = over && typeof over !== "function"; cut(b(n), sc, L ? r : a, { n: 6, ...(L ? { lab: over } : {}), ...o }); }, kick = t => Math.exp(-t * 9);
c(-20, "percep", { f: (p, t) => ({ on: 1 + 1.6 * kick(t), rad: 270, zoom: 1 + .05 * outExpo(p) }), over: lab("1958", "left and right") });
c(-18, "pic", { src: seq("table/king", 1), o: { mono: 1, foot: .82, gain: 1.25 }, over: lab("1997", "chess", { yr: .8 }) });
c(-16, "pic", { src: seq("table/lens", 12), o: { mono: 1, gain: 1.25 }, over: lab("2012", "pictures") });
c(-14, "pic", { src: seq("table/stone", 6), o: { mono: 1, foot: .82, gain: 1.25 }, over: lab("2016", "go", { yr: .8 }) });
c(-12, "attend", { over: lab("2017", "language") });
c(-10, "protein", { f: (p, t) => ({ yaw: .55 * (1 - outExpo(p)), pit: .1, grow: .25 + 1.2 * outCubic(p), r0: 16.2 }), over: lab("2020", "life") }, { px: { expo: 1.25 } });
c(-8, "think", { r: (p, t) => 270 * (1 - .13 * Math.sin(Math.min(1, t / (B * 1.0)) * Math.PI) * (t < B ? 1 : 0) - .13 * Math.sin(clamp((t - B) / B) * Math.PI)), over: lab("2022", "conversation", { ink: 1 }) }, { px: { bloom: .02, hal: 0, vig: .15, grain: .03 } });
c(-7, "pic", { src: seq("table/wafer", 20), o: { mono: 1, gain: 1.3 }, over: lab("2024", "reason") });
const hero = n => `assets/circles/plates/hero-${n}.jpg`, now = (n, y, word, id, z) => c(n, "pic", { src: () => hero(id), o: p => ({ mono: 1, gain: 1.25, zoom: 1 + z * outCubic(p) }), over: lab(y, word, { yr: .8, pool: .72 }) }, { id });
now(-6, "2025", "maths", "medal", .06); now(-5, "2025", "Mars", "mars", .06); now(-4, "2025", "worlds", "world", .06); now(-3.5, "2026", "physics", "physics", .04); now(-3, "2026", "hacking", "vault", .04);
G.plateList = ["06-eclipse.jpg", "05-cat-eye.jpg", "04-sun.jpg", "19-roundel.jpg", "01-moon.jpg", "17-rose-glass.jpg", "16-tape-reel.jpg", "03-earth.jpg", "33-iznik-dish.jpg", "12-petri-red.jpg", "40-pluto.jpg", "41-dandelion-clock.jpg", "35-heraldic-glass.jpg", "11-petri-mould.jpg", "45-urchin.jpg", "02-jupiter.jpg", "44-dandelion-flower.jpg", "29-mirror-gilt.jpg", "30-mirror-birds.jpg", "43-sun-teal.jpg", "37-gold-coin.jpg", "39-saturn.jpg", "10-iris-amber.jpg", "27-bubble-chamber.jpg", "15-jellyfish.jpg", "28-mirror-silver.jpg", "14-sun-flare.jpg", "09-iris-hazel.jpg", "23-chamber-mirror.jpg", "38-sundial.jpg", "34-maiolica.jpg", "20-dome.jpg", "13-petri-white.jpg", "22-astrolabe-rete.jpg", "42-sun-gold.jpg", "31-mirror-dragons.jpg", "18-rose-stone.jpg", "36-shield.jpg", "32-tsuba.jpg", "21-astrolabe-plate.jpg"]; const plate = i => `assets/circles/plates/${G.plateList ? G.plateList[i % G.plateList.length] : ""}`; let pi = 0; const NOW = lab("2026", "", { yr: 2.4, pool: .72 });
const runP = (from, to, step) => { const n = Math.round((to - from) / step); for (let i = 0; i < n; i++) { const k = pi++; c(from + (i + 1) * step, "pic", { src: () => plate(k), o: p => ({ mono: 1, gain: 1.15, zoom: 1 + .03 * p }), over: NOW }, { id: "plate" + k, n: 1 }); } };
runP(-3, -2, .25);
{ const t0 = at, t1 = b(-1); const fr = Math.round((t1 - t0) * 60); let u = 0; while (u < fr) { const s = u < fr * .5 ? 3 : 2, k = pi++; const to = f60(t0 + Math.min(fr, u + s) / 60); cut(to, "pic", { src: () => plate(k), o: { mono: 1, gain: 1.15 } }, { id: "plate" + k, n: 1, lab: NOW }); u += s; } }
c(0, "lone", { r: (p, t) => lerp(270, 7, outExpo(clamp(p * 1.5))) * (1 - .9 * inQuint(p)), k: p => 1 }, { n: 12 });

/* 2 the drop. Kicks: 0 2 5 6 8 10 13 14 | snares 3 7 11 15; second half opens on 32 */
c(3, "hole", { tm: 40, spd: 1.6, cam: p => ({ cam: [0, 1.5 + .9 * p, lerp(30, 13.2, outExpo(clamp(p * 1.05)))], fov: 1.0, grow: outExpo(clamp(p * 2.4)), roll: -.16 + .1 * p }) }, { n: 4 });
c(6, "hole", { tm: 47, spd: 1.6, cam: p => ({ cam: [5.4 - 1.8 * p, .55, 8.3], at: [-1.2, 0, 0], roll: .3 - .08 * p, fov: 1.15, textK: .75 }) }, { n: 4 });
c(8, "hole", { tm: 54, spd: 1.6, cam: p => ({ cam: [.01, 13 - 10 * inCubic(p), .3], fov: 1.1, textK: .8, roll: .6 * p }) }, { n: 4 });
/** a line of light crosses the word out in the last moments of a shot; the next shot opens along it */
const STR = 13 / 60; const cross = (d, ang, y, half, col) => t => { const q = (t - (d - STR)) / (7 / 60); if (q <= 0) return; const c0 = Math.cos(ang), s0 = Math.sin(ang), e = outCubic(clamp(q)); G.strike(960 - half * c0, y - half * s0, 960 + half * c0, y + half * s0, e, 30, 5, col); };
const open = (ang, y, o = {}) => ({ cut: { d: .32, ang, at: [960, y], ...o } }), len = (x, y) => b(y) - b(x);

/* walk */
const rob = (s, from, n, over, o = {}) => ({ src: seq("robot/" + s, from, n), o: { mono: 0, gain: 1.25, lim: .8, ...o }, over });
c(11, "joints", { from: 6, in: .16 }, { n: 8 });
c(14, "pic", rob("front", 1, 90)); c(16, "pic", rob("foot", 1, 62));
{ const x = cross(len(16, 20), -.10, 560, 900, [1, .42, .36]); c(20, "pic", rob("army", 1, 118, (G, { t, p }) => { if (t > B * 1.0) G.word("walk", { behind: seq("robot/army", 1, 118)(t), k: 3, px: 700, sc: 1.02 + .04 * p }); x(t); })); }
/* talk */
const GOLD = { tint: [1.12, .95, .62], sat: 1.12, hal: .05 };
c(22, "talk", { f: (p, t) => ({ from: 0, to: 2, mix: outExpo(p), eye: [0, 1.0, 1.75 - .2 * p], fov: .85, wave: p * 1.6, kick: kick(t) }) }, { px: GOLD, ...open(-.10, 560, { col: [1, .42, .36] }) });
c(24, "talk", { f: (p, t) => ({ from: 2, to: 5, mix: outExpo(p), eye: [.3, .34, .95], at: [0, -.02, .1], fov: .7, wave: p, kick: kick(t) }) }, { px: GOLD });
{ const x = cross(len(24, 28), .09, 540, 980, [1, .72, .36]); c(28, "talk", { f: (p, t) => ({ from: 6, to: 8, mix: outExpo(clamp(p * 1.7)), eye: [0, lerp(1.62, 1.30, outCubic(p)), .001], fov: .92, wave: p, aper: 2, kick: kick(t), hub: 1 - prog(p, .1, .35), gain: .62 }), over: (G, { t }) => x(t) }, { px: GOLD }); }
/* see */
const CITY = { sc: "city", t0: b(32), t1: b(40), a: { f: (p, t) => { const q = clamp(p, -.2, 1), z = lerp(-6, 137.2, q < 0 ? q * .6 : 1 - (1 - q) ** 2.1); return { eye: [0, 2.1 + 2.9 * smooth(clamp(q)), z], at: [0, 2.8 + 2.2 * smooth(clamp(q)), z + 40], scan: q < 0 ? 26 : 26 + 210 * outCubic(q), word: smooth(prog(q, .30, .5)), wb: 1 - outExpo(prog(q, .34, .9)), wf: 16, focus: 26, roll: .05 * Math.sin(p * 5) * (1 - q) }; } } };
const SEEN = "nuke vortex sunred liftoff earth binary padfire flare saturn moon corona".split(" "), PF = p => ({ pup: lerp(.52, .34, outExpo(clamp(p * 2))), rad: .62 + .05 * p }), seen = t => { const k = Math.floor((t - B * .5) * 60 / 4 + 1e-3); return k < 0 || t > B * 1.93 ? null : [SEEN[k % SEEN.length], (t - B * .5) - k * 4 / 60, k]; };
G.footExtra = Object.fromEntries(SEEN.map(k => [k, 6]));
c(30, "iris", { f: PF, over: (G, { p, t, T }) => { const f = Math.floor(T * 60 + 1e-3) / 60 - b(28), s = seen(f); if (!s) return; const q = PF(p); G.peek({ sc: "foot", t0: T - s[1], t1: T - s[1] + 4 / 60, a: { id: s[0], from: 1, o: { ctr: 1, zoom: ({ nuke: .5, earth: .72, sunred: .6, moon: .8, flare: .5, corona: .9 })[s[0]] || .56, gain: 1.5 } } }, T, q.pup * q.rad * 1080, 1); } }, { ...open(.09, 540, { col: [1, .72, .36] }), need: t => { const s = seen(t); return s ? G.footNeed({ id: s[0], from: 1 }, s[1]) : []; } });
{ const F = p => ({ pup: lerp(.24, .965, inCubic(p)), rad: lerp(.67, 1.9, inQuint(p)), glint: 1 - prog(p, .5, .8) }); c(32, "iris", { f: F, over: (G, { p, T }) => { const q = F(p); G.peek(CITY, T, q.pup * q.rad * 1080, smooth(prog(p, .12, .5))); } }, { uses: ["city"] }); }
{ const x = cross(len(32, 40), -.08, 545, 980, [.5, 1, .85]); c(40, "city", { ...CITY.a, over: (G, { t }) => x(t) }); }
/* write */
{ const x = cross(len(40, 48), .08, 560, 960, [.55, .75, 1]); c(48, "write", { f: (p, t) => ({ ez: 9.3 * (1 - io(prog(p, .15, .74))) - .02, typed: p < .17 ? 2 + Math.floor(p / .17 * 5.99) : 1e6, wave: 1e5, flood: smooth(prog(p, .68, .74)), cursor: p < .17 ? 2 + Math.floor(p / .17 * 5.99) : null, cr: 60 }), over: (G, { t }) => x(t) }, { n: 8, ...open(-.08, 545, { col: [.5, 1, .85] }) }); }
/* reproduce itself */
c(49, "cell", { f: p => ({ level: 0, s: ioQuint(clamp(p * 1.1)), dist: 4.6, yaw: .5 + p * .4, pit: .25 }) }, { n: 4, ...open(.08, 560, { col: [.55, .75, 1] }) });
c(50, "cell", { f: p => ({ level: 1, s: ioQuint(clamp(p * 1.1)), dist: 5.0, yaw: .8 + p * .3, pit: .28 }) }, { n: 4 });
c(51, "cell", { f: p => ({ level: 2, s: ioQuint(clamp(p * 1.1)), dist: 5.6, yaw: 1.1 + p * .3, pit: .3 }) }, { n: 4 });
{ const x = cross(len(51, 60), -.07, 540, 1000, [1, 1, 1]); c(60, "colony", { f: (p, t) => { const u = clamp(t / len(51, 56)), g = lerp(3, 12, u), n = Math.min(11, Math.floor(g)), r = 1.05 * 2 ** (g / 3) * 1.3, m = prog(t, len(51, 55.6), len(51, 58)); const D = lerp(r * 2.75, 176, ioQuint(m)) * (1 - .05 * prog(t, len(51, 56.5), len(51, 60))), y = .7 + 1.1 * t * (1 - smooth(clamp(m * 1.4))); const yw = lerp(1.4 + t * .55, 6.28318, smooth(clamp(m * 1.25))), pt = .3 * (1 - smooth(clamp(m * 1.25))); return { count: 2 ** (n + 1), birth: ioQuint(clamp((g - n) * 1.0)), morph: m, eye: [Math.sin(yw) * Math.cos(pt) * D, Math.sin(pt) * D, Math.cos(yw) * Math.cos(pt) * D], near: D, white: .2 + .95 * m, size: 1 + .22 * smooth(prog(m, .5, 1)) }; }, over: (G, { t }) => x(t) }, { n: 4 }); }

/* 3 one left */
const s3 = b(60), K3 = { st: .42, sd: B / 4, fade: 2.05, one: 2.3, gone: 3.95, left: 4.62, right: 5.3, back: 5.98, blink: 6.6, eye: 6.67, cut: 7.85 };
cut(f60(s3 + K3.cut), "act3", { K: K3 }, { n: 12, px: { bloom: .13, vig: .55 } }); cut(f60(s3 + K3.cut + 1.1), "lone", { r: () => 0, k: () => 0 }, { n: 1 });
const FACTS = [[12, 20, "2026", "beats the human half-marathon record"], [24.5, 28, "2025", "taken for the human 73% of the time"], [33, 40, "2026", "500,000 driverless rides a week"], [45.4, 48, "2026", "over 80% of Anthropic’s code"], [56, 60, "2026", "“instrumental in creating itself”"]];
/** the year swells and we pass through its zero */
const zero = q => { const T = G.text("2026", 420, { weight: 600 }), px = 64 * 150 ** (q ** 1.35), s = px / 420, ox = (T.xs[1] + T.xs[2]) / 2 - .5 * .045 * 420, oy = .352 * 420, m = clamp(q * 1.5), x0 = 960 - T.width * (64 / 420) / 2 + ox * 64 / 420, cx = lerp(x0, 960, smooth(m)), cy = lerp(948 - oy * 64 / 420, 540, smooth(m)); G.type(T, cx - ox * s, cy + oy * s, { align: 0, s, a: lerp(.62, 1, clamp(q * 4)) }); };
G.top = (t, e, fl, fx) => { const n = (t - D0) / B; if (n >= -2 && n < -1) return zero(n + 2); const f = FACTS.find(([a, z]) => n >= a && n < z), l = e.lab || (f && { yr: f[2], w: f[3], pool: .8 }); if (l) G.caption(l.yr, l.w, { ink: !!(l.ink && !fl) !== !!(fx && fx.flip), pool: l.pool }); };
G.film = E; G.DUR = at; G.cues = { b, s3, K0, K3 };
/* beat response of the lens */
G.post = (t, e, i) => { const n = (t - D0) / B; const o = {}; if (n >= 0 && n < 60) { const f = (n % 1) * B, bar = (n % 4) * B; const k = Math.exp(-f * 11), k4 = Math.exp(-bar * 7); o.zoom = 1 + .014 * k + .022 * k4; o.ca = .004 + .008 * k4; if (n >= 11 && n < 20) { const s = .0075 * Math.exp(-f * 13), h = Math.floor(n); o.shake = [s * Math.sin(f * 95 + h) * .6, s * Math.cos(f * 78)]; o.zoom += .01 * k; } } if (n >= 0 && n < 1) { const q = n * B; o.expo = 1 + 22 * Math.exp(-q * 17); o.rad = .16 * Math.exp(-q * 9); o.flash = q < 1 / 60 ? 1 : 0; o.ca = .004 + .03 * Math.exp(-q * 8); } return o; };
})();
