(() => { const { frag, full } = G;
const P = frag(`uniform float pup,rad,time,dive,glint; uniform vec2 ctr,jit; in vec2 uv; out vec4 o;
float rn(float a,float K,float q,float s){return vn3(vec3(cos(a)*K,sin(a)*K,q*s));}
float height(float r,float a,out float q,out float cr,out float col2){ q=(r-pup)/(1.-pup); float w=(rn(a,5.,q,2.2)-.5)*.16*q+(rn(a,16.,q,3.)-.5)*.045; float aa=a+w;
 float f1=1.-abs(2.*rn(aa,13.,q,1.1)-1.),f2=1.-abs(2.*rn(aa+1.7,31.,q,2.)-1.),f3=1.-abs(2.*rn(aa+4.1,74.,q,3.4)-1.),f4=rn(aa,150.,q,6.);
 float cz=.30+.07*(rn(a,7.,1.,1.)-.5)*2.+.02*rn(a,40.,2.,1.); col2=exp(-pow((q-cz)/.055,2.)); float inner=1.-ss(cz-.03,cz+.04,q);
 cr=ss(.56,.86,rn(aa+.3,15.,q,3.1)*.6+rn(aa,34.,q,2.)*.4)*ss(cz-.02,cz+.10,q)*(1.-ss(.55,.9,q)); 
 float h=pow(f1,2.2)*.55+pow(f2,2.)*.5+pow(f3,1.7)*.32+f4*.14; h=mix(h,pow(f3,1.4)*.6+f2*.35,inner*.7); h+=col2*.42*(.6+.6*f2); h*=1.-cr*.62; return h;}
void main(){ vec2 p=(((gl_FragCoord.xy+jit*vec2(1,-1))-res*.5)/res.y-ctr)/rad; float r=length(p),a=atan(p.y,p.x); float q,cr,c2; vec3 col=vec3(0);
 float wob=.006*(vn(vec2(a*9.,3.))+vn(vec2(cos(a)*4.,sin(a)*4.+time)))-.004; float rr=r+wob*ss(pup+.1,pup,r);
 if(rr>pup-.03&&r<1.12){ float h=height(max(rr,pup+.0005),a,q,cr,c2); float e=.0022/ max(rad,.4); float qq,cc,c3; float hx=height(max(length(p+vec2(e,0)),pup+.0005),atan(p.y,p.x+e),qq,cc,c3),hy=height(max(length(p+vec2(0,e)),pup+.0005),atan(p.y+e,p.x),qq,cc,c3);
  vec3 n=normalize(vec3(-(hx-h)/e*.016,-(hy-h)/e*.016,1.)); vec3 L=normalize(vec3(.62*cos(time*.7+.6),.62*sin(time*.7+.6)+.25,.62)); float df=max(dot(n,L),0.); float sp=pow(max(dot(reflect(-L,n),vec3(0,0,1)),0.),26.);
  vec3 deep=vec3(.0005,.008,.012),mid=vec3(.004,.115,.105),hi=vec3(.13,.78,.56),gold=vec3(.62,.40,.09);
  vec3 b=mix(deep,mid,ss(.12,.75,h)); b=mix(b,hi,pow(ss(.62,1.5,h),1.7)); float inn=1.-ss(.16,.44,q+.1*(rn(a,18.,q,2.)-.5)); b=mix(b,gold*(.10+.95*h*h*h),inn*.55); b*=1.-.75*cr;
  b*=.10+1.75*df*df; b+=sp*vec3(.6,1.,.95)*.55*h; b*=ss(-.01,.055,q); b*=1.-ss(.80,1.02,r)*.95; b*=.75+.35*(1.-q);
  vec3 scl=vec3(.018,.035,.040)*(.3+1.1*fbm(p*7.)); col=mix(b,scl*(1.-ss(1.,1.5,r)),ss(.985,1.05,r)); col*=ss(pup-.016,pup+.012,rr); }
 else if(r>=1.12) col=vec3(.018,.035,.040)*(.3+1.1*fbm(p*7.))*(1.-ss(1.,1.5,r));
 col*=2.3*(1.-dive);
 vec2 g=p-vec2(-.30,.36)*(.7+.3*pup); float ang=atan(g.y,g.x); float gr=length(g); float disc=ss(.092,.084,gr); float ring=exp(-pow((gr-.13)/.003,2.))*.25; col=mix(col,vec3(1.,1.02,1.04)*9.*glint,disc*min(1.,glint)); col+=ring*glint;
 vec2 g2=p-vec2(.34,-.46); float bx=ss(.0,.02,.16-abs(g2.x+g2.y*.3))*ss(0.,.02,.05-abs(g2.y-g2.x*.3)); col+=bx*vec3(.35,.6,.62)*.35*glint*(1.-ss(.9,1.1,r));
 o=vec4(col,1);}`, "iris");
G.scenes.iris = { draw(G, { t, p, a, T }) { const A = a.f(p, t); full(P, { pup: A.pup ?? .3, rad: A.rad ?? .62, ctr: A.ctr || [0, 0], time: (a.tm || 0) + t, dive: A.dive || 0, glint: A.glint ?? 1 }); if (a.over) a.over(G, { t, p, T }); } };
})();
