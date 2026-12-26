import {closeUp} from './profile.js'
import * as T from './three.module.min.js'
import {shader,batch,smo,mix,sin,cos,max,min,rand,rod,ell,TAU} from './stage.js'
import {crowd,hero,drops} from './people.js'
import {buildTraffic,lights,contactsWheels} from './traffic.js'
import {fs,vs,post} from './rain.js'
const defaults={cut:158,actors:2,traffic:true,rain:1,wet:1,raw:0};let settings={...defaults};
let opt=new URL(location.href).searchParams,cv=document.querySelector('#art')
const w=Number(opt.get('w'))||1600,h=Math.round(w*9/16),ss=Number(opt.get('ss'))||1,NS=Number(opt.get('samples'))||1
const W=Math.round(w*ss),H=Math.round(h*ss)
const r=new T.WebGLRenderer({canvas:cv,preserveDrawingBuffer:true,powerPreference:'high-performance',antialias:false,alpha:false})
r.setSize(w,h,false);r.autoClear=false;r.setClearColor(0x000000,0);r.sortObjects=false
let gl=r.getContext()
console.log('Device',gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),W,H)
const tex=await new T.TextureLoader().loadAsync('city.png')
tex.colorSpace=T.NoColorSpace;tex.anisotropy=4
const cam=new T.PerspectiveCamera(44,16/9,.1,100)
const city=new T.Scene(),clock={value:0},material=shader(tex,clock),people=batch(520000,material)
city.add(people.mesh)
let drive=buildTraffic(city,material)
let fg=new T.WebGLRenderTarget(W,H,{depthTexture:new T.DepthTexture(W,H,T.UnsignedIntType)}),mr=new T.WebGLRenderTarget(Math.round(W*.73),Math.round(H*.73))
let composite=new T.WebGLRenderTarget(W,H,{depthBuffer:false,type:T.HalfFloatType})
const eye=new T.Vector3(),lens=new T.Vector3(),lamps=Array.from({length:4},()=>new T.Vector4()),contacts=Array.from({length:12},()=>new T.Vector4())
const uniforms=o=>Object.fromEntries(Object.keys(o).map(k=>[k,{value:o[k]}]))
const fx=uniforms({rainLevel:1,wetLevel:1,raw:0,city:tex,people:fg.texture,mirrors:mr.texture,zbuffer:fg.depthTexture,eye,lens,lamps,contacts,time:0,pixel:new T.Vector2(1/W,1/H),blur:0,focus:0,weight:1})
const final=uniforms({imageTex:composite.texture,stepper:new T.Vector2(1/w,1/h),frame:0})
const plane=new T.PlaneGeometry(2,2)
function pass(fragmentShader,uniforms,blend=false){
 const mesh=new T.Mesh(plane,new T.ShaderMaterial({vertexShader:vs,fragmentShader,uniforms,depthWrite:false,depthTest:false,transparent:blend,blending:blend?T.CustomBlending:T.NoBlending,blendEquation:T.AddEquation,blendSrc:T.OneFactor,blendDst:T.OneFactor}))
 mesh.frustumCulled=false;return mesh
}
const render=pass(fs,fx,true),grade=pass(post,final)
const portraitShot=await closeUp(r,tex,material,clock,W,H)
function shoot(x,y,d,f,X,Y,Z,px,py,blur=0){
 eye.set(x,y,-d);lens.set(px-(X-x)*f/(Z-d),py+(Y-y)*f/(Z-d),f)
 fx.blur.value=blur;fx.focus.value=Z-d
}
function track(t,i){
 const [x,d]=hero(t)
 if(i<46){
  let a=t/(46/24),u=1-(1-a)**2
  shoot(3.54+.44*a,1.094-.153*a,3.75+a*.67,4550-648*a,7.16+3.42*(1-u),.599,14.36+1.66*(1-u),987-95*a,459+28*a,5.1)
 }else if(i<84){
  let a=(t-46/24)/(38/24)
  shoot(-1.5+.47*a,1.55-.11*a,1.81+a*.87,3340-632*a,x,.192+.083*a,d,813+123*a,466+122*a,5.2)
 }else if(i<135){
  let a=(t-93/24)/(42/24)
  shoot(-.72+.66*a,1.405+.19*smo(a),2.80+a*.12,3420-562*a,x,1.426+.092*a,d,850-158*a,514+18*a,5.8-1.2*a)
 }else{
  let a=(t-5.625)/(.726*93/24)
  shoot(.085+.85*smo(a),1.64+.067*sin(a*3.14)+.052*a,1.91+2.0*a,1626-455*(1-(1-a)**2),x,1.05,d,612+46*a,597-53*a,.055)
 }
}
function splash(t,i){
 if(i<46){
  for(let [x,d,s] of contactsWheels){
   if(s<.01)continue
   for(let j=0;j<120;j++){
    const u=(t*4+rand(j+1.221))%1
    let a=rand(j+.758)*1.65-.48
    let b=.025+.69*u*s
    let X=x+.121+b*cos(a),D=d+b*sin(a),y=.008+(.039+.128*rand(j+75))*s*4*u*(1-u)
    let sz=.002+rand(j+.78)*.008
    rod([X,y,-D],[X+sz*2,y+sz*4*(.5-u),-D-sz],sz,sz*.43,j%4?0xa4aab6:0xfde2ba,1,5)
   }
  }
 }
 for(let [x,d,a,k] of drops){
  if(a>.921||k<.5)continue
  for(let j=0;j<64;j++){
   let theta=j*TAU/64,progress=(a-.13*rand(j+.12))*(1.13+rand(j+25)*1.4)
   if(progress<0||progress>1)continue
   let r=.033+.22*progress*(.28+.8*rand(j+.43)),y=.006+(.017+.088*rand(j+.77)**2)*4*progress*(1-progress)
   let X=x+r*sin(theta),D=d+r*cos(theta)
   let sz=.0016+.0031*rand(7.8+j)
   rod([X,y,-D],[X+sz*sin(theta),y+sz*3.4*(1-progress*2),-D-sz*cos(theta)],sz,sz*.62,j%5?0xe1e0ef:0xffdaa1,1,5)
  }
 }
}
function draw(t,frame,n){
 if(frame>=68&&frame<118){portraitShot(t,n,composite);return}
 let beat=t*24
 if(frame<36) {t=beat*(46/36)/24; frame=0}
 else if(frame<68){t=(46+(beat-36)*1.1875)/24;frame=46}
 else if(frame<settings.cut){t=(93+(beat-118)*1.05)/24;frame=94}
 else {t=5.625+(beat-158)*.726*93/82/24;frame=150}
 track(t,frame)
 drive(t)
 city.children.forEach(o=>{if(o!==people.mesh)o.visible=settings.traffic})
 people.begin()
 if(settings.actors)crowd(t,frame,settings.actors===1)
 else drops.length=0
 if(settings.actors && settings.traffic)splash(t,frame)
 people.end()
 fx.rainLevel.value=settings.rain
 fx.wetLevel.value=settings.wet
 fx.raw.value=settings.raw
 clock.value=t;fx.time.value=t;fx.weight.value=1/n
 const {x,y,z}=lens
 for(let j=0;j<4;j++){
  if(!settings.traffic){lamps[j].set(-999999,-999999,1,200);continue}
  let a=lights[j],D=eye.z-a[2]
  lamps[j].set(x+(a[0]-eye.x)*z/D,y+(eye.y-a[1])*z/D,z/D,D)
 }
 for(let j=0;j<contacts.length;j++)contacts[j].set(...(drops[j]||[0,0,0,0]))
 cam.position.copy(eye)
 cam.projectionMatrix.makePerspective(-x*.1/z,(1672-x)*.1/z,y*.1/z,(y-940.5)*.1/z,.1,100)
 cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()
 r.setRenderTarget(fg);r.clear();r.render(city,cam)
 cam.position.y=-eye.y;cam.projectionMatrix.elements[5]*=-1
 cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()
 r.setRenderTarget(mr);r.clear();r.render(city,cam)
 r.setRenderTarget(composite);r.render(render,cam)
}
function animate(i){
 r.setRenderTarget(composite);r.clear()
 let n=NS+(NS>=5&&i>=140&&i<=179?4:0)
 for(let k=0;k<n;k++)draw(max(0,(i+((k+.5)/n-.5)*.48)/24),i,n)
 final.frame.value=i;r.setRenderTarget(null);r.clear();r.render(grade,cam)
}
window.snap=async i=>{
 animate(i)
 const blob=await new Promise(ok=>cv.toBlob(ok,'image/jpeg',.989))
 let response=await fetch('/'+String(i).padStart(4,'0')+'.jpg',{method:'POST',body:blob})
 if(!response.ok)throw Error(response.status)
 return [blob.size,people.p]
}

if(new URLSearchParams(location.search).has('lab')){
 window.frameLab=(i,opts)=>{
   settings={...defaults,...opts}
   animate(i)
   return true
 }
}

if(!opt.has('w')&&!opt.has('lab')){
 let begin=performance.now()
 function play(tm){animate((tm-begin)*.024%240);requestAnimationFrame(play)}
 requestAnimationFrame(play)
}
