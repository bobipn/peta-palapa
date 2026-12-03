// usage: node rshot.js <url> <outdir> t1 t2 ...   (stills)   |  node rshot.js <url> <out.mp4> --video <dur> <ffmpeg>
const { chromium } = require('/opt/node22/lib/node_modules/playwright');const fs=require('fs');const {spawn}=require('child_process');
(async()=>{const [url,out,...rest]=process.argv.slice(2);
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.type()==='error')console.log('CERR',m.text())});
 await p.goto(url,{waitUntil:'load'});await p.waitForFunction(()=>window.renderAt&&window.ready,null,{timeout:120000});await p.evaluate(()=>window.ready);
 if(rest[0]==='--video'){const dur=+rest[1],FF=rest[2],N=Math.round(dur*30);
  const ff=spawn(FF,['-y','-f','image2pipe','-framerate','30','-c:v','png','-i','-','-c:v','libx264','-preset','slow','-crf','14','-pix_fmt','yuv420p',out],{stdio:['pipe','ignore','inherit']});const t0=Date.now();
  for(let f=0;f<N;f++){await p.evaluate(t=>window.renderAt(t),f/30);const buf=await p.screenshot({type:'png'});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(f%150===0)console.log('frame',f,'/',N,((Date.now()-t0)/1000).toFixed(0)+'s')}
  ff.stdin.end();await new Promise(r=>ff.on('close',r));console.log('done',((Date.now()-t0)/1000).toFixed(0))}
 else{fs.mkdirSync(out,{recursive:true});for(const s of rest){const t=+s;const t0=Date.now();await p.evaluate(t=>window.renderAt(t),t);await p.screenshot({path:`${out}/${t.toFixed(2)}.jpg`,type:'jpeg',quality:80});console.log(t,Date.now()-t0,'ms')}}
 await b.close()})();
