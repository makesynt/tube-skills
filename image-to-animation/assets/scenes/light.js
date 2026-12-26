export const vs=`varying vec2 v;
void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}`
export const fs=`
varying vec2 v;
uniform sampler2D bg,objectsTex,ztex;
uniform float t,closeA,focus,blur,gain,front;
uniform float night,ringScale;
uniform bool bridge;
uniform vec3 lens,eye;
uniform vec2 res,hero;
uniform vec4 lamp[4];
const vec2 sz=vec2(1672.,940.5);
float sat(float x){return clamp(x,0.,1.);}
float h(vec2 p){vec3 a=fract(vec3(p.xyx)*vec3(.103,.0973,.1058));a+=dot(a,a.yzx+31.71);return fract((a.x+a.y)*a.z);}
float noise(vec2 p){
 vec2 b=floor(p),w=fract(p);w=w*w*(3.-2.*w);
 return mix(mix(h(b),h(b+vec2(1,0)),w.x),mix(h(b+vec2(0,1)),h(b+1.),w.x),w.y);
}
vec2 uv(vec2 b){vec2 u=b/sz;return vec2(u.x,1.-u.y);}
vec3 paint(vec2 b,float r){
 vec2 u=uv(b);
 vec3 c=texture2D(bg,u).rgb;
 if(r<.51)return c;
 for(int i=0;i<16;i++){
  float j=float(i)+.5;vec2 k=vec2(sin(2.4*j),cos(2.4*j))*sqrt(j/16.);
  c+=texture2D(bg,u+k*r/sz,max(0.,log2(r)-1.5)).rgb;
 }
 return c/17.;
}
float depth(vec2 u){return 15./(150.-texture2D(ztex,u).r*149.9);}
float bulb(vec2 d,float w){return exp(-dot(d,d)/(w*w));}
float halo(vec2 d,float w){return exp(-length(d)/w);}
float beam(vec2 q,float r,float u){
 return .55*halo(q,.33*r)+.39*bulb(q,.239*r)+.153*halo(q*vec2(.32,9.),.418*r)+.093*halo(q*vec2(.89,1.),1.23*r);
}
float leaves(vec2 p,float time){
 float l=0.;
 for(int k=0;k<19;k++){
  float i=float(k),seed=h(vec2(24.,i)),x=h(vec2(76.,i));
  vec2 pos=vec2(fract(x+(.053+.069*seed)*time),.49+.38*sin(6.*seed+time*.59+i)+.046*cos(time*2.74+i));
  vec2 a=(p-pos)*vec2(1.7777,1.);
  l+=bulb(a,.0012+.0034*seed)*(.55+.32*sin(i+time*3.));
 }
 return l;
}
void main(){
 vec2 q=vec2(v.x,1.-v.y),p=q*sz;
 vec4 fg=texture2D(objectsTex,v);
 float z=depth(v);
 vec3 col;
 vec3 amber=vec3(1.,.583,.255);
 if(closeA>=-.01){
   vec2 b=(bridge?vec2(986.,212.):vec2(543.,385.))+(q-.5)*vec2(734.,415.)+vec2(206.*closeA,31.*cos(3.*closeA));
   col=paint(b,19.)*(bridge?vec3(.977,.96,.93):vec3(.77,.77,.94));
   col=mix(col,bridge?vec3(.96,.71,.38):vec3(.163,.128,.251),.25);
   for(int j=0;j<35;j++){
    float i=float(j),k=h(vec2(i,37.));
    vec2 a=vec2(h(vec2(i,137.))*1.68-.1-.42*closeA,.194+.72*h(vec2(i,25.))+.036*sin(2.*closeA+i));
    float r=.004+.034*k*k;
    float d=length((q-a)*vec2(1.778,1.))/r;
    vec3 l=mix(vec3(.39,.55,.94),vec3(.98,.596,.247),step(bridge?.12:.317,h(vec2(i,92.))));
    col+=l*(.241*(1.-smoothstep(.77,1.13,d))+.22*exp(-d*.77));
   }
   col=mix(col,fg.rgb,fg.a);
   col+=vec3(.204,.115,.048)*halo(p-vec2(1450.,124.),481.);
   col+=leaves(q,t)*vec3(.76,.611,.337);
 }else{
   vec2 ray=(p-lens.xy)/lens.z;
   vec2 base=bridge?vec2(836.,260.):vec2(836.,505.);
   float f=bridge?1480.:1350.;
   vec2 b=base+ray*f;
   float d;
   if(bridge){
    float waterDepth=7300./max(1.,b.y-260.);
    d=mix(19.65,min(waterDepth,21.),smoothstep(588.,719.,b.y));
   }else{
    float ground=min(61.,2673./max(1.,b.y-505.));
    float wall=4.2+12.9*smoothstep(0.,1000.,b.x);
    d=mix(wall,ground,smoothstep(730.,1060.,b.x));
   }
   b+=eye.xy*vec2(1.,-1.)*f/d;
   float B=blur;
   float shine=0.,sea=0.,rings=0.,drop=0.;
   if(bridge){
    float edge=651.+max(0.,b.x-950.)*.097;
    sea=smoothstep(edge,edge+27.,b.y)*smoothstep(529.,578.,b.x);
    if(sea>.001){
     vec2 a=b*vec2(.023,.164);
     float n=noise(a+vec2(t*1.24,-t*1.03));
     float m=noise(a*vec2(.25,.58)+vec2(-.51*t,-1.21*t));
     float r=length((b-vec2(1022.,759.))*vec2(1.,3.72)),age=t-8.51;
     for(int i=0;i<4;i++){
      float j=float(i),life=age-j*.168;
      float rad=life*(151.-life*22.);
      float w=(.54+.46*noise(b*.096+vec2(t)))*smoothstep(0.,.083,life)*(1.-smoothstep(.55,1.81,life));
      float u=r-rad+.99*sin(b.x*.197+6.*t);
      rings+=w*(.302*exp(-abs(u)*.7)-.158*exp(-abs(u-3.)*.58));
     }
     rings*=ringScale; b.x+=sea*(2.04*(m-.5)+.52*sin(1.3*t+b.y*.7));
     b.y+=sea*(1.8*(n-.5)+2.34*(m-.5)+5.*rings);
     shine=smoothstep(.68,.912,n)*smoothstep(.42,.68,m);
     if(age>0.)drop=bulb((b-vec2(1022.+28.*age,759.+6.*age))*vec2(1.,2.92),15.);
    }
   }
   col=paint(b,B);
   if(bridge){
    col+=sea*((vec3(.97,.79,.453)*shine*.532+vec3(1.,.86,.63)*rings)-drop*.18);
    col+=vec3(.076,.063,.034)*halo(b-vec2(1115.,140.),373.);
    // Near railing stays in front of both walkers. Gaps reveal their gait.
    float top=389.5+.000251*(b.x-818.)*(b.x-818.);
    float dy=b.y-top;
    if(b.x>588.&&b.x<1131.&&dy>-.5&&dy<100.&&z>17.&&z<21.4){
      float red=smoothstep(.048,.091,col.r-col.g)*smoothstep(.028,.095,col.r-col.b);
      float rails=max(1.-smoothstep(8.,10.,dy),smoothstep(51.,56.,dy));
      rails=max(rails,1.-smoothstep(3.5,5.5,abs(dy-33.)));
      fg.a*=1.-max(rails,red);
    }
    if(z<14.14&&z>9.&&sea>.2&&fg.a>.01){
      float pat=noise(b*vec2(.036,.264)+vec2(-1.82*t,t));
      vec4 submerged=texture2D(objectsTex,v+vec2(.002,.006)*(pat-.5));
      fg.rgb=mix(col,submerged.rgb*vec3(.91,.93,.844)+vec3(.025,.111,.128),(.406+.163*pat)*submerged.a);
      fg.rgb+=vec3(.161,.148,.12)*smoothstep(.613,.882,pat);
    }
   }else{
    float r=smoothstep(4.6,8.22,t);
    vec2 foot=hero;
    col*=1.-.35*bulb((b-foot)*vec2(.41,2.36),11.)-.27*bulb((b-foot+vec2(43.,-3.))*vec2(.47,1.61),15.);
    col+=amber*(.358*halo(b-vec2(429.,297.),34.)+.284*halo(b-vec2(981.,356.),19.));
    col+=amber*.127*(1.+.24*cos(2.6*t))*halo(b-vec2(1123.,484.),9.);
    col+=amber*r*.21*bulb((b-vec2(1051.,595.+18.*(t-5.)))*vec2(.45,2.1),87.);
    float distY=505.+2673./max(front,2.);
    float width=(distY-505.)*.737;
    float railX=1171.+.992*(b.y-560.)+88.*exp(-max(-10.,b.y-535.)/12.);
    if(b.y>505.&&front>2.){
     float under=bulb(vec2((b.y-distY+.163*width)*2.74,b.x-railX),width*1.28);
     col*=1.-.744*under;
    }
    col+=smoothstep(988.,1105.,b.x)*smoothstep(519.,566.,b.y)*amber*.113*bulb(vec2((b.y-505.-2673./max(front,2.))*.37,b.x-1172.-.97*(b.y-560.)),44.);
   }
   if(fg.a>.001){
    float off=1.46;
    vec2 a=off/res;
    float delta=max(max(depth(v+vec2(a.x,0.)),depth(v-vec2(a.x,0.))),max(depth(v+vec2(0.,a.y)),depth(v-vec2(0.,a.y))))-z;
    float contour=(bridge&&b.y>675.)?.15:.54;
    fg.rgb=mix(fg.rgb,vec3(.109,.086,.131),contour*smoothstep(.029,.147,delta));
    float coc=min(12.,blur*1.19*abs(z-focus)/max(2.,z));
    if(coc>1.){
      vec3 sum=fg.rgb;
      for(int k=1;k<=15;k++){
       float i=float(k);
       vec4 v0=texture2D(objectsTex,v+coc*sqrt(i/15.)*vec2(sin(i*2.4),cos(i*2.4))/sz);
       sum+=mix(col,v0.rgb,v0.a);
      }
      fg.rgb=mix(fg.rgb,sum/16.,smoothstep(.9,2.,coc));
    }
    col=mix(col,fg.rgb,fg.a);
   }
   if(!bridge){
    if(fg.a>.1&&abs(z-12.02)<.76&&b.x<1089.){
     col*=vec3(.843,.882,.893);
     col+=amber*.244*bulb(vec2((b.x-1018.)*.812,(b.y-522.)),102.)*exp(-abs(t-7.56)*2.42);
    }
    for(int k=0;k<4;k++){
     vec4 l=lamp[k];
     if(l.w<.6||l.w>z+.46)continue;
     col+=vec3(1.,.536,.215)*beam(p-l.xy,l.z,1.)*(k<2?1.:.65);
    }
    col+=leaves(q,t)*vec3(.57,.384,.18);
    if(night>.0){
     vec3 lit=col;
     float sky=(1.-smoothstep(278.,434.,b.y))*smoothstep(470.,810.,b.x);
     float window=(1.-smoothstep(542.,641.,b.x))*(1.-smoothstep(579.,718.,b.y))*smoothstep(85.,175.,b.y);
     float warm=smoothstep(.042,.265,lit.r-lit.b)*smoothstep(.182,.77,lit.r)*window;
     float litFloor=bulb((b-vec2(613.,710.))*vec2(.71,1.41),150.)*smoothstep(.055,.255,lit.r-lit.b);
     float bulbMask=smoothstep(.61,.95,lit.r)*smoothstep(.31,.61,lit.g)*(1.-sky);
     float power=clamp(warm*1.05+litFloor+.84*bulbMask,0.,1.);
     vec3 cobalt=lit*vec3(.255,.406,.698)+vec3(.009,.021,.06);
     float lum=dot(lit,vec3(.26,.62,.12));
     cobalt=mix(cobalt,vec3(.046,.11,.35)*lum+vec3(.018,.049,.123)+.022*lit,sky);
     vec3 emissive=lit*vec3(1.36,1.112,.873)+vec3(.094,.057,.018);
     vec3 nx=mix(cobalt,emissive,power);
     nx+=vec3(.137,.056,.002)*halo(b-vec2(434.,342.),215.);
     nx+=vec3(.212,.114,.016)*halo(b-vec2(981.,356.),40.);
     nx+=vec3(.11,.055,.01)*bulb((b-vec2(458.,595.))*vec2(.62,1.),159.)*(.34+lum);
     nx+=vec3(.10,.055,.026)*bulb((b-vec2(950.,570.))*vec2(.83,1.22),119.);
     vec2 cell=floor(b/6.);
     float seed=fract(sin(dot(cell,vec2(43.7,51.64)))*5273.6);
     nx+=smoothstep(.991,.9998,seed)*(1.-smoothstep(.05,.27,length(fract(b/6.)-.5)))*smoothstep(.22,.44,lit.b)*sky*.62;
     col=mix(lit,nx,night);
    }
   }else col+=leaves(q,t)*vec3(.873,.63,.29)*.56;
 }
 gl_FragColor=vec4(col*gain,gain);
}`
export const post=`varying vec2 v;
uniform sampler2D img;
uniform vec2 pixel;
uniform float frame;
float hash(vec2 p){return fract(52.982*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){
 vec3 c=texture2D(img,v).rgb;
 vec3 g=vec3(0.);
 for(int j=0;j<14;j++){
  float i=float(j),a=i*2.399;
  vec3 col=texture2D(img,v+pixel*(1.5+i*i*.187)*vec2(sin(a),cos(a))).rgb;
  g+=max(vec3(0.),col-.693)*col;
 }
 c+=g*.024;
 c=(c-.39)*1.034+.39;
 c*=1.-.208*dot(v-.5,v-.5);
 c+=.021*(hash(gl_FragCoord.xy+floor(frame)*.149)-.5);
 gl_FragColor=vec4(c,1.);
}`
