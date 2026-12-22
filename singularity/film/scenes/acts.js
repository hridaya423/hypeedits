(() => { const { gl, frag, full, M } = G; const { lerp, clamp, prog, io, ioQuint, outExpo, outCubic, outQuint, inCubic, smooth } = M;
const FS = 86, LH = 122, tx = (s, px = FS, w = 600) => G.text(s, px, { weight: w, res: px < 200 ? 2 : 1 });
/* camera: world point c is held at screen point h, scaled by z */
const cam = (c, z, h = [960, 540]) => ({ z, X: (x, y) => [h[0] + (x - c[0]) * z, h[1] + (y - c[1]) * z] });
const line = (s, x, y, C, o, px) => { const T = tx(s, px), q = C.X(x, y); G.type(T, q[0], q[1], { align: 0, s: C.z, ...o, clip: o.clipX != null ? [-1e5, -1e5, C.X(o.clipX, 0)[0], 1e5] : undefined, lpos: o.lp ? C.X(o.lp[0], o.lp[1]) : [0, 0], lrad: (o.lrad || 300) * C.z }); return T; };
const L1 = "The Navy says one day it will", L2 = "walk, talk, see, write, reproduce itself", L3 = "and be conscious of its existence", DR = 8.2;
G.verse = () => { const a = tx(L1), b = tx(L2), c = tx(L3); const x1 = 960 - a.width / 2, x2 = 960 - b.width / 2, x3 = 960 - (c.width + 26) / 2, y0 = 540 + 30; return { a, b, c, x1, x2, x3, y1: y0 - LH, y2: y0, y3: y0 + LH, stop: [x3 + c.width + 13, y0 + LH - DR] }; };

/* ACT 0. Everything is lit by the dot. K holds the cue times in seconds. */
G.scenes.act0 = { draw(G, { t, a, T, e }) { const K = a.K, V = G.verse(), XL = 520, XR = 1400, WY = 690, DY = 508;
    let x = 960, y = 540, r = 15, C = cam([960, 540], 1); const on = t < K.on ? 0 : (t < K.on + .05 ? .5 : t < K.on + .09 ? .06 : 1);
    const hopTo = q => q <= 0 ? 0 : 1 - Math.exp(-9 * q) * Math.cos(q * 5.2) * (1 - q ** 4), u1 = hopTo(prog(t, K.left, K.left + .7)), u2 = hopTo(prog(t, K.right, K.right + .7)); x = lerp(960, XL, u1); x = lerp(x, XR, u2); y = lerp(540, DY, io(prog(t, K.head - .25, K.head + .35)));
    const g = ioQuint(prog(t, K.go, K.l1 + .05)), s1 = prog(t, K.l1, K.l1 + K.d1), s2 = (K.w2 || (q => q))(prog(t, K.l2, K.l2 + K.d2)), s3 = prog(t, K.l3, K.l3 + K.d3), RS = 10.5; const at = (x0, w, yy, s) => [x0 - 26 + (w + 52) * s, yy - 21];
    if (g > 0) { const st = at(V.x1, V.a.width, V.y1, 0); x = lerp(x, st[0], g); y = lerp(y, st[1], g) - 90 * Math.sin(g * Math.PI); r = lerp(r, RS, g); }
    const hop = (p0, p1, q) => [lerp(p0[0], p1[0], ioQuint(q)), lerp(p0[1], p1[1], io(q))]; let lp = [x, y];
    if (t >= K.l1) lp = at(V.x1, V.a.width, V.y1, s1); if (s1 >= 1) lp = hop(at(V.x1, V.a.width, V.y1, 1), at(V.x2, V.b.width, V.y2, 0), prog(t, K.l1 + K.d1, K.l2)); if (t >= K.l2) lp = at(V.x2, V.b.width, V.y2, s2); if (s2 >= 1) lp = hop(at(V.x2, V.b.width, V.y2, 1), at(V.x3, V.c.width, V.y3, 0), prog(t, K.l2 + K.d2, K.l3)); if (t >= K.l3) lp = at(V.x3, V.c.width, V.y3, s3);
    const land = prog(t, K.l3 + K.d3 - .03, K.l3 + K.d3 + .16); if (land > 0) { lp = [lerp(lp[0], V.stop[0], outCubic(land)), lerp(lp[1], V.stop[1], land * land)]; r = lerp(r, DR, land); } [x, y] = lp;
    const pz = prog(t, K.push, K.end), zz = Math.exp(Math.log(270 / DR) * (pz < 1 ? inCubic(pz) * .55 + ioQuint(pz) * .45 : 1)), hc = smooth(clamp(pz * 1.25)); C = cam([x, y], zz, [lerp(x, 960, hc), lerp(y, 540, hc)]); const D = C.X(x, y), R = r * zz;
    G.fog(D[0], D[1], R, on * (1 + .05 * Math.sin(T * 5.1)) * (1 + pz * .4), T);
    const go = prog(t, K.go, K.go + .3), out0 = 1 - smooth(go);
    if (t < K.go + .32 && t > K.head - .1) { const w0 = outCubic(prog(t, K.head, K.head + .45)), w1 = outCubic(prog(t, K.left + .03, K.left + .3)), w2 = outCubic(prog(t, K.right + .03, K.right + .3)), wf = outCubic(prog(t, K.right - .3, K.right)); const lamp = { lpow: 5 * on, lp: [x, y], lrad: 330, col: [1, .99, .97], blur: 3 * go };
      const ln = (s, cx, yy, w, amb) => line(s, cx - tx(s).width / 2, yy, C, { ...lamp, amb, a: out0 * w }); ln("A machine learns", 960, 372, w0, .62); ln("left", XL, WY, w1, .24); ln("from", 960, WY, wf, .24); ln("right", XR, WY, w2, .24); }
    const yr = tx("1958", 64), ya = prog(t, K.year, K.year + .08) * (1 - prog(t, K.go, K.go + .25)); if (ya > 0) G.type(yr, 960, 948, { amb: .55, a: ya });
    const am = .30 + .75 * prog(t, K.l3 + K.d3, K.l3 + K.d3 + .5), fz = 1 - prog(pz, .72, .95), V1 = { ...{ lpow: 1.9 * on, lp: [x, y], lrad: 230, col: [1, .99, .97] }, a: fz }, cl = s => s < 1 ? x - r - 5 : 1e4;
    if (t >= K.l1) line(L1, V.x1, V.y1, C, { ...V1, amb: am * .55, clipX: cl(s1) }); if (t >= K.l2) line(L2, V.x2, V.y2, C, { ...V1, amb: am, clipX: cl(s2) }); if (t >= K.l3) line(L3, V.x3, V.y3, C, { ...V1, amb: am, clipX: cl(s3) });
    G.lampDot(D[0], D[1], R, 7 * on, clamp(1 - pz)); } };

const PG = frag(`uniform vec2 c; uniform float r,k,time,foc; uniform vec2 jit; out vec4 o; void main(){vec2 q=(vec2(gl_FragCoord.x+jit.x,res.y-gl_FragCoord.y+jit.y)-c)/r;float d=length(q),a=atan(q.y,q.x);float p0=1.+.55*foc;float u=(d-p0)/(8.4-p0);vec2 e=vec2(cos(a),sin(a));float w=(vn3(vec3(e*3.,u*2.))-.5)*.5*u;e=vec2(cos(a+w),sin(a+w));float f1=1.-abs(2.*vn3(vec3(e*11.,u*1.6))-1.),f2=1.-abs(2.*vn3(vec3(e*29.+4.,u*2.6))-1.),f3=1.-abs(2.*vn3(vec3(e*70.+9.,u*4.))-1.);float h=pow(f1,3.)*.6+pow(f2,2.4)*.55+pow(f3,2.)*.35;float cz=.30+.05*(vn3(vec3(e*6.,1.))-.5);h+=.5*exp(-pow((u-cz)/.06,2.))*(.5+f2);h*=ss(.0,.05,u)*ss(1.,.72,u+.05*(f2-.5));h*=.45+.55*ss(.95,.1,u);h=h*h*1.7;h*=ss(k*1.25,k*1.25-.3,u);vec3 col=mix(vec3(1.,.96,.90),vec3(.34,.60,1.),ss(.12,.75,u));o=vec4(col*h*k*1.5,0);}`, "gaze");
G.gaze = (x, y, r, k, t, foc = 0) => full(PG, { c: [x, y], r, k, time: t, foc }, "add");

/* ACT 3. The same sentence, five phrases struck. */
G.scenes.act3 = { draw(G, { t, a, T }) { const K = a.K, V = G.verse(), C = cam([960, 540], 1); const f1 = 1 - smooth(prog(t, K.fade, K.fade + .5)), one = tx("One left", 150), ox = 960 - (one.width + 40) / 2, oy = 592, or = 15, op = [ox + one.width + 27, oy - or];
    const mv = ioQuint(prog(t, K.one, K.one + .55)); let x = lerp(V.stop[0], op[0], mv), y = lerp(V.stop[1], op[1], mv) - Math.sin(mv * Math.PI) * 60, r = lerp(DR, or, mv);
    const al = 1 - smooth(prog(t, K.gone, K.gone + .4)); const c0 = ioQuint(prog(t, K.gone + .25, K.gone + .95)); x = lerp(x, 960, c0); y = lerp(y, 540, c0); r = lerp(r, 15, c0);
    const uL = outExpo(prog(t, K.left, K.left + .42)), uR = outExpo(prog(t, K.right, K.right + .42)), uC = ioQuint(prog(t, K.back, K.back + .6)); const LX = 340; x += -LX * uL + 2 * LX * uR - LX * uC; const eye = K.eye ? outCubic(prog(t, K.eye, K.cut + .1)) : 0; const foc = K.eye ? smooth(prog(t, K.cut - .55, K.cut - .28)) : 0; r = lerp(r, 32.1, eye); const g = 0;
    const bl = K.blink ? Math.max(0, 1 - Math.abs(t - K.blink) / .075) : 0; const lit = 1 - .97 * smooth(clamp(bl * 1.3));
    G.fog(x, y, r, lit * (1 - .35 * eye), T); if (eye > 0) G.gaze(x, y, r, eye * lit, T, foc);
    if (f1 > 0) { const am = { amb: .34 * f1, lpow: .6 * f1, lp: [x, y], lrad: 500, a: 1 }; line(L2, V.x2, V.y2, C, am); const full3 = line("and", V.x3, V.y3, C, am); line("be conscious of its existence", V.x3 + V.c.xs[4], V.y3, C, { amb: 2.6 * f1, lpow: 1.2 * f1, lp: [x, y], lrad: 420 });
      const ph = [[0, 4], [6, 10], [12, 15], [17, 22], [24, 40]]; ph.forEach(([i, j], n) => { const X0 = V.x2 + V.b.xs[i] - 6, X1 = V.x2 + (j >= V.b.xs.length ? V.b.width : V.b.xs[j]) + 4, Y = V.y2 - 25; G.line(X0, Y, X1, Y, 2.4, (1.6 + 9 * Math.exp(-Math.max(0, t - K.st - n * K.sd) * 14)) * f1, { head: 1.2 * outCubic(prog(t, K.st + n * K.sd, K.st + n * K.sd + .1)) }); }); }
    if (t > K.one) { const w = outCubic(prog(t, K.one + .26, K.one + .62)) * al; line("One left", ox, oy, C, { amb: 2.4, a: w, lpow: 1, lp: [x, y], lrad: 300 }, 150); }
    G.lampDot(x, y, r * (1 - .1 * bl) * (1 + .55 * foc), 6.5 * lit, .3 + .7 * (1 - g)); } };

/* one dot, waiting */
G.scenes.lone = { draw(G, { t, p, a, T }) { const r = a.r ? a.r(p, t) : 15, k = a.k ? a.k(p, t) : 1; G.fog(960, 540, r, k * .8, T); G.lampDot(960, 540, r, 6.5 * k); if (a.over) a.over(G, { t, p, T }); } };
/* the typing dot: black on white */
const PT = frag(`uniform float r; uniform vec2 jit; in vec2 uv; out vec4 o; void main(){vec2 s=vec2(gl_FragCoord.x+jit.x,res.y-gl_FragCoord.y+jit.y)-res*.5;float d=length(s);float a=ss(r+.7,r-.7,d);vec3 bg=vec3(3.4)*(1.-.10*ss(300.,1100.,d));vec3 k=vec3(.004)+vec3(.05,.055,.065)*pow(max(0.,1.-abs(d-r*.93)/(r*.09)),2.)*max(0.,dot(normalize(s+1e-3),vec2(-.6,-.8)));o=vec4(mix(bg,k,a),1);}`, "think");
G.scenes.think = { draw(G, { t, p, a, T }) { full(PT, { r: a.r ? a.r(p, t) : 270 }); if (a.over) a.over(G, { t, p, T }); } };

/* thirteen lights on a walking body: 1973, Johansson. J = frames x 13 x [x,y,depth] in px */
let J = null; G.scenes.joints = { async init() { try { J = await (await fetch("assets/robot/joints.json")).json(); } catch (_) { J = null; } }, draw(G, { t, p, a, T }) { if (!J) return; const F = J.frames, i = (a.from || 0) + t * 60 * (a.rate || 1), k = Math.floor(i), f = i - k, A = F[clamp(k, 0, F.length - 1)], B = F[clamp(k + 1, 0, F.length - 1)]; const gr = a.grow ? a.grow(p, t) : 1; A.forEach((q, n) => { const w = B[n], x = lerp(q[0], w[0], f), y = lerp(q[1], w[1], f); const u = a.in ? outExpo(prog(t, 0, a.in)) : 1; G.lampDot(lerp(960, x, u), lerp(540, y, u), 13 * gr, 6, 0); }); if (a.over) a.over(G, { t, p, T }); } };

/* words */
const S3 = G.target(1920, 1080); const PO = frag(`uniform sampler2D w,s; uniform float lo,hi,on,mir; in vec2 uv; out vec4 o; void main(){vec4 a=texture(w,uv);vec3 c=pow(textureLod(s,vec2(uv.x,1.-uv.y),0.).rgb,vec3(2.2));float l=max(c.r,max(c.g,c.b));float k=mix(1.,ss(lo,hi,l),on);o=a*k;}`, "occl");
/** Set a giant word; o.behind = plate url hides it behind that plate's dark shapes. */
G.word = (s, o = {}) => { const { px = 560, x = 960, y, behind, lo = .0012, hi = .006, k = 2.8, col = [1, .985, .96], a = 1, sc = 1, blur = 0, weight = 700, sx = 1, lines } = o; const L = lines || [s], T0 = G.text(L[0], px, { weight }); const lh = px * .92, y0 = y ?? 540 + px * .25 - (L.length - 1) * lh / 2; const S = G.cur; if (behind) { G.bind(S3); G.clear(0, 0, 0, 0); } L.forEach((q, i) => G.type(G.text(q, px, { weight }), x, 540 + (y0 + i * lh - 540) * sc, { s: sc, sx, col, amb: k, a, blur })); if (behind) { G.bind(S); const pl = G.cached && G.cached(behind); full(PO, { w: S3, s: pl || G.black, lo, hi, on: pl ? 1 : 0 }, "over"); } return { w: T0.width * sc, y: y0, xh: y0 - px * .25 }; };
/** the caption: after the flash pass, in display values, so it never changes while the picture does */
G.caption = (yr, w, o = {}) => { const px = o.px || 64, a = yr && tx(yr, px), b = w && tx(w, px), gap = a && b ? px * .31 : 0, W = (a ? a.width : 0) + gap + (b ? b.width : 0), x = 960 - W / 2, y = o.y || 948, k = o.ink ? [.02, .02, .02] : [1, 1, 1]; if (!o.ink) G.full(POOL, { k: o.pool ?? .62, hw: W / 2, cy: y - 22 }, "over"); if (a) G.type(a, x, y, { align: 0, col: k, a: o.ink ? .5 : .62 }); if (b) G.type(b, x + (a ? a.width : 0) + gap, y, { align: 0, col: k, a: 1 }); };
/** year and one word, always in the same place */
const POOL = G.frag(`uniform float k,hw,cy; in vec2 uv; out vec4 o; void main(){vec2 q=vec2((uv.x-.5)*res.x,(1.-uv.y)*res.y-cy);q.x=max(abs(q.x)-hw,0.);float a=k*exp(-dot(q/vec2(150.,74.),q/vec2(150.,74.)));o=vec4(0.,0.,0.,a);}`, "pool");
G.label = (yr, w, o = {}) => { const px = o.px || 64, a = tx(yr, px), b = w && tx(w, px), gap = px * .31, W = a.width + (b ? gap + b.width : 0), x = 960 - W / 2, c = o.ink ? [0, 0, 0] : [1, 1, 1]; if (o.pool) G.full(POOL, { k: o.pool, hw: W / 2, cy: 926 }, "over"); G.type(a, x, 948, { align: 0, amb: o.ink ? 1 : o.yr || .55, a: o.ink ? .94 : 1, col: c }); if (b) G.type(b, x + a.width + gap, 948, { align: 0, amb: 2.4, col: c }); };
})();
