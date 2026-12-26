import * as T from './three.module.min.js'
import {sin,cos,PI,TAU,max,abs,smo,tint,rand,box,ell,line,poly,pose,pop,shape,rod,hull,batch} from './stage.js'
const tire=0x151420,black=0x1e1d28,car=0x131523,trim=0xaebbd1,glass=0x111421,lit=0xffecaf
function sedan(bodyColor,taxi){
 const c=bodyColor
 hull([[.152,.82,-2.24,2.24,.11],[.279,.878,-2.32,2.31,.091],[.51,.875,-2.26,2.279,.07],[.759,.868,-2.235,2.24,.064],[.851,.81,-2.21,2.146,.085],[.94,.81,-1.99,1.12,.10]],c,2)
 hull([[.88,.816,-1.84,1.22,.119],[1.381,.655,-1.241,.574,.115],[1.441,.626,-1.144,.514,.161],[1.48,.538,-1.03,.36,.16]],c,2)
 // Windshield and dark rear glass
 poly([[-.78,.937,1.173],[.78,.937,1.173],[.627,1.369,.590],[-.627,1.369,.590]],glass,3)
 poly([[-.737,.94,-1.79],[.737,.94,-1.79],[.613,1.372,-1.262],[-.613,1.372,-1.262]],glass,3)
 line([[-.773,.94,1.18],[-.627,1.375,.59],[.627,1.375,.59],[.773,.94,1.18]],.012,trim,6)
 for(let s of [-1,1]){
  for(let v of [-1,1]){
   let z=v>0?1.439:-1.494
   let arch=[]
   for(let i=0;i<=18;i++)arch.push([s*.888,.317+.381*sin(PI*i/18),z+.38*cos(PI*i/18)])
   line(arch,.022,0x383343,2)
   poly(arch,tire)
  }
  let a=s*.808,b=s*.679
  for(let [l,r,L,R] of [[-1.61,-.322,-1.125,-.322],[-.262,1.023,-.262,.484]]){
   const w=[[a,.945,l],[a,.945,r],[b,1.335,R],[b,1.335,L]]
   poly(w,glass,3);line(w.concat([w[0]]),.012,trim,2)
   line([[s*.878,.785,l],[s*.895,.31,l]],.006,black)
   box(s*.884,.761,l+.26,.044,.037,.185,trim,6)
  }
  line([[s*.861,.788,-2.17],[s*.882,.788,1.147],[s*.857,.784,2.161]],.014,trim,2)
  line([[s*.891,.263,-1.02],[s*.891,.263,1.012]],.029,trim,2)
  rod([s*.792,.919,.905],[s*.985,.987,.92],.028,.025,car,2)
  ell(s*.993,1.008,.938,.123,.062,.064,c,2)
  // Front rectangular lights, halos and indicator lamps
  box(s*.609,.633,2.274,.433,.21,.046,trim,6)
  box(s*.607,.637,2.309,.341,.173,.033,0xffb44a,1)
  box(s*.595,.636,2.331,.277,.153,.012,0xfff6ce,1)
  for(let j=0;j<9;j++)box(s*(.442+.034*j),.637,2.342,.006,.155,.01,0xffdd9e,1)
  box(s*.814,.639,2.25,.074,.185,.096,0xff973a,1)
  box(s*.70,.346,2.327,.186,.064,.022,0xffbe69,1)
  box(s*.61,.597,-2.269,.404,.164,.049,0xfc4328,1)
  box(s*.64,.60,-2.30,.295,.057,.022,0xffaba1,1)
  line([[s*.679,.85,2.014],[s*.528,.932,1.16]],.009,0x94adc6,2)
 }
 box(0,.601,2.29,.858,.366,.043,trim,2)
 box(0,.614,2.316,.785,.317,.035,black,1)
 for(let j=0;j<9;j++)box(0,.47+j*.035,2.34,.768,.009,.01,trim,6)
 box(0,.598,2.362,.058,.082,.009,trim,6)
 box(0,.427,2.32,1.64,.052,.031,trim,2)
 box(0,.31,2.369,.388,.178,.018,0x244b49,0)
 for(let j=0;j<4;j++){
   let x=.124-j*.079
   let bits=[58,79,41,125][j]
   for(let b=0;b<7;b++)if((bits>>b)&1){
    let vertical=b>2
    box(x+(vertical?(b%2===1?.018:-.018):0),.297+(vertical?(b>4?-.018:.018):.035-b*.035),2.382,vertical?.007:.033,vertical?.032:.006,.007,0xcddbd3,1)
   }
   box(x+.003,.361,2.382,.025,.017,.007,0x8dbfb1)
 }
 for(let s of [-1,1]){
   box(s*.679,.561,2.344,.152,.009,.004,0xfffdd2,1)
   for(let j=0;j<3;j++)line([[s*.14,.15+j*.039,2.286],[s*.712,.15+j*.039,2.315]],.008,0x0d151f,1)
   line([[s*.623,1.368,.599],[s*.478,1.397,.578],[s*.083,1.40,.603]],.012,0xc4d0ee,2)
   rod([s*.619,.789,2.217],[s*.474,.903,1.334],.004,.004,trim,6)
 }
 // Small hood ornament, rubber trim and inner mirror
 rod([0,.841,2.102],[0,.924,2.091],.006,.005,trim,6)
 ell(0,.923,2.091,.021,.021,.009,trim,2)
 box(.044,1.335,.659,.206,.052,.024,0x1e2230)
 line([[-.719,.961,1.147],[.769,.961,1.147]],.011,0x202134)

 if(taxi){
  box(0,1.507,.045,.453,.071,.248,0x18395c,2)
  ell(0,1.565,.04,.198,.127,.12,0xffedc1,1)
  for(let k=-1;k<=1;k++)box(k*.057,1.586,.164,.034,.061,.011,0x286598)
  box(.431,1.027,1.087,.21,.089,.044,0xfa4045,1)
  for(let i=-1;i<=1;i++)box(.431+i*.05,1.03,1.113,.026,.04,.007,0xffc495,1)
 }
 // reflected accents
 for(let i=0;i<180;i++){
   let x=rand(i+.4)*1.52-.76,z=1.156+rand(i+.3)*.86,y=.945-(z-1.15)*.083
   ell(x,y,z,.003+rand(i+.05)*.008,.003,.009,i%2?0xffde99:0xadb9d7,1,4,3)
 }
}
function coach(){
 hull([[.187,1.125,-4.915,4.95,.126],[.47,1.16,-5,5,.12],[1.05,1.18,-5,5,.128],[1.36,1.18,-5,5,.127],[2.94,1.145,-4.93,4.92,.096],[3.069,1.059,-4.842,4.83,.08]],0xddd1b7,2)
 box(0,2.013,5.019,2.134,1.62,.075,0x151a2a,3)
 box(0,2.035,5.06,.022,1.38,.024,trim)
 box(0,2.702,5.099,1.58,.296,.011,0x252231)
 for(let j=0;j<10;j++)for(let k=0;k<4;k++){
   if(rand(j*k+.15)>.23)box(-.57+j*.125,2.62+.05*k,5.112,.072,.031,.025,0xffbc46,1)
 }
 box(0,3.1,-1.111,1.687,.207,4.029,0x858995)
 for(let s of [-1,1]){
   box(.86*s,1.577,5.086,.11,.59,.009,0x262335,2)
   box(.522*s,1.4,5.089,.939,.036,.015,0x171722)
   line([[s*.96,1.247,5.073],[s*.45,1.522,5.084],[s*.19,1.738,5.081]],.018,tire,1)
  }
  box(0,1.021,5.007,2.28,.185,.045,0x416093)
 box(0,.39,5.002,2.304,.102,.04,0x416093)
 for(let s of [-1,1]){
  box(s*1.187,1.028,0,.058,.201,9.761,0x416093)
  for(let j=0;j<8;j++){
   const z=4.256-j*1.212
   box(s*1.154,2.068,z,.088,1.304,1.149,0x171b2a,3)
   box(s*1.198,2.39,z,.017,.023,1.142,0x536378)
   if(j%3===0)box(s*1.204,2.573,z,.012,.03,.802,0xffd796,1)
  }
  box(s*.855,.731,5.044,.424,.215,.045,0xf8c362,1)
  box(s*.84,.735,5.082,.345,.138,.045,0xfffadb,1)
  line([[s*.977,2.609,4.875],[s*1.304,2.619,5.265],[s*1.305,2.231,5.295]],.022,black)
  box(s*1.302,2.19,5.284,.131,.312,.088,car)
 }
}
function wheel(){
 pose(0,0,0,0,0,PI*.5)
 shape([[-.116,.252],[-.084,.317],[.081,.317],[.108,.285],[.12,.223]],tire,32)
 for(let s of [-1,1]){
  shape([[s*.112,.21],[s*.127,.192],[s*.131,.168]],trim,28,2)
  rod([0,s*.132,0],[0,s*.137,0],.168,.168,0x383943)
  ell(0,s*.13,0,.137,.041,.137,0x9ea7af,2,18)
  for(let j=0;j<10;j++){
   const u=j*TAU/10
   ell(.146*cos(u),s*.137,.146*sin(u),.021,.015,.018,tire,0,5,3)
  }
 }
 pop()
}
export const lights=[],contactsWheels=[]
export function buildTraffic(scene,mat){
 function baked(func){let b=batch(22000,mat);b.begin();func();b.end();return b.mesh}
 let tireModel=baked(wheel)
 let cars=[]
 function make(taxi,bus,color,x,d,angle,k){
  let root=new T.Group()
  root.add(baked(()=>bus?coach():sedan(color,taxi)))
  scene.add(root)
  let wheels=[]
  for(let s of [-1,1])for(let z of [-1,1]){
   let m=tireModel.clone()
   m.position.set((bus?1.098:.863)*s,bus?.472:.322,bus?z*2.953:z>0?1.439:-1.494)
   if(bus)m.scale.setScalar(1.47)
   wheels.push(m);root.add(m)
  }
  let wipers=baked(()=>{rod([0,0,0],[.346,0,0],.009,.012,0x191a25);rod([.179,.001,0],[.649,.002,0],.011,.012,0x1b1c27)})
  let arms=[]
  if(!bus)for(let s of [-1,1]){
   let m=wipers.clone();m.position.set(s*.35-.289,.957,1.176)
   root.add(m);arms.push(m)
  }
  cars.push({root,wheels,arms,x,d,angle,k,bus})
 }
 make(true,false,car,7.44,14.83,-.979,0)
 make(false,true,0,15.95,20.56,-.991,1)
 make(false,false,0x753940,-16.25,17.4,1.96,2)
 return t=>{
  lights.length=0;contactsWheels.length=0
  for(let {root,wheels,arms,x,d,angle:a,k,bus} of cars){
   let dist=-(bus?4.21:5.92)*max(0,1-t/(bus?2.23:1.66))**1.71

   let speed=bus?1.8:1.13
   let bob=(t>speed?.013*Math.exp(-5*(t-speed))*sin(12*(t-speed)):0)
   if(k===2)dist=-12+t*1.7
   const X=x+sin(a)*dist,Z=-d+cos(a)*dist
   root.position.set(X,.004+bob,Z);root.rotation.y=a
   for(let m of wheels){m.rotation.x=dist/(bus?.467:.317);if(k===0){let u=m.position.x,v=m.position.z;contactsWheels.push([X+cos(a)*u+sin(a)*v,-Z-cos(a)*v+sin(a)*u,max(0,1-t/1.66)])}}
   for(let m of arms){
    let phi=.023+1.274*(.5-.5*cos(t*4.39))

    m.quaternion.setFromAxisAngle(new T.Vector3(0,.81,.585),phi)
   }
   for(let s of [-1,1]){
    let u=s*(bus?.85:.608),v=bus?5.12:2.36
    lights.push([X+cos(a)*u+sin(a)*v,(bus?.719:.634)+bob,Z+cos(a)*v-sin(a)*u])
   }
  }
 }
}
