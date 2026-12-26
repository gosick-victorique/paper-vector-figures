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
 const typed=C.analyze({width:1200,height:740,equations:[{id:'m1',role:'inline_symbol'},{id:'m2',role:'inline_symbol'},{id:'m3',role:'operator'},{id:'eq1',role:'display_equation'}],connections:wires.map((w,i)=>i===0?{...w,role:'bypass'}:w)});
 assert.equal(typed.issues.some(i=>i.code==='excessive-equations'),false);
 assert.equal(typed.issues.some(i=>i.code==='spaghetti-wire'),false);
});
test('checks catch AI-trace inline operator equations, pill badge overload, and pastel zone cards',()=>{
 const eqs=[
  {id:'e1',role:'inline_symbol',source:'f_i = \\sum_h q_h^T k_h / \\sqrt{d_h}'},
  {id:'e2',role:'inline_symbol',source:'\\alpha_t = \\sigma(u^T r_t + v)'},
  {id:'e3',role:'inline_symbol',source:'\\pi(7)=11 \\Rightarrow \\pi^*(6)=11'}
 ];
 const report=C.analyze({width:1200,height:740,equations:eqs,pillBadges:['p1','p2','p3','p4','p5','p6','p7','p8','p9'],pastelZones:['z1','z2','z3']});
 assert.equal(report.issues.some(i=>i.code==='excessive-equations'),true);
 assert.equal(report.issues.some(i=>i.code==='ui-pill-badges'),true);
 assert.equal(report.issues.some(i=>i.code==='pastel-zone-cards'),true);
 assert.equal(report.aiTrace.formulaExpressions,3);
});
test('teaser profiles enforce zero-formula, anti-poster badges/hype, unrounded wire cap, and allow valid metric literals',()=>{
 assert.throws(()=>C.analyze({width:1770,height:780},{profile:'nonexistent_profile'}));
 const validTeaser=C.analyze({
  width:1770,height:780,
  texts:[
   text('m1',{x:10,y:10,w:80,h:20},{text:'TAP-J'}),
   text('m2',{x:100,y:10,w:60,h:20},{text:'+2.3K',purpose:'metric'}),
   text('m3',{x:180,y:10,w:80,h:20},{text:'50% kept',purpose:'metric'}),
   text('m4',{x:280,y:10,w:100,h:20},{text:'53.7 box AP',purpose:'metric'}),
   text('m5',{x:400,y:10,w:90,h:20},{text:'Enc 1.32×',purpose:'metric'}),
   text('m6',{x:510,y:10,w:50,h:20},{text:'−0.1',purpose:'metric'})
  ]
 },{profile:'pictorial_teaser'});
 assert.deepEqual(validTeaser.issues,[]);
 assert.equal(validTeaser.figureRole,'teaser');

 const posterSmells=C.analyze({
  width:1000,height:500,
  texts:[
   text('v1',{x:10,y:10,w:80,h:20},{text:'❌ Baseline'}),
   text('v2',{x:100,y:10,w:80,h:20},{text:'✅ Ours'}),
   text('h1',{x:200,y:10,w:90,h:20},{text:'Collapse!'}),
   text('f1',{x:310,y:10,w:80,h:20},{text:'α = 0'})
  ],
  connections:[{id:'w-over',from:'a',to:'b',role:'callout',box:{x:0,y:0,w:401,h:10},points:[{x:0,y:0},{x:401,y:0}]}]
 },{profile:'teaser'});
 const codes=posterSmells.issues.map(i=>i.code);
 assert.ok(codes.includes('teaser-verdict-badge'));
 assert.ok(codes.includes('teaser-hype-slogan'));
 assert.ok(codes.includes('excessive-equations'));
 assert.ok(codes.includes('all-wire-burden'));
 assert.ok(posterSmells.issues.every(i=>i.severity==='error'));

 const exactBoundary=C.analyze({
  width:1000,height:500,
  connections:[{id:'w-ok',from:'a',to:'b',role:'flow',box:{x:0,y:0,w:400,h:10},points:[{x:0,y:0},{x:400,y:0}]}]
 },{profile:'teaser'});
 assert.equal(exactBoundary.issues.some(i=>i.code==='all-wire-burden'&&i.severity==='error'),false);

 const editorialR3=C.analyze({
  width:1770,height:850,
  texts:[
   text('a1',{x:20,y:20,w:90,h:18},{text:'(a) TAP-J'}),
   text('a2',{x:20,y:45,w:180,h:18},{text:'Task register selects patches'}),
   text('a3',{x:20,y:70,w:80,h:18},{text:'50% kept',purpose:'metric'}),
   text('a4',{x:420,y:70,w:110,h:18},{text:'+2.3K params',purpose:'metric'}),
   text('b1',{x:610,y:20,w:120,h:18},{text:'(b) Detection'}),
   text('b2',{x:610,y:45,w:200,h:18},{text:'Box prediction: object focus'}),
   text('b3',{x:610,y:70,w:100,h:18},{text:'53.7 box AP',purpose:'metric'}),
   text('b4',{x:1020,y:70,w:110,h:18},{text:'Encoder 1.32×',purpose:'metric'}),
   text('c1',{x:1200,y:20,w:140,h:18},{text:'(c) Segmentation'}),
   text('c2',{x:1200,y:45,w:220,h:18},{text:'Pixel labels: edges and context'}),
   text('c3',{x:1200,y:70,w:90,h:18},{text:'47.0 mIoU',purpose:'metric'}),
   text('c4',{x:1610,y:70,w:110,h:18},{text:'Encoder 1.30×',purpose:'metric'}),
   text('h1',{x:20,y:710,w:360,h:18},{text:'Fixed recovery: accuracy change vs. adaptive TAP-F'}),
   text('h2',{x:1110,y:710,w:45,h:18},{text:'ΔAP'}),
   text('h3',{x:1690,y:710,w:55,h:18},{text:'ΔmIoU'}),
   text('r1',{x:340,y:760,w:90,h:18},{text:'Copy only'}),
   text('r2',{x:290,y:805,w:140,h:18},{text:'Full detail offset'}),
   text('d1',{x:1050,y:760,w:40,h:18},{text:'−0.1',purpose:'metric'}),
   text('d2',{x:810,y:805,w:40,h:18},{text:'−1.0',purpose:'metric'}),
   text('s1',{x:1240,y:760,w:40,h:18},{text:'−1.6',purpose:'metric'}),
   text('s2',{x:1660,y:805,w:40,h:18},{text:'−0.1',purpose:'metric'})
  ]
 },{profile:'pictorial_teaser'});
 assert.deepEqual(editorialR3.issues,[]);
 assert.equal(editorialR3.counts.totalWords,50);
 assert.equal(editorialR3.counts.visibleChars,264);

 const overExplain=C.analyze({
  width:1770,height:850,
  texts:[
   text('sent',{x:20,y:20,w:480,h:20},{text:'We prune half of the visual patches across every task layer.'}),
   text('lbl12',{x:20,y:60,w:520,h:20},{text:'One two three four five six seven eight nine ten eleven twelve'}),
   ...Array.from({length:12},(_,i)=>text('w'+i,{x:20,y:100+i*24,w:180,h:18},{text:'Four short extra words'}))
  ]
 },{profile:'pictorial_teaser'});
 assert.ok(overExplain.issues.some(i=>i.code==='teaser-over-explanation'&&i.severity==='error'&&i.ids.includes('sent')&&i.ids.includes('lbl12')));
 assert.ok(overExplain.issues.some(i=>i.code==='teaser-word-budget'&&i.severity==='error'));

 // v0.24.0 scientific_teaser: rejects R3-style second-order AI tells (including 120-point collinear subdivided triangle!)
 const tri3=[[100,100],[200,500],[0,500]],subdivided120=[];
 for(let e=0;e<3;e++){const a=tri3[e],b=tri3[(e+1)%3];for(let s=0;s<40;s++){const t=s/40;subdivided120.push({x:a[0]+(b[0]-a[0])*t,y:a[1]+(b[1]-a[1])*t});}}
 const r3SecondOrder=C.analyze({
  width:1770,height:850,
  roundedMediaClips:['panel-input','panel-det','panel-seg'],
  mediaPanels:[{id:'p1',x:20,y:140,w:550,h:550},{id:'p2',x:610,y:140,w:550,h:550},{id:'p3',x:1200,y:140,w:550,h:550}],
  maskPolygons:[{id:'subdivided-triangle',points:subdivided120}],
  axislessBarCharts:['recovery-det','recovery-seg'],
  texts:[
   text('t1a',{x:20,y:36,w:80,h:18},{text:'(a) TAP-J'}),text('t1b',{x:20,y:119,w:70,h:18},{text:'50% kept'}),text('t1c',{x:470,y:119,w:95,h:18},{text:'+2.3K params'}),
   text('t2a',{x:610,y:36,w:110,h:18},{text:'(b) Detection'}),text('t2b',{x:610,y:119,w:90,h:18},{text:'53.7 box AP'}),text('t2c',{x:1060,y:119,w:95,h:18},{text:'Encoder 1.32×'}),
   text('t3a',{x:1200,y:36,w:130,h:18},{text:'(c) Segmentation'}),text('t3b',{x:1200,y:119,w:80,h:18},{text:'47.0 mIoU'}),text('t3c',{x:1650,y:119,w:95,h:18},{text:'Encoder 1.30×'})
  ]
 },{profile:'scientific_teaser'});
 const t24Codes=r3SecondOrder.issues.map(i=>i.code);
 assert.ok(t24Codes.includes('T24-rounded-media-clip'));
 assert.ok(t24Codes.includes('T24-cloned-kpi-header'));
 assert.ok(t24Codes.includes('T24-coarse-mask-polygon'));
 assert.ok(t24Codes.includes('T24-axisless-bar-chart'));
 assert.ok(r3SecondOrder.issues.every(i=>i.severity==='error'));

 // Legitimate academic figure with sharp photos, bottom captions, and verified pixel contour passes scientific_teaser cleanly
 const pixelContour=Array.from({length:48},(_,k)=>({x:100+Math.cos(k*Math.PI/24)*80,y:100+Math.sin(k*Math.PI/24)*80}));
 const cleanR4=C.analyze({
  width:1770,height:820,
  mediaPanels:[{id:'p1',x:5,y:85,w:540,h:540},{id:'p2',x:575,y:10,w:320,h:320},{id:'p3',x:575,y:380,w:320,h:320}],
  maskPolygons:[{id:'pixel-boundary',points:pixelContour}],
  texts:[
   text('c1',{x:220,y:660,w:60,h:16},{text:'Input'}),
   text('c2',{x:690,y:364,w:90,h:16},{text:'Detection'}),
   text('c3',{x:680,y:734,w:110,h:16},{text:'Segmentation'}),
   text('ca',{x:160,y:795,w:360,h:18},{text:'(a) Task-specific patch selection at 50% retention'}),
   text('cb',{x:1120,y:397,w:380,h:18},{text:'(b) Single-layer pruning: rankings reverse across tasks'}),
   text('cc',{x:1120,y:795,w:380,h:18},{text:'(c) Multi-layer pruning: smallest losses at 50% retention'})
  ],
  phenomenonAreaRatio:.7391
 },{profile:'scientific_teaser'});
 assert.deepEqual(cleanR4.issues,[]);

 // v0.27.0 opt-in pure_visual_teaser rejects charts & stripped-metadata coordinate axes, and enforces >=42% visible visual evidence union
 const pureVisualReject=C.analyze({
  width:1770,height:820,
  mediaPanels:[{id:'p1',x:5,y:85,w:540,h:540}],
  coordinatePlots:['panel-bc-scientific-plots'],
  texts:[text('ca',{x:160,y:795,w:240,h:18},{text:'(a) Input image'})]
 },{profile:'pure_visual_teaser'});
 assert.equal(pureVisualReject.profile,'pure_visual_teaser');
 assert.ok(pureVisualReject.issues.some(i=>i.code==='T25-unexpected-chart-in-pure-teaser'&&i.severity==='error'));
 assert.ok(pureVisualReject.issues.some(i=>i.code==='T27-insufficient-visual-evidence'&&i.severity==='error'));

 const strippedAxesReject=C.analyze({
  width:1770,height:860,unitsPerMm:10,
  mediaPanels:[{id:'p1',x:15,y:40,w:1700,h:760}],
  openAxisSegments:[
   {id:'xspine',x1:1070,y1:300,x2:1700,y2:300},
   {id:'t1',x1:1100,y1:300,x2:1100,y2:312},
   {id:'t2',x1:1350,y1:300,x2:1350,y2:312},
   {id:'t3',x1:1600,y1:300,x2:1600,y2:312}
  ],
  texts:[
   text('n1',{x:1095,y:320,w:18,h:14},{text:'0'}),
   text('n2',{x:1345,y:320,w:24,h:14},{text:'1.0'}),
   text('n3',{x:1595,y:320,w:24,h:14},{text:'2.0'})
  ]
 },{profile:'pure_visual_teaser'});
 assert.ok(strippedAxesReject.issues.some(i=>i.code==='T25-unexpected-chart-in-pure-teaser'&&i.severity==='error'));

 const pureVisualR7=C.analyze({
  width:1770,height:860,unitsPerMm:10,
  mediaPanels:[
   {id:'in',x:15,y:170,w:520,h:520},
   {id:'f1',x:590,y:40,w:365,h:365},{id:'f2',x:990,y:40,w:365,h:365},{id:'f3',x:1390,y:40,w:365,h:365},
   {id:'a1',x:590,y:452.5,w:365,h:365},{id:'a2',x:990,y:452.5,w:365,h:365},{id:'a3',x:1390,y:452.5,w:365,h:365}
  ],
  maskPolygons:[{id:'pixel-boundary',points:pixelContour}],
  texts:[
   text('h1',{x:700,y:18,w:140,h:16},{text:'Classification'}),
   text('h2',{x:1080,y:18,w:170,h:16},{text:'Object Detection'}),
   text('h3',{x:1460,y:18,w:210,h:16},{text:'Semantic Segmentation'}),
   text('ca',{x:160,y:710,w:200,h:18},{text:'(a) Input image'}),
   text('cb',{x:960,y:426,w:380,h:18},{text:'(b) Task-agnostic pruning (50% kept)'}),
   text('cc',{x:930,y:838,w:440,h:18},{text:'(c) Task-Adaptive Pruning (Ours, 50% kept)'})
  ]
 },{profile:'pure_visual_teaser'});
 assert.equal(pureVisualR7.profile,'pure_visual_teaser');
 assert.deepEqual(pureVisualR7.issues,[]);

 // v0.27.0 opt-in pure_visual_teaser T26 & T27 checks
 const missingMediaTeaser=C.analyze({width:1770,height:920,texts:[text('ca',{x:100,y:900,w:180,h:18},{text:'(a) Empty teaser'})]},{profile:'pure_visual_teaser'});
 assert.ok(missingMediaTeaser.issues.some(i=>i.code==='T27-insufficient-visual-evidence'&&i.severity==='error'));

 const badConceptsTeaser=C.analyze({
  width:177,height:92,unitsPerMm:1,
  mediaPanels:[{id:'p1',x:.5,y:13,w:176,h:74}],
  conceptSurfaces:[
   {id:'c1',x:10,y:2,w:18,h:9,rxMm:1.2},
   {id:'c2',x:30,y:2,w:18,h:9,rxMm:0},
   {id:'c3',x:50,y:2,w:18,h:9,rxMm:0},
   {id:'c4',x:70,y:2,w:18,h:9,rxMm:0},
   {id:'c5',x:90,y:2,w:18,h:9,rxMm:0},
   {id:'c6',x:100,y:12,w:76,h:76,rxMm:0}
  ]
 },{profile:'pure_visual_teaser'});
 const badConceptCodes=badConceptsTeaser.issues.map(i=>i.code);
 assert.ok(badConceptCodes.includes('concept-surfaces'));
 assert.ok(badConceptCodes.includes('T26-rounded-concept-surface'));
 assert.ok(badConceptCodes.includes('T26-concept-area-overflow'));

 const monotonousClones=C.analyze({
  width:1770,height:885,unitsPerMm:10,
  mediaPanels:[
   {id:'in',x:15,y:172,w:530,h:530,sceneId:'same-photo'},
   {id:'f1',x:590,y:43,w:365,h:365,sceneId:'same-photo'},{id:'f2',x:990,y:43,w:365,h:365,sceneId:'same-photo'},{id:'f3',x:1390,y:43,w:365,h:365,sceneId:'same-photo'},
   {id:'a1',x:590,y:474,w:365,h:365,sceneId:'same-photo'},{id:'a2',x:990,y:474,w:365,h:365,sceneId:'same-photo'},{id:'a3',x:1390,y:474,w:365,h:365,sceneId:'same-photo'}
  ]
 },{profile:'pure_visual_teaser'});
 assert.ok(monotonousClones.issues.some(i=>i.code==='T26-single-scene-monotony'&&i.severity==='error'));

 const flatMultiSceneGrid=C.analyze({
  width:177,height:87.5,unitsPerMm:1,
  mediaPanels:[
   {id:'a0',x:.5,y:8.2,w:42,h:36,sceneId:'sceneA'},{id:'a1',x:46.5,y:8.2,w:42,h:36,sceneId:'sceneA'},{id:'a2',x:90.5,y:8.2,w:42,h:36,sceneId:'sceneA'},{id:'a3',x:134.5,y:8.2,w:42,h:36,sceneId:'sceneA'},
   {id:'b0',x:.5,y:46.2,w:42,h:36,sceneId:'sceneB'},{id:'b1',x:46.5,y:46.2,w:42,h:36,sceneId:'sceneB'},{id:'b2',x:90.5,y:46.2,w:42,h:36,sceneId:'sceneB'},{id:'b3',x:134.5,y:46.2,w:42,h:36,sceneId:'sceneB'}
  ],
  conceptSurfaces:[
   {id:'tiny1',x:89.5,y:2.9,w:5,h:5,rxMm:0},
   {id:'tiny2',x:97.5,y:2.9,w:5,h:5,rxMm:0}
  ],
  connections:[
   {id:'arr1',from:'tiny1',to:'tiny2',role:'flow',box:{x:95,y:5,w:2,h:1},points:[{x:95,y:5.4},{x:97,y:5.4}]}
  ]
 },{profile:'pure_visual_teaser'});
 assert.ok(flatMultiSceneGrid.issues.some(i=>i.code==='T27-flat-image-grid-monotony'&&i.severity==='error'));
 assert.equal(flatMultiSceneGrid.aiTrace.flatImageGridMonotony,true);

 const narrativeTeaser=C.analyze({
  width:177,height:81,unitsPerMm:1,
  mediaPanels:[
   {id:'hero-scene',x:1,y:1,w:67.2,h:57.6,sceneId:'urban'},
   {id:'detail-fixed',x:1,y:60.2,w:32.4,h:12.6,sceneId:'urban'},
   {id:'detail-adaptive',x:35.8,y:60.2,w:32.4,h:12.6,sceneId:'urban'},
   {id:'det-panorama',x:130.5,y:21,w:45.5,h:24.7,sceneId:'urban'},
   {id:'seg-field',x:135.4,y:52,w:40.6,h:23.2,sceneId:'urban'}
  ],
  mediaFragments:[
   {id:'tok-strip',x:70.8,y:21.8,w:5.4,h:32.4},
   {id:'cls-frag',x:109,y:1.5,w:31.4,h:17},
   {id:'det-frag',x:109,y:28.15,w:15.6,h:9.9},
   {id:'seg-frag',x:109,y:53,w:15,h:12.3}
  ],
  conceptSurfaces:[
   {id:'reg-a',x:76.1,y:12.6,w:4.8,h:4.8,rxMm:0},
   {id:'reg-b',x:89.1,y:18.85,w:4.8,h:4.8,rxMm:0},
   {id:'reg-c',x:102.1,y:12.6,w:4.8,h:4.8,rxMm:0},
   {id:'shared-core',x:80,y:21,w:23,h:36.5,rxMm:0}
  ],
  connections:[
   {id:'c1',from:'tok-strip',to:'shared-core',role:'flow',box:{x:77,y:39,w:2.45,h:1},points:[{x:77,y:39.25},{x:79.45,y:39.25}]},
   {id:'c2',from:'shared-core',to:'cls-frag',role:'flow',box:{x:103.65,y:16.55,w:4.75,h:6.25},points:[{x:103.65,y:22.8},{x:108.4,y:16.55}]},
   {id:'c3',from:'shared-core',to:'det-frag',role:'flow',box:{x:103.65,y:33.35,w:4.6,h:2.95},points:[{x:103.65,y:36.3},{x:108.25,y:33.35}]},
   {id:'c4',from:'shared-core',to:'seg-frag',role:'flow',box:{x:103.65,y:51.8,w:4.6,h:4.5},points:[{x:103.65,y:51.8},{x:108.25,y:56.3}]},
   {id:'c5',from:'det-frag',to:'det-panorama',role:'flow',box:{x:125.35,y:33,w:4.35,h:1},points:[{x:125.35,y:33.35},{x:129.7,y:33.35}]},
   {id:'c6',from:'seg-frag',to:'seg-field',role:'flow',box:{x:125.2,y:63,w:9.3,h:1},points:[{x:125.2,y:63.6},{x:134.5,y:63.6}]}
  ],
  texts:[
   text('t1',{x:74,y:2,w:35,h:3},{text:'One active control token'}),
   text('t2',{x:2,y:74,w:30,h:3},{text:'Static baseline'}),
   text('t3',{x:37,y:74,w:30,h:3},{text:'Adaptive selection'}),
   text('t4',{x:83,y:65,w:18,h:3},{text:'50% kept'}),
   text('t5',{x:148,y:3,w:24,h:3},{text:'Classification'}),
   text('t6',{x:136,y:47,w:34,h:3},{text:'Object detection'}),
   text('t7',{x:136,y:76,w:38,h:3},{text:'Semantic segmentation'})
  ]
 },{profile:'pure_visual_teaser'});
 assert.equal(narrativeTeaser.profile,'pure_visual_teaser');
 assert.deepEqual(narrativeTeaser.issues,[]);
 assert.equal(narrativeTeaser.aiTrace.flatImageGridMonotony,false);
 assert.ok(narrativeTeaser.aiTrace.dominantPanelAreaRatio>=3.4);
 assert.ok(narrativeTeaser.aiTrace.visualEvidenceAreaRatio>=.48);

 // v0.29.0 opt-in problem_idea_teaser still works when explicitly selected
 const cleanIdeaTeaser=C.analyze({
  width:1770,height:720,unitsPerMm:10,
  connections:[
   {id:'tr1',from:'old',to:'new',role:'flow',box:{x:820,y:340,w:120,h:10},points:[{x:820,y:345},{x:940,y:345}]}
  ],
  texts:[
   text('a1',{x:40,y:30,w:240,h:24},{text:'(a) Existing paradigm'}),
   text('a2',{x:40,y:64,w:320,h:20},{text:'Unimodal average collides with obstacle'}),
   text('b1',{x:960,y:30,w:220,h:24},{text:'(b) Our core idea'}),
   text('b2',{x:960,y:64,w:340,h:20},{text:'Multimodal field separates valid paths'})
  ]
 },{profile:'problem_idea_teaser'});
 assert.equal(cleanIdeaTeaser.profile,'problem_idea_teaser');
 assert.deepEqual(cleanIdeaTeaser.issues,[]);

 // v0.30.0 problem_motivation_teaser is the new default for figureRole:'teaser':
 // 1. Pure problem pain point / phenomenon discovery (optional desired target state, zero method/core-idea, zero concept boxes, zero raster photos) passes cleanly
 const cleanMotivationTeaser=C.analyze({
  width:1770,height:720,unitsPerMm:10,
  texts:[
   text('a1',{x:40,y:30,w:260,h:24},{text:'(a) Existing static rule'}),
   text('a2',{x:40,y:64,w:320,h:20},{text:'Unimodal average collides with obstacle'}),
   text('b1',{x:960,y:30,w:240,h:24},{text:'(b) Desired target state'}),
   text('b2',{x:960,y:64,w:340,h:20},{text:'Distinct feasible paths avoid collision'})
  ]
 },{figureRole:'teaser'});
 assert.equal(cleanMotivationTeaser.profile,'problem_motivation_teaser');
 assert.deepEqual(cleanMotivationTeaser.issues,[]);

 // 2. Single clean diagnostic plot is allowed when the pain point itself is empirical/statistical; >=2 plots triggers experiment dashboard error
 const singleDiagnosticPlot=C.analyze({
  width:1770,height:720,unitsPerMm:10,
  coordinatePlots:['pain-point-drift-plot'],
  texts:[
   text('a1',{x:40,y:30,w:280,h:24},{text:'(a) Representation drift under edits'}),
   text('b1',{x:960,y:30,w:260,h:24},{text:'(b) Desired invariant stability'})
  ]
 },{figureRole:'teaser'});
 assert.deepEqual(singleDiagnosticPlot.issues,[]);

 const multiPlotDashboard=C.analyze({
  width:1770,height:720,unitsPerMm:10,
  coordinatePlots:['plot-a','plot-b'],
  texts:[text('a1',{x:40,y:30,w:240,h:24},{text:'(a) Drift failure'}),text('b1',{x:960,y:30,w:240,h:24},{text:'(b) Collapse failure'})]
 },{figureRole:'teaser'});
 assert.ok(multiPlotDashboard.issues.some(i=>i.code==='T29-experiment-dashboard-in-teaser'&&i.severity==='error'));

 // 3. Our-method / core-idea claims AND any concept boxes are strictly blocked under default problem_motivation_teaser
 const methodIdeaLeakage=C.analyze({
  width:1770,height:720,unitsPerMm:10,
  conceptSurfaces:[{id:'idea-box',x:800,y:250,w:180,h:120,rxMm:0}],
  methodSolutionMarkers:['concept-switch-1'],
  texts:[
   text('a1',{x:40,y:30,w:240,h:24},{text:'(a) Existing paradigm'}),
   text('b1',{x:960,y:30,w:240,h:24},{text:'(b) Our core idea'}),
   text('b2',{x:960,y:64,w:240,h:20},{text:'Ours: adaptive selector'})
  ]
 },{figureRole:'teaser'});
 assert.equal(methodIdeaLeakage.profile,'problem_motivation_teaser');
 assert.ok(methodIdeaLeakage.issues.some(i=>i.code==='T30-method-solution-leakage'&&i.severity==='error'));
 assert.ok(methodIdeaLeakage.issues.some(i=>i.code==='concept-surfaces'&&i.severity==='error'));
 assert.ok(methodIdeaLeakage.aiTrace.methodSolutionLeakageCount>=3);

 // 4. Method architecture leakage & qualitative results showcase leakage are strictly blocked under default problem_motivation_teaser
 const archAndQualLeakage=C.analyze({
  width:1770,height:810,unitsPerMm:10,
  architectureMarkers:['enc-trapezoid'],
  mediaPanels:[
   {id:'p1',x:20,y:100,w:420,h:320,sceneId:'s1'},
   {id:'p2',x:480,y:100,w:420,h:320,sceneId:'s1'},
   {id:'p3',x:940,y:100,w:420,h:320,sceneId:'s1'}
  ],
  texts:[
   text('arch1',{x:500,y:30,w:220,h:20},{text:'Shared frozen ViT'}),
   text('arch2',{x:500,y:58,w:160,h:20},{text:'+ task LoRA'}),
   text('q1',{x:20,y:450,w:180,h:20},{text:'Classification'}),
   text('q2',{x:480,y:450,w:200,h:20},{text:'Object detection'}),
   text('q3',{x:940,y:450,w:240,h:20},{text:'Semantic segmentation'})
  ]
 },{figureRole:'teaser'});
 assert.equal(archAndQualLeakage.profile,'problem_motivation_teaser');
 assert.ok(archAndQualLeakage.issues.some(i=>i.code==='T29-architecture-leakage'&&i.severity==='error'));
 assert.ok(archAndQualLeakage.issues.some(i=>i.code==='T29-qualitative-result-leakage'&&i.severity==='error'));
 assert.ok(archAndQualLeakage.aiTrace.architectureLeakageCount>=3);
 assert.ok(archAndQualLeakage.aiTrace.qualitativeResultLeakageCount>=1);

 // 5. Adding a concept box cannot excuse a 2x4 qualitative photo grid under problem_motivation_teaser
 const gridWithConceptBox=C.analyze({
  width:177,height:87.5,unitsPerMm:1,
  mediaPanels:[
   {id:'a0',x:.5,y:8.2,w:42,h:36,sceneId:'sceneA'},{id:'a1',x:46.5,y:8.2,w:42,h:36,sceneId:'sceneA'},{id:'a2',x:90.5,y:8.2,w:42,h:36,sceneId:'sceneA'},{id:'a3',x:134.5,y:8.2,w:42,h:36,sceneId:'sceneA'},
   {id:'b0',x:.5,y:46.2,w:42,h:36,sceneId:'sceneB'},{id:'b1',x:46.5,y:46.2,w:42,h:36,sceneId:'sceneB'},{id:'b2',x:90.5,y:46.2,w:42,h:36,sceneId:'sceneB'},{id:'b3',x:134.5,y:46.2,w:42,h:36,sceneId:'sceneB'}
  ],
  conceptSurfaces:[{id:'core',x:75,y:2,w:24,h:12,rxMm:0}],
  connections:[
   {id:'c1',from:'a0',to:'core',role:'flow',box:{x:1,y:1,w:4,h:1},points:[{x:1,y:1},{x:5,y:1}]},
   {id:'c2',from:'a1',to:'core',role:'flow',box:{x:1,y:2,w:4,h:1},points:[{x:1,y:2},{x:5,y:2}]},
   {id:'c3',from:'a2',to:'core',role:'flow',box:{x:1,y:3,w:4,h:1},points:[{x:1,y:3},{x:5,y:3}]}
  ]
 },{figureRole:'teaser'});
 assert.ok(gridWithConceptBox.issues.some(i=>i.code==='T27-flat-image-grid-monotony'&&i.severity==='error'));
 assert.ok(gridWithConceptBox.issues.some(i=>i.code==='concept-surfaces'&&i.severity==='error'));

 // v0.31.0 domain_blackbox_contrast_teaser: allows external threat-model & sealed black-box defense contrast,
 // while strictly vetoing T31 quarantined internal mechanism spoilers, T29 architecture modules, and T27 photo-table walls
 const cleanSecurityTeaser=C.analyze({
  width:1770,height:700,unitsPerMm:10,
  mediaPanels:[
   {id:'orig',x:20,y:120,w:420,h:420,sceneId:'portrait'},
   {id:'prior-leaked',x:920,y:40,w:320,h:300,sceneId:'portrait-leaked'},
   {id:'ours-protected',x:920,y:370,w:320,h:300,sceneId:'portrait-disrupted'}
  ],
  conceptSurfaces:[
   {id:'channel-box',x:480,y:150,w:240,h:90,rxMm:1.0},
   {id:'defense-blackbox',x:480,y:400,w:240,h:90,rxMm:1.0}
  ],
  connections:[
   {id:'w1',from:'orig',to:'channel-box',role:'flow',box:{x:440,y:190,w:40,h:10},points:[{x:440,y:195},{x:480,y:195}]},
   {id:'w2',from:'channel-box',to:'prior-leaked',role:'flow',box:{x:720,y:190,w:190,h:10},points:[{x:720,y:195},{x:910,y:195}]},
   {id:'w3',from:'orig',to:'defense-blackbox',role:'flow',box:{x:440,y:440,w:40,h:10},points:[{x:440,y:445},{x:480,y:445}]},
   {id:'w4',from:'defense-blackbox',to:'ours-protected',role:'flow',box:{x:720,y:440,w:190,h:10},points:[{x:720,y:445},{x:910,y:445}]}
  ],
  texts:[
   text('p1',{x:490,y:40,w:220,h:18},{text:'Prompt: "Put him in a leather jacket"'}),
   text('c1',{x:490,y:180,w:210,h:18},{text:'Web upload: 1-7px shift + JPEG75'}),
   text('d1',{x:490,y:430,w:210,h:18},{text:'Ours: PASO Protection (12.5s)'}),
   text('o1',{x:930,y:348,w:220,h:18},{text:'Prior defense broken'}),
   text('o2',{x:930,y:678,w:230,h:18},{text:'Identity blocked'})
  ]
 },{profile:'domain_blackbox_contrast_teaser',forbiddenMethodTerms:['unit sphere','angular shift','radial push','8x8 phases','jacobian']});
 assert.equal(cleanSecurityTeaser.profile,'domain_blackbox_contrast_teaser');
 assert.deepEqual(cleanSecurityTeaser.issues,[]);

 const leakedBenchmarkAndMechanism=C.analyze({
  width:1770,height:700,unitsPerMm:10,
  mediaPanels:[{id:'orig',x:20,y:100,w:700,h:520,sceneId:'portrait'}],
  coordinatePlots:['sota-slope-chart'],
  texts:[
   text('l1',{x:40,y:40,w:200,h:18},{text:'Token unit sphere'}),
   text('l2',{x:1200,y:80,w:260,h:18},{text:'(b) Blocking on CelebA-HQ'}),
   text('l3',{x:80,y:120,w:200,h:18},{text:'PhotoGuard baseline'})
  ]
 },{profile:'domain_blackbox_contrast_teaser',forbiddenMethodTerms:['unit sphere','angular shift','8x8 phases'],forbiddenCompetitorNames:['PhotoGuard','LCSA','FaceLOCK']});
 assert.ok(leakedBenchmarkAndMechanism.issues.some(i=>i.code==='T31-internal-mechanism-leakage'&&i.severity==='error'));
 assert.ok(leakedBenchmarkAndMechanism.issues.some(i=>i.code==='T31-competitor-name-leakage'&&i.severity==='error'));
 assert.ok(leakedBenchmarkAndMechanism.issues.some(i=>i.code==='T31-benchmark-results-leakage'&&i.severity==='error'));
 assert.ok(leakedBenchmarkAndMechanism.issues.some(i=>i.code==='T25-unexpected-chart-in-pure-teaser'&&i.severity==='error'));
});
