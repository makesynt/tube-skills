import * as T from './three.module.min.js'
import {vs} from './light.js'
const fs=`
varying vec2 v;
uniform float a,style;
uniform sampler2D prevTex,nextTex;
vec3 gather(sampler2D s,vec2 pos,float d,float zoom){
 vec3 rgb=vec3(0.);
 for(int i=0;i<21;i++){
  float k=float(i)-10.,u=k/10.;
  vec2 p=pos+(vec2(d*u,.002*cos(k*2.4))+(pos-.5)*zoom*u);
  rgb+=texture2D(s,p).rgb;
 }
 return rgb/21.;
}
void main(){
 vec2 uv=v;float k=sin(a*3.14159265);
 float wave=mix(.22,.45,style),lead=mix(1.-v.x,v.x,style)+.054*(v.y-.5);
 float p=a*(1.+wave)-wave*lead;
 float w=smoothstep(.157,.841,p);
 float z=pow(k,2.);
 vec2 focus=mix(vec2(.615,.71),vec2(.68,.55),style);
 vec2 A=focus+(v-focus)*(1.-a*a*.219)-vec2(.029*z,0.);
 vec2 B=focus+(v-focus)*(1.-(1.-a)*(1.-a)*.119)+vec2(.047*z,0.);
 vec3 c=gather(prevTex,A,z*.036*style,.118*z);
 vec3 b=gather(nextTex,B,z*.035,.071*z);
 float power=exp(-pow(abs(.5-p)*5.5,2.));
 vec3 amber=vec3(1.,.513,.17);
 vec3 color=mix(c,b,w)+power*(mix(.106,.199,style)*amber+.24*max(c,b)*max(c,b));
 gl_FragColor=vec4(color,1.);
}`
export function cut(renderer){
 const loader=new T.TextureLoader()
 const cam=new T.Camera()
 const params={a:{value:0},style:{value:0},prevTex:{value:null},nextTex:{value:null}}
 const mesh=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:params,fragmentShader:fs,vertexShader:vs,depthTest:false,depthWrite:false}))
 mesh.frustumCulled=false
 return async i=>{
  let id=i-480,j=id%12,second=id>=12
  let name=(folder,n)=>folder+'/'+String(n).padStart(4,'0')+'.jpg'
  const [x,y]=await Promise.all([loader.loadAsync(name(second?'master':'rain',228+j)),loader.loadAsync(name('master',second?240+j:j))])
  params.a.value=(j+.5)/12;params.style.value=+second
  params.prevTex.value=x;params.nextTex.value=y
  renderer.setRenderTarget(null);renderer.clear();renderer.render(mesh,cam)
  x.dispose();y.dispose()
 }
}
