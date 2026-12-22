(() => { const { gl, frag, full, M } = G; const { clamp, lerp } = M;
/* flash treatments over the finished frame. Everything is a function of the frame. */
const FX = frag(`uniform sampler2D s; uniform float mode,amt,cell,ang,seed,split,slice,mos,streak,sy,echo,zoom,thr,wire,frame,rin,rsoft,outk; uniform vec2 at,push; uniform vec3 c0,c1,c2,c3; uniform vec4 r0,r1,r2; uniform float inv; in vec2 uv; out vec4 o;
float L(vec3 c){return dot(c,vec3(.3,.6,.1));}
vec2 bend(vec2 p){ p=(p-at)/zoom+at-push; if(mos>1.){vec2 k=vec2(mos)/res;p=(floor(p/k)+.5)*k;}
 if(slice>0.){float y=p.y*res.y;float b=floor(y/(18.+90.*h11(floor(y/140.)+seed)));float r=h21(vec2(b,seed*7.3));p.x+=(r>.45?(h21(vec2(b*3.1,seed))-.5)*slice:0.);}
 if(streak>0.){float x=floor(p.x*res.x/3.);float n=vn(vec2(x*.013,seed))*.6+vn(vec2(x*.11,seed+9.))*.3+h11(x+seed)*.12;float y0=sy+(n-.5)*.7*min(1.,streak*3.)+(1.-streak)*-1.1;if(p.y<y0)p.y=mix(p.y,y0+.002,min(1.,streak*4.));}
 return p;}
vec3 fetch(vec2 p){vec3 c;if(split>0.){vec2 d=vec2(split/res.x,0);c=vec3(texture(s,p+d).r,texture(s,p).g,texture(s,p-d).b);}else c=texture(s,p).rgb;
 if(echo>0.){for(int i=1;i<7;i++){float k=float(i)/6.;vec3 e=texture(s,(p-at)*(1.-echo*k)+at).rgb;c=max(c,e*(1.-k*.75));}}return c;}
vec3 ramp(float l){return l<.33?mix(c0,c1,l/.33):l<.66?mix(c1,c2,(l-.33)/.33):mix(c2,c3,(l-.66)/.34);}
vec3 look(vec2 p,vec3 c){float l=L(c);int m=int(mode+.5);
 if(m==1)return 1.-c;
 if(m==2)return ramp(clamp((l-thr)*1.12/(1.-thr),0.,1.));
 if(m==3||m==4){vec2 e=vec2(wire)/res;float a=L(fetch(p+vec2(-e.x,e.y))),b=L(fetch(p+vec2(0,e.y))),d=L(fetch(p+vec2(e.x,e.y))),f=L(fetch(p-vec2(e.x,0))),g=L(fetch(p+vec2(e.x,0))),h=L(fetch(p+vec2(-e.x,-e.y))),i=L(fetch(p-vec2(0,e.y))),j=L(fetch(p+vec2(e.x,-e.y)));float gx=d+2.*g+j-a-2.*f-h,gy=a+2.*b+d-h-2.*i-j;float q=ss(.10,.42,length(vec2(gx,gy)));return mix(c0,c3,q);}
 if(m==5){vec2 g=rot(ang)*(uv*res);vec2 id=floor(g/cell)+.5;vec2 ce=(rot(-ang)*(id*cell))/res;float v=L(textureLod(s,bend(ce),0.).rgb);v=clamp((v-thr)/(1.-thr),0.,1.);float r=sqrt(v)*.66;float d=length(g/cell-id);return mix(c0,c3,ss(r+.6/cell*1.2,r-.6/cell*1.2,d)*step(.03,v));}
 if(m==6){float a=L(textureLod(s,p,0.).rgb);float y=uv.y*res.y+(a-.4)*cell*2.6;float q=abs(fract(y/cell)-.5)*2.;float w=.10+.80*a;return mix(c0,c3,ss(w+.16,w-.16,q)*ss(.02,.09,a));}
 if(m==7)return l>thr?c3:c0;
 if(m==8){vec2 id=floor(uv*res/cell);vec2 q=fract(uv*res/cell);float v=L(texture(s,bend((id+.5)*cell/res)).rgb);float n=h21(id+floor(frame/2.));float bar=step(.18,q.x)*step(q.x,.82)*step(.12,q.y)*step(q.y,.88);float gx=step(.5,h21(floor(q*vec2(3.,5.))+id*7.+floor(n*9.)));return mix(c0,mix(c2,c3,v),bar*gx*ss(.05,.5,v));}
 return c;}
bool inR(vec4 r){return r.z>0.&&uv.x>r.x&&uv.x<r.x+r.z&&1.-uv.y>r.y&&1.-uv.y<r.y+r.w;}
void main(){vec2 p=bend(uv);vec3 c=fetch(p),k=look(p,c);if(mode>.5)k=mix(c,k,amt);
 bool any=r0.z>0.||r1.z>0.||r2.z>0.;if(any&&!(inR(r0)||inR(r1)||inR(r2)))k=c;
 if(rin>0.){float d=length((uv-vec2(at.x,at.y))*res);float a=ss(rin+rsoft,rin-rsoft,d);k=mix(outk<0.?texture(s,uv).rgb:vec3(outk),k,a);}
 k=mix(k,1.-k,inv);o=vec4(k+(h21(gl_FragCoord.xy+frame)-.5)/255.,1);}`, "fx");
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255), R = (...h) => ({ mode: 2, c0: hex(h[0]), c1: hex(h[1]), c2: hex(h[2]), c3: hex(h[3]) }), two = (m, a, b, x) => ({ mode: m, c0: hex(a), c3: hex(b), c2: hex(b), ...x });
/** named looks */
const LK = G.looks = {
  inv: { mode: 1 }, heat: R("#050014", "#5a0a8a", "#ff3b12", "#fff3b0"), therm: R("#0613ff", "#00d27a", "#ffe600", "#ff1500"), red: R("#060000", "#5e0402", "#ff2a10", "#ffe6cf"), ember: R("#0a0503", "#4a1a06", "#f0782a", "#fff1da"), gold: R("#080400", "#5a3304", "#ffb020", "#fff6da"), ice: R("#01040a", "#06384f", "#36d6ff", "#f2ffff"), acid: R("#0b0018", "#0d5a2a", "#7dff3c", "#fdffe0"), toxic: R("#00230a", "#0a7a1e", "#ff25e0", "#ffd9ff"), blue: R("#02031a", "#1016a8", "#5a78ff", "#f0f4ff"), violet: R("#0b0020", "#4a10c0", "#b86bff", "#fbeaff"), bone: R("#0b0b0a", "#5c5850", "#c9c3b4", "#f7f3e8"), neg: R("#f4f2ec", "#b9c4cc", "#38424c", "#020304"), negred: R("#fff4ea", "#ff8a5c", "#c81408", "#0c0000"), negblue: R("#eef6ff", "#8cc4ff", "#1246d8", "#00020e"),
  edge: two(3, "#030304", "#ffffff", { wire: 1.6 }), edgeW: two(4, "#f1efe9", "#050505", { wire: 1.6 }), edgeR: two(3, "#080000", "#ff3a1c", { wire: 2 }), edgeG: two(3, "#000400", "#4dff6a", { wire: 1.6 }), edgeB: two(3, "#1a22d8", "#ffffff", { wire: 2 }),
  dots: two(5, "#050506", "#ffffff", { cell: 13, ang: .4 }), dotsW: two(5, "#f3f1ea", "#0a0a0a", { cell: 12, ang: .4 }), dotsV: two(5, "#1a1a12", "#5a3cff", { cell: 26, ang: 0 }), dotsG: two(5, "#062a10", "#3dff5a", { cell: 20, ang: 0 }), dotsR: two(5, "#140000", "#ff2f14", { cell: 18, ang: .3 }), dotsY: two(5, "#1b3cff", "#fff34a", { cell: 24, ang: 0 }), dotsM: two(5, "#0f6e2c", "#ff4fe4", { cell: 22, ang: 0 }),
  lines: two(6, "#050505", "#f6f4ee", { cell: 9 }), linesW: two(6, "#f2f0ea", "#080808", { cell: 9 }), linesR: two(6, "#0a0000", "#ff3818", { cell: 10 }),
  bw: two(7, "#000000", "#ffffff", { thr: .36 }), wb: two(7, "#ffffff", "#000000", { thr: .36 }), rk: two(7, "#0a0000", "#ff2410", { thr: .33 }), code: two(8, "#010301", "#d8ffe0", { cell: 17, c2: hex("#12a838") }),
};
const D0 = { mode: 0, amt: 1, cell: 14, ang: 0, seed: 1, split: 0, slice: 0, mos: 0, streak: 0, sy: .5, echo: 0, zoom: 1, thr: .02, wire: 1.5, rin: 0, rsoft: 1.2, outk: 0, at: [.5, .5], push: [0, 0], c0: [0, 0, 0], c1: [.3, .3, .3], c2: [.7, .7, .7], c3: [1, 1, 1], r0: [0, 0, 0, 0], r1: [0, 0, 0, 0], r2: [0, 0, 0, 0], inv: 0 };
for (const k of ["inv", "neg", "negred", "negblue", "edgeW", "dotsW", "linesW", "wb"]) LK[k].flip = 1;
G.look = (n, x) => ({ ...(typeof n === "string" ? LK[n] : n), ...x });
G.fxPass = (src, o, f) => full(FX, { ...D0, seed: (f * 7.13) % 97, ...o, s: src, frame: f });
/** Absolute-time treatments: G.fxl = [{ t0, t1, fx }] ; later entries win; fx may be a function of (frame index, progress). */
G.fxl = []; G.fxAt = t => { let r = null; for (const e of G.fxl) if (t >= e.t0 && t < e.t1) { const n = Math.floor((t - e.t0) * 60 + 1e-3), v = typeof e.fx === "function" ? e.fx(n, (t - e.t0) / (e.t1 - e.t0)) : e.fx; if (v) r = { ...(r || {}), ...v }; } return r; };

/* footage: frames at assets/foot/<id>/0001.jpg, G.feet[id] = { n, fps, c:[cx,cy,r] } */
const PF = frag(`uniform sampler2D s,b; uniform float gain,mono,zoom,con,black,lim,rotz,hole,soft,bk,edge; uniform vec2 jit,off,piv,hc; uniform vec3 tint; in vec2 uv; out vec4 o;
vec3 g(sampler2D t,vec2 q){vec3 c=textureLod(t,vec2(q.x,1.-q.y),0.).rgb;return pow(c,vec3(2.2));}
void main(){vec2 A=vec2(res.x/res.y,1);vec2 q=uv+(jit*vec2(1,-1))/res;vec2 z=rot(rotz)*((q-vec2(.5))*A)/zoom/A+piv+off;vec3 c=g(s,z);c=mix(c,vec3(dot(c,vec3(.25,.65,.1))),mono);c=max(c-black,0.)/(1.-black);c=pow(c,vec3(con));c=min(lim*(1.-exp(-c/lim*1.25)),.985);c=-log(1.-c)*gain*tint;
 if(z.x<0.||z.x>1.||z.y<0.||z.y>1.)c*=edge;
 if(hole>0.){float d=length((q-hc)*res);float a=ss(hole+soft,hole-soft,d);c=mix(vec3(bk),c,a);}o=vec4(c,1);}`, "foot");
G.feet = {}; const url = (id, k) => `assets/foot/${id}/${String(k).padStart(4, "0")}.jpg`;
const idx = (a, t) => { const F = G.feet[a.id] || { n: 1, fps: 30 }; const k = (a.from || 1) + Math.floor(t * F.fps * (a.rate || 1) + 1e-3); return clamp(a.rev ? (a.from || F.n) - Math.floor(t * F.fps * (a.rate || 1) + 1e-3) : k, 1, F.n); };
G.footNeed = (a, t) => [url(a.id, idx(a, t))];
G.foot = (a, t, p, x = {}) => { const F = G.feet[a.id] || {}, u = url(a.id, idx(a, t)), s = G.cached(u), v = typeof a.o === "function" ? a.o(p, t) : a.o || {}; const c0 = v.ctr && F.c ? [F.c[0], 1 - F.c[1]] : [.5, .5], z0 = x.zoom || v.zoom || 1, zm = z0 < 1 ? z0 : Math.max(z0, Math.min(1.5, ...c0.map(q => .5 / Math.min(q, 1 - q)).sort((m, n) => n - m).slice(0, 1))), mg = .5 / zm, c = c0.map(q => zm < 1 ? .5 : Math.min(1 - mg, Math.max(mg, q))); full(PF, { gain: 1.25, mono: 0, zoom: 1, con: 1.12, black: .004, lim: .93, rotz: 0, hole: 0, soft: 1.5, bk: 0, edge: 0, off: [0, 0], piv: c, hc: [.5, .5], tint: [1, 1, 1], ...v, ...x, zoom: zm, s: s || G.black, b: G.black }); };
G.scenes.foot = { need: G.footNeed, draw(G, { t, p, a, T, e }) { const f = Math.floor(T * 60 + 1e-3) / 60 - e.t0; G.foot(a, Math.max(0, f), p); if (a.over) a.over(G, { t, p, T }); } };
})();
