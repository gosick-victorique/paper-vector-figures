// Read-only audit of an external SVG folder. Outputs stay in evaluation-results.
// node tests/svg-import-corpus.mjs C:/path/to/figures
import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import {chromium} from 'playwright-core';
import {createWorkbenchServer} from '../agent/server.mjs';
import Safety from '../agent/svg-safety.cjs';
const directory=process.argv[2];if(!directory)throw Error('Provide a directory containing SVG files');
const output=path.resolve('evaluation-results/svg-import-corpus');await fs.mkdir(output,{recursive:true});
const jobsDir=await fs.mkdtemp(path.join(os.tmpdir(),'figure-import-audit-'));
const app=createWorkbenchServer({jobsDir});await new Promise(resolve=>app.server.listen(0,'127.0.0.1',resolve));
const base=`http://127.0.0.1:${app.server.address().port}`,results=[];
let browser;
try{
 browser=await chromium.launch({headless:true,...(process.platform==='win32'?{channel:'msedge'}:{})});
 const page=await browser.newPage({viewport:{width:1400,height:1000}});
 await page.route('**/*',route=>route.request().url().startsWith(base+'/')||route.request().url().startsWith('data:')?route.continue():route.abort());
 await page.goto(base);await page.waitForFunction(()=>window.FigureBoard&&document.querySelector('#import-media'));
 const files=(await fs.readdir(directory,{recursive:true})).filter(f=>/\.svg$/i.test(f));
 for(const file of files){
  try{
   const bytes=await fs.readFile(path.join(directory,file));if(bytes.length>10*1024*1024)throw Error('文件超过 10 MB');
   const result=await page.evaluate(async({file,data})=>{
    const token=(await(await fetch('/api/session')).json()).token;
    const response=await fetch('/api/media/import',{method:'POST',headers:{'Content-Type':'application/json','X-Workbench-Token':token},body:JSON.stringify({name:file,type:'image/svg+xml',data})});
    const media=await response.json();if(!response.ok)throw Error(media.error);
    document.querySelector('#reset-view').click();FigureBoard.importMedia({...media,name:file,point:{x:0,y:0}});
    const state=FigureBoard.getState(),component=state.nodes[state.selection[0]],snapshot=FigureBoard.snapshot();
    const parsed=new DOMParser().parseFromString(snapshot,'image/svg+xml'),root=parsed.documentElement;
    root.setAttribute('viewBox',`0 0 ${component.w} ${component.h}`);root.setAttribute('width',component.w);root.setAttribute('height',component.h);
    const imported=new XMLSerializer().serializeToString(root);
    const width=800,height=Math.max(1,Math.round(width*component.h/component.w));
    async function pixels(source){const img=new Image();img.src=source;await img.decode();const c=document.createElement('canvas');c.width=width;c.height=height;const ctx=c.getContext('2d');ctx.fillStyle='white';ctx.fillRect(0,0,width,height);ctx.drawImage(img,0,0,width,height);return{pixels:ctx.getImageData(0,0,width,height).data,png:c.toDataURL('image/png')};}
    const original=await pixels('data:image/svg+xml;base64,'+data),actual=await pixels('data:image/svg+xml;charset=utf-8,'+encodeURIComponent(imported));
    let changed=0,total=0;for(let i=0;i<original.pixels.length;i+=4){let delta=0;for(let c=0;c<3;c++)delta=Math.max(delta,Math.abs(original.pixels[i+c]-actual.pixels[i+c]));if(delta>8)changed++;total+=delta;}
    return{svg:snapshot,changedPixels:changed/(width*height),meanDelta:total/(width*height),...(changed/(width*height)>.01?{original:original.png,imported:actual.png}:{})};
   },{file,data:bytes.toString('base64')});
   Safety.parse(result.svg);delete result.svg;
   if(result.original){const stem=String(results.length).padStart(3,'0');for(const key of ['original','imported']){await fs.writeFile(path.join(output,`${stem}-${key}.png`),Buffer.from(result[key].split(',')[1],'base64'));delete result[key];}result.comparison=stem;}
   results.push({file,ok:true,...result});
  }catch(error){results.push({file,ok:false,error:error.message});}
  if(results.length%25===0)console.log(`Checked ${results.length}/${files.length}`);
 }
 const report={files:results.length,imported:results.filter(r=>r.ok).length,visualDifferences:results.filter(r=>r.ok&&r.changedPixels>.01).length,results};
 await fs.writeFile(path.join(output,'report.json'),JSON.stringify(report,null,2));
 console.log(JSON.stringify({files:report.files,imported:report.imported,visualDifferences:report.visualDifferences,report:path.join(output,'report.json')}));
 if(report.imported!==report.files)process.exitCode=1;
}finally{await browser?.close();await app.close();await fs.rm(jobsDir,{recursive:true,force:true});}
