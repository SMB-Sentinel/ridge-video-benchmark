import React from 'react';
import {registerRoot,Composition,AbsoluteFill,useCurrentFrame,Img,staticFile} from 'remotion';
import scene from './timeline.json';
const {width,height,frames,fps}=scene;
const ease=(p,e)=>e==='smooth'?p*p*(3-2*p):e==='out'?1-(1-p)**3:p;
const fade=(a,n)=>!n||a>=n?1:ease(a/n,'smooth');
function Film(){
 const f=useCurrentFrame();
 return <AbsoluteFill style={{background:'black'}}>{scene.layers.map((l,i)=>{
  if(f<l.start||f>=l.end)return null;
  const age=f-l.start;
  const a=l.keys.filter(k=>k.frame<=age).pop(),b=l.keys.find(k=>k.frame>age)||a;
  const t=a===b?0:ease((age-a.frame)/(b.frame-a.frame),a.ease);
  const val=k=>a[k]+(b[k]-a[k])*t;
  const style={position:'absolute',left:val('x'),top:val('y'),opacity:val('opacity')*fade(age,l.fadeIn)*fade(l.end-1-f,l.fadeOut),
    transform:'translate(-50%,-50%) scale('+val('scale')+')'};
  const url=l.src==='film'?l.start+'/'+age+'.jpg':l.src+'.png';
  return <Img key={i} src={staticFile(url)} style={style}/>;
 })}</AbsoluteFill>
}
registerRoot(()=> <Composition id="Film" component={Film} width={width} height={height} fps={fps} durationInFrames={frames}/>);
