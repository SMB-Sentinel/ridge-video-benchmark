const {bundle}=require('@remotion/bundler');
const {renderFrames,selectComposition}=require('@remotion/renderer');
const {once}=require('events');
const path=require('path');
(async()=>{
 const serveUrl=await bundle({entryPoint:path.resolve('film.jsx'),publicDir:path.resolve('public')});
 console.error('bundled');const opts={serveUrl,id:'Film',browserExecutable:'/usr/bin/chromium',inputProps:{},logLevel:'error'};
 const composition=await selectComposition(opts);
 console.error('selected');let next=process.argv.includes('still')?150:0;
 const queue=new Map();
 await renderFrames({...opts,composition,outputDir:null,imageFormat:next?'png':'jpeg',jpegQuality:next?undefined:95,concurrency:3,
   frameRange:next?150:[0,899],onStart:()=>{},onFrameUpdate:n=>{if(n%100===0)console.error(n)},
   onFrameBuffer:async(buf,n)=>{
      queue.set(n,buf);
      while(queue.has(next)){
        const b=queue.get(next);queue.delete(next++);
        if(!process.stdout.write(b))await once(process.stdout,'drain');
      }
   }});
 if(next!==(process.argv.includes('still')?151:900))throw Error('frame gap');
})().catch(e=>{console.error(e);process.exit(1)});
