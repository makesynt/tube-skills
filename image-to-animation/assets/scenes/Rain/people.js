import {sin,cos,PI,TAU,floor,sqrt,abs,max,min,mix,rand,smo,tint,box,ell,line,poly,pop,pose,shape,vert,rod,face,tri} from './stage.js'
const ink=0x241d26,skin=0xf1bd97,boot=0x291f26,denim=0x323344,brass=0xe3b363
const raincoats=[0x3c4554,0x46556b,0x273144,0x705872,0x837c83,0x253347,0x8287a0,0x3b4351,0x37425c,0x243445,0x554c51,0xc3aa8e,0xbd939a,0xbba7a1,0x986976,0x948597,0x667188,0x3d6470]
const fabrics=[0x283451,0x3c5576,0x3a3949,0x343854,0x29304b,0xa1a3b9,0xacaeb9,0x8089a2,0x93a3b9,0x575872,0x4c6881,0x82526b,0xbfb8bf,0x496880,0x9babc7]
const hairtone=[0x261e27,0x342736,0x2f2430,0x171a28,0x322627,0x55423b]
function canopy(t,id,main,detail,c){
 const R=main?.559:.446+.078*rand(340+id), H=main?.23:.185+.069*rand(id+.97)
 const nr=main?8:detail?8:7,np=main?8:detail?3:2,n=nr*np
 let rim=tint(c,.66)
 const point=(k,a)=>{
  let rad=R*a*(1-.029*sin(PI*(k%np)/np)*a)
  return [cos(TAU*k/n)*rad,H*(1-.54*a*a-.46*a**4)+(.027*sin(PI*(k%np)/np))*a**4,sin(TAU*k/n)*rad]
 }
 let p=null
 for(let a of (main?[0,.18,.33,.47,.61,.73,.84,.92,.978,1]:[0,.5,.81,1])){
  let first
  for(let k=0;k<n;k++){
   const v=point(k,a),val=1.01+.045*cos(k*TAU/n-.44)-.093*a+.035*sin(k%np/np*PI)
   let j=vert(...v,tint(c,val),main?4:0)
   if(!k)first=j
  }
  if(p!==null)for(let k=0;k<n;k++){let h=(k+1)%n;face(p+k,p+h,first+h,first+k)}
  p=first
 }
 for(let k=0;k<nr;k++){
  const j=k*np,tip=point(j,1)
  if(main||detail){
   let pts=[0,.31,.59,.78,.91,1].map(a=>{let [x,y,z]=point(j,a);return [x,y+.001,z]})
   line(pts,main?.00165:.00195,main?0x99682b:rim,1,4)
   rod([0,-.095,0],point(j,.76),.003,.0018,0x594645,1,4)
   if(main)ell(...tip,.005,.009,.005,0x734722,0,6,4)
  }
 }
 if(main||detail){
  let v0=point(0,1)
  for(let k=1;k<=n;k++){
   let v=point(k,1)
   rod(v0,v,main?.0028:.0025,main?.0028:.0025,main?0xa56616:rim,1,4)
   v0=v
  }
  rod([0,H-.01,0],[0,H+.037,0],.009,.005,0x312c2b)
 }
 if(main){
  for(let k=0;k<316;k++){
   let a=sqrt(rand(k+592))+(k%4===1?.085*sin(t*4.3+k):0);a=min(.995,max(.04,a));let ang=rand(k+128.83)*TAU,idx=ang*n/TAU
   let p=point(idx,a),b=rand(3700+k),h=.0015+b**3*.0039*(.78+.22*sin(k*21.4+t*7.4))
   ell(p[0],p[1]+.002,p[2],h,h*1.1,h,b>.65?0xfff9c2:0xffdf71,1,4,3)
  }
  for(let k=0;k<19;k++){
   let v=point(k*n/19,1),u=(t*(1.5+rand(k)*1.6)+rand(k*4.7))%1
   ell(v[0],v[1]-.003-u**4*.12,v[2],.0027,.0037+u*.006,.003,0xffedb3,1,5,3)
  }
 }
}
function lock(pts,width,colour){
 let prev=pts[0],r=width
 for(let j=1;j<=18;j++){
  let v=j/18,h=1-v,s=pts[0].map((_,k)=>h**3*pts[0][k]+3*h*h*v*pts[1][k]+3*h*v*v*pts[2][k]+v**3*pts[3][k])
  let r2=width*(1-.976*v*v)
  rod(prev,s,r,r2,colour,1,5);prev=s;r=r2
 }
}
function faceHair(main,detail,girl,hair,p,t,id){
 if(main){
  for(let j=-14;j<=14;j++){
   let a=j/15,x=abs(a)
   lock([[.061*a,.121,-.063+x*.027],[.165*a,.071,-.144+x*x*.094],[.116*a,-.017,-.149+x*x*.054],[.03*a,-.051,-.119]],j%3?.0014:.0028,j%4===0?0x674039:j%2?0x402628:0x291b26)
  }
 }
 let k=main?32:detail?20:12
 // Neck, jaw, cheeks, hair crown
 shape([[-.132,.034,.041,0,.050],[-.113,.060,.068,0,.036],[-.089,.075,.083,0,.028],[-.051,.094,.103,0,.012],[.029,.102,.105],[.093,.086,.085],[.127,.049,.056]],skin,k)
 if(true){
  for(let s of [-1,1]){
   ell(s*.093,-.043,.01,.019,.026,.015,0xe2ad91,0,7,5)
   rod([s*.021,-.017,.121],[s*.060,-.016,.105],.004,.003,0x46333a,1,5)
   ell(s*.038,-.024,.119,.0064,.009,.0039,ink,1,6,4)
   rod([s*.022,.000,.116],[s*.062,.004,.097],.0028,.0027,hair,1,4)
  }
  rod([0,-.028,.106],[0,-.055,.126],.008,.01,skin)
  line([[-.018,-.083,.105],[.003,-.084,.110],[.018,-.082,.105]],.0019,0xa66257)
 }
 const layers=[[-.110,.096,.096,0,-.03],[-.035,.116,.117,0,-.012],[.042,.119,.119,0,-.005],[.099,.10,.102],[.136,.065,.06],[.147,.022,.021]]
 shape(layers,hair,k,0,(x,y,z,col,m,j,i,co,si)=>{
   let a=max(0,si+.17)
   if(i<3)y+=(i===0?.149:i===1?.095:.018)*min(1,a*1.65)
   if(i===0)y+=.01*sin(j*2.39)+(!girl&&id%3===1?.04:0)
   vert(x,y,z,tint(col,1+.075*cos(j*3.13)),0)
 })
 if(detail||main){
   for(let s of [-1,1]){
    rod([s*.081,.078,.037],[s*.107,-.009,.048],.03,.018,hair)
    rod([s*.107,-.009,.048],[s*.092,girl?-.088:-.040,.041],.018,.002,hair)
   }
 }
 if(detail){
    for(let j=-6;j<=6;j++){
      let x=j/7
      const a=[.097*x,.084,.072-.028*x*x],b=[.100*x-.021,.018+.018*sin(j*5),.112-.031*x*x],k=[.109*x-.019,.008+.022*cos(j*4),.123-.050*x*x]
      rod(a,b,.026,.011,hair,0,7)
      rod(b,k,.013,.0009,hair,0,6)
    }
   }
 if(id===1||(!girl&&detail&&id%5===0)){
  for(const s of [-1,1]){
   let rim=[[.007*s,-.010,.133],[.071*s,-.008,.106],[.069*s,-.042,.106],[.056*s,-.05,.118],[.023*s,-.05,.133],[.008*s,-.04,.133]]
   poly(rim,0x354057,3)
   line(rim.concat([rim[0]]),.0035,0x1e1a29)
   line([rim[1],[s*.104,-.009,.046],[s*.113,-.013,-.002]],.004,0x212133)
   line([[s*.027,-.042,.133],[s*.045,-.016,.120]],.002,0xa39a8e)
   if(id===1){
    ell(.107*s,-.029,.001,.027,.057,.049,0x1e1e2b,0,17,12)
    ell(.127*s,-.029,.001,.016,.049,.043,0x414457,2,17,12)
    ell(.135*s,-.029,.001,.011,.037,.033,0x27283a,0,14,9)
    line([[s*.127,.003,0],[s*.121,.075,.001],[s*.084,.134,.002],[s*.052,.151,.002],[0,.156,.001]],.011,0x181927,0,9)
   }
  }
  rod([-.013,-.019,.129],[.013,-.019,.129],.004,.004,ink)
 }
 if(girl){
  const wind=main?.10*sin(t*2.47)+.05*cos(t*4.18):.024*sin(p+t)
  pose(0,-.044,-.101,.09*sin(p-.77),.238+.155*sin(p+2.14)+.064*sin(t*5.1),.241+.183*cos(p-.92)+wind)
  if(main||detail)ell(0,0,-.012,.044,.034,.037,0x56312a,0,10)
  if(main){
   const sway=.016*sin(p-1.35)+.014*sin(t*3.58)
   shape([[.01,.026,.026],[-.038,.039,.034,0,-.023],[-.089,.055,.043,.008,-.048],[-.157,.043,.038,.037+sway*.32,-.047],[-.216,.031,.02,.052+sway,-.059],[-.245,.006,.005,.078+sway*1.6,-.082]],hair,20)
   for(let j=-14;j<=14;j++){
    const x=j/15,h=.021*cos(j*7.8)+.008*sin(t*4+j),d=.047*x+sway*1.51+.009*sin(t*5.84+j*.67)
    const colour=j%7===0?0x704236:j%5===0?0x543133:j%2===0?0x311b24:0x43242b
    lock([[.027*x,-.012,-.035],[.078*x-.027,-.121,-.115+.026*x*x],[.021+sway*.45+.057*x,-.168,-.084+.016*x*x],[.092+d,-.256+h,-.081+.032*x*x]],.0038,colour)
    if(j%4===0)lock([[.026*x,-.039,-.064],[.08*x,-.096,-.118],[.046+d,-.269,-.109],[.136+d,-.212+h,-.076]],.00125,colour)
   }
  }else if(detail)ell(.008,-.092,-.044,.052,.111,.043,hair)
  else ell(0,-.08,.025,.093,.122,.054,hair,0,7,4)
  pop()
 }
}
function shoe(s,v,hi,main,base,pitch,detail){
 let [x,y,z]=v
 pose(x,y,z,0,pitch)
 if(main||detail){
  const c=main?0x30212a:boot
  const tip=main?.164:.19
  shape([[-.086,.047,.116,0,tip-.117],[-.067,.052,.123,0,tip-.119],[-.051,.05,.121,0,tip-.117],[-.019,.045,.088,0,.019],[.003,.043,.055,0,-.005],[.033,.042,.048,0,-.001]],c,main?22:8,0)
  shape([[-.085,.046,.108,0,tip-.109],[-.075,.051,.122,0,tip-.12]],0x151521,10,0)
  if(main){
   box(0,-.077,-.041,.074,.018,.062,0x211b22)
   line([[-.042,-.026,.012],[0,-.022,.080],[.04,-.027,.013]],.004,0x724e40)
   rod([-.027,-.028,-.068],[.032,-.029,-.068],.003,.002,0xab7260)
   shape([[.022,.044,.053],[.046,.046,.052]],0x251d25,12)
   line([[-.044,.042,-.021],[-.031,.042,-.038],[0,.042,-.053],[.032,.042,-.038],[.044,.042,-.021]],.002,0x785747)
   line([[0,-.052,-.063],[0,.021,-.056]],.002,0x493338)
  }
 }else ell(0,-.046,.045,.053,.045,.123,0x1b1922,0,7,4)
 pop()
}
export const drops=[]
function walker(t,id,x,d,angle,size,dist,gait,phase,config={}){
 const main=id===0,det=main||id<14||id%4===1
 let seed=rand(id+.24),girl=config.girl??(id%7>=4),c=config.color??raincoats[(floor(rand(112+id)*8)+(girl?10:0))],pants=girl?denim:[0x222333,0x353746,0x343b47,0x504b4a][id%4]
 let hair=main?0x362427:hairtone[id%hairtone.length]
 const umbrella=config.umbrella??(id%10!==7),uc=main?0xffbf11:(config.uc||fabrics[floor(rand(id+.724)*fabrics.length)])
 const step=(main?.568:.547+.049*seed)*size
 let u=dist/(2*step)+phase,p=TAU*u,sw=sin(p),bob=cos(p*2-.32)*-.018*gait,dx=.023*sw*gait+.005*sin(t*1.2+id)
 let hip=.883+bob+.005*cos(t*2+id)*(1-gait),turn=.116*cos(p)*gait
 const ss=sin(angle),cc=cos(angle)
 pose(x,0,-d,angle,0,0,size)
 // Foot planted for the first half-cycle. Inverse kinematics for knee and ankle.
 for(let s of [-1,1]){
  let h=(u+(s===1?.5:0))%1,A=max(0,h*2-1),w=sin(A*PI),l=step/size
  let za=(.5-2*h+2*smo(A))*l*gait+.039*s*(1-gait)
  // The centre of rotation travels from heel to forefoot during stance.
  const plant=-.145*(1-smo(h/.113))+.25*smo((h-.365)/.135)
  const flex=.25+.224*sin(PI*smo(A/.49))-.395*smo((A-.24)/.60)
  const pitch=gait*(h<.5?plant:flex)
  const pivot=pitch<0?-.072:(main?.163:.189)
  const elevation=.086*cos(pitch)+pivot*sin(pitch)
  za+=pivot*(1-cos(pitch))+.086*sin(pitch)
  const ankle=[s*(girl?.061:.091)+w*.013*sw,elevation+.071*w*gait,za]
  let root=[s*(girl?.076:.085)+dx,hip,-s*turn*.3],vy=root[1]-ankle[1],vz=ankle[2]-root[2]
  let leg=sqrt(vy*vy+vz*vz),m=sqrt(max(.001,.409**2-.25*leg*leg))
  let knee=[(root[0]+ankle[0])*.5,(hip+ankle[1])*.5+vz/leg*m,(root[2]+za)*.5+vy/leg*m]
  let cloth=girl?skin:pants
  if(girl){
   const H=.353+bob
   let fraction=max(.0,min(.91,(H-ankle[1])/(knee[1]-ankle[1])))
   let down=ankle.map((a,j)=>mix(a,knee[j],fraction))
   let calf=ankle.map((a,j)=>mix(a,down[j],.68))
   rod(down,calf,.048,.049,cloth,0,det?11:6)
   rod(calf,ankle,.049,.032,cloth,0,det?11:6)
  }else{
   rod(root,knee,.097,.076,pants);rod(knee,ankle,.077,.063,pants)
   if(det){ell(...knee,.076,.078,.075,pants,0,8,5);rod(ankle,[ankle[0],ankle[1]+.068,za],.075,.068,pants)}
  }
  shoe(s,ankle,hip,main,boot,pitch,det)
  if(h<.29&&gait>.35&&d<18){
   const X=ankle[0]*size,Z=ankle[2]*size
   drops.push([x+cc*X+ss*Z,d+ss*X-cc*Z,h/.29,main?1:.48])
  }
 }
 if(girl){
  let hem=main?.315:.301+.019*seed
  let rows=[[hem,.218,.334,0,.039],[hem+.088,.218,.298,0,.035],[.666,.19,.225,0,.014],[.82,.174,.141],[1.02,.122,.115]]
  // Keep the dress inside the open coat, tapering only the hidden panels.
  if(main)rows.splice(2,3,[.448,.202,.260,0,.024],[.495,.164,.222,0,.012],[.543,.130,.175],[.679,.124,.133],[.826,.121,.108],[1.02,.109,.093])
  shape(rows,pants,main?48:det?21:11,0,(x,y,z,col,mo,j,i,co,si)=>{
   let a=main?1-smo((y-hem)/.304):(1-i/4),flap=cos(p+.1)*co*gait,pleat=(main?.010*a:.014)*sin(j*2.46+sin(t*3+j*.4)*.57)
   vert(x+dx+(main?.051+.030*sin(2.75*t+.73):.02)*a*a+.010*sin(t*4)*a+co*pleat,y+bob+a*(.012*sin(j*.91)+.017*flap),z-si*.014+flap*a*-.110-a*.018+pleat*si,tint(col,.93+.09*cos(j*1.35)),mo)
  },true)
 }
 // Shoulders and coat move in opposition to the pelvis.
 pose(dx,hip,.0,-turn,.028+.024*gait,-.033*sw*gait)
 const wa=girl?.152:.175,wd=girl?.194:.21,lo=girl?-.355:-.096
 let panel=[[lo,wa*1.47,girl?.302:.178,0,girl?-.028:-.012],[lo+.088,wa*1.40,girl?.252:.165,0,-.011],[.018,wa*1.22,.165],[.146,wa,.116],[.308,wa*1.06,.124,0,.012],[.443,wd,.119,0,.012],[.508,wd*.97,.099],[.569,.084,.086]]
 if(main)panel.splice(1,2,[lo+.046,.221,.282,0,-.019],[lo+.10,.21,.248,0,-.009],[lo+.182,.20,.215,0,-.003],[lo+.283,.19,.185],[.018,.185,.165],[.078,.168,.136])
 shape(panel,c,main?48:det?16:8,0,(x,y,z,col,mo,j,i,co,si)=>{
   const a=1-smo((y-lo)/.418),gust=sin(2.75*t-.95*(y-lo))+.39*cos(t*4+.5)
   const flap=a*(-.073+.014*sin(t*4))*cos(p-.28-a*.49)*co*gait
   const phase=j*1.178+.61*sin(j*.26)+a*(.55*cos(p-.42)+.39*gust)
   const fold=main?(.003+.010*a)*sin(phase):.002
   vert(x+(main?.061+.029*gust:.016)*a*a+fold*co,y+a*(.010*cos(j*.52)+.016*gust*co+.009*sin(p+j*.26)),z+flap-a*.028+si*fold,tint(c,1+(main?.056:.032)*cos(phase)),mo)
 })
 if(true){
  shape([[.507,.11,.094],[.59,.090,.089]],tint(c,.83),12)
  rod([0,.548,0],[0,.635,0],.062,.057,skin)
  if(girl){
    shape([[.136,wa+.009,.127],[.182,wa+.011,.128]],tint(c,.77),20)
    box(-.012,.16,-.133,.049,.044,.015,tint(c,.92))
    if(main){
     const seam=tint(c,.62)
     shape([[.542,.137,.102],[.566,.122,.1],[.604,.115,.105]],tint(c,.92),24)
     line([[-.094,.56,-.067],[-.068,.58,-.099],[.063,.58,-.099],[.111,.56,-.063]],.0025,seam)
     for(let s of [-1,1]){
      line([[.081*s,.535,-.086],[.131*s,.522,-.085],[.196*s,.485,-.076],[.216*s,.432,-.073]],.003,seam)
      rod([s*.086,.538,-.064],[s*.179,.515,-.06],.011,.014,tint(c,1.09))
      poly([[s*.087,.536,-.079],[s*.118,.491,-.12],[s*.196,.463,-.104],[s*.217,.501,-.064]],tint(c,.945))
      line([[s*.088,.536,-.079],[s*.118,.491,-.122],[s*.196,.463,-.105],[s*.217,.501,-.064]],.0017,0x855839)
      ell(s*.137,.498,-.116,.009,.007,.004,0x84533a)
      line([[s*.209,.414,-.075],[s*.231,.338,-.072],[s*.238,.265,-.073]],.0015,0xb28a6b)
      ell(.14*s,.53,-.073,.008,.011,.009,0xb98b58)
      line([[s*.139,.405,-.075],[s*.165,.367,-.073],[s*.144,.318,-.079]],.003,tint(c,.9))
     }
     shape([[.292,.18,.146,0,.013],[.40,.19,.123],[.503,.19,.11],[.548,.104,.091]],tint(c,1.026),24)
     line([[-.142,.29,-.083],[-.072,.288,-.125],[0,.287,-.135],[.087,.29,-.121],[.143,.295,-.086]],.0023,seam)
     line([[.012,.148,-.132],[.022,.038,-.173],[.023,-.084,-.198],[.038,-.203,-.245],[.061,-.313,-.316]],.0026,seam)
     for(let k of [-1,1]){rod([.006,.157,-.13],[k*.042,.014,-.183],.014,.013,tint(c,.85));ell(k*.122,.15,-.089,.008,.02,.008,seam)}
    }
  }else{
    poly([[-.093,.521,.1],[.093,.521,.1],[0,.29,.149]],0xf2ece2)
    rod([0,.523,.114],[0,.33,.153],.016,.02,0x56303a)
  }
 }
 if(id===1){
  shape([[.448,.121,.177,0,.031],[.482,.156,.17,0,.022],[.544,.157,.161,0,.026],[.592,.138,.144,0,.015],[.617,.130,.141,0,.007]],0x47323d,28,0,(x,y,z,c,m,j,i,co,si)=>vert(x,y+.018*co+.015*sin(si*2+i*.5),z,tint(c,.93+.09*cos(i*1.9)),0))
  line([[-.066,.53,.158],[-.066,.386,.141],[-.048,.199,.146],[-.061,.092,.137]],.043,0x50303a,0,8)
  line([[.018,.52,-.136],[.145,.48,-.108],[.210,.419,-.068],[.226,.339,-.061]],.003,0x545968)
 }
 pose(0,.699,.019+.014*gait,main?-.16-.179*sin(t*1.34)-.29*sin(t*2.14):id===1?-.203+.041*cos(t*2):sin(id*14+t)*.192,-.083+.032*cos(p*2),.019*sw)
 faceHair(main,det,girl,hair,p,t,id)
 pop()
 let lift=.011*cos(2*p-.89)*gait,handle=[-.165+.014*sw,.343+lift,.205],top=[-.026+(main?.040*sin(t*2.75)+.012*sw:0), (main?.893:.79+seed*.057)+lift, main?-.01:.07]
 let elbowHint=.12
 for(let s of [-1,1]){
  let shoulder=[s*(wd-.012),.447,.016]
  let wave=(s===-1?.19:-.19)*cos(p-.27)*gait
  let elbow=[s*(wd+.048),.196,.018+wave*.71],hand=[s*(wd+.035),-.049+.048*abs(wave),.054+wave]
  if(s===-1&&umbrella){elbow=[-wd-.055,.209,.026];hand=handle}
  if(main&&s===1){elbow=[.224+.012*sw,.196+.014*sw,.034+.054*cos(p)];hand=[.155,.231+.036*sw,.211]}
  let sl=main?.069:.073
  rod(shoulder,elbow,.082,sl,c,0,det?10:6);rod(elbow,hand,sl,.051,c,0,det?10:6)
  if(det){
    ell(...shoulder,.081,.079,.079,c,0,10,6);ell(...elbow,sl,sl,sl,c,0,9,5)
    if(main){
      for(let z of [.23,.50,.84]){
       let a=elbow.map((v,i)=>mix(v,hand[i],z)),b=elbow.map((v,i)=>mix(v,hand[i],z+.07))
       rod(a,b,sl-.016*z,sl-.012*z,tint(c,.91),0,12)
      }
    }
  }
  ell(...hand,.034,.054,.032,skin,0,8,4)
  if(!girl&&s===1&&id%3===1){
   let [x,y,z]=hand
   line([[x,y-.057,z-.067],[x,y,z-.053],[x,y,z+.053],[x,y-.057,z+.067]],.012,boot)
   box(x,y-.189,z,.116,.279,.402,0x241f2c)
   box(x+.062,y-.139,z,.008,.013,.329,0x503b38)
  }
 }
 if(umbrella){
  rod([handle[0]-.026,handle[1]-.084,handle[2]+.03],top,.007,.005,0x4b3e40,2)
  pose(...top,.11+id+.028*sin(t*2.4+id),(main?-.049:.253)+.048*cos(t*2.6+id),main?-.159+.055*sin(t*2-.6)+.029*sin(p-.73):.118*sin(id+1)+.041*sin(p))
  canopy(t,id,main,det,uc);pop()
 }
 if(main||girl&&id%3===0){
  let color=main?0x9f4e2a:0x40323a
  line([[-.128,.548,-.078],[-.07,.418,-.13],[.014,.271,-.14],[.123,.112,-.124],[.205,.018,-.185],[.233,-.044,-.20]],.014,tint(color,.77),0)
  pose(.227+.018*sin(p-.60),-.087+.019*sin(p-.32),-.209+.039*cos(p-.87),.34+.078*cos(p-.65),.135*sw,-.134+.163*cos(p-.87))
  box(0,0,0,.159,.195,.081,color)
  box(0,.04,-.046,.165,.102,.014,tint(color,1.07))
  line([[-.083,.084,-.051],[-.082,-.02,-.055],[.078,-.018,-.055],[.079,.089,-.055]],.003,0x492934)
  box(0,-.019,-.061,.034,.036,.009,brass)
  if(main){
   line([[.079,.077,-.055],[.073,.091,-.055],[-.076,.091,-.055],[-.084,.077,-.054],[-.083,-.083,-.044],[-.07,-.098,-.044],[.077,-.096,-.044],[.079,-.077,-.045]],.0028,0x4c2924)
   box(0,-.02,-.068,.021,.021,.003,0x80451f)
   line([[.001,-.008,-.076],[.001,-.024,-.076]],.003,0xd2ac66)
   for(let k=0;k<14;k++)box(-.063+k*.0094,-.005,-.057,.0053,.0016,.002,0xffc182)
  }
  rod([-.074,.092,0],[-.077,.147,.016],.012,.011,0x693929)
  pop()
 }
 if(!girl&&id%4===0){ell(0,.307,-.157,.173,.227,.097,0x253951);box(0,.224,-.241,.217,.139,.055,0x2a3546)}
 pop();pop()
}
export function run(t,start,speed){
 let a=max(0,t-start)
 return speed*(a<.52?a*a/(2*.52):a-.26)
}
export function hero(t){
 let a=run(t,1.53,1.12)
 return [-1.024+a*.055,4.95+a*.998,a]
}
export function crowd(t,cut,solo=false){
 drops.length=0
 let [x,d,m]=hero(t)
 if(cut>=46)walker(t,0,x,d,PI-.055,1,m,smo((t-1.48)/.63),.075,{girl:true,umbrella:true,color:0xd6af83})
 if(solo)return
 for(let [id,X,D,angle,size,start,velocity,girl,coat,umbrella,uc] of cast){
   let dist=run(t,start,velocity)
   let px=X+sin(angle)*dist,pd=D-cos(angle)*dist
   if(cut<46&&pd<21)continue
   if(id>=14&&id<24&&X>0)continue
   if(id===37||id===26||id===14||id===21)continue
   if(cut>=84&&cut<135&&id===6)continue
   walker(t,id,px,pd,angle,size,dist,smo((t-start)*2),rand(id+.75),{girl,color:coat,umbrella,uc})
 }
}
const cast=[
 [1,-6.53,4.13,1.761,1.048,1.34,1.585,false,0x252433,true,0x233250],
 [2,-2.86,5.99,3.32,.961,1.64,1.14,true,0xb9a387,true,0x9ea8c1],
 [3,8.63,9.96,-1.98,.967,1.74,1.171,true,0xc496a4,true,0xacb1c3],
 [4,11.24,6.62,-2.04,1.026,2.04,1.437,false,0x314565,true,0x485970],
 [5,3.34,7.53,3.29,1.025,1.93,1.21,false,0x434552,true,0x3e475c],
 [6,-2.15,4.56,3.195,.97,3.17,1.163,false,0x4a4246,true,0x656686],
 [7,4.17,15.24,-1.76,.98,1.43,1.29,false,0x3b4357,false],
 [8,-6.76,13.23,1.80,.989,1.77,1.17,true,0xc5b697,true,0x464c69],
 [9,2.68,28.66,.122,.948,2.18,1.04,true,0x5f536a,true,0x585678],
 [12,1.6,6.46,3.07,1.02,1.43,1.07,false,0x243149,true,0x294065]
]
for(let i=0;i<26;i++){
 let s=i%2===0?1:-1,k=rand(i*2.71)
 let a=(i%4<2?s*1.68:s*1.44)+s*.06*sin(i*6.2)
 cast.push([i+14,-s*(5.8+rand(i+22)*6.6),15.42+i*.55+rand(i*57)*.39,a,.93+.136*k,1.45-rand(i*.351)*4.7,1.02+rand(i+.71)*.52])
}
for(let i=0;i<28;i++){
 let c=rand(379+i*.2),z=rand(i+.41)
 let x=((i*5)%15-6)*1.51+rand(99+i)*1.51
 cast.push([i+40,x,27.8+z*17,i%2?2.99:.26,.945+c*.116,-1.7-c*4,1.14])
}
