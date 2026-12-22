/* Sparks and embers: every one is a closed-form path, drawn as the streak it leaves while the shutter is open. */
(() => { const { gl, W, H, compile, setU, blend } = G;
const VS = `#version 300 es
precision highp float; precision highp int; uniform float t,seed,v,spread,grav,drag,life,span,w,rise,wob,asp,sh,dof; uniform vec2 o,dir,area,hw,jit; out vec2 q; out vec4 c;
float h1(float n){vec3 q=fract(vec3(n)*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec2 at(float a,vec2 p0,vec2 u,float i){float d=(1.-exp(-drag*a))/drag;vec2 p=p0+u*d+vec2(0,-.5*grav*a*a+rise*a);float f=smoothstep(0.,.6,a)*wob;return p+f*vec2(sin(a*(3.+5.*h1(i+.3))+i*1.7)+.5*sin(a*11.+i*2.9),.6*sin(a*(4.+3.*h1(i+.7))+i));}
void main(){float i=float(gl_InstanceID)+seed*917.;float b=span*h1(i+.11),a=t-b,L=life*(.35+.9*h1(i+.23));q=vec2(gl_VertexID&1,gl_VertexID>>1);if(a<0.||a>L){gl_Position=vec4(2,2,2,1);return;}
float an=atan(dir.y,dir.x)+(h1(i+.37)-.5)*spread;vec2 u=vec2(cos(an),sin(an))*v*(.25+1.1*pow(h1(i+.51),1.6));vec2 p0=o+area*(vec2(h1(i+.61),h1(i+.71))-.5);
float z=dof>0.?h1(i+.83):.5,co=dof*abs(z-.45)*abs(z-.45)*4.;float par=dof>0.?mix(.6,1.7,z):1.;p0=(p0-vec2(asp*.5,.5))*par+vec2(asp*.5,.5);u*=par;
vec2 A=at(max(a-sh,0.),p0,u,i),B=at(a,p0,u,i),d=B-A;float l=length(d);d=l>1e-5?d/l:vec2(0,1);vec2 n=vec2(-d.y,d.x);float r=w*(.5+h1(i+.91))*par+co*.013;
vec2 p=mix(A-d*r,B+d*r,q.y)+n*(q.x-.5)*2.*r;float x=a/L;float e=(1.-x)*(1.-x)*(w*w*4.)/(r*(r+l*.5)*4.);vec3 k=mix(vec3(1.,.22,.03),vec3(1.,.62,.24),(1.-x)*(1.-x));c=vec4(k*e,co);gl_Position=vec4((p/vec2(asp,1.))*2.-1.+jit/hw*2.,0,1);}`;
const FS = `#version 300 es
precision highp float; uniform float k; in vec2 q; in vec4 c; out vec4 o; void main(){vec2 p=(q-.5)*2.;float g=c.w>.02?smoothstep(1.,.86,length(p)):exp(-p.x*p.x*3.)*smoothstep(1.,.5,abs(p.y));o=vec4(c.rgb*g*k,1);}`;
const P = compile(VS, FS, "sparks"), vao = gl.createVertexArray();
/** o: origin in frame heights from the lower left */
G.sparks = (t, b) => { if (t < 0 || t > (b.span || .001) + b.life * 1.3) return; blend("add"); gl.useProgram(P.p); gl.bindVertexArray(vao); setU(P, { seed: 1, v: 1, spread: 6.28, grav: 1, drag: 3, life: .6, span: .001, w: .0011, rise: 0, wob: 0, sh: 1 / 90, dof: 0, k: 1, dir: [0, 1], area: [0, 0], ...b, t, asp: W / H, hw: [W, H], jit: G.jit }); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, b.n); blend(null); };

/* The thread off a dead match: a ribbon of points carried up, folding on itself; the draw pulls it back into the ember. */
const SV = `#version 300 es
precision highp float; precision highp int; uniform float t,tin,asp,pts; uniform ivec2 grid; uniform vec2 foot,hw,jit; out float a;
float h1(float n){vec3 q=fract(vec3(n)*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
void main(){int id=gl_VertexID;float i=float(id%grid.x),j=float(id/grid.x);float u=(i+.5)/float(grid.x)*2.-1.,s=(j+h1(j*3.1+i*7.7))/float(grid.y);
float age=s*3.4;float born=t-age;if(born<0.){gl_Position=vec4(2,2,2,1);return;}
float y=.155*age+.028*age*age,g=smoothstep(.55,2.9,age),g2=g*g;float ph=born*2.1;
float th=u*1.5+2.4*sin(ph*.7+y*3.)+y*6.;vec2 p=vec2(.0032*u*(1.+9.*g2),0.);
p.x+=g*(.020*sin(y*15.-t*2.9+ph*.4)+.011*sin(y*31.-t*4.3+u*1.1*g+1.3));p.x+=g2*(.045*sin(y*7.5-t*1.3+u*.9)+.030*sin(th));p.y+=g2*(.020*cos(th+.6)+.012*sin(y*19.+u*2.2-t*2.));
vec2 P=foot+vec2(p.x,y+p.y);float dn=1.;
if(t>tin){float w=t-tin;float reach=smoothstep(0.,1.,(w*1.35-y*.95)/.42);reach=reach*reach;vec2 d=P-foot;float tw=reach*2.6*(1.-reach);float c=cos(tw),q=sin(tw);d=mat2(c,q,-q,c)*d*(1.-reach);P=foot+d;dn=1.+reach*1.4;if(reach>.985)dn=0.;}
float src=exp(-max(born,0.)*.55);a=src*smoothstep(0.,.5,born)*(1.-smoothstep(2.3,3.4,age))*smoothstep(0.,.12,age)*dn*(.55+.45*exp(-age*1.1));gl_PointSize=pts;gl_Position=vec4((P/vec2(asp,1.))*2.-1.+jit/hw*2.,0,1);}`;
const SF = `#version 300 es
precision highp float; uniform vec3 col; in float a; out vec4 o; void main(){vec2 p=gl_PointCoord*2.-1.;o=vec4(col*a*exp(-dot(p,p)*2.5),1);}`;
const PS = compile(SV, SF, "smoke");
G.smoke = (t, tin, foot, col) => { if (t <= 0) return; const gx = 90, gy = 2200; blend("add"); gl.useProgram(PS.p); gl.bindVertexArray(vao); setU(PS, { t, tin, asp: W / H, pts: Math.max(2, 2.4 * H / 1080), foot, hw: [W, H], jit: G.jit, col }); gl.uniform2i(PS.u.grid.loc, gx, gy); gl.drawArrays(gl.POINTS, 0, gx * gy); blend(null); };
})();
