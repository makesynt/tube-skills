import {PI,TAU,cos,sin,smo,abs,max,min,mix,sqrt,tint,rand,pose,pop,shape,box,rod,line,ell,poly,hull,vert,face,tri} from './stage.js'
const reds=[0xbb2c19,0xe54521,0xf57529,0xb7291d,0xed5126]
export function maple(col,vein=true){
 // The two halves of each lobe catch the sun at different angles.
 for(let i=-3;i<=3;i++){
  const a=i*.688,len=[1,.842,.615,.392][abs(i)],wid=[.142,.158,.141,.102][abs(i)]
  const pt=(u,v)=>[sin(a)*u*len+cos(a)*v*wid,cos(a)*u*len-sin(a)*v*wid,.066*u*u-.073*abs(v)+.028*sin(i*3)*u]
  for(let s of [-1,1]){
   let last=pt(0,0)
   for(let j=1;j<=14;j++){
    let u=j/14,k=(sin(u*PI)**1.19)*(1.28-.62*u)*(j%2?1.04:.731)
    let end=pt(u,k*s),c=tint(col,(s>0?.91:1.022)*(.87+.31*u))
    poly([pt(u-1/14,0),last,end,pt(u,0)],c,4)
    last=end
   }
  }
  if(vein){
   rod([0,0,.009],pt(.77,0),.011,.003,0xffae5e,4,4)
   for(let j of [-1,1])rod(pt(.28,0),pt(.55,j*.78),.005,.002,0xe98139,4,4)
  }
 }
 rod([0,0,0],[.126,-.57,-.025],.018,.009,0x94411c,4,5)
}
const land=8.51
export function falling(t){
 let a=smo((t-5.97)/(land-5.97)),u=max(0,t-land)
 return [mix(938,1022,a)+sin(a*PI)*(111*sin(a*6.12)+39)+u*28,mix(153,759,a)-sin(a*12.57)*18+u*6,14.6+(1-a)*.6]
}
function fish(t,i){
 const a=t-8.5
 const x=(i?1218:1348)-a*(i?114:106),b=(i?817:800)-a*(i?19:-9)+8*sin(2.75*t+i),d=7300/(b-260)
 const size=i?.56:.458,col=i?0xffedbe:0xe8cb89
 pose((x-836)*d/1480,-7300/1480-.085,-d,i?-1.67:-1.24,0,0,size)
 const p=(u,l,r)=>[(.169*u*u+.086*u*u*u)*sin(t*6.89-6*u+i)+l,r,.58-1.35*u]
 let prev
 for(let j=0;j<=32;j++){
  let u=j/32,rad= .151*Math.pow(max(.01,sin(PI*Math.pow(u,.71))),.68)*(1.1-.56*u),first
  for(let k=0;k<20;k++){
   let phi=TAU*k/20
   let c=sin(15*u+cos(phi)*2+i)+sin(27*u-phi)>.28?0xde4a1c:col
   let v=vert(...p(u,rad*cos(phi),rad*.68*sin(phi)),tint(c,.84+.15*sin(phi)),5)
   if(!k)first=v
  }
  if(j)for(let k=0;k<20;k++){let n=(k+1)%20;face(prev+k,prev+n,first+n,first+k)}
  prev=first
 }
 for(let j=0;j<12;j++){
  let q=.182+j*.041
  rod(p(q,0,.093-j*.005),p(q+.086,-.013,.112-j*.004),.009,.004,0xefe3bd,5,4)
 }
 for(let s of [-1,1]){
  ell(...p(.092,.079*s,.065),.024,.019,.032,0x271a28,5,8,5)
  poly([p(.26,.114*s,0),p(.28,.199*s,.026),p(.4,.216*s,.05*sin(6*t)),p(.47,.12*s,0)],col,5)
  poly([p(.866,0,0),p(1.01,.097*s,0),p(1.161,.163*s,.038),p(1.081,0,0)],col,5)
 }
 pop()
}
export function foliage(t){
 fish(t,0);fish(t,1)
 let [x,y,d]=falling(t),a=smo((t-8.29)/.245),s=.253+.109*(1-a)
 if(t>5.8){
  pose((x-836)*d/1480,(260-y)*d/1480,-d,(1-a)*.94*sin(t*7)+a*(t-8.51)*.67,mix(.18+.79*sin(t*6.5),-1.145+.046*cos(11*t),a),mix(-.58+1.5*sin(t*4.52),.41,a),s)
  maple(0xf34820)
  pop()
 }
 for(let j=0;j<14;j++){
  const f=rand(j+12.41),r=rand(6363.22+j)
  let u=(t*.192+rand(23.8+j))%1
  const d=8+12*r,x=34+f*1103+u*528+88*cos(10*u+j),y=-80+791*u+35*cos(14*u+f*4)
  if(t>6.05&&abs(x-992)<310)continue
  if(y>689)continue
  pose((x-836)*d/1480,(260-y)*d/1480,-d,sin(t*4.723+j),.19+1.53*cos(2.4*t+j),u*9+j*4,.068+.058*f)
  maple(reds[j%5],false)
  pop()
 }
 if(t<2.42){
  // Nearest branch sits several metres ahead of the camera. The dolly travels underneath.
  let d=3.8
  for(let j=0;j<19;j++){
   let x=-85+j*55,y=58+70*sin(x*.0047)+rand(j+.72)*97
   let anchor=[(x-836)*d/1480,(260-y)*d/1480,-d]
   let root=[(x-874)*d/1480,(260-y+88)*d/1480,-d]
   rod(root,anchor,.006,.003,0x70231b,4)
   pose(...anchor,.41*sin(t*3.72+j),.39*cos(t*4.72+j),PI+.78*cos(j*1.7+t*3.57),.154+.125*rand(j+82))
   maple(reds[j%5])
   pop()
  }
 }
}
export function blossoms(t){
 // Small group of four-petalled hydrangea heads
 if(t>2.33&&t<6.31)return
 for(let j=0;j<4;j++){
  let x=-36+j*88,y=706+47*sin(j*2.59)+39*j,d=3.73+.21*sin(j*3.69)
  const pos=[(x-836)*d/1350,1.98+(505-y)*d/1350,-d]
  let bend=.01*sin(t*3.11+j)+.058*smo((t-6.3)/1.42)*sin(7*t)
  pose(...pos,0,0,bend)
  rod([.021,-.58,0],[bend,.03,.02],.009,.005,0x363f2e)
  pose(bend,0,0,.05*sin(t+j))
  ell(0,0,0,.19,.157,.186,0x514765)
  for(let k=0;k<75;k++){
   const a=2.4*k,b=(k+1)/76,v=sqrt(1-b*b),q=.043+.023*rand(k+.46)
   let c=tint([0x9481c1,0x896bb2,0xc496ca,0x9d90d7][k%4],.76+v*sin(a)*.23)
   pose(.18*v*cos(a),.156*v*sin(a),.169*b,v*cos(a),-.88*v*sin(a),k,q)
   for(let h=0;h<4;h++){
    pose(0,0,0,0,0,h*1.571)
    poly([[0,0,0],[-.41,.56,.062],[-.23,.86,.205],[.238,.787,.253],[.376,.42,.114]],tint(c,1+.064*sin(h+k)),4)
    pop()
   }
   ell(0,0,.082,.109,.11,.1,0xffdead,4,5,3)
   pop()
  }
  pop();pop()
 }
}
