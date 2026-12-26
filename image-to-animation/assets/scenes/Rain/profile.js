import * as T from './three.module.min.js'
import {batch,pose,pop,ell,rod,line,vert,face,rand,cos,sin,PI,TAU,smo,mix} from './stage.js'
import {vs} from './rain.js'
const fi=`
varying vec2 canvas;
uniform sampler2D shop,subject;
uniform float progress,seconds,weight;
float sat(float x){return clamp(x,0.,1.);}
float hash(vec2 p){vec3 m=fract(vec3(p.xyx)*vec3(.1031,.11369,.13787));m+=dot(m,m.yzx+19.19);return fract((m.x+m.y)*m.z);}
float droplet(vec2 p,float d,float rate,float W,float stepid){
 p.x+=.177*p.y+stepid;
 p*=vec2(d,d*.28);float v=hash(vec2(floor(p.x),stepid));
 p.y-=seconds*rate*(.73+.62*v);
 float t=hash(floor(p)+stepid);vec2 z=fract(p);
 return (1.-smoothstep(0.,W,abs(z.x-(.15+.70*hash(floor(p)+.35)))))*
 (1.-smoothstep(.0,.44,abs(z.y-.47)))*smoothstep(.29,.93,t);
}
vec3 lamp(vec2 uv, vec2 p,float r,vec3 col){
 float d=length((uv-p)*vec2(1.776,1.))/r;
 return col*(.68*(1.-smoothstep(.84,1.12,d))+.29*exp(-d*.88)+.10*exp(-abs(1.-d)*39.));
}
void main(){
 vec2 u=vec2(canvas.x,1.-canvas.y);
 float a=progress,tm=seconds;
 vec2 pt=vec2(.497+.31*a+.394*(u.x-.5),.39+.364*(u.y-.5)+.023*cos(3.6*a));
 vec3 city=vec3(0.);
 for(int i=0;i<30;i++){
  float k=float(i),angle=2.4*k;
  vec2 dp=vec2(cos(angle),sin(angle))*vec2(.015,.026)*sqrt((k+.5)/30.);
  vec3 s=texture2D(shop,vec2(pt.x,1.-pt.y)+dp,2.4).rgb;
  city+=s*s;
 }
 city=sqrt(city/30.)*vec3(.74,.78,.91);
 city=mix(city,vec3(.08,.135,.285),.28);
 vec3 bokeh=vec3(0.);
 for(int j=0;j<41;j++){
  float i=float(j),h=hash(vec2(.134,i));
  vec2 p=vec2(hash(vec2(i,74.8))*2.42-.2-a*(.86+.62*h),.31+.53*hash(vec2(i,18.2))+.014*cos(6.*a+i));
  bokeh+=lamp(u,p,.010+pow(h,2.)*.041,mix(vec3(.19,.47,.82),vec3(.97,.68,.295),step(.38,hash(vec2(i,95.3)))));
 }
 city+=bokeh*.83;
 // Reflections from a passing bus, then a shop window
 float warm=smoothstep(.17,.59,a)*(1.-smoothstep(.63,.95,a));
 city+=warm*vec3(.07,.025,.009);
 float rain=droplet(u,48.,11.4,.057,2.59)*.26+droplet(u,82.,13.2,.067,26.)*.24;
 city=mix(city,vec3(.88,.88,.93),rain);
 vec4 hero=texture2D(subject,canvas);
 vec3 c=mix(city,hero.rgb,hero.a);
 float nearRain=droplet(u,15.,9.8,.033,4.)*.21+droplet(u,28.,12.6,.058,51.)*.15;
 c=mix(c,vec3(.83,.89,.96),nearRain);
 gl_FragColor=vec4(c*weight,weight);
}`
const paintVS=`
varying vec2 st;
void main(){st=vec2(uv.x,1.-uv.y);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}
`
const paintFS=`
varying vec2 st;
uniform sampler2D drawing;
uniform float blink,warm,tm,look;
float sat(float t){return clamp(t,0.,1.);}
float line(float y,float x,float width){return 1.-smoothstep(width,width+1.15,abs(y-x));}
void main(){
 vec2 p=st*vec2(1536.,1024.);
 vec4 col=texture2D(drawing,vec2(st.x,1.-st.y));
 if(col.a<.19)discard;
 vec3 c=col.rgb;
 if(p.x>946.&&p.x<1028.&&p.y>278.&&p.y<355.){
  float u=sat((p.x-955.)/55.);
  float lower=315.7+28.5*u-1.1*sin(3.14*u);
  float lid=mix(312.-24.*u-7.*sin(3.14159*u),315.+9.*u+7.5*sin(3.14159*u),blink);
  float m=smoothstep(948.,963.,p.x)*(1.-smoothstep(1006.,1024.,p.x));
  float region=smoothstep(280.,291.,p.y)*(1.-smoothstep(lower+1.,lower+10.,p.y))*m;
  vec3 skin=mix(vec3(.828,.547,.364),vec3(.967,.767,.591),sat((p.y-279.)/61.));
  float shade=sat((lid-p.y)*.026);
  c=mix(c,skin*(1.-.085*shade),region*smoothstep(.00,.29,blink)*(1.-smoothstep(lid-1.,lid+1.8,p.y)));
  c=mix(c,skin,region*smoothstep(.49,.97,blink));
  float stroke=1.15+1.17*sin(3.14159*u)+.62*blink;
  c=mix(c,vec3(.177,.086,.083),m*line(lid,p.y,stroke)*smoothstep(.0,.31,blink));
  c=mix(c,vec3(.531,.256,.128),m*.38*line(lid-6.,p.y,.7)*blink);
  // Shop window and pedestrian signal reflected in the pupil
  vec2 q=p-vec2(998.-2.2*look,322.-look*6.);
  c+=vec3(.64,.96,1.)*exp(-dot(q,q)*.22)*(1.-smoothstep(.04,.55,blink))*(.33+.59*look);
 }
 float w=exp(-pow(abs(p.x-(tm*616.-55.))*.0034,2.));
 c*=vec3(.946,.929,.954);
 c+=vec3(.094,.049,.013)*warm+vec3(.096,.052,.01)*w;
 c+=vec3(.015,.034,.066)*(1.-warm)*smoothstep(.0,.57,1.-st.x);
 c=mix(c,vec3(.175,.138,.204),.065*smoothstep(.35,.92,st.y));
 gl_FragColor=vec4(c,1.);
}`
// Wrapped drawing on a shallow head/shoulder surface, hinged at the base of the neck.
// The original cel's texture coordinates are fixed. The canopy and loose locks move independently.
function portrait(drawing){
 let g=new T.PlaneGeometry(1536,1024,146,128)
 const p=g.attributes.position,rest=new Float32Array(p.array)
 const uni={drawing:{value:drawing},blink:{value:0},warm:{value:0},tm:{value:0},look:{value:0}}
 let mat=new T.ShaderMaterial({vertexShader:paintVS,fragmentShader:paintFS,side:T.DoubleSide,uniforms:uni})
 let m=new T.Mesh(g,mat);m.frustumCulled=false
 function update(t,a,walk){
   let lift=smo((a-.28)/.25)*(1-.59*smo((a-.77)/.31)),angle= -.064+.146*lift+.012*sin(walk+.4)
   let closed=smo((a-.257)/.051)*(1-smo((a-.323)/.076))
   uni.blink.value=closed;uni.warm.value=smo((a-.14)/.42)*(1-smo((a-.68)/.28));uni.tm.value=t;uni.look.value=lift
   for(let j=0;j<p.count;j++){
    let x=rest[j*3],y=rest[j*3+1]
    const Y=512-y,X=768+x
    const roll=angle*(1-smo((Y-519)/103))
    let z=105*Math.sqrt(Math.max(0,1-((x-27)/316)**2-((y-221)/264)**2))+92*smo((Y-510)/330)
    let dx=x-34,dy=y+25
    p.setXYZ(j,34+cos(roll)*dx-sin(roll)*dy,-25+sin(roll)*dx+cos(roll)*dy,z)
   }
   p.needsUpdate=true
   return angle
 }
 return {m,update}
}
const metal=0x3e2c29
function umbrella(t,h,a,phase){
 const spokes=10,segments=spokes*10
 const ridge=(k,v)=>{
  let scallop=sin(PI*(k%10)/10),theta=TAU*k/segments
  const r=1192*v*(1-.045*scallop*v*v)
  return [r*cos(theta),425-392*(.66*v**1.77+.34*v**4.4)+41*scallop*v**5, r*sin(theta)]
 }
 let base
 const colors=[0xffb522,0xffc83b,0xffca3f,0xffbc22,0xffb724,0xffcd48,0xffb71d,0xffbe26,0xffcd47,0xffb424]
 for(let u=0;u<=16;u++){
  let v=u/16,start
  for(let k=0;k<segments;k++){
   let [x,y,z]=ridge(k,v),c=colors[Math.floor(k/10)]
   if(z>80&&y<171) y+=Math.min(63,z*.055)
   const j=vert(x,y,z,c,4)
   if(!k)start=j
  }
  if(u)for(let k=0;k<segments;k++){let b=(k+1)%segments;face(base+k,base+b,start+b,start+k)}
  base=start
 }
 for(let k=0;k<segments;k++){
  const end=ridge(k,1)
  if(end[2]>30)continue
  rod(end,ridge(k+1,1),4.5,4.5,0x8f4e16,1,5)
  if(k%10===0){
   let pts=[]
   for(let j=0;j<=20;j++){let v=j/20,p=ridge(k,v);p[1]-=6;pts.push(p)}
   line(pts,3.3,0x764823,1,6)
   rod([0,46,0],pts[14],3.6,3.6,metal,1,6)
   ell(end[0],end[1]-4,end[2],6,15,6,metal)
  }
  for(let j=0;j<3;j++){
   let [x,y,z]=ridge(k+j/3,1),r=rand(10*k+j+.308)
   const p=(t*(.72+r*2.7)+rand(k+86.2*j))%1
   let dy=p<.61?1.5+p*9:9+Math.pow((p-.61)*2.56,2)*910
   let width=1.6+2.8*r
   ell(x,y-dy,z,width,width*(1+p*2.5),width,0xe4d3ae,1,7,5)
   ell(x-1,y-dy+1,z+width,.9,1.8,.7,0xffffff,1,6,4)
  }
 }
 rod([0,-1035,0],[0,328,0],8,8,metal,2,12)
 rod([-3,-1035,6],[-3,310,6],1.4,1.4,0xffda89,1)
 rod([0,-5,0],[0,69,0],11,11,0x483528)
}
export async function closeUp(r,tex,mat,clock,W,H){
 const img=await new T.TextureLoader().loadAsync('profile.png')
 img.anisotropy=4
 const stage=new T.Scene(),frame=new T.OrthographicCamera(0,1672,0,-940.5,.1,5500)
 frame.position.z=2900
 const shot=new T.WebGLRenderTarget(W,H,{depthBuffer:true})
 const U={shop:{value:tex},subject:{value:shot.texture},progress:{value:0},seconds:{value:0},weight:{value:1}}
 const m=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({vertexShader:vs,fragmentShader:fi,uniforms:U,depthWrite:false,depthTest:false,transparent:true,blending:T.CustomBlending,blendEquation:T.AddEquation,blendSrc:T.OneFactor,blendDst:T.OneFactor}))
 m.frustumCulled=false
 const character=portrait(img),props=batch(62000,mat)
 stage.add(character.m,props.mesh)
 return (t,n,output)=>{
  let a=(t*24-68)/50,beat=(t-1.79)*TAU*.985,dt=t-68/24
  const tilt=character.update(dt,a,beat)
  let S=1.002+.181*smo(a),x=702-85*smo(a)+6*sin(beat),y=600-18*smo(a)+15*cos(2*beat+.38)
  character.m.scale.setScalar(S);character.m.position.set(x,-y,0)
  props.begin()
  // A few animated hair contours in front of the painted silhouette
  pose(x,-y,0,0,0,0,S)
  pose(34,-25,0,0,0,tilt)
  for(let j=0;j<7;j++){
   let points=[]
   for(let k=0;k<=17;k++){
    let h=k/17
    points.push([-204-h*(241+j*14),58-h*(86+9*j)+sin(h*6+j*.6+2.6*t)*h*29+cos(beat*.96+j*.43)*h*h*25,78])
   }
   line(points,.55+j*.053,j===0?0xc08361:0x493037,1,4)
  }
  pop();pop()
  pose(x+462-45*a,-191-22*sin(t*2.77)+19*cos(beat*2+.6),-78,.12,-.064,.085-.035*sin(beat))
  umbrella(t,y,a,beat)
  pop()
  props.end()
  U.progress.value=a;U.seconds.value=t;U.weight.value=1/n;clock.value=t
  r.setRenderTarget(shot);r.clear();r.render(stage,frame)
  r.setRenderTarget(output);r.render(m,frame)
 }
}
