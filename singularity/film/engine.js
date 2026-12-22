(() => {
const W = 1920, H = 1080, FPS = 60;
const canvas = document.getElementById("film");
const gl = canvas.getContext("webgl2", { antialias: false, alpha: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
if (!gl) throw new Error("WebGL2 missing");
gl.getExtension("EXT_color_buffer_float"); gl.getExtension("OES_texture_float_linear"); gl.getExtension("EXT_float_blend");
const aniso = gl.getExtension("EXT_texture_filter_anisotropic");

const M = {
  clamp: (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp: (a, b, t) => a + (b - a) * t,
  prog: (t, a, b) => M.clamp((t - a) / (b - a)),
  outExpo: x => x >= 1 ? 1 : 1 - 2 ** (-10 * x), inExpo: x => x <= 0 ? 0 : 2 ** (10 * x - 10), outCubic: x => 1 - (1 - x) ** 3, outQuint: x => 1 - (1 - x) ** 5,
  inCubic: x => x ** 3, inQuint: x => x ** 5, io: x => x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2, ioQuint: x => x < .5 ? 16 * x ** 5 : 1 - (-2 * x + 2) ** 5 / 2, smooth: x => x * x * (3 - 2 * x),
  hash: n => { let x = Math.imul((n | 0) ^ 0x9e3779b9, 0x85ebca6b); x ^= x >>> 13; x = Math.imul(x, 0xc2b2ae35); x ^= x >>> 16; return (x >>> 0) / 4294967296; },
  rng: s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; },
};

const HEAD = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
uniform vec2 res;
#define PI 3.14159265359
#define TAU 6.28318530718
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec2 h22(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.xx+q.yz)*q.zy);}
float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float vn3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<6;i++){s+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
float fbm3(vec3 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*vn3(p);p=p*2.03+vec3(7.1,3.3,1.7);a*=.5;}return s;}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
`;
const VS = `#version 300 es
out vec2 uv; void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);uv=p*.5+.5;gl_Position=vec4(p,0,1);}`;

function compile(vs, fs, name = "") {
  const p = gl.createProgram();
  for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
    const sh = gl.createShader(t); gl.shaderSource(sh, s); gl.compileShader(sh);
    if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) { const L = gl.getShaderInfoLog(sh), n = +(L.match(/0:(\d+)/) || [])[1]; throw new Error(name + " " + L + "\n" + s.split("\n").slice(Math.max(0, n - 3), n + 2).join("\n")); }
    gl.attachShader(p, sh);
  }
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(name + " " + gl.getProgramInfoLog(p));
  const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
  for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i), k = a.name.replace(/\[0\]$/, ""); u[k] = { loc: gl.getUniformLocation(p, a.name), type: a.type, size: a.size }; }
  return { p, u, name };
}
const frag = (fs, name) => compile(VS, HEAD + fs, name);
function setU(P, o) {
  let unit = 0;
  for (const k in o) {
    const d = P.u[k]; if (!d) continue; const v = o[k], l = d.loc;
    switch (d.type) {
      case gl.FLOAT: d.size > 1 ? gl.uniform1fv(l, v) : gl.uniform1f(l, v); break;
      case gl.FLOAT_VEC2: gl.uniform2fv(l, v); break; case gl.FLOAT_VEC3: gl.uniform3fv(l, v); break; case gl.FLOAT_VEC4: gl.uniform4fv(l, v); break;
      case gl.INT: case gl.BOOL: gl.uniform1i(l, v); break; case gl.FLOAT_MAT4: gl.uniformMatrix4fv(l, false, v); break; case gl.FLOAT_MAT3: gl.uniformMatrix3fv(l, false, v); break;
      case gl.SAMPLER_2D: gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, v.tex || v); gl.uniform1i(l, unit++); break;
    }
  }
}
const vaoEmpty = gl.createVertexArray();
function target(w, h, fmt = gl.RGBA16F, depth = false) {
  const tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texStorage2D(gl.TEXTURE_2D, 1, fmt, w, h);
  for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
  const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
  if (depth) { const rb = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, rb); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, rb); }
  return { tex, fb, w, h };
}
const bind = t => { gl.bindFramebuffer(gl.FRAMEBUFFER, t ? t.fb : null); gl.viewport(0, 0, t ? t.w : W, t ? t.h : H); cur = t; };
let cur = null;
const clear = (r = 0, g = 0, b = 0, a = 1) => { gl.clearColor(r, g, b, a); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); };
const blend = m => { if (!m) gl.disable(gl.BLEND); else { gl.enable(gl.BLEND); gl.blendEquation(gl.FUNC_ADD); m === "add" ? gl.blendFunc(gl.ONE, gl.ONE) : gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); } };
function full(P, o = {}, bl = null) { blend(bl); gl.useProgram(P.p); gl.bindVertexArray(vaoEmpty); setU(P, { res: [cur ? cur.w : W, cur ? cur.h : H], jit: G.jit, ...o }); gl.drawArrays(gl.TRIANGLES, 0, 3); }

function texFrom(src, { mip = true, wrap = gl.CLAMP_TO_EDGE, fmt = gl.RGBA8, srgb = false } = {}) {
  const tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
  gl.texImage2D(gl.TEXTURE_2D, 0, srgb ? gl.SRGB8_ALPHA8 : fmt, gl.RGBA, gl.UNSIGNED_BYTE, src);
  if (mip) gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wrap); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wrap);
  if (aniso) gl.texParameterf(gl.TEXTURE_2D, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 8);
  return { tex, w: src.width, h: src.height };
}

const texts = new Map(); let G_inkPoints;
function text(str, px, { weight = 600, track = -.045, font = "Figtree", res = 1 } = {}) {
  const key = [str, px, weight, track, font, res].join("|"); if (texts.has(key)) return texts.get(key);
  const c = document.createElement("canvas"), x = c.getContext("2d"), s = px * res, pad = Math.ceil(s * .3);
  const setup = () => { x.font = `${weight} ${s}px ${font}`; x.letterSpacing = `${track * s}px`; x.textBaseline = "alphabetic"; x.fontKerning = "normal"; };
  setup(); const w = x.measureText(str).width - track * s, xs = [...str].map((_, i) => x.measureText(str.slice(0, i)).width / res);
  c.width = Math.ceil(w + pad * 2); c.height = Math.ceil(s * 1.5 + pad); setup(); x.fillStyle = "#fff"; const base = Math.ceil(s * 1.05 + pad * .5); x.fillText(str, pad, base);
  const t = texFrom(c); const r = { ...t, res, str, px, width: w / res, pad: pad / res, base: base / res, xs, qw: c.width / res, qh: c.height / res }; texts.set(key, r); return r;
}
/** n random points inside the set type, centred, scaled to `width`; lines may be an array. edge > 0 crowds that share of 10 onto the outline. */
G_inkPoints = (str, n, width, edge = 0, { px = 300, weight = 700, lead = .92, seed = 5 } = {}) => { const L = [].concat(str), T = L.map(s => text(s, px, { weight })), W0 = Math.max(...T.map(t => t.width)), lh = px * lead, c = document.createElement("canvas"); c.width = Math.ceil(W0 + 40); c.height = Math.ceil(lh * L.length + px * .6); const x = c.getContext("2d", { willReadFrequently: true }); x.font = `${weight} ${px}px Figtree`; x.letterSpacing = `${-.045 * px}px`; x.fillStyle = "#fff"; L.forEach((s, i) => x.fillText(s, 20 + (W0 - T[i].width) / 2, px * .95 + i * lh)); const im = x.getImageData(0, 0, c.width, c.height).data, w = c.width, h = c.height, at = (i, j) => i >= 0 && j >= 0 && i < w && j < h && im[(j * w + i) * 4 + 3] > 127; let y0 = h, y1 = 0; for (let j = 0; j < h; j++) for (let i = 0; i < w; i += 2) if (at(i, j)) { y0 = Math.min(y0, j); y1 = Math.max(y1, j); } const cx = w / 2, cy = (y0 + y1) / 2, k = width / W0, R = M.rng(seed), o = new Float32Array(n * 2), ed = 4; for (let q = 0; q < n;) { const u = R() * w, v = y0 + R() * (y1 - y0 + 1), i = u | 0, j = v | 0; if (!at(i, j)) continue; const e = !(at(i - ed, j) && at(i + ed, j) && at(i, j - ed) && at(i, j + ed)); if (!e && R() < edge / 10) continue; o[q * 2] = (u - cx) * k; o[q * 2 + 1] = (v - cy) * k; q++; } return o; };
const PQ = compile(`#version 300 es
uniform vec4 rect; uniform vec2 piv; uniform vec4 mat; uniform vec2 off,jit,persp; out vec2 q,scr; out float ww;
void main(){vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1);q=c;vec2 p=rect.xy+c*rect.zw-piv;p=vec2(mat.x*p.x+mat.y*p.y,mat.z*p.x+mat.w*p.y);float w=1.+dot(p,persp);p=p/w+piv+off;scr=p;ww=w;gl_Position=vec4(((p+jit)/vec2(960.,540.)-1.)*vec2(1,-1),0,1);}`, HEAD + `
uniform sampler2D tx; uniform vec3 col; uniform float alpha,amb,lpow,lrad,blur,sweep,soft; uniform vec2 lpos; uniform vec4 clip; in vec2 q,scr; in float ww; out vec4 o;
void main(){float a=blur>0.?textureLod(tx,q,blur).a:texture(tx,q).a;
if(blur>0.){vec2 e=exp2(blur)/vec2(textureSize(tx,0));a=0.;for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)a+=textureLod(tx,q+vec2(i,j)*e*.6,blur).a*(i==0&&j==0?.25:(i==0||j==0?.125:.0625));}
float L=amb; if(lpow>0.){float d=length(scr-lpos);L+=lpow*exp(-pow(d/lrad,1.6));}
if(sweep>-1.)a*=1.-smoothstep(sweep,sweep+soft,q.x); if(scr.x<clip.x||scr.x>clip.z||scr.y<clip.y||scr.y>clip.w)a=0.;
a*=alpha; o=vec4(col*L*a,a);}`, "text");
/** Draw text. x,y = anchor of the baseline (align centre by default); scale about the anchor. */
function type(t, x, y, o = {}) {
  const { s = 1, sx = 1, r = 0, col = [1, 1, 1], a = 1, align = .5, amb = 1, lpow = 0, lrad = 300, lpos = [0, 0], blur = 0, sweep = -2, soft = .05, skew = 0, persp = [0, 0], mode = "over", clip = [-1e5, -1e5, 1e5, 1e5] } = o;
  if (a <= 0.001) return; const c = Math.cos(r) * s, n = Math.sin(r) * s;
  blend(mode); gl.useProgram(PQ.p); gl.bindVertexArray(vaoEmpty);
  setU(PQ, { tx: t, rect: [x - t.pad - t.width * align, y - t.base, t.qw, t.qh], piv: [x, y], mat: [c * sx, -n + skew * s, n * sx, c], off: [0, 0], jit: G.jit, persp, col, alpha: a, amb, lpow, lrad, lpos, blur, sweep, soft, clip });
  gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
}

/* post */
const PDown = frag(`uniform sampler2D s; uniform vec2 px; uniform float first; in vec2 uv; out vec4 o; vec3 S(vec2 d){vec3 c=texture(s,uv+d*px).rgb;return first>0.?c/(1.+max(c.r,max(c.g,c.b))*.04):c;}
void main(){vec3 a=S(vec2(-1,-1))+S(vec2(1,-1))+S(vec2(-1,1))+S(vec2(1,1));vec3 b=S(vec2(-2,-2))+S(vec2(2,-2))+S(vec2(-2,2))+S(vec2(2,2));vec3 c=S(vec2(-2,0))+S(vec2(2,0))+S(vec2(0,-2))+S(vec2(0,2));o=vec4(a*.125+b*.03125+c*.0625+S(vec2(0))*.125,1);}`, "down");
const PUp = frag(`uniform sampler2D s,base; uniform vec2 px; uniform float k; in vec2 uv; out vec4 o; void main(){vec3 c=vec3(0);for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)c+=texture(s,uv+vec2(i,j)*px).rgb*float((2-abs(i))*(2-abs(j)))/16.;o=vec4(mix(texture(base,uv).rgb,c,k),1);}`, "up");
const PAcc = frag(`uniform sampler2D s; uniform float w; in vec2 uv; out vec4 o; void main(){vec3 c=texture(s,uv).rgb;c=clamp(c,0.,400.);if(any(isnan(c)))c=vec3(0);o=vec4(c*w,w);}`, "acc");
const PPost = frag(`uniform sampler2D s,b0,b1,b2; uniform float bloom,hal,ca,vig,grain,expo,frame,flash,zoom,ang,rad,sat,lift,streak,inv; uniform vec2 shake; uniform vec3 tint; in vec2 uv; out vec4 o;
vec3 tone(vec3 x){x*=expo;float m=max(x.r,max(x.g,x.b));vec3 pc=1.-exp(-x);float mt=1.-exp(-m);vec3 hp=x/max(m,1e-5)*mt;hp=mix(hp,vec3(mt),smoothstep(1.2,7.,m)*.85);return mix(pc,hp,.72);}
void main(){vec2 a=vec2(res.x/res.y,1);vec2 c=(uv-.5)*a;c=rot(ang)*c/zoom;vec2 p=c/a+.5+shake;float r2=dot(c,c);
vec3 col=vec3(0);int N=rad>.0005?14:1;float wt=0.;for(int i=0;i<N;i++){float f=N>1?(float(i)+h21(gl_FragCoord.xy+frame))/float(N):0.;vec2 q=(p-.5)*(1.-rad*f)+.5;vec2 d=(q-.5)*ca*(.3+r2);col+=vec3(texture(s,q+d).r,texture(s,q).g,texture(s,q-d).b);wt+=1.;}col/=wt;
vec3 B=texture(b0,p).rgb;vec3 HL=texture(b1,p).rgb;col=mix(col,B,bloom);col+=HL*vec3(1.,.32,.12)*hal;
if(streak>0.){vec3 k=vec3(0);for(int i=-24;i<=24;i++){float f=float(i)/24.;k+=texture(b2,p+vec2(f*.42*sign(f)*f*sign(f),0)*vec2(1.,0.)).rgb*exp(-f*f*3.);}col+=k/24.*streak*vec3(.55,.8,1.);}
col=mix(vec3(dot(col,vec3(.2126,.7152,.0722))),col,sat)*tint;
col*=1.-vig*smoothstep(.12,1.05,r2);col=tone(col);col=mix(col,vec3(1),flash);col=mix(col,1.-col,inv);col=pow(max(col,0.),vec3(1./2.2));
float l=dot(col,vec3(.3,.6,.1));vec2 gp=gl_FragCoord.xy;float g=(h21(gp+vec2(frame*17.3,frame*5.7))+h21(gp*.5+vec2(frame*3.1,-frame*9.2))-1.);col+=g*grain*(.35+.65*(1.-abs(l*2.-1.)))+lift*0.;
col+=(h21(gp+frame*1.37)-.5)/255.;o=vec4(col,1);}`, "post");

const S0 = target(W, H, gl.RGBA16F, true), S1 = target(W, H, gl.RGBA16F, true), S2 = target(W, H, gl.RGBA16F, true), AC = target(W, H, gl.RGBA32F), OUT = target(W, H, gl.RGBA8);
const mips = [], ups = []; for (let i = 1; i <= 7; i++) { mips.push(target(W >> i, H >> i)); ups.push(target(W >> i, H >> i)); }

function post(o) {
  let src = AC;
  mips.forEach((m, i) => { bind(m); full(PDown, { s: src, px: [1 / src.w, 1 / src.h], first: i ? 0 : 1 }); src = m; });
  let up = mips[6]; for (let i = 5; i >= 0; i--) { bind(ups[i]); full(PUp, { s: up, base: mips[i], px: [1 / up.w, 1 / up.h], k: .62 }); up = ups[i]; }
  const { fx, ...rest } = o; o = rest; bind(fx ? OUT : null);
  full(PPost, { s: AC, b0: ups[0], b1: ups[3], b2: mips[3], bloom: .1, hal: .035, ca: .004, vig: .5, grain: .045, expo: 1, frame: Math.round(o.T * FPS), flash: 0, zoom: 1, ang: 0, rad: 0, sat: 1, lift: 0, streak: 0, inv: 0, shake: [0, 0], tint: [1, 1, 1], ...o });
  if (fx) { bind(null); G.fxPass(OUT, fx, Math.round(o.T * FPS)); }
}

const jx = [], jy = []; { const h = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; }; for (let i = 1; i <= 64; i++) { jx.push(h(i, 2) - .5); jy.push(h(i, 3) - .5); } }

const G = { ins: [], gl, W, H, FPS, M, jit: [0, 0], frag, compile, full, setU, blend, bind, clear, target, texFrom, text, type, inkPoints: G_inkPoints, S0, S1, S2, AC, vaoEmpty, get cur() { return cur; }, scenes: {}, edit: [], assets: {} };

/* An edit entry: { id, sc, t0, t1, n (sub-frames), a (args), px (post overrides or fn), out:{type:'slash',d} } */
/** G.ins = flashes over the edit, same fields as an edit entry; the last one listed wins. */
G.insAt = t => { let r = null; for (const e of G.ins) if (t >= e.t0 && t < e.t1) r = e; return r; };
G.renderAt = T => {
  T = Math.max(0, T); const f = Math.floor(T * FPS + 1e-4) / FPS, mid = f + .5 / FPS;
  const E = G.edit; let i = E.findIndex(e => mid >= e.t0 && mid < e.t1); if (i < 0) i = E.length - 1; const base = E[i], fl = G.insAt(mid), e = fl || base;
  const N = e.n || 8, sh = e.sh ?? .5; bind(AC); clear(0, 0, 0, 0);
  for (let k = 0; k < N; k++) {
    G.jit = [jx[k], jy[k]]; const t = Math.min(e.t1 - 1e-5, Math.max(e.t0, f + sh / FPS * ((k + .5) / N)));
    G.sub = k; bind(S0); clear(); gl.disable(gl.DEPTH_TEST); fl ? G.scenes[e.sc].draw(G, { t: t - e.t0, d: e.t1 - e.t0, p: Math.min(1, (t - e.t0) / (e.t1 - e.t0)), T: t, a: e.a || {}, e, i, rest: e.t1 - t }) : G.shot(e, t, i); if (G.after) { bind(S0); G.after(mid); } bind(AC); full(PAcc, { s: S0, w: 1 / N }, "add");
  }
  G.jit = [0, 0]; const P = { ...(G.post ? G.post(mid, e, i, fl) : {}), ...(typeof e.px === "function" ? e.px(mid - e.t0, e) : e.px || {}) };
  if (G.fxAt) { const x = G.fxAt(mid); if (x || P.fx) P.fx = { ...(P.fx || {}), ...(x || {}) }; } post({ T: f, ...P }); if (G.top) { bind(null); G.top(mid, base, fl, P.fx); }
};
G.shot = (e, t, i) => { const sc = G.scenes[e.sc]; if (!sc) { clear(.2, 0, .2); return; } sc.draw(G, { t: t - e.t0, d: e.t1 - e.t0, p: Math.min(1, (t - e.t0) / (e.t1 - e.t0)), T: t, a: e.a || {}, e, i, rest: e.t1 - t }); };
window.G = G;
})();
