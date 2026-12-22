/* A tokamak: particles run along the twisted field lines of nested D-shaped surfaces; hot blue-white in the core, amber at the edge. */
(() => { const { gl, M, W, H, compile, setU, blend } = G, FL = 1 / Math.tan(38 * Math.PI / 360);
const SURF = `const float R0=1.,A=.34,KP=1.55,DL=.42; vec3 tor(float s,float th,float ph){float r=R0+A*s*cos(th+DL*s*sin(th));return vec3(r*cos(ph),KP*A*s*sin(th),r*sin(ph));}
float h1(float n){vec3 q=fract(vec3(n)*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}`;
const VS = `#version 300 es
precision highp float; precision highp int; uniform vec3 C,R,U,F; uniform float t,fl,asp,hh,grow,shrink,sh,d0,ap; uniform vec2 jit,hw; out vec2 q; out vec3 c; flat out float bk; ${SURF}
vec3 path(float t,float i,float s,float th0,float ph0,float w){float ph=ph0+w*t*mix(1.,3.,shrink);float qs=1.05+2.4*s*s;float tu=.05*sin(ph*7.+t*3.+i)*s+.035*sin(ph0*13.-t*7.);vec3 p=tor(s*(1.+tu)*mix(1.,.05,shrink),th0+(ph-ph0)/qs+.6*tu,ph);p.xz*=mix(1.,.0,shrink*shrink);return p;}
void main(){float i=float(gl_InstanceID);float s=pow(h1(i+.13),.62),th=6.28318*h1(i+.31),ph=6.28318*h1(i+.57),w=mix(3.4,1.5,s)*(.8+.4*h1(i+.77));float lit=smoothstep(0.,.09,grow*7.2-abs(ph-3.14159-1.2));
vec3 A0=path(t-sh,i,s,th,ph,w),B0=path(t,i,s,th,ph,w);q=vec2(gl_VertexID&1,gl_VertexID>>1);vec3 a=A0-C,b=B0-C;vec3 ca=vec3(dot(a,R),dot(a,U),dot(a,F)),cb=vec3(dot(b,R),dot(b,U),dot(b,F));if(ca.z<.06||cb.z<.06||lit<=0.){gl_Position=vec4(2,2,2,1);return;}
vec2 pa=ca.xy*fl/ca.z,pb=cb.xy*fl/cb.z;vec2 d=pb-pa;float l=length(d);d=l>1e-6?d/l:vec2(1,0);vec2 n=vec2(-d.y,d.x);float coc=ap*abs(1.-d0/cb.z)/hh*2.;float r=max(.0011*fl/cb.z*.9,1.1/hh)+coc;vec2 p=mix(pa-d*r,pb+d*r,q.y)+n*(q.x-.5)*2.*r;
float T=1.-s;vec3 k=mix(vec3(1.,.30,.07),vec3(1.,.62,.42),smoothstep(0.,.35,T));k=mix(k,vec3(.30,.56,1.45),smoothstep(.20,.60,T));float fil=mix(.35,1.,h1(i+.91))+9.*pow(h1(i+.43),26.);float hot=1.+3.*exp(-abs(grow*7.2-abs(ph-3.14159-1.2))*2.2)*(1.-smoothstep(.9,1.,grow));
float e=(.10+3.4*T*T*T+.45*T*T)*fil*lit*hot*(1.+2.*shrink);float r0=max(.0011*fl/cb.z*.9,1.1/hh);e*=r0*r0/(r*(r+l*.5));e*=min(1.,pow(.0011*fl/cb.z*.9*hh/1.1,1.4)+.25);c=k*e;bk=coc>.004?1.:0.;gl_Position=vec4(p/vec2(asp,1.)+jit/hw*2.,0,1);}`;
const FS = `#version 300 es
precision highp float; uniform float k; in vec2 q; in vec3 c; flat in float bk; out vec4 o; void main(){float x=(q.x-.5)*2.;o=vec4(c*exp(-x*x*(bk>.5?1.4:3.))*k,1);}`;
const P = compile(VS, FS, "plasma"), vao = gl.createVertexArray();
const VC = `#version 300 es
precision highp float; precision highp int; uniform vec3 C,R,U,F; uniform float t,fl,asp,hh,glow; uniform vec2 jit,hw; out float a; out float x; ${SURF}
vec3 coil(float u,float ph){float th=u*6.28318;float r=1.+.54*cos(th+.42*sin(th));return vec3(r*cos(ph),.86*sin(th),r*sin(ph));}
void main(){int seg=gl_InstanceID%72,cn=gl_InstanceID/72;float ph=(float(cn)+.5)/18.*6.28318;float u0=float(seg)/72.,u1=float(seg+1)/72.;vec3 p0=coil(u0,ph),p1=coil(u1,ph);vec3 A=p0-C,B=p1-C;vec3 ca=vec3(dot(A,R),dot(A,U),dot(A,F)),cb=vec3(dot(B,R),dot(B,U),dot(B,F));vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1);if(ca.z<.12||cb.z<.12){gl_Position=vec4(2,2,2,1);return;}
vec2 pa=ca.xy*fl/ca.z,pb=cb.xy*fl/cb.z;vec2 d=normalize(pb-pa+1e-7);vec2 n=vec2(-d.y,d.x);float r=.0065*fl/mix(ca.z,cb.z,q.y);x=(q.x-.5)*2.;vec2 p=mix(pa,pb,q.y)+n*x*r;vec3 m=(p0+p1)*.5;vec3 ax=normalize(vec3(m.x,0,m.z));float dd=length(m-ax);a=glow*.016/(dd*dd*dd+.05)*(.35+.65*smoothstep(1.7,.6,length(m.xz)));gl_Position=vec4(p/vec2(asp,1.)+jit/hw*2.,0,1);}`;
const FC = `#version 300 es
precision highp float; in float a,x; out vec4 o; void main(){o=vec4(vec3(1.,.62,.36)*a*sqrt(max(0.,1.-x*x))*(.6+.4*x),1);}`;
const Q = compile(VC, FC, "coils");
G.plasma = (t, d, k) => { const grow = M.clamp(t / .5), shr = M.inCubic(M.prog(t, d - .42, d - .03)), az = .5 + t * .23, el = .42 - .05 * t, r = 2.95 - .13 * t + 1.1 * Math.exp(-t * 7), ta = [0, -.20, 0], C = [r * Math.cos(el) * Math.sin(az), r * Math.sin(el), r * Math.cos(el) * Math.cos(az)], f = ta.map((v, i) => v - C[i]), n = Math.hypot(...f), F = f.map(v => v / n), R = (() => { const q = [-F[2], 0, F[0]], m = Math.hypot(...q); return q.map(v => v / m); })(), U = [R[1] * F[2] - R[2] * F[1], R[2] * F[0] - R[0] * F[2], R[0] * F[1] - R[1] * F[0]];
  const D = { C, R, U, F, t, fl: FL * (H > W ? .62 : 1), asp: W / H, hh: H, hw: [W, H], jit: G.jit, d0: n - .55, ap: 9 }; blend("add"); gl.bindVertexArray(vao);
  gl.useProgram(Q.p); setU(Q, { ...D, glow: grow * (1 - shr) * k }); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, 72 * 18);
  gl.useProgram(P.p); setU(P, { ...D, grow, shrink: shr, sh: 1 / 24, k: k * 6.6 }); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, 90000); blend(null); };
})();
