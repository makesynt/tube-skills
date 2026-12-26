import * as T from './three.module.min.js'
import {sin,cos,PI,smo,mix,pose,pop,line,rod} from './stage.js'
import {silk} from './actors.js'
import {maple} from './wind.js'
const vs=`varying vec2 st;
void main(){st=vec2(uv.x,1.-uv.y);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`
const fs=`
varying vec2 st;
uniform sampler2D cel;
uniform float blink,tm,look;
uniform bool girl;
void main(){
 vec4 s=texture2D(cel,vec2(st.x,1.-st.y));
 if(s.a<.44)discard;
 vec3 c=s.rgb;
 vec2 p=st*vec2(1536.,1024.);
 vec2 a=girl?vec2(823.,286.):vec2(799.,317.);
 float w=girl?57.:46.;
 float x=(p.x-a.x)/w;
 float u=clamp(x,0.,1.);
 float y=p.y-a.y;
 if(x>-.24&&x<1.22&&y<47.&&y> -58.){
  float upper=girl?-43.*u-10.*sin(3.14159*u):-20.*u-6.*sin(3.14159*u);
  float low=(girl?13.:24.)*u+2.*sin(3.14159*u);
  float lid=mix(upper,low*.58+7.5*sin(3.14159*u),blink);
  float m=smoothstep(-.15,.08,x)*(1.-smoothstep(.94,1.13,x));
  float r=smoothstep(upper-14.,upper-6.,y)*(1.-smoothstep(low+2.,low+9.,y))*m;
  vec3 tone=girl?vec3(.99,.763,.546):vec3(.797,.545,.414);
  c=mix(c,tone*(1.-.05*clamp((lid-y)/38.,0.,1.)),r*smoothstep(.01,.28,blink)*max(smoothstep(.45,.95,blink),1.-smoothstep(lid,lid+1.5,y)));
  c=mix(c,vec3(.135,.071,.079),m*(1.-smoothstep(1.66,3.12,abs(y-lid)))*smoothstep(0.,.22,blink));
  vec2 iris=p-(girl?vec2(862.,268.):vec2(836.,314.))+vec2(2.,3.)*look;
  c+=vec3(.95,.80,.55)*exp(-dot(iris,iris)*.13)*(1.-smoothstep(.01,.34,blink))*(.23+.66*look);
 }
 float glow=exp(-pow(abs(p.x-(tm*1372.+20.)+.16*p.y)*.0031,2.));
 c+=vec3(.082,.037,.012)*glow;
 c+=vec3(.047,.022,.003)*look;
 if(girl)c*=vec3(.98,.972,.965);
 if(!girl)c+=vec3(.026,.037,.078)*(1.-look);
 gl_FragColor=vec4(c,1.);
}`
export function portrait(cel,girl){
 const geo=new T.PlaneGeometry(1536,1024,126,102)
 const pts=geo.attributes.position,init=new Float32Array(pts.array)
 const u={cel:{value:cel},tm:{value:0},girl:{value:girl},look:{value:0},blink:{value:0}}
 let mesh=new T.Mesh(geo,new T.ShaderMaterial({uniforms:u,vertexShader:vs,fragmentShader:fs,side:T.DoubleSide}));mesh.frustumCulled=false
 function show(a,t){
  const b=smo((a-.226)/.065)*(1-smo((a-.314)/.082)),lift=smo((a-.24)/.38)*(1-.116*smo((a-.84)/.2))
  let axis=girl?-.155+.205*lift:-.11+.146*lift
  const x=girl?652-59*a:763+94*a,y=girl?519+12*sin(4*t):517+6*sin(6*t),k=1.019+.215*smo(a)
  u.blink.value=b;u.look.value=lift;u.tm.value=a
  for(let j=0;j<pts.count;j++){
   let X=init[j*3],Y=init[j*3+1],h=512-Y,rot=axis*(1-smo((h-447)/148))
   const z=104*Math.sqrt(Math.max(0,1-((X+133)/330)**2-((Y-207)/286)**2))+67*smo((h-530)/300)
   let dx=X+99,dy=Y+28
   pts.setXYZ(j,-99+dx*cos(rot)-dy*sin(rot),-28+dx*sin(rot)+dy*cos(rot),z)
  }
  pts.needsUpdate=true;mesh.position.set(x,-y,0);mesh.scale.setScalar(k)
  if(girl){
   pose(x+11,-y-146*k,-102,0,0,.014*cos(t*6),k)
   silk(t,1234,151,1)
   pop()
   let f=(a-.06)*1.25
   pose(1756-603*f,-487+305*f+95*sin(4.3*f),196,.742*sin(t*5),.59*cos(t*4),-2.44+f*5,103+48*f)
   maple(0xed5024)
   pop()
  }
  pose(x,-y,0,0,0,0,k)
  pose(-99,-28,0,0,0,axis)
  for(let j=0;j<7;j++){
   let prev
   for(let h=0;h<=18;h++){
    let q=h/18
    const pt=girl?[-183-175*q-39*sin(4*q+j*.65),208-110*q+q*24*sin(4*t+j),23]:[-102-137*q-31*sin(3.8*q+j*.74),376+26*sin(q*4)-66*q+q*18*sin(6*t+j),14]
    if(h)rod(prev,pt,1.08*(1-q)+.28,.96*(1-q)+.18,girl?0x613522:0x28212f,1,4)
    prev=pt
   }
  }
  pop();pop()
 }
 return {mesh,show}
}
