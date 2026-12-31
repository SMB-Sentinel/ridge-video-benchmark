const {bundle}=require('@remotion/bundler');
const {renderFrames,selectComposition}=require('@remotion/renderer');
const {once}=require('events');
const path=require('path');
(async()=>{
 const serveUrl=await bundle({entryPoint:path.resolve('film.jsx'),publicDir:path.resolve('public')});
 const opts={serveUrl,id:'Film',browserExecutable:'/usr/bin/chromium',logLevel:'error'};
 const composition=await selectComposition(opts);
 const count=composition.durationInFrames;
 const queue=new Map();let next=0;
 await renderFrames({...opts,composition,outputDir:null,imageFormat:'png',concurrency:3,
   frameRange:[0,count-1],onStart:()=>{},onFrameUpdate:n=>{if(n%60===0)console.error(n)},
   onFrameBuffer:async(buf,n)=>{
      queue.set(n,buf);
      while(queue.has(next)){
        const b=queue.get(next);queue.delete(next++);
        if(!process.stdout.write(b))await once(process.stdout,'drain');
      }
   }});
 if(next!==count)throw Error('frame gap');
})().catch(e=>{console.error(e);process.exit(1)});
