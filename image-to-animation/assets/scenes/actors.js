import {PI,TAU,cos,sin,abs,max,min,smo,mix,sqrt,tint,rand,pose,pop,shape,box,rod,line,ell,poly,hull,vert,face} from './stage.js'
const dark=0x30202a,skin=0xf4bc91,hair=0x271e29,scarf=0xb54120
export function silk(t,length,height,side=-1){
 const v=(u,h)=>{
  const wind=.7+.3*sin(2.64*t+.48)
  return [side*length*u*(.91+.05*sin(t*2.8+u*4)),height*(h*(1+.12*cos(u*11-4.33*t))+.68*u*sin(6.92*u-t*4.18)+(.64*wind-.56)*u+u*u*(wind-.97)*3),height*(.47*sin(8*u-4.9*t)*u+.45*h*cos(4*u-2.66*t))]
 }
 let pre
 for(let i=0;i<=44;i++){
  const u=i/44;let a
  for(let j=0;j<=8;j++){
   const c=j===0||j===8?0x6d201b:j===7?0xe97439:j===2?0xd65727:scarf
   let w=vert(...v(u,j/8-.5),tint(c,.879+.091*sin(u*7-t*3)),length>10?8:4)
   if(!j)a=w
  }
  if(i)for(let j=0;j<8;j++)face(pre+j,pre+j+1,a+j+1,a+j)
  pre=a
 }
 for(let j=0;j<11;j++){
  let h=j*.1-.5
  let p=v(1,h),b=v(1.077+.017*sin(j),h)
  b[1]+=height*.07*sin(j+8*t)
  rod(p,b,height*.018,height*.011,j%2?0x8f291b:0xc34325,4)
 }
}
function head(g,st,t,lift){
 const brown=g?0x352325:hair
 shape([[-.125,.035,.046,0,.047],[-.104,.061,.078,0,.035],[-.067,.085,.102,0,.018],[.011,.099,.104,0,.008],[.089,.082,.081],[.117,.065,.063]],skin,20)
 shape([[-.1,.098,.094,0,-.047],[-.047,.119,.119,0,-.025],[.024,.125,.125,0,-.007],[.092,.107,.113],[.124,.079,.079],[.147,.029,.039]],brown,24,0,(x,y,z,c,m,j,i,co,si)=>{
  let a=min(1,max(0,(si+.13)*1.63));vert(x,y+max(0,.147-i*.062)*a,z,tint(c,1+.1*cos(j*4)),m)
 })
 for(let s of [-1,1]){
  ell(s*.097,-.041,.005,.018,.024,.015,skin)
  rod([s*.022,-.017,.117],[s*.063,-.015,.093],.004,.003,dark,1)
  ell(s*.041,-.025,.112,.007,.011,.004,dark,1)
  rod([s*.022,.001,.112],[s*.056,.004,.102],.003,.002,dark,1)
  rod([s*.084,.062,.052],[s*.096,-.049,.044],.026,.003,brown)
 }
 rod([0,-.028,.111],[0,-.047,.128],.007,.008,skin)
 rod([-.016,-.077,.114],[.014,-.078,.113],.002,.002,0x9b4933)
 if(g){
  ell(0,-.051,-.132,.087,.074,.086,brown)
  for(let j=0;j<6;j++){
   let x=.1-j*.004
   line([[x,.061,.044],[x+.006,-.012,.052],[x+.013,-.082,.036+.012*sin(j*3+t*5)],[x,-.11,.024+.014*sin(j*2+t*4)]],.0018,brown)
  }
 }else{
  for(let i=0;i<24;i++){
   let a=i*TAU/24,b=rand(i+.231)
   let y=.044+.111*b
   rod([.072*cos(a),.07,.086*sin(a)],[.154*cos(a)+.014*sin(6*t+i),y-.042,.149*sin(a)],.044,.0018,tint(brown,.89+.28*b),0,6)
  }
 }
}
function make(t,st,g,x,D,y,yaw,travel,speed,size){
 const coat=g?0xffdfac:st?0xe7dae1:0x39526a,pants=g?0x975439:st?0x453a42:0x634436
 const stride=.586,cycle=travel/(2*stride)+.042,phase=TAU*cycle,wave=sin(phase)*speed
 const bob=-.022*cos(phase*2)*speed+.006*sin(3.32*t),hip=.889+bob
 const lift=st?smo((t-1)/1.36):smo((t-2.08)/1.77)
 const adjust=st?smo((t-1.12)/.62)*(1-smo((t-5.85)/1.021)):g?1:0
 pose(x,y,-D,yaw,0,0,size)
 for(let s of [-1,1]){
  let u=(cycle+(s===1?.5:0))%1,a=max(0,2*u-1),w=sin(a*PI)
  const z=stride*(.5-2*u+2*smo(a))*speed+(1-speed)*.10*s
  const foot=[s*.084,.077+.113*w*speed,z],root=[s*.084,hip,-.034*cos(phase)*speed*s]
  let dz=foot[2]-root[2],h=hip-foot[1],l=sqrt(h*h+dz*dz),b=sqrt(max(.001,.414**2-l*l*.25))
  const knee=[s*.093,(hip+foot[1])*.5+b*dz/l,(z+root[2])*.5+b*h/l]
  rod(root,knee,.095,.074,pants);rod(knee,foot,.075,.06,pants);ell(...knee,.074,.082,.078,pants)
  pose(...foot,0,w*.27*speed)
  shape([[-.077,.056,.129,0,.042],[-.057,.057,.13,0,.042],[-.024,.055,.117,0,.038],[.016,.049,.059]],0x402e2a,12)
  pop()
 }
 pose(.023*wave,hip,0,-.126*cos(phase)*speed+.064*sin(t*2.1)*(1-speed),.022+.036*speed+.04*adjust,.018*wave)
 let lo=g?-.311:st?.039:-.087
 shape([[lo,g?.234:.191,g?.25:.144,0,g?-.018:0],[lo+.07,g?.231: .193,g?.223:.143],[.141,.164,.13],[.319,.179,.137],[.447,.211,.123],[.508,.19,.091],[.552,.095,.087]],coat,24,st?6:0,(x,y,z,col,m,j,i,co,si)=>{
  const a=g?1-smo((y-lo)/.454):0
  vert(x,y+a*.01*sin(j),z+.007*sin(j*2.3)+a*(.029*sin(t*4)-.074*wave*co),tint(col,1+.035*sin(j*2.36)),m)
 })
 shape([[.542,.063,.062],[.631,.057,.062]],skin,12)
 shape([[.495,.112,.119],[.557,.092,.083],[.579,.101,.097]],g?scarf:tint(coat,.86),16)
 if(st){
   line([[-.187,.437,-.081],[-.098,.416,-.119],[.016,.409,-.134],[.111,.419,-.118],[.169,.425,-.096]],.002,0xa093a7)
   line([[0,.406,-.136],[.004,.326,-.139],[.011,.204,-.137],[.003,.138,-.131]],.002,0xb3a2ac)
   for(let s of [-1,1])line([[s*.158,.068,-.083],[s*.122,.147,-.094],[s*.149,.236,-.078]],.004,0xa59bac)
   shape([[-.013,.184,.14],[.046,.186,.144]],0x402e2b,16);box(0,.027,.145,.056,.04,.02,0x98806a)}
 if(g){
  shape([[.502,.133,.124],[.562,.126,.136],[.605,.116,.133]],scarf,22)
  pose(.006,.562,-.048,-yaw)
  silk(t,.87,.138,1)
  pop()
 }
 let turn=st?-.73+.584*lift-.25*smo((t-6.3)/1.39):g?-.134:-.226
 pose(0,.702+.005*sin(t*2),.031,turn,(st?.197:g?.155:.067)-(g?.578:st?.31:.206)*lift,.052*sin(t*2.88))
 head(g,st,t,lift)
 pop()
 const bx=st?.132:.139,bz=-.139-.019*cos(phase-.57)*speed
 line([[bx,-.015,bz],[.116,.167,-.165],[.068,.34,-.156],[-.021,.48,-.145],[-.061,.519,-.121],[-.106,.541,-.089],[-.125,.548,-.021],[-.126,.522,.083],[-.067,.321,.141],[.101,.162,.132],[bx,-.015,bz]],st?.018:.014,0x5c3927,0)
 pose(bx,-.053+.028*adjust+.018*wave,bz,.39,.089*wave,-.091*wave)
 const leather=st?0x937750:g?0x925133:0xc59357
 shape([[-.137,.121,.047],[-.114,.157,.061],[.063,.152,.057],[.127,.143,.051]],leather,16)
 for(let s of [-1,1]){
  line([[.125*s,.124,-.076],[.128*s,.021,-.078],[.127*s,-.035,-.077]],.003,0xb3814b)
  rod([s*.106,-.045,-.069],[s*.106,-.105,-.053],.006,.006,0x583324)
 }
 box(0,-.018,-.092,.036,.042,.008,0x492722)
 box(0,.034,-.06,.283,.139,.03,tint(leather,1.07))
 line([[-.137,.109,-.078],[-.136,-.033,-.078],[.136,-.033,-.078],[.136,.11,-.078]],.005,0x482827)
 box(0,-.025,-.086,.026,.051,.01,0xd4994a)
 pop()
 for(let s of [-1,1]){
  let lift=s>0?(st?adjust*.52:0):g?1:0
  let root=[s*.187,.46,.006],a=cos(phase-.21)*speed*s
  let elbow=[s*(.224+.028*lift),.184+.054*lift,.042-.122*a+.136*lift]
  let hand=[s*(.217-.094*lift),-.087+.57*lift,.048-.19*a+.123*lift]
  let cl=st?skin:coat
  let cuff=root.map((q,j)=>mix(q,elbow[j],st?.746:1))
  rod(root,cuff,.085,st?.069:.074,coat,st?6:0,14)
  ell(...root,.089,.08,.091,coat,st?6:0)
  if(st){
    rod(root.map((a,j)=>mix(a,elbow[j],.64)),elbow,.045,.044,skin)
    rod(root.map((a,j)=>mix(a,elbow[j],.702)),cuff,.071,.071,0xb7aab0,6,14)
    line([[s*.135,.502,-.077],[s*.191,.462,-.079],[s*.218,.40,-.061]],.0028,0x918497)
   }
  ell(...elbow,st?.048:.071,st?.051:.066,st?.05:.074,cl)
  rod(elbow,hand,st?.046:.073,st?.029:.05,cl)
  ell(...hand,.037,.056,.036,skin)
 }
 pop();pop()
}
export const deck=x=>445+.00025*(x-817)**2
export function actors(t,autumn){
 if(!autumn){
  const d=12.24-.46*smo((t-6.55)/.917)
  make(t,true,false,1.54+.275*smo((t-6.55)/.917),d,1.98-1.15,2.441-.51*smo((t-5.845)/1.82),.56*smo((t-6.55)/.917),.8*sin(PI*smo((t-6.55)/.917)),1)
 }else{
  for(let g of [true,false]){
   const end=g?3.75:4.16,v=g?.993:1.084,k=max(0,min(1,(t-end+.92)/.92)),a=min(t,end-.92)+.92*(k-.5*k*k)
   const d=19.65+(g?0:.29),m=v*a,size=g?.934:1
   let x=(g?718:564)+m*1480/d
   make(t,false,g,(x-836)*d/1480,d,(260-deck(x))*d/1480,1.53,m/size,1-k,size)
  }
 }
}
