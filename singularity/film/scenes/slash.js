(() => { const { gl, frag, full, M } = G;
const PS = frag(`uniform sampler2D a,b; uniform vec2 p0,n; uniform float gap,heat,w,sep,k; uniform vec3 col; in vec2 uv; out vec4 o; void main(){vec2 s=vec2(gl_FragCoord.x,res.y-gl_FragCoord.y);float d=dot(s-p0,n);float sg=d>=0.?1.:-1.;vec2 q=s-n*sg*gap;float dq=dot(q-p0,n);bool open=abs(d)<gap;vec3 A=vec3(0);{vec2 u=q/res;A=texture(a,vec2(u.x,1.-u.y)).rgb;}vec3 B=texture(b,uv).rgb;vec3 c=open?B:A*k;
 float e=abs(abs(d)-gap);float core=exp(-pow(e/w,2.)*3.)+.05*exp(-e/(w*5.))+.0028*exp(-e/(w*20.));c+=col*core*heat;o=vec4(c,1);}`, "slash");
/** Composite S1 over S2, split along a line: gap in px each side. */
G.slashFx = (o) => full(PS, { a: G.S1, b: G.S2, k: 1, w: 3, col: [1, 1, 1], heat: 0, gap: 0, ...o });
const base = G.shot;
/* e.cut = { d: seconds, ang, col, at:[x,y], hold } splits this shot open over the next one during its first d seconds (the shot starts d early underneath). */
G.shot = (e, t, i) => { const pv = G.edit[i - 1]; if (!e.cut || t - e.t0 >= e.cut.d || !pv) { base(e, t, i); return; }
  const c = e.cut, q = M.clamp((Math.floor(t * 60 + 1e-3) / 60 + .5 / 60 - e.t0) / c.d), S = G.cur; const n = [Math.sin(c.ang || 0), -Math.cos(c.ang || 0)];
  G.bind(G.S1); G.clear(); gl.disable(gl.DEPTH_TEST); base(pv, Math.min(t, pv.t1 + c.d), i - 1); G.bind(G.S2); G.clear(); gl.disable(gl.DEPTH_TEST); base(e, t, i); G.bind(S);
  const g = M.outCubic(q) * .82 + M.inCubic(q) * .18; G.slashFx({ p0: c.at || [960, 540], n, gap: (c.lead ? M.inQuint(q) : g) * (c.max || 1250), heat: (c.heat ?? 26) * (1 - q) ** 1.5, w: 2.5 + 5 * (1 - q), col: c.col || [1, 1, 1], k: 1 - .5 * q }); };
/** Show another shot through a round hole of radius r px (additive). */
const PH = frag(`uniform sampler2D a; uniform float r,k; in vec2 uv; out vec4 o; void main(){vec2 s=gl_FragCoord.xy-res*.5;o=vec4(texture(a,uv).rgb*k*ss(r+3.,r-10.,length(s)),0);}`, "peek");
const S3 = G.target(G.W, G.H, gl.RGBA16F, true); G.peek = (e, T, r, k = 1) => { const S = G.cur; G.bind(S3); G.clear(); gl.disable(gl.DEPTH_TEST); const t = T - e.t0; G.scenes[e.sc].draw(G, { t, d: e.t1 - e.t0, p: t / (e.t1 - e.t0), T, a: e.a, e }); G.bind(S); full(PH, { a: S3, r, k }, "add"); };
/* one straight line of light that crosses the frame and cuts the word: q 0..1 */
G.strike = (x0, y0, x1, y1, q, k = 14, w = 5, col = [1, 1, 1]) => { if (q <= 0) return; const h = M.clamp(q) * 1.06; G.line(x0, y0, x1, y1, w * 14, k * .06, { col, head: h, tail: -.3, soft: 1 }); G.line(x0, y0, x1, y1, w, k, { col, head: h, tail: -.3 }); };
})();
