(() => { const { frag, full, M } = G;
const PD = frag(`uniform vec2 c; uniform float r,k,rim; uniform vec2 jit; in vec2 uv; out vec4 o; void main(){vec2 s=vec2(gl_FragCoord.x+jit.x,res.y-gl_FragCoord.y+jit.y);float d=length(s-c);float a=ss(r+.6,r-.6,d);float lim=mix(1.,.62+.38*sqrt(max(0.,1.-d*d/(r*r))),rim);o=vec4(vec3(1.,.985,.96)*k*lim*a,a);}`, "lamp");
/** The Dot: position in px, radius, intensity (HDR). */
G.lampDot = (x, y, r, k = 5, rim = 1) => { if (r <= 0 || k <= 0) return; full(PD, { c: [x, y], r, k, rim }, "over"); };
const PF = frag(`uniform vec2 c; uniform float k,time,r,ir; uniform vec2 vel,jit; in vec2 uv; out vec4 o; void main(){vec2 s=vec2(gl_FragCoord.x+jit.x,res.y-gl_FragCoord.y+jit.y);vec2 q=(s-c)/540.;float d=length(q);vec2 w=s/540.;float n=fbm3(vec3(w*2.3+vec2(time*.05,-time*.03),time*.05));float n2=fbm3(vec3(w*vec2(7.,9.)-vec2(time*.06,0)+n*3.,time*.08));float f=.35+1.5*pow(n*.55+n2*.62,2.4);
 float fall=.0105/(d*d+.010)+.040*exp(-d*2.6);vec3 col=mix(vec3(.80,.88,1.),vec3(1.,.97,.92),exp(-d*5.))*k*fall*f*.40; vec2 g=s/2.5;float mo=step(.9985,h21(floor(g+vec2(time*4.,time*-2.))));col+=mo*fall*k*.8*h21(floor(g)*1.7);
 if(ir>0.){float a=atan(q.y,q.x),rr=length(s-c)/r;float fb=1.-abs(2.*vn3(vec3(cos(a)*22.,sin(a)*22.,rr*1.5))-1.);col+=vec3(.5,.62,.7)*pow(fb,3.)*ss(1.02,1.25,rr)*ss(3.4,1.5,rr)*ir*.5;}
 o=vec4(col,1);}`, "fog");
G.fog = (x, y, r, k, t, ir = 0) => full(PF, { c: [x, y], k, time: t, r, ir, vel: [0, 0] });
G.scenes.dot = { draw(G, s) { s.a.f(G, s); } };
G.scenes.white = { draw(G, { p, t, a, T }) { const k = a.k ? a.k(p, t) : 1; G.clear(k, k, k, 1); if (a.over) a.over(G, { t, p, T }); } };
})();
