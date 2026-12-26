export const vs=`
varying vec2 canvas;
void main(){gl_Position=vec4(position.xy,0.,1.);canvas=uv;}
`
export const fs=`
precision highp float;
varying vec2 canvas;
uniform float rainLevel,wetLevel,raw;
uniform sampler2D city,people,mirrors,zbuffer;
uniform vec3 eye, lens;
uniform vec4 contacts[12];
uniform vec4 lamps[4];
uniform float time,weight,focus,blur,xgrain;
uniform vec2 pixel;
const vec2 full=vec2(1672.,940.5),base=vec2(836.,446.);
const float F=1220.;
float rand(vec2 p){ vec3 m=fract(vec3(p.xyx)*vec3(.1031,.11369,.13787));m+=dot(m,m.yzx+19.19);return fract((m.x+m.y)*m.z);}
float noise(vec2 p){ vec2 u=fract(p),b=floor(p);u=u*u*(3.-2.*u);
 return mix(mix(rand(b),rand(b+vec2(1.,0.)),u.x),mix(rand(b+vec2(0.,1.)),rand(b+1.),u.x),u.y);}
vec2 vuv(vec2 p){return vec2(p.x/1672.,1.-p.y/940.5);}
vec2 world(vec2 p){float d=(eye.y*lens.z)/max(1.,p.y-lens.y);return vec2(eye.x+(p.x-lens.x)*d/lens.z,d-eye.z);}
vec2 project(vec3 a){return lens.xy+(a.xy-eye.xy)*vec2(1.,-1.)*lens.z/(eye.z-a.z);}
float depth(vec2 uv){float k=texture2D(zbuffer,uv).r;return .1*100./(100.-k*99.90);}
vec2 pinhole(vec2 p,out float g,out float d){
 vec2 ray=(p-lens.xy)/lens.z;vec2 v=world(p);
 float side=abs(ray.x+.205);
 float delta=smoothstep(.025,.31,side);
 float bD=34.;
 float dist=(eye.y*F)/(max(ray.y*F,1.))-eye.z;
 d=min(dist,bD);g=smoothstep(-.05,.02,(bD-dist)/bD);
 vec2 fixedPt=base+F*(ray*(d+eye.z)+vec2(eye.x,1.68-eye.y))/d;
 return fixedPt;
}
vec3 samplePaint(vec2 p, float size){
 vec2 uv=clamp(vuv(p),vec2(.0001),vec2(.9999));
 vec3 a=texture2D(city,uv).rgb;
 if(size<.28)return a;
 vec3 b=a;
 for(int j=0;j<12;j++){
   float i=float(j),k=i*2.399;
   b+=texture2D(city,uv+vec2(cos(k),sin(k))*size*sqrt((1.+i)*.0833)/full).rgb;
 }
 return b/13.;
}
float ringlet(vec2 worldPos,float freq,float hz,vec2 key){
 vec2 v=worldPos*freq+key,q=floor(v),cell=fract(v);
 float base=rand(q),age=fract(time*hz+base);
 vec2 center=.25+.5*vec2(rand(q+.47),rand(q+.23));
 float radial=length(cell-center);
 return (1.-smoothstep(.009,.026,abs(radial-age*.32)))*pow(1.-age,1.45)*smoothstep(.15,.57,base);
}
float streaks(vec2 pt,float density,float speed,float len,float width,float id,float sec){
 vec2 q=pt; q.x+=q.y*.166+id+sin(sec*1.7+id)*.009;
 q*=vec2(density,density*.31);
 float layer=rand(vec2(floor(q.x),id));
 q.y-=sec*speed*(.74+.68*layer);
 vec2 cell=floor(q);vec2 f=fract(q);
 float h=rand(cell+id),x=.11+.78*rand(cell+.451);
 float line=1.-smoothstep(width*.16,width,abs(f.x-x));
 float z=1.-smoothstep(.0,len*(.5+.65*h),abs(f.y-.5));
 return line*z*smoothstep(.19,.74,h);
}
void main(){
 vec2 uv=canvas,p=vec2(uv.x,1.-uv.y)*full;
 float floorHit,d;
 vec2 b=pinhole(p,floorHit,d);
 vec2 asphalt=world(p);
 float rnd=rand(floor(b*vec2(1.5,2.))),wave=0.,glint=0.,shade=0.,spray=0.;
 float bl=blur*abs(d-focus)/max(d,1.);
 vec2 drift=vec2(0.);float ripple=.5;
 if(floorHit>.001){
   float gate=1.-smoothstep(13.,28.,asphalt.y);
   wave=rainLevel*gate*(ringlet(asphalt,2.2,1.67,vec2(2.319,3.72))+.62*ringlet(asphalt,3.7,2.17,vec2(.3,-.4)));
   vec2 tv=asphalt*vec2(11.,31.);
   float bits=noise(tv+vec2(0.,time*.93));
   float tiny=noise(asphalt*vec2(117.,198.));
   ripple=noise(asphalt*vec2(13.,87.)+vec2(.12*sin(time),time*.22));
   drift=vec2(.31*bits+.39*(tiny-.5),1.8*(bits-.5)+4.6*wave)*gate;
   for(int i=0;i<12;i++){
    vec4 contact=contacts[i];
    if(contact.w<.001)continue;
    vec2 delta=asphalt-contact.xy;
    float a=contact.z,r=length(delta);
    float w=contact.w*(1.-a);
    float rr=abs(r-(.035+.32*a));
    float second=abs(r-(.036+.19*a));
    wave+=w*smoothstep(.13,.46,a)*(1.-smoothstep(.002,.015,second))*.84;
    wave+=w*(1.-smoothstep(.003,.013,rr))*1.05;
    spray+=w*smoothstep(.069,.081,r)*(1.-smoothstep(.096,.154,r))*(.35+.48*tiny);
   }
   glint=gate*(wave*.266+.022*tiny+spray*.63);
 }
 vec3 c=samplePaint(b+drift*floorHit,bl);
 // Change signals only when the intersection is clear.
 float walk=smoothstep(1.35,1.41,time);
 if(b.x>266. && b.x<310. && b.y>178. && b.y<291. && walk<1.){
    vec2 r=b-vec2(289.,206.);
    if(b.y>229.)c=mix(vec3(.10,.14,.18),c,walk);
    float person=1.-smoothstep(3.,5.,min(length(r+vec2(0.,8.)),length(vec2(r.x,max(0.,abs(r.y-4.)-7.)))));
    c+=vec3(.91,.115,.08)*(person+.29*exp(-.012*dot(r,r)))*(1.-walk);
 }
 // A restrained passing glint on the backlit sign.
 if(b.x>1420.&&b.y<211.){
   float sheen=exp(-pow(abs(b.x+.42*b.y-1340.-(time-5.2)*131.)/44.,2.));
   c+=vec3(.07,.10,.15)*sheen*smoothstep(.38,.76,c.b)*smoothstep(1420.,1460.,b.x)*(1.-smoothstep(164.,211.,b.y));
 }
 vec4 fg=texture2D(people,uv);
 float depth0=depth(uv);
 float sheet=smoothstep(0.,1.,(p.y-lens.y)/28.);
 if(floorHit>.001){
   vec2 a=asphalt;
   float arp=noise(a*vec2(5.1,15.2)),stone=noise(a*vec2(49.,172.));
   float g=(arp-.5)*1.9+(stone-.5)*3.4+(ripple-.5)*2.8;
   vec2 q=uv+(vec2(g,1.62*g+wave*12.)+drift*1.7)/full;
   vec4 refl=texture2D(mirrors,q);
   refl+=texture2D(mirrors,q+vec2(.002,.006));
   refl+=texture2D(mirrors,q-vec2(.002,.007));
   refl+=texture2D(mirrors,q+vec2(-.001,.016));
   refl*=.25*wetLevel;
   vec3 glossy=refl.rgb/max(.02,refl.a);
   float highlights=smoothstep(.36,.96,glossy.r);
   float wet=(.57+arp*.25-stone*.19+.189*highlights)*refl.a;
   float roadshade=1.-smoothstep(0.,.38,abs(arp-.56));
   vec3 reflected=glossy*(.66+.43*stone)+c*(.13+roadshade*.12);
   c=mix(c,reflected,wet*floorHit);
   vec4 down=texture2D(people,uv+vec2(.0,.009));
   vec4 down2=texture2D(people,uv+vec2(.0,.024));
   c*=1.-.4*(down.a*.67+down2.a*.33);
   if(time<1.92){
    vec2 tire1=vec2(7.44,14.83)+vec2(.83,.557)*5.92*pow(max(0.,1.-time/1.66),1.71);
    vec2 w=asphalt-tire1;
    float occ=length(vec2(dot(w,vec2(.558,-.83))*.89,dot(w,vec2(.83,.558))*.432));
    c*=.48+.52*smoothstep(.37,1.15,occ);
   }
   c+=glint*vec3(.85,.89,.96)*floorHit;
   // Warm streak where the sodium colour scatters off the paving
   c+=max(glossy-vec3(.5,.51,.45),vec3(0.))*.32*refl.a*floorHit;
 }
 for(int i=0;i<4;i++){
   vec4 L=lamps[i];
   vec2 dd=(L.xy-p)/L.z;
   float q=abs(dd.x+drift.x*.023+(ripple-.5)*.14+wave*.085);
   float reach=smoothstep(.77,1.08,-dd.y)*(1.-smoothstep(1.8,6.2,-dd.y));
   float fragmented=mix(.27,1.07,smoothstep(.16,.88,ripple))+.12*(rnd-.5)+wave*.24;
   float glow=exp(-q*(10.-reach*7.4))*.68+.135*exp(-q*1.52);
   c+=mix(vec3(1.,.53,.18),vec3(1.,.86,.62),exp(-q*10.))*glow*reach*fragmented*floorHit;
 }
 // Cel outlines and depth-dependent aerial focus.
 if(fg.a>.05){
   vec2 off=pixel*min(1.87,.73+lens.z*.0012/max(.4,depth0*.17));
   float diff=max(max(depth(uv+vec2(off.x,0.)),depth(uv-vec2(off.x,0.))),max(depth(uv+vec2(0.,off.y)),depth(uv-vec2(0.,off.y))))-depth0;
   fg.rgb=mix(fg.rgb,vec3(.093,.087,.136),.78*smoothstep(.016,.091,diff));
   float gr=rand(floor(p*.92))-.5;
   fg.rgb+=.019*gr;
   float coc=min(10.,blur*abs(depth0-focus)/max(.1,depth0));
   if(time>=5.62) coc+=3.35*(1.-smoothstep(2.7,4.7,depth0));
   if(coc>.86){
      vec3 sum=fg.rgb;
      for(int k=0;k<14;k++){
        float z=float(k)+1.;
        vec2 offset=coc*vec2(sin(z*2.4),cos(z*2.4))*sqrt(z/14.)/full;
        vec4 cc=texture2D(people,uv+offset);
        sum+=mix(c,cc.rgb,cc.a);
      }
      fg.rgb=mix(fg.rgb,sum/15.,smoothstep(.6,1.75,coc));
   }
   c=mix(c,fg.rgb,fg.a);
 }
 for(int i=0;i<4;i++){
   vec4 L=lamps[i];vec2 dd=(L.xy-p)/L.z;
   float atten=step(L.w-.37,depth0);
   float flare=.53*exp(-6.1*length(dd))+.174*exp(-2.47*length(dd))+.138*exp(-4.6*length(dd*vec2(.25,7.)));
   c+=vec3(1.,.65,.26)*flare*atten;
 }
 // Rain visible in several depth bands, including the gaps between pedestrians.
 vec2 q=(p-lens.xy)/lens.z;float t=time;
 float da=min(depth0,d);
 float drops=streaks(q+eye.xy*.224,42.,10.4,.188,.051,47.,t)*.44;
 drops+=streaks(q+eye.xy*.079,95.,11.3,.185,.087,27.3,t)*.36*smoothstep(1.,6.,da);
 drops+=streaks(q+eye.xy*.052,167.,13.4,.187,.119,285.4,t)*.31*smoothstep(3.,12.,da);
 drops+=streaks(q+eye.xy*.62,21.,8.31,.229,.033,38.,t)*.25;
 c=mix(c,vec3(.855,.895,.992),min(.56,drops*rainLevel));
 if(raw>.5){
     vec4 m=texture2D(mirrors,uv);
     c=mix(vec3(.032,.069,.107)+vec3(.045)*uv.y,m.rgb/max(.001,m.a),m.a);
  }
  gl_FragColor=vec4(c*weight,weight);
}`
export const post=`
varying vec2 canvas;
uniform sampler2D imageTex;
uniform float frame;
uniform vec2 stepper;
float hash(vec2 p){return fract(52.982*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){
 vec2 uv=canvas;
 vec3 c=texture2D(imageTex,uv).rgb;
 vec3 sum=vec3(0.);
 for(int k=0;k<16;k++){
  float i=float(k),a=i*2.399;
  vec2 pt=uv+vec2(cos(a),sin(a))*stepper*(1.4+i*i*.13);
  vec3 v=texture2D(imageTex,pt).rgb;
  sum+=max(vec3(0.),v-.68)*v;
 }
 c+=sum*.029;
 c=(c-.4)*1.034+.4;
 c*=1.-.198*dot(uv-.5,uv-.5);
 c+=.019*(hash(gl_FragCoord.xy+floor(frame)*.112)-.5);
 gl_FragColor=vec4(c,1.);
}`
