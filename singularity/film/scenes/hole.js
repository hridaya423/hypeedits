(() => { const { frag, full, M } = G;
// Schwarzschild photon paths, rs = 1. The disc is woven from text: rows of the sentence wound into orbits.
const P = frag(`uniform sampler2D words; uniform vec3 cam; uniform mat3 view; uniform float fov,time,heat,chroma,textK,starK,grow; uniform vec2 jit; in vec2 uv; out vec4 o;
vec3 spec(float x){ x=clamp(x,0.,1.)*5.; vec3 c0=vec3(.10,.20,1.35),c1=vec3(.42,.78,1.3),c2=vec3(1.05,1.,.95),c3=vec3(1.25,.66,.26),c4=vec3(1.2,.10,.045),c5=vec3(.34,.008,.012);
 return x<1.?mix(c0,c1,x):x<2.?mix(c1,c2,x-1.):x<3.?mix(c2,c3,x-2.):x<4.?mix(c3,c4,x-3.):mix(c4,c5,x-4.);}
vec3 stars(vec3 d){vec3 c=vec3(0);for(int k=0;k<2;k++){float s=k==0?90.:210.;vec3 a=abs(d);vec2 q;float f;if(a.x>a.y&&a.x>a.z){q=d.yz/a.x;f=1.+step(0.,d.x);}else if(a.y>a.z){q=d.xz/a.y;f=3.+step(0.,d.y);}else{q=d.xy/a.z;f=5.+step(0.,d.z);}
 vec2 g=q*s*.5,i=floor(g);vec2 r=h22(i+f*31.7+float(k)*7.);vec2 e=g-i-.15-.7*r;float m=h21(i*1.7+f*11.);float b=pow(m,k==0?26.:40.)*5.;c+=b*exp(-dot(e,e)*220.)*mix(vec3(.7,.85,1.3),vec3(1.3,1.,.75),r.x);}return c;}
void main(){
 vec2 p=((gl_FragCoord.xy+jit*vec2(1,-1))-res*.5)/res.y; vec3 rd=normalize(view*vec3(p*fov,-1.)); vec3 ro=cam;
 vec3 col=vec3(0);float tr=1.; vec3 x=ro,v=rd; vec3 hv=cross(x,v);float h2=dot(hv,hv); float glow=0.; bool cap=false;
 for(int i=0;i<260;i++){ float r2=dot(x,x),r=sqrt(r2); if(r<1.){cap=true;break;} if(r>42.&&dot(x,v)>0.)break;
  float dt=clamp((r-.96)*.16,.012,1.6); dt=min(dt,max(.03,abs(x.y)*.55+.02+.05*max(0.,r-9.)));
  vec3 acc=-1.5*h2*x/(r2*r2*r); vec3 v1=v+acc*dt; vec3 x1=x+(v+v1)*.5*dt;
  glow+=dt*exp(-abs(r-1.5)*3.2)*.03;
  if(x.y*x1.y<0.){ float f=x.y/(x.y-x1.y); vec3 c=mix(x,x1,f); float R=length(c.xz);
   float Ro=mix(2.6,15.,grow); if(R>2.35&&R<Ro){ float u=(R-2.35)/(15.-2.35); float ang=atan(c.z,c.x); float om=1.9/pow(R,1.5); 
     float rows=26.; float lr=log(R/2.35)/log(15./2.35); float row=lr*rows; float ri=floor(row); float a2=ang+time*om*1.35;
     float rowR=2.35*pow(15./2.35,(ri+.5)/rows); float a3=ang+time*1.9/pow(rowR,1.5)*1.35+h11(ri*3.7)*TAU;
     float reps=max(1.,floor(rowR*.62)); vec2 tq=vec2(fract(-a3/TAU*reps),1.-fract(row)); float tx=textureGrad(words,vec2(tq.x,(1.-tq.y)*.94+.03),vec2(fwidth(p.x)*.35),vec2(0,fwidth(p.y)*.35)).a;
     float n=fbm(vec2(lr*46.+h11(ri)*0.,a2*1.6+lr*9.)),n2=fbm(vec2(lr*130.,a2*3.2+4.*n)); float dens=ss(.22,.8,n*.75+n2*.45);
     dens*=ss(2.35,2.9,R)*(1.-ss(Ro*.55,Ro,R)); float body=mix(dens*(.35+1.3*n2),tx*1.9+dens*.12,textK);
     vec3 dir=normalize(vec3(-c.z,0,c.x)); float beta=clamp(sqrt(.5/max(R-1.,.3)),0.,.72); float gam=1./sqrt(1.-beta*beta); float D=1./(gam*(1.+beta*dot(dir,normalize(v)))); float gr=sqrt(1.-1./R);
     float shift=D*gr; float I=pow(shift,3.6)*pow(2.6/R,2.15)*heat; float hue=clamp(.02+u*1.18+(1.-shift)*.62,0.,1.);
     vec3 em=mix(vec3(1.,.97,.93),spec(hue)*1.7,chroma); 
     col+=tr*em*body*I*9.; tr*=1.-clamp(dens*.62+tx*textK*.3,0.,.9)*(1.-ss(.5,1.,u)*.5); }}
  x=x1;v=v1; if(tr<.02)break; }
 if(!cap)col+=tr*stars(normalize(v))*starK; col+=vec3(.85,.93,1.)*glow*.35*heat*step(.5,heat)*(cap?0.:1.);
 o=vec4(col,1);}`, "hole");
G.lookAt = (c, t, roll = 0) => { const n = v => { const l = Math.hypot(...v); return v.map(x => x / l); }, X = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const f = n([t[0] - c[0], t[1] - c[1], t[2] - c[2]]); let r = n(X(f, [Math.sin(roll), Math.cos(roll), 0])); const u = X(r, f); return [...r, ...u, -f[0], -f[1], -f[2]]; };
let words;
G.scenes.hole = { P, init() { const c = document.createElement("canvas"); c.width = 4096; c.height = 96; const x = c.getContext("2d"); x.font = "600 74px Figtree"; x.letterSpacing = "-1px"; x.fillStyle = "#fff"; x.textBaseline = "middle"; const s = "walk, talk, see, write, reproduce itself and be conscious of its existence.  "; const w = x.measureText(s).width; const n = Math.round(4096 / w); x.setTransform(4096 / (w * n), 0, 0, 1, 0, 0); for (let i = 0; i < n; i++) x.fillText(s, i * w, 50); words = G.texFrom(c, { wrap: G.gl.REPEAT }); },
  draw(G, { t, p, a, T }) { const A = typeof a.cam === "function" ? a.cam(p, t) : a; const cam = A.cam;
    full(P, { words, cam, view: G.lookAt(cam, A.at || [0, 0, 0], A.roll || 0), fov: A.fov || 1, time: (a.tm || 0) + t * (a.spd || 1), heat: A.heat ?? 1, chroma: A.chroma ?? 1, textK: A.textK ?? .35, starK: A.starK ?? 1, grow: A.grow ?? 1 }); if (a.over) a.over(G, { t, p, T }); } };
})();
