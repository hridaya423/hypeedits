/* one flame, its neighbours, a field of them, and from high enough the sun they make */
(() => { const { gl, M, W, H, compile, setU, blend, bind, clear, full, frag } = G, P = G.path.P, FOV = 34 * Math.PI / 180, FL = 1 / Math.tan(FOV / 2), ASP = W / H;
const VSH = `#version 300 es
precision highp float; precision highp int;
uniform sampler2D sun; uniform vec3 C,R,U,F; uniform float fl,asp,T,tau,V,d0,ap,hh,kind,far,hit; uniform ivec4 grid; uniform vec2 jit,hw; out vec2 q; flat out float cell,e,round_,mir;
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
void main(){int id=gl_InstanceID;ivec2 g=ivec2(id%grid.x,id/grid.x)+grid.zw;vec2 gf=vec2(g);float h=h21(gf+7.),h2=h21(gf*1.7+31.),h3=h21(gf*2.3+3.);bool one=g==ivec2(0);
vec2 w=gf+(one?vec2(0):(vec2(h2,h3)-.5)*.72);if(abs(g.y)%2==1)w.x+=.5;float r=length(w)*(1.+.16*(h-.5));
float t0=log(1.+r/.9)/4.2+.0;float age=one?9.:tau-t0;float up=smoothstep(0.,.16,age)*(1.+1.3*exp(-max(age,0.)*7.));if(one)up=1.+.55*hit;
vec2 su=(vec2(${P.F[0]}.,${P.F[1]}.)+w)/4096.;float L=textureLod(sun,su,0.).r;L=pow(max(L-.1,0.)/.9,1.7)*2.6;
float size=.75*(one?1.:mix(.62+.62*h2,.55+.8*L,far*.6))*up;float br=mix(one?1.:.75+.5*h3,L*(.55+.9*h2*h2*1.6),far);vec3 p=vec3(w.x,0.,w.y);
br*=1.+2.4*exp(-max(age,0.)*6.)*(one?0.:1.-far)+(one?2.6*hit:0.);q=vec2(gl_VertexID&1,gl_VertexID>>1);float sp=abs(F.y),dist;vec3 X;e=br*step(.001,up);cell=mod(T*39.588+h*640.,64.);mir=!one&&h2>.5?1.:0.;round_=0.;
float d=dot(p+vec3(0,.3*size,0)-C,F);float pxu=fl*hh*.5/max(d,.01);float coc=ap*abs(1.-d0/max(d,.05));float solid=smoothstep(.22,.50,coc/max(max(size,.6)*pxu,1.))*smoothstep(3.,9.,coc);
if(kind<.5){float s=1.-smoothstep(.55,.93,sp);e*=s*(1.-solid);float hgt=size*1.6,wd=hgt*144./256.;X=p+R*(q.x-.5)*wd+vec3(0,1,0)*((q.y-.10)*hgt);}
else if(kind<1.5){float s=max(smoothstep(.55,.93,sp),solid);float rad=mix(size*.17*pxu,max(coc,size*.22*pxu),solid);float en=mix(1.,.030*size*size*pxu*pxu*4.6/max(rad*rad,1.),solid)*s;if(rad<.95){en*=rad*rad/.9;rad=.95;}round_=solid;float ext=mix(2.6,1.15,solid);
 X=p+vec3(0,.3*size,0)+(R*(q.x-.5)+U*(q.y-.5))*2.*rad*ext/pxu;q=(q-.5)*2.*ext;e*=en*mix(2.2,1.,solid);}
else{float ra=2.4*sqrt(size)*(one?1.+1.6*hit:1.);X=p+vec3((q.x-.5)*2.*ra,0.,(q.y-.5)*2.*ra);q=(q-.5)*2.;e*=size*.55;}
vec3 v=X-C;float z=dot(v,F);if(z<.05||e<=0.){gl_Position=vec4(2,2,2,1);return;}gl_Position=vec4(dot(v,R)*fl/asp+jit.x*2./hw.x*z,dot(v,U)*fl+jit.y*2./hw.y*z,0.,z);}`;
const FSH = `#version 300 es
precision highp float; uniform sampler2D atl; uniform float kind,k,far; in vec2 q; flat in float cell,e,round_,mir; out vec4 o;
vec3 fl(float n,vec2 u){vec2 g=vec2(mod(n,8.),floor(n/8.));return texture(atl,(g+u)/8.).rgb;}
void main(){vec3 c;if(kind<.5){vec2 m=vec2(.5/144.,.5/256.);vec2 u=clamp(vec2(mix(q.x,1.-q.x,mir),1.-q.y),m,1.-m);float n0=floor(cell);vec3 l=mix(fl(n0,u),fl(mod(n0+1.,64.),u),cell-n0);c=(exp(l*8.00670)-1.)/50.;c=max(c-.002,0.)*vec3(1.16,.92,.66);}
else if(kind<1.5){float r=length(q);float gs=exp(-r*r*1.4);float ds=smoothstep(1.03,.97,r)*(.8+.35*smoothstep(.6,.98,r));c=mix(vec3(3.2,1.04,.14)*gs,vec3(4.2,1.4,.17)*ds,round_);}
else{float r=length(q);c=vec3(1.,.30,.05)*exp(-r*r*5.)*smoothstep(1.,.7,r)*.05;}
o=vec4(c*e*k,1.);}`;
const PF = compile(VSH, FSH, "field"), vao = gl.createVertexArray();
const PPl = frag(`uniform sampler2D f; uniform float k; in vec2 uv; out vec4 o; void main(){vec3 e=texture(f,vec2(uv.x,1.-uv.y)).rgb;o=vec4((exp(e*8.00670)-1.)/50.*k,1);}`, "plate");
const first = Math.round(P.go * 60), sunUrl = T => { const n = G.fireN.sun || G.fireN.sunv || 1, st = G.sunStep || 1, f = Math.floor(T * 60 + 1e-3) - G.sunFirst; return f < 0 ? null : `assets/fire/${H > W ? 'sunv' : 'sun'}/${String(Math.floor(Math.min(n - 1, f) / st) * st + 1).padStart(4, "0")}.jpg`; };
G.scenes.field = { need: T => ["assets/sun/f0.jpg", "assets/fire/seed.jpg", ...(sunUrl(T) ? [sunUrl(T)] : [])],
  draw(g, { T }) { const a = G.path.at(T), ph = a.phi * Math.PI / 180, d = a.V / 2 * FL, tgt = [a.cx - P.F[0], .30 * Math.cos(ph) ** 2, a.cy - P.F[1]], yaw = -.35 * (1 - Math.min(1, a.phi / 90)) * Math.min(1, Math.max(0, a.u) / .8);
    const s = Math.sin(ph), c = Math.cos(ph), sy = Math.sin(yaw), cy = Math.cos(yaw), F = [-sy * c, -s, -cy * c], C = tgt.map((v, i) => v - F[i] * d), R = [cy, 0, -sy], U = [R[1] * F[2] - R[2] * F[1], R[2] * F[0] - R[0] * F[2], R[0] * F[1] - R[1] * F[0]];
    clear(); const sunk = a.sun, k = (1 - sunk), far = M.smooth(M.prog(Math.log(a.V), Math.log(14), Math.log(120)));
    if (k > 0) { const nx = Math.min(900, Math.ceil(a.V * ASP * 1.25) + 60) | 1, nz = Math.min(560, Math.ceil(a.V * 1.5) + 70) | 1, low = 1 - Math.min(1, a.phi / 80), ox = Math.round(tgt[0]) - (nx >> 1), oz = Math.round(tgt[2]) - Math.round(nz * (.5 + .38 * low));
      const D = { sun: G.cached("assets/sun/f0.jpg"), atl: G.cached("assets/fire/seed.jpg"), C, R, U, F, fl: FL, asp: ASP, T, tau: a.u, V: a.V, d0: d, ap: 26 * low ** 1.5 * M.clamp(8 / a.V), hh: H, hw: [W, H], jit: G.jit, far, k: k * (1.5 + .0 * far), hit: a.u < 0 ? 0 : Math.exp(-a.u * 5) };
      gl.useProgram(PF.p); gl.bindVertexArray(vao); blend("add"); const n = nx * nz; for (const kind of a.phi > 72 ? [1] : [2, 0, 1]) { gl.useProgram(PF.p); setU(PF, { ...D, kind }); gl.uniform4i(PF.u.grid.loc, nx, nz, ox, oz); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, n); } blend(null); }
    const u = sunUrl(T); if (u && sunk > 0) full(PPl, { f: G.cached(u) || G.black, k: sunk }, "add");
    const E = G.end; if (T >= E.t) { const q = M.outCubic(M.prog(T, E.t, E.t + .22)), px = H > W ? 118 : 100, gap = 268, o = { col: [1.9 * q, 1.42 * q, 1.02 * q], lpow: 1.1, lrad: 900, lpos: [W / 2, H / 2], amb: .15 }, qr = M.outCubic(M.prog(T, E.tr, E.tr + .22)), or = { ...o, col: [1.9 * qr, 1.42 * qr, 1.02 * qr] }; if (H > W) { G.type(G.text(E.L, px, { res: 1.5 }), W / 2, H / 2 - 430, o); if (T >= E.tr) G.type(G.text(E.R, px, { res: 1.5 }), W / 2, H / 2 + 500, or); } else { G.type(G.text(E.L, px, { res: 1.5 }), W / 2 - gap, H / 2 + 30, { ...o, align: 1 }); if (T >= E.tr) G.type(G.text(E.R, px, { res: 1.5 }), W / 2 + gap, H / 2 + 30, { ...or, align: 0 }); } } } };
})();
