import * as T from './three.module.min.js'
export const {sin,cos,PI,abs,sqrt,max,min,pow,floor,atan2}=Math,TAU=2*PI
export const sat=a=>max(0,min(1,a)),smo=a=>sat(a)**2*(3-2*sat(a)),mix=(a,b,q)=>a+(b-a)*q
export const rand=i=>{let r=sin(i*37.99+3.2)*49873;return r-floor(r)}
export function tint(c,k){return min(255,(c>>16)*k)<<16|min(255,((c>>8)&255)*k)<<8|min(255,(c&255)*k)|0}
const vertex=`
attribute vec4 ink;
varying vec3 pos; varying vec4 paint;varying vec3 soft;
void main(){
 vec4 w=modelMatrix*vec4(position,1.);
 pos=w.xyz;paint=ink;soft=mat3(modelMatrix)*normal;
 gl_Position=projectionMatrix*viewMatrix*w;
}`
const fragment=`
varying vec3 pos,soft;
varying vec4 paint;
uniform sampler2D city;
uniform float time;
float hash(vec2 p){return fract(52.982*fract(dot(p, vec2(.06711056,.00583715))));}
void main(){
 vec3 v=normalize(cameraPosition-pos);
 vec3 n=normalize(cross(dFdx(pos),dFdy(pos)));
 if(length(soft)>.01){vec3 ns=normalize(soft);if(dot(n,ns)<0.)ns=-ns;n=normalize(n+.78*ns);}
 if(dot(n,v)<0.)n=-n;
 vec3 c=paint.rgb;
 float mode=paint.w;
 float sun=dot(n,normalize(vec3(.82,1.16,.41)));
 float warm=smoothstep(-.1,.12,sun);
 float rim=pow(1.-max(0.,dot(n,v)),2.8);
 vec3 col=c*(vec3(.66,.66,.78)+vec3(.286,.251,.192)*warm+.057*n.y)+vec3(.028,.021,.026);
 col+=vec3(.105,.062,.025)*smoothstep(.61,.7,sun)+rim*vec3(.206,.143,.084);
 if(mode>.5&&mode<1.5)col=c;
 if(mode>1.5&&mode<3.5){
   vec3 ray=reflect(-v,n);
   vec2 uv=vec2(fract(.35+atan(ray.x,ray.z)*.255+.013*pos.z),.607+.245*ray.y+.012*pos.y);
   vec3 env=texture2D(city,uv,1.1).rgb;
   float panel=sin(pos.z*1.93+pos.x*1.4+pos.y*.7);
   if(mode>2.5){
    col=c*.64+env*(.242+.14*rim)+vec3(.092,.047,.03)*smoothstep(.77,.99,panel);
    col+=vec3(.14,.069,.023)*exp(-abs(pos.z+12.6+.53*pos.y)*.63);
   }else{
    col=col*vec3(.766,.734,.79)+env*.148+vec3(.125,.059,.028)*smoothstep(.88,.98,panel)+rim*.113;
    col+=vec3(.18,.084,.018)*pow(abs(sin(pos.z*.427+pos.y*.37)),19.);
   }
 }
 if(mode>3.5&&mode<4.5){
  col=mix(c,col,.43)+vec3(.14,.064,.015)*smoothstep(-.2,.48,sun);
  col+=vec3(.093,.056,.012)*rim;
 }
 if(mode>4.5&&mode<5.5)col=c*vec3(.89,.967,.90);
 if(mode>5.5)col=col*vec3(.89,.852,.93)+vec3( .31,.164,.025)*smoothstep(3.4,7.5,time)*smoothstep(-.49,.75,n.x);
 if(mode>7.5){
  vec2 uv=vec2(pos.x,pos.y+.45*pos.z);
  float weave=sin(.89*uv.x+.68*uv.y)*sin(.68*uv.x-.94*uv.y);
  float twist=hash(floor(uv*.31))-.5;
  float wool=hash(floor(uv*.59))-.5;
  col=c*(.87+.081*weave+.122*twist+.21*wool+.119*sun)+vec3(.075,.041,.029);
  col+=vec3(.173,.064,.01)*smoothstep(.4,.96,sun);
 }
 col+=.015*(hash(gl_FragCoord.xy)-.5);
 if(mode<3.5)col=mix(col,vec3(.40,.37,.56),.43*smoothstep(20.,104.,length(pos)));
 gl_FragColor=vec4(col,1.);
}`
export function shader(texture,uniform){return new T.ShaderMaterial({
 uniforms:{city:{value:texture},time:uniform},vertexShader:vertex,fragmentShader:fragment,side:T.DoubleSide,
 depthTest:true,depthWrite:true
})}
let H,M,mt=[],tmp=new T.Matrix4(),q=new T.Quaternion(),e=new T.Euler()
export function batch(cap,mat){
 const g=new T.BufferGeometry()
 let h={g,v:new Float32Array(cap*3),c:new Float32Array(cap*4),i:new Uint32Array(cap*6),p:0,n:0,id:new T.Matrix4()}
 g.setAttribute("position",new T.BufferAttribute(h.v,3).setUsage(T.DynamicDrawUsage))
 g.setAttribute("ink",new T.BufferAttribute(h.c,4).setUsage(T.DynamicDrawUsage))
 g.setAttribute("normal",new T.BufferAttribute(new Float32Array(cap*3),3).setUsage(T.DynamicDrawUsage))
 g.setIndex(new T.BufferAttribute(h.i,1).setUsage(T.DynamicDrawUsage))
 h.mesh=new T.Mesh(g,mat); h.mesh.frustumCulled=false
 h.begin=()=>{h.n=h.p=0;H=h;M=h.id;mt=[]}
 h.end=()=>{
  if(h.p>cap||h.n>cap*6)throw Error('geometry budget '+h.p+' / '+h.n)
  let nv=g.attributes.normal.array,v=h.v,I=h.i
  nv.fill(0,0,h.p*3)
  for(let k=0;k<h.n;k+=3){
   let a=3*I[k],b=3*I[k+1],c=3*I[k+2]
   let u=v[b]-v[a],w=v[b+1]-v[a+1],s=v[b+2]-v[a+2],x=v[c]-v[a],y=v[c+1]-v[a+1],z=v[c+2]-v[a+2]
   let i=w*z-y*s,j=s*x-z*u,l=u*y-x*w
   nv[a]+=i;nv[a+1]+=j;nv[a+2]+=l
   nv[b]+=i;nv[b+1]+=j;nv[b+2]+=l
   nv[c]+=i;nv[c+1]+=j;nv[c+2]+=l
  }
  for(let k=0;k<h.p*3;k+=3){
   let z=1/Math.sqrt(1e-19+nv[k]*nv[k]+nv[k+1]*nv[k+1]+nv[k+2]*nv[k+2])
   nv[k]*=z;nv[k+1]*=z;nv[k+2]*=z
  }
  for(let a of [g.attributes.position,g.attributes.normal,g.attributes.ink,g.index]){
    a.clearUpdateRanges();a.addUpdateRange(0,a===g.index?h.n:h.p*a.itemSize);a.needsUpdate=true
  }
  g.setDrawRange(0,h.n)
 }
 return h
}
export function pose(x=0,y=0,z=0,ry=0,rx=0,rz=0,s=1,sy=s,sz=s){
 mt.push(M);let m=new T.Matrix4()
 tmp.makeRotationFromEuler(e.set(rx,ry,rz,'YXZ'))
 const v=tmp.elements
 for(let i=0;i<3;i++){v[i]*=s;v[i+4]*=sy;v[i+8]*=sz}
 tmp.setPosition(x,y,z)
 M=m.multiplyMatrices(M,tmp)
}
export function pop(){M=mt.pop()}
export function vert(x,y,z,c,t=0){
 let b=M.elements,h=H.p++,i=h*3,j=h*4
 H.v[i]=x*b[0]+y*b[4]+z*b[8]+b[12]
 H.v[i+1]=x*b[1]+y*b[5]+z*b[9]+b[13]
 H.v[i+2]=x*b[2]+y*b[6]+z*b[10]+b[14]
 H.c[j]=(c>>16)/255;H.c[j+1]=((c>>8)&255)/255;H.c[j+2]=(c&255)/255;H.c[j+3]=t
 return h
}
export function tri(a,b,c){let i=H.n;H.i[i]=a;H.i[i+1]=b;H.i[i+2]=c;H.n+=3}
export function face(a,b,c,d){tri(a,b,c);tri(a,c,d)}
export function poly(points,col,t=0){
 let j=H.p
 for(let p of points)vert(p[0],p[1],p[2],col,t)
 for(let i=j+2;i<H.p;i++)tri(j,i-1,i)
}
let circles={}
export function ring(n){return circles[n]||=Array.from({length:n},(_,k)=>[cos(TAU*k/n),sin(TAU*k/n)])}
function strip(start,n){for(let k=0;k<n;k++){let a=start+k,b=start+(k+1)%n;face(a,b,b+n,a+n)}}
export function shape(rows,c,n=12,t=0,fn=null,cap=true){
 const cs=ring(n),j=H.p
 for(let r=0;r<rows.length;r++){
  const row=rows[r],ry=row[0],rx=row[1],rz=row[2]??rx,x=row[3]||0,z=row[4]||0,col=row[5]??c
  for(let k=0;k<n;k++){
   let [co,si]=cs[k]
   if(fn)fn(x+rx*co,ry,z+rz*si,col,t,k,r,co,si)
   else vert(x+rx*co,ry,z+rz*si,col,t)
  }
  if(r)strip(H.p-2*n,n)
 }
 if(cap)for(let k=1;k<n-1;k++){let p=H.p-n;tri(j,j+k,j+k+1);tri(p,p+k,p+k+1)}
}
export function ell(x,y,z,a,b,d,c,t=0,n=10,l=6){
 let cs=ring(n)
 for(let k=0;k<=l;k++){
  let v=k*PI/l,rad=sin(v),h=y-b*cos(v)
  for(let j=0;j<n;j++)vert(x+cs[j][0]*a*rad,h,z+cs[j][1]*d*rad,c,t)
  if(k)strip(H.p-2*n,n)
 }
}
export function rod(a,b,u,v,c,t=0,n=7){
 let x=b[0]-a[0],y=b[1]-a[1],z=b[2]-a[2]
 let w=1/sqrt(x*x+y*y+z*z+1e-24)
 x*=w;y*=w;z*=w
 let l=abs(y)<.94?[z,0,-x]:[y,-x,0],h=1/sqrt(l[0]**2+l[1]**2+l[2]**2+1e-20)
 let X=l[0]*h,Y=l[1]*h,Z=l[2]*h,U=y*Z-z*Y,V=z*X-x*Z,W=x*Y-y*X
 const cs=ring(n)
 for(let j=0;j<2;j++){
  let p=j?b:a,r=j?v:u
  for(let k=0;k<n;k++){let co=r*cs[k][0],si=r*cs[k][1];vert(p[0]+co*X+si*U,p[1]+co*Y+si*V,p[2]+co*Z+si*W,c,t)}
 }
 strip(H.p-2*n,n)
}
export function line(points,r,c,t=1,n=5){for(let i=1;i<points.length;i++)rod(points[i-1],points[i],r,r,c,t,n)}
export function box(x,y,z,w,h,d,c,t=0){
 const j=H.p
 for(let b of [-1,1])for(let a of [[-1,-1],[1,-1],[1,1],[-1,1]])vert(x+a[0]*w*.5,y+a[1]*h*.5,z+b*d*.5,c,t)
 face(j,j+1,j+2,j+3);face(j+4,j+5,j+6,j+7);strip(j,4)
}
export function hull(rows,c,t=0){
 for(let j=0;j<rows.length;j++){
  const [y,w,back,front,k=.05,col=c]=rows[j]
  for(let [a,b] of [[-w+k,back],[w-k,back],[w,back+k],[w,front-k],[w-k,front],[-w+k,front],[-w,front-k],[-w,back+k]])vert(a,y,b,col,t)
  if(j)strip(H.p-16,8)
 }
 for(let k=1;k<=6;k++)tri(H.p-8,H.p-8+k,H.p-7+k)
}
