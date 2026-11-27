const {test}=require('node:test'),assert=require('node:assert/strict'),C=require('./figure-checks.js');
const text=(id,box,extra={})=>({id,owner:id,box,text:id,fontPt:8,foreground:[0,0,0],background:[255,255,255],...extra});
test('preflight detects cropped geometry and physical-size labels',()=>{
 const report=C.analyze({width:1200,height:740,leaves:[{id:'outside',box:{x:1180,y:20,w:40,h:20}}],texts:[text('small',{x:20,y:20,w:50,h:10},{fontPt:4})]});assert.deepEqual(report.issues.map(i=>i.code),['outside','small-text']);assert.equal(report.issues[0].severity,'error');
});
test('overlap checks ignore touching boxes and group duplicate findings',()=>{
 const texts=[text('a',{x:10,y:10,w:60,h:20}),text('b',{x:35,y:10,w:60,h:20}),text('c',{x:95,y:10,w:40,h:20})];const report=C.analyze({width:1200,height:740,texts});assert.equal(report.issues.length,1);assert.deepEqual(report.issues[0].ids,['a','b']);
});
test('contrast is measured only against a known opaque background',()=>{
 assert.equal(C.contrast([0,0,0],[255,255,255]),21);assert.equal(C.rgb('rgba(1, 2, 3, 0.5)'),null);
 const report=C.analyze({width:1200,height:740,texts:[text('low',{x:0,y:0,w:40,h:20},{foreground:[220,220,220]}),text('unknown',{x:0,y:40,w:40,h:20},{foreground:[220,220,220],background:null})]});assert.equal(report.issues.length,1);assert.equal(report.issues[0].code,'contrast');
});
test('checks return explicit partial status instead of silently dropping findings',()=>{
 const report=C.analyze({width:100,height:100,leaves:Array.from({length:5},(_,i)=>({id:String(i),box:{x:110,y:0,w:20,h:20}}))},{maxIssues:2});assert.equal(report.issues.length,2);assert.equal(report.truncated,true);
});
test('checks flag explanatory prose and excessive equations while allowing concise labels',()=>{
 const ok=C.analyze({width:1200,height:740,texts:[text('title',{x:10,y:10,w:220,h:24},{text:'Multi-Scale Feature Alignment'}),text('abbr',{x:10,y:50,w:180,h:24},{text:'Fig. 1. Overview (vs. Baseline)'}),text('zh',{x:10,y:90,w:180,h:24},{text:'多尺度时空特征融合模块'})],equations:[{id:'eq1'},{id:'eq2'}]});
 assert.deepEqual(ok.issues,[]);assert.equal(ok.counts.equations,2);
 const bloated=C.analyze({width:1200,height:740,texts:[text('prose-en',{x:10,y:10,w:400,h:30},{text:'We encode the input tokens into latent features and apply cross-attention.'}),text('prose-zh',{x:10,y:50,w:400,h:30},{text:'通过跨模态注意力权重抑制背景噪声干扰。'})],equations:[{id:'eq1'},{id:'eq2'},{id:'eq3'}]});
 assert.deepEqual(bloated.issues.map(i=>i.code),['long-text','long-text','excessive-equations']);assert.equal(bloated.issues[2].severity,'warning');assert.deepEqual(bloated.issues[2].ids,['eq1','eq2','eq3']);
 const grown=C.analyze({width:1200,height:740,texts:[text('prose-en',{x:10,y:10,w:400,h:30},{text:'We encode the input tokens into latent features and apply cross-attention across every spatial layer.'})]});
 assert.equal(C.regressions(bloated,grown).some(i=>i.code==='long-text'),true);
});
test('checks flag slide commentary badges and whole-figure text density overload',()=>{
 const slide=C.analyze({width:1200,height:740,texts:[text('verb',{x:10,y:10,w:180,h:20},{text:'omits mid-layer delta'}),text('bullet',{x:10,y:40,w:220,h:20},{text:'Broad cover · restores +delta'}),text('caveat',{x:10,y:70,w:220,h:20},{text:'Patch Grid (Schematic 4x4 layout)'})]});
 assert.deepEqual(slide.issues.map(i=>i.code),['slide-prose','slide-prose','slide-prose']);
 const dense=C.analyze({width:1200,height:740,texts:Array.from({length:16},(_,i)=>text('t'+i,{x:10,y:10+i*28,w:160,h:20},{text:'Feature Token Layer'}))});
 assert.equal(dense.issues.some(i=>i.code==='excessive-text-density'),true);
});
test('checks flag long multi-bend spaghetti wires and whole-figure wire dominance',()=>{
 const wires=[
  {id:'w1',from:'a',to:'b',box:{x:0,y:0,w:500,h:380},points:[{x:40,y:40},{x:40,y:380},{x:520,y:380},{x:520,y:60}]},
  {id:'w2',from:'b',to:'c',box:{x:0,y:0,w:600,h:300},points:[{x:80,y:60},{x:660,y:60}]},
  {id:'w3',from:'c',to:'d',box:{x:0,y:0,w:600,h:300},points:[{x:80,y:120},{x:660,y:120}]},
  {id:'w4',from:'d',to:'e',box:{x:0,y:0,w:600,h:300},points:[{x:80,y:180},{x:660,y:180}]}
 ];
 const report=C.analyze({width:1200,height:740,connections:wires});
 assert.equal(report.issues.some(i=>i.code==='spaghetti-wire'&&i.ids[0]==='w1'),true);
 assert.equal(report.issues.some(i=>i.code==='wire-dominance'),true);
});
