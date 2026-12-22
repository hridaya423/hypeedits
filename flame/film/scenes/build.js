(() => { const { gl, M, W, H, frag, full, target, texFrom, bind } = G, TALL = H > W;
const FIRE = `uniform sampler2D fire; uniform float fk,fz; uniform vec2 fp; vec3 fireAt(vec2 p){p=(p-fp)/vec2(fz)+fp;vec2 a=vec2(res.x/res.y,1.);p.x=(p.x-.5)*a.x/(16./9.)+.5;if(p.x<0.||p.x>1.||p.y<0.||p.y>1.)return vec3(0);vec3 e=texture(fire,p).rgb;return (exp(e*8.00670)-1.)/50.*fk;}`;
G.FIRE = FIRE;
/* the wall: slope.xy, albedo, letters; baked once a line */
const PBase = frag(`uniform sampler2D ink,plas; in vec2 uv; out vec4 o;
float a(vec2 p){vec2 q=vec2(p.x,1.-p.y);vec4 m=textureLod(ink,q,1.6),n=textureLod(ink,q,3.);return m.a*m.g*.6+n.a*n.g*.4;}
void main(){vec2 e=vec2(1.2)/res;vec2 g=vec2(a(uv+vec2(e.x,0))-a(uv-vec2(e.x,0)),a(uv+vec2(0,e.y))-a(uv-vec2(0,e.y)))/(2.*e.y)*.0052;
vec2 q=vec2((uv.x-.5)*res.x,(.5-uv.y)*res.y)/2048.+.5;vec3 t=texture(plas,q).rgb;vec2 s=(t.rg*255.-128.)/160.;float tone=1.+(t.b*255.-128.)/128./1.2;
vec4 k=texture(ink,vec2(uv.x,1.-uv.y));float wear=smoothstep(.10,.42,fbm(q*19.+4.)*.9+dot(s,vec2(.5,.5))*1.3+(tone-1.)*1.2);o=vec4(s+g,clamp(tone,.5,1.5),k.a*mix(1.,mix(.66,1.,wear),k.g));}`, "base");
const PWall = frag(`uniform sampler2D base; uniform vec3 lp,lq; uniform float li,lj,ember,stick,txt,amb,cuty; uniform vec2 foot; ` + FIRE + ` in vec2 uv; out vec4 o;
const vec3 fc=vec3(1.,.40,.115);vec3 lamp(vec3 lp,float li,vec2 p,vec3 N,float al){vec3 d=lp-vec3(p,0.);float r2=dot(d,d);return al*li*max(dot(N,d*inversesqrt(r2)),0.)/(pow(r2,.64)+.030)*fc;}
void main(){vec2 as=vec2(res.x/res.y,1.);vec2 p=uv*as;vec4 b=texture(base,uv);vec3 N=normalize(vec3(b.xy*1.7,1.));float al=mix(.040*b.z,1.30*mix(1.,b.z,.5),b.w*txt);
vec3 c=lamp(lp,li,p,N,al)+lamp(lq,lj,p,N,al);c+=al*amb*vec3(1.,.4,.12);
vec2 s=p-foot;float w=.0068;s.x-=s.y*.02;if(s.y<.004&&stick>0.){float x=s.x/w;float in_=smoothstep(1.,.86,abs(x))*smoothstep(-cuty,-cuty*.45,s.y);float dd=max(-s.y,.004);float k=(li+lj*2.)*.055/(dd*dd*9.+.02);float grain=.75+.4*vn(vec2(s.x*900.,s.y*26.));float ch=smoothstep(-.095,-.02,s.y+.02*vn(vec2(s.x*300.,s.y*90.)));vec3 wd=mix(vec3(.60,.36,.17),vec3(.018),ch);vec3 lit=wd*grain*k*fc*(.35+.65*sqrt(max(0.,1.-x*x)))*.5;c=mix(c,lit,in_*stick);}
vec2 hd=(p-foot-vec2(0.,-.012))/vec2(.0125,.018);float hr=length(hd);if(hr<1.2&&stick>0.){float in_=smoothstep(1.,.86,hr)*stick;float cr=fbm(hd*3.+7.),c2=fbm(hd*7.+2.);vec3 hc=vec3(.012)*(li+lj)*3.*fc*(1.-hr*.6);float g=pow(max(cr*1.7-.30+.25*(ember-1.),0.),1.5)*(1.25-hr*hr*.8)*(.6+.8*c2);hc+=ember*mix(vec3(1.,.115,.012),vec3(1.,.42,.10),clamp(ember*.32-.2,0.,1.))*g*9.;c=mix(c,hc,in_);}
c+=fireAt(vec2(uv.x,1.-uv.y));o=vec4(c,1);}`, "wall");
const WALL = "assets/fire/wall.png", bases = new Map();
const line = (L, R, src) => { const key = [L, R, src].join("|"); if (bases.has(key)) return bases.get(key);
  const c = document.createElement("canvas"); c.width = W; c.height = H; const x = c.getContext("2d"), fx = W / 2, fy = H * (1 - G.build.y0); x.fillStyle = "#fff"; x.textBaseline = "alphabetic";
  const set = (px, w, tr) => { x.font = `${w} ${px}px Figtree`; x.letterSpacing = `${tr * px}px`; }, rows = (s, X, y, px) => s.split("\n").forEach((r, i, a) => x.fillText(r, X, y + (i - (a.length - 1) / 2) * px * .98));
  if (TALL) { const px = 104, all = (L + "\n" + R.replace("\n", " ")).split("\n").filter(Boolean), y = fy + 300; set(px, 600, -.045); x.textAlign = "center"; all.forEach((r, i) => x.fillText(r, fx, y + i * px * .98)); set(34, 500, .004); x.fillStyle = "#f00"; x.globalAlpha = .78; x.fillText(src, fx, y + (all.length - 1) * px * .98 + 74); }
  else { const gap = 178, px = 108, y = fy - 66; set(px, 600, -.045); x.textAlign = "right"; rows(L, fx - gap, y, px); x.textAlign = "left"; rows(R, fx + gap - 6, y, px); set(27, 500, .004); x.fillStyle = "#f00"; x.globalAlpha = .78; x.fillText(src, fx + gap, y + (R.split("\n").length - 1) * px * .49 + 62); }
  const ink = texFrom(c), t = target(W, H), keep = G.cur; bind(t); const j = G.jit; full(PBase, { ink, plas: G.cached(WALL) }); G.jit = j; bind(keep); gl.deleteTexture(ink.tex); bases.set(key, t); return t; };
const n4 = k => String(k).padStart(4, "0"), fr = t => { const k = Math.max(1, Math.min(G.fireN.act1 || 1, Math.floor(t * 60 + 1e-3) + 1)), s = G.fireStep || 1; return Math.floor((k - 1) / s) * s + 1; }, url = t => t < G.build.out ? `assets/fire/act1/${n4(fr(t))}.jpg` : null;
const at = t => { const g = G.fireLogs.act1, i = M.clamp(t * 60, 0, g.length - 1), a = g[Math.floor(i)], b = g[Math.min(g.length - 1, Math.ceil(i))], f = i % 1; return a.map((v, k) => v + (b[k] - v) * f); };
G.flareRef = u => 1.6 + 6.5 * Math.exp(-u * 3.2);
const FL = t => t < G.build.strike.b - .04 || t > 1.25 ? null : `assets/fire/flare/${n4(Math.min(100, Math.floor((t - G.build.strike.b + .04) * 60 * 1.5) + 1))}.jpg`;
G.scenes.build = { need: T => [WALL, url(T), FL(T)].filter(Boolean), draw(g, { T, a }) { const t = T, B = G.build, l = B.lines.findLast(q => t >= q.t) || B.lines[0], live = t < B.out; let [E, x, y] = live ? at(t) : [0, 960, 648]; if (!E) { x = 960; y = 640; } if (t > B.die) [, x, y] = at(B.die);
  const big = M.clamp(Math.sqrt(E) * .22, .02, .3), em = B.ember(t), S = B.strike, p = M.prog(t, S.a, S.b), hx = -.34 * (1 - M.outCubic(p)), fx = W / H / 2, foot = [fx + hx, B.y0 - .008 + .006 * (1 - p)], sp = t < S.b + .2 ? M.prog(t, S.a, S.a + .05) * (1 - M.prog(t, S.b, S.b + .18)) * (.6 + .5 * M.hash(Math.floor(t * 60))) : 0, z = TALL ? 1.32 - .12 * M.smooth(M.prog(t, G.bar(4) + .2, G.bar(4) + 1.4)) - .20 * M.smooth(M.prog(t, G.bar(6) + .2, G.bar(6) + 1.6)) : 1;
  full(PWall, { base: line(l.L, l.R, l.src || ""), fire: (live && G.cached(url(t))) || G.black, fk: live ? 1.7 : 0, fz: z, fp: [.5, 1 - B.y0], lp: [fx + (x - 960) / 1080 * z, B.y0 + (1 - y / 1080 - .40) * z, .13 + big * .5], li: Math.max(B.li(E, t), t > B.die ? .111 * Math.exp((B.die - t) * 9) : 0) * (TALL ? 1.25 : 1) * (1.35 - .35 * M.prog(t, G.bar(2) + .1, G.bar(2) + .5)) + (t > S.b - .04 ? .55 * Math.exp(-(t - S.b + .04) * 5.5) : 0), lq: [foot[0], foot[1], em > 0 ? .02 : .06], lj: em * .00035 + sp * .012, foot, stick: 1, cuty: TALL ? .115 : 9, txt: M.prog(t, l.t, l.t + .05) * (1 - M.prog(t, B.die + .06, B.out)), amb: 0, ember: em + sp * 2.4 });
  const fl = FL(t); if (fl) { const u = t - S.b + .04; G.layer(fl, { k: 7 * Math.exp(-u * 11) * (1 - M.smooth(M.prog(u, .09, .27))), z: .20 + .22 * u, c: [.468, .405], off: [0, B.y0 - .5 + .012 + .05 * u], red: .62, gam: 2.6, ref: G.flareRef(u), fe: .16 }); }
  for (const b of B.sparks) G.sparks(t - b.t, { ...b, o: b.follow ? foot : [fx, B.y0 + (b.y || 0)] });
  if (t > B.out - .2) G.smoke(t - B.out + .2, B.draw - B.out + .2, [fx, B.y0 - .004], [.0052 * B.smoke(t), .0026 * B.smoke(t), .0012 * B.smoke(t)]); } };
})();
