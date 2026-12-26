import {cut} from './dissolve.js'
import * as T from './three.module.min.js'
import {batch,shader,cos,sin,smo,sat,mix,max,min} from './stage.js'
import {flights,train,lamps,nose,track} from './local.js'
import {actors} from './actors.js'
import {foliage,blossoms,falling} from './wind.js'
import {portrait} from './portrait.js'
import {vs,fs,post} from './light.js'
const defaults={night:0,wide:false,delay:0,locked:false,rings:1,earlyLight:false};let settings={...defaults};
const query=new URL(location.href).searchParams,cv=document.querySelector('#art')
const w=Number(query.get('w'))||1440,h=Math.round(w*9/16),ss=Number(query.get('ss'))||1,ns=Number(query.get('samples'))||1
const W=Math.round(w*ss),H=Math.round(h*ss)
const r=new T.WebGLRenderer({canvas:cv,preserveDrawingBuffer:true,powerPreference:'high-performance',antialias:false,alpha:false})
r.setSize(w,h,false);r.autoClear=false;r.setClearColor(0,0);r.sortObjects=false
let gl=r.getContext()
const device=gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)
console.log('Device',device,W,H)
if(query.has('w')&&/swiftshader|llvmpipe/i.test(device))throw Error('Hardware acceleration unavailable')
let loader=new T.TextureLoader()
const [station,bridge,boy,girl]=await Promise.all(['station','bridge','boy','girl'].map(n=>loader.loadAsync(n+'.png')))
const plates=[station,bridge]
const faces=[portrait(boy,false),portrait(girl,true)]
const outputs=[0,1].map(i=>{
 let scene=new T.Scene(),clock={value:0},dyn=batch(195000,shader(plates[i],clock))
 scene.add(faces[i].mesh,dyn.mesh)
 return {scene,dyn,clock}
})
const cam=new T.PerspectiveCamera(42,16/9,.1,150),oc=new T.OrthographicCamera(0,1672,0,-940.5,.1,5100)
oc.position.z=2600
const fg=new T.WebGLRenderTarget(W,H,{depthTexture:new T.DepthTexture(W,H,T.UnsignedIntType)})
const comp=new T.WebGLRenderTarget(W,H,{depthBuffer:false,type:T.HalfFloatType})
const un=o=>Object.fromEntries(Object.entries(o).map(([k,value])=>[k,{value}]))
let lens=new T.Vector3(),eye=new T.Vector3(),lights=Array.from({length:4},()=>new T.Vector4())
const fx=un({night:0,ringScale:1,bg:station,objectsTex:fg.texture,ztex:fg.depthTexture,t:0,closeA:-1,bridge:false,focus:0,blur:0,gain:1,lamp:lights,lens,eye,res:new T.Vector2(W,H),hero:new T.Vector2(),front:0})
const grade=un({img:comp.texture,frame:0,pixel:new T.Vector2(1/w,1/h)})
function pass(fragmentShader,uniforms,blend){
 let m=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({vertexShader:vs,uniforms,fragmentShader,depthTest:false,depthWrite:false,transparent:blend,blending:blend?T.CustomBlending:T.NoBlending,blendEquation:T.AddEquation,blendSrc:T.OneFactor,blendDst:T.OneFactor}))
 m.frustumCulled=false;return m
}
let composite=pass(fs,fx,true),master=pass(post,grade,false)
function camera(b,x,y,scale,focus,blur=0,dx=0,dy=0){
 const F=b?1480:1350,Y=b?260:505
 eye.set(dx,dy,0)
 lens.set(836+(836-x)*scale,470.25+(Y-y)*scale,F*scale)
 fx.focus.value=focus;fx.blur.value=blur
 cam.position.set(dx,(b?0:1.98)+dy,0)
 cam.projectionMatrix.makePerspective(-lens.x*.1/lens.z,(1672-lens.x)*.1/lens.z,lens.y*.1/lens.z,(lens.y-940.5)*.1/lens.z,.1,150)
 cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()
}
function render(frame,offset,n){
 let b=frame>=240,id=+b,i=frame-id*240,f=i+offset,t=max(0,f/24)
 let close=settings.locked||settings.wide?false:b?i>=104&&i<152:i>=56&&i<104
 const {scene,dyn,clock}=outputs[id]
 clock.value=t;fx.bg.value=plates[id];fx.bridge.value=b
 fx.night.value=settings.night;fx.ringScale.value=settings.rings;fx.gain.value=1/n;fx.t.value=t;fx.closeA.value=-1
 faces[id].mesh.visible=close;dyn.begin()
 if(close){
  const u=(f-(b?104:56))/48
  fx.closeA.value=u
  faces[id].show(u,t)
 }else if(b){
  if(i<58){
   let a=f/58,r=1-(1-a)**2
   camera(true,743+100*r,371+94*r,1.05+.587*(1-r),19.65,2.52*(1-r)+.14,-.45+.537*r,.438*(1-r))
  }else if(i<104){
   let a=(f-58)/46
   camera(true,859+78*a,384-38*a,2.12+.545*a,19.7,1.3,-.47+.36*a,.03)
  }else if(i<200){
   let a=(f-152)/48,r=smo(a),[x,y]=falling(t),zoom=1.879-.353*sin(a*3.14159)+.721*a
   camera(true,918+.73*(x-918),min(940-475/zoom,288*(1-r)+y*r+33*sin(3.14159*a)),zoom,14.6,.78+1.7*r,.042*sin(a*5),0)
  }else{
   let a=(f-200)/40,r=smo(a)
   camera(true,1059+98*r,756+6*r,4.21-1.33*r,14.6,.481,-.19+.295*r,0)
  }
  actors(t,true);foliage(t);flights(t,true)
 }else{
  const tt=max(0,t-settings.delay),d=nose(tt)
  if(settings.wide){camera(false,843+42*t/10,468,1.094+.043*t/10,14,.26,-.09+.105*t/10,0)}else if(settings.locked){camera(false,1110,393,1.59,27,.05,0,0)}else if(i<56){
   let a=f/56,r=1-(1-a)**2
   camera(false,638+205*r,552-79*r,1.04+.621*(1-r),12.24,.24+2.62*(1-r),-.321+.34*r,.026*cos(a*3))
  }else if(i<151){
   let a=(f-104)/47
   camera(false,1170+31*a,504-23*a,4.28-.35*a,d,2.048,-.71+.26*a,.027)
  }else{
   let a=(f-151)/89,k=smo(a)
   camera(false,926+81*k,484+31*k,1.184+.32*sin(2.1*a),max(8.,d),.38+.38*k,-.12+.26*k,.045*sin(a*4.2))
  }
  train(tt);actors(t,false);flights(t,false);blossoms(t)
  fx.front.value=settings.earlyLight?nose(t):d
  let u=smo((t-6.55)/.917)
  fx.hero.value.set(836+(1.54+.275*u)*1350/(12.24-.46*u),505+1.15*1350/(12.24-.46*u))
  for(let j=0;j<4;j++){
   if(!lamps[j]){lights[j].set(0,0,0,0);continue}
   let [x,y,D]=lamps[j],m=lens.z/D
   lights[j].set(lens.x+(x-eye.x)*m,lens.y+(cam.position.y-y)*m,m,D)
  }
 }
 dyn.end()
 r.setRenderTarget(fg);r.clear();r.render(scene,close?oc:cam)
 r.setRenderTarget(comp);r.render(composite,cam)
}
function animate(i){
 r.setRenderTarget(comp);r.clear()
 let n=ns+(ns>3&&i>183&&i<240?4:0)
 for(let k=0;k<n;k++)render(i,((k+.5)/n-.5)*.46,n)
 grade.frame.value=i;r.setRenderTarget(null);r.clear();r.render(master,cam)
}
const join=cut(r)
window.snap=async i=>{
 if(i>=480)await join(i)
 else animate(i)
 const file=await new Promise(resolve=>cv.toBlob(resolve,'image/jpeg',.989))
 let res=await fetch('/'+String(i).padStart(4,'0')+'.jpg',{method:'POST',body:file})
 if(!res.ok)throw Error(res.status)
 return [file.size,outputs[+(i>=240)].dyn.p]
}

if(new URLSearchParams(location.search).has('lab')){
 window.frameLab=(i,opts)=>{
   settings={...defaults,...opts}
   animate(i)
   return true
 }
}

if(!query.has('w')&&!query.has('lab')){
 const start=performance.now()
 function next(tm){animate(Math.floor((tm-start)*.024)%480);requestAnimationFrame(next)}
 requestAnimationFrame(next)
}
