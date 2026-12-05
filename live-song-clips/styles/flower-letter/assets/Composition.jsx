import React from 'react';
import {AbsoluteFill,Composition,OffthreadVideo,Img,registerRoot,staticFile,useCurrentFrame} from 'remotion';
import words from './text.json';
const W=1080,H=1920,FPS=30;
import scene from './scene.json';
const groups=scene.groups;
const cap=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const ease=t=>1-(1-cap(t))**3;
const smooth=t=>{let q=cap(t);return q*q*(3-2*q)};
const peach='#f8a498',pale='#f9c7b1',muted='#d78385';
const spark=(x,y,s=1)=>'M'+x+' '+(y-9*s)+' Q'+x+' '+y+' '+(x+6*s)+' '+y+' Q'+x+' '+y+' '+x+' '+(y+9*s)+' Q'+x+' '+y+' '+(x-6*s)+' '+y+' Q'+x+' '+y+' '+x+' '+(y-9*s)+'Z';
const line=(pts)=>pts.map(([x,y],i)=>(i?'L':'M')+x.toFixed(2)+','+y.toFixed(2)).join(' ');
function flower(time,p){
 const layers=Array.from({length:16},(_,j)=>{
  let k=j/15,pts=[];for(let i=0;i<=260;i++){
   let th=i*2*Math.PI/260, ph=th+.15*Math.sin(k*3.14159)+.13*k;
   let radius=102+25*Math.cos(6*th-.48)+4*Math.sin(3*th-.8)+1.8*Math.cos(2*th+time*.42);
   let fold=(k-.5)*26*Math.sin(6*th+1.25+.20*Math.sin(time*.5));
   let x=(radius+fold)*Math.cos(ph)*(1+(k-.5)*.08),y=(radius+fold)*Math.sin(ph)*.93+(k-.5)*34;
   pts.push([x,y]);
  }return <path key={j} d={line(pts)+'Z'} stroke={j%5===0?pale:peach} strokeWidth={j===0||j===15?2.55:1.48} opacity={j===0||j===15?.97:.72}/>;
 });
 return <g transform={'rotate('+(-12+2*Math.sin(time*.63))+') scale('+(.84+.17*ease(p)+.095*smooth((time-1.63)/.65)+.016*Math.sin(time*1.5))+')'}>{layers}</g>
}
const pen=(d,p,props={})=><path d={d} pathLength="1" strokeDasharray="1" strokeDashoffset={1-cap(p)} {...props}/>;
function motif(type,t,p){
 const g=ease(p); const flutter=Math.sin(t*2.45);
 if(type==='flower') return flower(t,p);
 if(type==='bird')return <g transform={'rotate('+(-7+2*flutter)+')'}>
 {pen('M-117 26 Q-94 24 -74 41 C-51 23 -52 -9 -22 -32 C-3 -47 19 -36 25 -19 C41 -27 68 -38 86 -56 Q86 -29 54 -2 Q89 -10 107 -18 Q95 -1 58 19 C33 37 23 66 -16 69 Q-48 72 -76 55 L-107 65 L-91 45 Z',g,{stroke:pale,strokeWidth:3.7})}
 {Array.from({length:6},(_,j)=><path key={j} d={'M-48 '+(39+j*2)+' Q-19 '+(46+j*1.8)+' '+(44+j*4)+' '+(-30+j*3+flutter*2)} opacity={.85-j*.075} strokeWidth="1.65"/>)}
 <circle cx="-35" cy="-14" r="3.4" fill={pale} stroke="none"/>
 {pen('M-55 -19 L-75 -16 L-58 -11',g)}
 <g transform={'translate(0 '+(-flutter*4)+')'}>{pen('M79 -72 Q87 -78 87 -70 L88 -99 L107 -107 L108 -81 M87 -73 q-11 -5 -14 2 q-2 8 8 5 Z M109 -82 q-12 -5 -14 2 q-1 8 8 5 Z',ease(p-.25),{strokeWidth:2})}</g></g>;
 if(type==='steps')return <g transform="rotate(-12)">
 {pen('M-125 60 C-92 27 -54 43 -22 15 S48 -45 108 -66',g,{strokeWidth:1.35,strokeDasharray:'0.016 0.025'})}
 {[[ -86,54,-22],[-41,14,-2],[5,9,-16],[53,-39,12],[98,-48,-10]].map(([x,y,rot],j)=><g key={j} opacity={ease(p*2-j*.15)} transform={'translate('+x+' '+(y+2*Math.sin(t*2-j))+') rotate('+rot+')'}>{pen('M-10 -9 C-16 -20 -11 -32 -2 -31 C10 -28 14 -11 10 0 Q6 7 -1 4 Q-5 1 -10 -9Z M-2 11 Q7 7 13 4 Q18 18 9 22 Q2 24 -2 11Z',g,{strokeWidth:2.2,stroke:j%2===0?peach:pale})}</g>)}</g>;
 if(type==='cloud')return <g transform={'translate(0 '+(3*Math.sin(t*.9))+')'}>{Array.from({length:7},(_,j)=><g key={j} transform={'translate('+(j*1.8-6)+' '+(j*2.6-6)+') scale('+(1-j*.013)+')'}>{pen('M-102 29 C-131 9 -116 -29 -78 -31 C-71 -71 -21 -86 8 -53 Q28 -66 50 -47 Q64 -33 64 -19 C111 -34 137 13 103 34 C82 50 37 42 10 44 Q-75 54 -102 29Z',g,{stroke:j%3?pale:peach,strokeWidth:j===0?2.8:1.3,opacity:.80-j*.065})}</g>)}{pen('M-54 73 Q-24 74 -9 66 M12 69 Q39 68 54 60',g,{strokeWidth:2})}</g>;
 if(type==='stream')return <g transform="rotate(-6)">{Array.from({length:9},(_,j)=><g key={j} transform={'translate(0 '+(j*8-36)+')'}>{pen('M-120 11 C-74 -31 -47 41 2 9 S78 -33 117 0',g,{stroke:j%3?pale:peach,strokeWidth:j===2?3.3:1.8,opacity:.93-j*.035})}</g>)}{pen('M-38 -53 C-39 -61 -28 -71 -24 -80 C-18 -68 -12 -61 -16 -54 Q-23 -41 -33 -48Z',ease(p-.15),{strokeWidth:2.5})}</g>;
 return <g transform="rotate(-5)">{pen('M-119 49 Q-67 9 -15 17 Q35 23 56 -3 Q77 -31 9 -39 Q-18 -41 -7 -47 Q17 -59 60 -66',g,{strokeWidth:3.2})}{pen('M-113 78 Q-49 25 -5 30 C70 49 104 -11 50 -29 Q18 -41 31 -44 Q48 -50 84 -53',g,{strokeWidth:2})}{pen('M-108 57 Q-61 22 -30 22 M-10 22 Q35 28 53 12 M64 0 Q71 -15 48 -24',g,{strokeWidth:1,opacity:.65})}<path d={spark(88,-73,.7)} fill={pale} stroke="none"/></g>;
}
function Graphic({group,local,idx}){
 const {a,b,shape}=group,dur=b-a,op=ease(local/.20)*cap((dur-local)/.14);
 if(op<=0||shape==='none')return null;
 const swell=ease((local-.04)/.90);
 return <svg width={1080} height={1920} style={{position:'absolute',inset:0,opacity:op}} viewBox="0 0 1080 1920">
 <g transform={'translate(755 428) scale('+(.88+.12*swell)+')'} fill="none" stroke={peach} strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5">
 {motif(shape,local,local/1.2)}
 {[[105,-104,.62],[-112,78,.42]].map(([x,y,s],i)=><path key={i} d={spark(x,y,s)} fill={pale} stroke="none" opacity={(.45+.3*Math.sin(local*2+i))*swell}/>)}
 </g></svg>
}
function Captions({group,idx,time}){
 const local=time-group.a, duration=group.b-group.a;
 if(local<0||local>=duration)return null;
 return <>{words[idx].map((w,n)=>{
 const j=w.slot;
 const dt=local-group.words[n], rise=ease(dt/(j===2?.28:.18)), out=cap((duration-local)/.13);if(dt<0)return null;
 const ys=[270,372,489],xs=[108,117,104],rot=[-2.3,1.6,-2.6][j];
 return <Img key={j} src={staticFile(w.src)} style={{position:'absolute',left:xs[j],top:ys[j]+(1-rise)*(j===2?11:8),width:w.w,height:w.h,opacity:rise*out,transformOrigin:'10% 60%',transform:'rotate('+(rot+(1-rise)*1.6)+'deg) scale('+(j===2?.93+.07*rise:1)+')'}}/>
 })}</>
}
function Film({decor=false}){
 const fr=useCurrentFrame(),t=fr/FPS;
 return <AbsoluteFill style={{backgroundColor:decor?'transparent':'#271e26',overflow:'hidden'}}>
 {!decor&&<OffthreadVideo muted src={staticFile('performance.mp4')} style={{position:'absolute',inset:0,width:'100%',height:'100%',objectFit:'cover'}}/>}
 <AbsoluteFill style={{background:'linear-gradient(180deg,rgba(50,30,46,.96) 0%,rgba(63,37,55,.93) 12%,rgba(63,37,55,.83) 20%,rgba(59,35,50,.62) 25%,rgba(55,34,48,.32) 30%,rgba(52,33,44,.08) 34%,transparent 36%)'}}/>
 <AbsoluteFill style={{background:'radial-gradient(ellipse 53% 18% at 85% 8%,rgba(171,94,112,.085),transparent 88%)'}}/>
 {groups.map((group,idx)=><React.Fragment key={idx}><Graphic group={group} local={t-group.a} idx={idx}/>{!decor&&<Captions group={group} idx={idx} time={t}/>}
 {(!decor&&group.english&&t>=group.a&&t<group.b)&&<div style={{position:"absolute",top:"67.5%",left:"11%",width:"72%",textAlign:"center",fontSize:36,color:"#fff0d6",textShadow:"0 2px 5px #392938",fontFamily:"Avenir Next, sans-serif"}}>{group.english}</div>}</React.Fragment>)}
 {scene.coda&&t>=scene.coda.start&&<svg width={1080} height={1920} style={{position:'absolute',inset:0,opacity:smooth((t-scene.coda.start)/.60)*(.8+.2*Math.min(1,(scene.duration-t)/.2))}}>
 <g transform="translate(740 435) scale(.65)" fill="none" stroke={peach} strokeLinecap="round">{flower(t,.92)}</g>
 <image href={staticFile('coda.png')} x="114" y="365" width="298" height="112"/></svg>}
 </AbsoluteFill>;
}
const Decor=()=> <Film decor/>;
const dims={width:1080,height:1920,fps:FPS,durationInFrames:Math.max(1,Math.round(scene.duration*FPS))};
const Root=()=> <><Composition id="FlowerLetter" component={Film} {...dims}/><Composition id="FlowerLetterDecor" component={Decor} {...dims}/></>;
registerRoot(Root);
