(function(root,factory){
 let policyData=null;
 if(typeof module==='object'){try{policyData=require('../references/styles/visual-first-v2.json');}catch{policyData=null;}}
 const api=factory(typeof module==='object'?require('./connection-checks.js'):root.FigureConnectionChecks,policyData);
 if(typeof module==='object')module.exports=api;else root.FigureChecks=api;
})(typeof window==='object'?window:globalThis,function(ConnectionChecks,sharedPolicy){
 'use strict';
 const fallbackProfiles={
  method_overview:{figure_role:'method_overview',max_formula_expressions:4,max_math_fragments:13,max_pill_badges:8,max_pastel_zone_cards:2,max_all_wire_ratio:2.0,strict_errors:false},
  pictorial_method_overview:{figure_role:'method_overview',max_formula_expressions:0,max_math_fragments:0,max_pill_badges:0,max_pastel_zone_cards:0,max_all_wire_ratio:.85,max_visible_char_proxy:120,strict_errors:true},
  teaser:{figure_role:'teaser',warn_all_wire_ratio:.25,max_formula_expressions:0,max_math_fragments:0,max_pill_badges:0,max_pastel_zone_cards:0,max_all_wire_ratio:.40,warn_visible_char_proxy:300,max_visible_char_proxy:350,warn_total_words:50,max_total_words:58,max_label_words:11,max_sentence_words:10,warn_visible_connectors:2,max_visible_connectors:4,max_hype_slogans:0,max_verdict_badges:0,strict_errors:true},
  pictorial_teaser:{figure_role:'teaser',warn_all_wire_ratio:.15,max_formula_expressions:0,max_math_fragments:0,max_pill_badges:0,max_pastel_zone_cards:0,max_all_wire_ratio:.30,warn_visible_char_proxy:280,max_visible_char_proxy:320,warn_total_words:50,max_total_words:58,max_label_words:11,max_sentence_words:10,warn_visible_connectors:1,max_visible_connectors:3,max_hype_slogans:0,max_verdict_badges:0,strict_errors:true},
  problem_motivation_teaser:{figure_role:'teaser',policy_revision:'0.31.0',default_composition_mode:'problem_motivation',warn_all_wire_ratio:.15,max_formula_expressions:0,max_math_fragments:0,max_pill_badges:0,max_pastel_zone_cards:0,max_dashed_connectors:0,max_dashed_orthogonal_wires:0,max_all_wire_ratio:.25,warn_visible_char_proxy:220,max_visible_char_proxy:280,warn_total_words:40,max_total_words:52,max_label_words:11,max_sentence_words:10,warn_visible_connectors:2,max_visible_connectors:3,warn_concept_surfaces:0,max_concept_surfaces:0,max_concept_area_ratio:0,max_concept_corner_radius_mm:0,forbid_architecture_modules:true,max_architecture_leakage:0,forbid_method_solution_claims:true,max_method_solution_leakage:0,forbid_internal_mechanism_leakage:true,max_internal_mechanism_leakage:0,forbid_benchmark_results:true,max_benchmark_result_leakage:0,forbid_qualitative_results:true,max_qualitative_result_leakage:0,flat_image_grid:{enabled:true,min_panels:6,min_rows:2,min_columns:2,max_panel_area_ratio:1.35,max_relative_size_deviation:.12,center_alignment_tolerance_ratio:.08,min_grid_occupancy:.80,min_grid_media_share:.75,min_meaningful_hero_ratio:1.60,allow_concept_locus_excuse:false},max_hype_slogans:0,max_verdict_badges:0,max_rounded_media_clips:0,max_cloned_kpi_headers:0,max_coarse_mask_polygons:0,min_mask_contour_vertices:36,max_axisless_bar_charts:0,warn_coordinate_plots:1,max_coordinate_plots:1,strict_errors:true},
  domain_blackbox_contrast_teaser:{figure_role:'teaser',policy_revision:'0.32.0',domain_routed:true,default_composition_mode:'domain_blackbox_contrast',review_mode:'single_ai_trace_after_user_selection',candidate_variants_default:3,require_label_off_silhouette:false,warn_all_wire_ratio:.45,max_formula_expressions:0,max_math_fragments:0,warn_pill_badges:2,max_pill_badges:4,max_pastel_zone_cards:0,warn_dashed_connectors:2,max_dashed_connectors:3,max_dashed_orthogonal_wires:0,max_all_wire_ratio:.65,warn_visible_char_proxy:390,max_visible_char_proxy:470,warn_total_words:72,max_total_words:88,max_label_words:12,max_sentence_words:10,warn_visible_connectors:6,max_visible_connectors:8,warn_concept_surfaces:3,max_concept_surfaces:4,max_concept_area_ratio:.22,max_concept_corner_radius_mm:1.5,forbid_architecture_modules:true,max_architecture_leakage:0,forbid_method_solution_claims:false,forbid_internal_mechanism_leakage:true,max_internal_mechanism_leakage:0,forbid_competitor_names:true,max_competitor_name_leakage:0,forbid_benchmark_results:true,max_benchmark_result_leakage:0,forbid_qualitative_results:true,max_qualitative_result_leakage:0,min_visual_evidence_area_ratio:.28,target_visual_evidence_area_ratio:.45,flat_image_grid:{enabled:true,min_panels:6,min_rows:2,min_columns:2,max_panel_area_ratio:1.35,max_relative_size_deviation:.12,center_alignment_tolerance_ratio:.08,min_grid_occupancy:.80,min_grid_media_share:.75,min_meaningful_hero_ratio:1.60,allow_concept_locus_excuse:false},max_hype_slogans:0,max_verdict_badges:0,max_rounded_media_clips:0,max_cloned_kpi_headers:0,max_coarse_mask_polygons:0,min_mask_contour_vertices:36,max_axisless_bar_charts:0,max_coordinate_plots:0,strict_errors:true},
  problem_idea_teaser:{figure_role:'teaser',policy_revision:'0.29.0',opt_in_only:true,default_composition_mode:'problem_idea_contrast',warn_all_wire_ratio:.25,max_formula_expressions:0,max_math_fragments:0,max_pill_badges:0,max_pastel_zone_cards:0,max_all_wire_ratio:.40,warn_visible_char_proxy:240,max_visible_char_proxy:300,warn_total_words:44,max_total_words:56,max_label_words:11,max_sentence_words:10,warn_visible_connectors:4,max_visible_connectors:6,warn_concept_surfaces:2,max_concept_surfaces:3,max_concept_area_ratio:.22,max_concept_corner_radius_mm:0,forbid_architecture_modules:true,max_architecture_leakage:0,forbid_qualitative_results:true,max_qualitative_result_leakage:0,flat_image_grid:{enabled:true,min_panels:6,min_rows:2,min_columns:2,max_panel_area_ratio:1.35,max_relative_size_deviation:.12,center_alignment_tolerance_ratio:.08,min_grid_occupancy:.80,min_grid_media_share:.75,min_meaningful_hero_ratio:1.60,allow_concept_locus_excuse:false},max_hype_slogans:0,max_verdict_badges:0,max_rounded_media_clips:0,max_cloned_kpi_headers:0,max_coarse_mask_polygons:0,min_mask_contour_vertices:36,max_axisless_bar_charts:0,warn_coordinate_plots:1,max_coordinate_plots:1,strict_errors:true},
  pure_visual_teaser:{figure_role:'teaser',policy_revision:'0.27.0',opt_in_only:true,default_composition_mode:'narrative_visual',warn_all_wire_ratio:.30,max_formula_expressions:0,max_math_fragments:0,max_pill_badges:0,max_pastel_zone_cards:0,max_all_wire_ratio:.45,warn_visible_char_proxy:240,max_visible_char_proxy:275,warn_total_words:40,max_total_words:48,max_label_words:11,max_sentence_words:10,warn_visible_connectors:8,max_visible_connectors:8,warn_concept_surfaces:5,max_concept_surfaces:5,max_concept_area_ratio:.32,max_concept_corner_radius_mm:0,max_weak_single_scene_repetitions:5,min_visual_evidence_area_ratio:.42,target_visual_evidence_area_ratio:.48,flat_image_grid:{enabled:true,min_panels:6,min_rows:2,min_columns:2,max_panel_area_ratio:1.35,max_relative_size_deviation:.12,center_alignment_tolerance_ratio:.08,min_grid_occupancy:.80,min_grid_media_share:.75,min_meaningful_hero_ratio:1.60,min_transformational_concept_area_ratio:.015,min_transformational_connectors:3},max_hype_slogans:0,max_verdict_badges:0,max_rounded_media_clips:0,max_cloned_kpi_headers:0,max_coarse_mask_polygons:0,min_mask_contour_vertices:36,max_axisless_bar_charts:0,max_coordinate_plots:0,strict_errors:true},
  empirical_hybrid_teaser:{figure_role:'teaser',policy_revision:'0.25.0',opt_in_only:true,warn_all_wire_ratio:.15,max_formula_expressions:0,max_math_fragments:0,max_pill_badges:0,max_pastel_zone_cards:0,max_all_wire_ratio:.30,warn_visible_char_proxy:365,max_visible_char_proxy:420,warn_total_words:76,max_total_words:86,max_label_words:12,max_sentence_words:10,warn_visible_connectors:1,max_visible_connectors:3,max_hype_slogans:0,max_verdict_badges:0,max_rounded_media_clips:0,max_cloned_kpi_headers:0,max_coarse_mask_polygons:0,min_mask_contour_vertices:36,max_axisless_bar_charts:0,min_phenomenon_area_ratio:.55,strict_errors:true},
  scientific_teaser:{figure_role:'teaser',warn_all_wire_ratio:.15,max_formula_expressions:0,max_math_fragments:0,max_pill_badges:0,max_pastel_zone_cards:0,max_all_wire_ratio:.30,warn_visible_char_proxy:365,max_visible_char_proxy:420,warn_total_words:76,max_total_words:86,max_label_words:12,max_sentence_words:10,warn_visible_connectors:1,max_visible_connectors:3,max_hype_slogans:0,max_verdict_badges:0,max_rounded_media_clips:0,max_cloned_kpi_headers:0,max_coarse_mask_polygons:0,min_mask_contour_vertices:36,max_axisless_bar_charts:0,strict_errors:true}
 };
 const profiles=sharedPolicy?.profiles||fallbackProfiles;
 const limits={minFontPt:6,minContrast:3,maxTextChars:70,maxTextWords:10,maxTextCjk:25,maxSentenceChars:12,maxTotalProseWords:42,maxTextNodes:40,maxWireSpanRatio:.32,maxTotalWireWidthRatio:1.75,maxAllWireWidthRatio:2.0,maxEquations:2,maxMathFragments:13,maxPillBadges:8,maxPastelZones:2,maxElements:6000,maxText:1200,maxIssues:150};
 const FORMULA_OP_RE=/(?:\\(?:sum|prod|sqrt|sigma|Rightarrow|implies|subset|subseteq|in|notin|circ|argmax|argmin|frac|equiv|approx|leq|geq)\b|[=≈≠≤≥∑∏√σ⇒⊂⊆∈∉∘])/;
 const PLAIN_TEXT_FORMULA_RE=/(?:[αβγδεζηθλμνξπρστφχψωΔΘΛΠΣΦΨΩ]\s*[=≈≠≤≥≡]|\b(?:sigmoid|softmax|argmax|argmin|log|exp)\s*\(|\b[A-Za-z]_[A-Za-z0-9]+\b)/;
 const VERDICT_BADGE_RE=/[❌✅✗✓✘✔☑☒]/;
 const HYPE_SLOGAN_RE=/(?:\b(?:sota|breakthrough|revolutionary|amazing|perfect|unbeatable|blazing[- ]fast)\b|(?:collapse|fast|better|faster|best|win|shift)\s*[!！]+)/i;
 const EXCLAMATION_RE=/[!！]+/;
 const TERMINAL_ABBR_RE=/(?:\b(?:vs|et\s+al|e\.g|i\.e|etc|cf|fig|tab|sec|eq|alg|no)|\d)\.\s*$/i;
 const ARCHITECTURE_LEAKAGE_RE=/(?:\b(?:image|text|prompt|vision|visual|feature|video|audio)\s+(?:encoder|decoder)\b|\b(?:shared\s+)?frozen\s+(?:vit|backbone|encoder|decoder|weights|llm|vlm|model)\b|\b(?:backbone|lora|adapter\s+(?:module|layer|block)|transformer\s+(?:block|layer|encoder|decoder)|conv(?:olution(?:al)?)?\s+(?:block|layer)|res(?:idual)?\s*block|mlp\s*(?:head|block|layer)|ffn|feed[- ]?forward\s+network|layer\s*norm|batch\s*norm|cross[- ]attention(?:\s+(?:layer|block|module))?|self[- ]attention(?:\s+(?:layer|block|module))?|memory\s+(?:bank|attention|encoder)|(?:detection|segmentation|classification|prediction|projection|dpt|regression)\s+head|feature\s+pyramid|fpn|u-?net|token\s+recovery|dense\s+recovery|recovery\s*:\s*(?:once|per\s+read)|loss\s+(?:function|term)|backprop(?:agation)?|gradient\s+(?:descent|update|flow)|training\s+(?:loop|pipeline|stage)|inference\s+pipeline)\b)|(?:图像编码器|文本编码器|视觉编码器|特征编码器|掩码解码器|解码器模块|编码器模块|主干网络|冻结主干|特征提取器|特征金字塔|注意力层|交叉注意力|自注意力|微调模块|适配器模块|投影头|检测头|分割头|分类头|损失函数|反向传播|梯度更新|训练流程|推理流水线)/i;
 const QUALITATIVE_GALLERY_HEADER_RE=/\b(?:qualitative\s+(?:results?|comparisons?|examples?|evaluation)|visual\s+(?:results?|comparisons?)|downstream\s+(?:results?|outputs?|predictions?)|benchmark\s+(?:results?|comparison)|sota\s+comparison)\b|(?:定性结果|定性对比|可视化结果|下游任务结果|实验结果对比|效果展示)/i;
 const DOWNSTREAM_TASK_LABEL_RE=/\b(?:classification|object\s+detection|semantic\s+segmentation|instance\s+segmentation|panoptic\s+segmentation|depth\s+estimation|pose\s+estimation|3d\s+reconstruction|image\s+captioning|visual\s+grounding|video\s+tracking)\b|(?:图像分类|目标检测|语义分割|实例分割|深度估计|姿态估计)/gi;
 const ARCHITECTURE_PRIMITIVES=new Set(['tapered_block','scope_sleeve','module_box']);
 const METHOD_SOLUTION_LEAKAGE_RE=/\b(?:our\s+(?:method|approach|framework|model|paradigm|core\s+idea|idea|solution|mechanism|algorithm|pipeline|system|design)|proposed\s+(?:method|approach|framework|model|mechanism|solution|idea)|ours)\b|(?:本文方法|我们的方法|本文核心思想|核心思想对比|所提方法|本文方案|本文框架|本文机制|我们提出)/i;
 const BENCHMARK_RESULTS_LEAKAGE_RE=/(?:\bon\s+(?:celeba(?:-hq)?|imagenet(?:-1k)?|coco|ade20k|magicbrush|cifar(?:-?10|-?100)?|mmmu|textvqa|vqav2|laion|ffhq)\b|\b(?:sota\s+baselines?|benchmark\s+(?:table|leaderboard|comparison|results?)|quantitative\s+(?:results?|comparison))\b)|(?:定量实验结果|基准数据集对比|跑分对比)/i;
 const intersect=(a,b)=>Math.max(0,Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x))*Math.max(0,Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y));
 function rectUnionArea(rects){
  if(!rects?.length)return 0;
  const xs=[...new Set(rects.flatMap(r=>[r.x,r.x+r.w]))].sort((a,b)=>a-b),ys=[...new Set(rects.flatMap(r=>[r.y,r.y+r.h]))].sort((a,b)=>a-b);
  let area=0;
  for(let i=0;i<xs.length-1;i++){const xm=(xs[i]+xs[i+1])*.5,dx=xs[i+1]-xs[i];for(let j=0;j<ys.length-1;j++){const ym=(ys[j]+ys[j+1])*.5;if(rects.some(r=>r.x<=xm&&xm<=r.x+r.w&&r.y<=ym&&ym<=r.y+r.h))area+=dx*(ys[j+1]-ys[j]);}}
  return area;
 }
 function resolveProfile(name,figureRole){
  const effName=name||(figureRole==='teaser'?(sharedPolicy?.default_teaser_profile||'problem_motivation_teaser'):null);
  if(!effName)return null;
  if(!Object.prototype.hasOwnProperty.call(profiles,effName))throw Error(`未知检查配置: ${effName}`);
  return{name:effName,...profiles[effName]};
 }
 function textBloatMagnitude(text,config){
  const s=String(text||'').replace(/\s+/g,' ').trim();
  if(!s)return 0;
  const words=s.split(/\s+/).length,cjk=(s.match(/[\u4e00-\u9fff]/g)||[]).length;
  const sentence=/[。！？；]/.test(s)&&s.length>config.maxSentenceChars||words>4&&/[!?]/.test(s)||words>=6&&/\.\s*$/.test(s)&&!/\b(?:et al|e\.g|i\.e|vs|etc)\.\s*$/i.test(s)||words>=8&&/\.\s+[A-Z]/.test(s)&&!/\b(?:Fig|Eq|Sec|Tab|Alg|No|vs)\.\s+/i.test(s);
  if(!sentence&&s.length<=config.maxTextChars&&words<=config.maxTextWords&&cjk<=config.maxTextCjk)return 0;
  return Math.max(1,(s.length-config.maxTextChars)/10,words-config.maxTextWords,cjk-config.maxTextCjk);
 }
 function slideProseMagnitude(text){
  const s=String(text||'').replace(/\s+/g,' ').trim();if(!s)return 0;
  const words=s.split(/\s+/).length,cjk=(s.match(/[\u4e00-\u9fff]/g)||[]).length;
  if((words>=3||cjk>=6)&&(/\b(?:bypasses|omits|restores|skips|sent\s+only|kept\s+out|never\s+re-?enters?)\b/i.test(s)||/(?:跳过|省略|不回流|不重入|留给正文|不参与)/.test(s)))return 1.5;
  if((words>=5||cjk>=10)&&/[·•|]/.test(s))return 1.2;
  if(/\([A-Za-z0-9\s×+-]{12,}\)/.test(s)&&!/\(\s*(?:vs\.?|e\.g\.?|i\.e\.?|cf\.?)\b/i.test(s))return 1.2;
  return 0;
 }
 function rgb(value){const m=String(value).match(/^rgba?\(\s*([\d.]+)[, ]+([\d.]+)[, ]+([\d.]+)(?:\s*[,/]\s*([\d.]+))?\s*\)$/);return m&&(!m[4]||Number(m[4])===1)?m.slice(1,4).map(Number):null;}
 function contrast(a,b){const luminance=c=>c.map(v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4;}).reduce((sum,v,i)=>sum+v*[.2126,.7152,.0722][i],0),x=luminance(a),y=luminance(b);return(Math.max(x,y)+.05)/(Math.min(x,y)+.05);}
 function analyze(measurement,options={}){
  const prof=resolveProfile(options.profile,options.figureRole),isTeaser=prof?.figure_role==='teaser',strictSev=prof?.strict_errors?'error':'warning';
  const {width,height,leaves=[],texts=[],equations=[],skipped=0,truncated=false}=measurement;
  const profileOverrides=prof?{
   maxEquations:prof.max_formula_expressions??limits.maxEquations,
   maxMathFragments:prof.max_math_fragments??limits.maxMathFragments,
   maxPillBadges:prof.max_pill_badges??limits.maxPillBadges,
   maxPastelZones:prof.max_pastel_zone_cards??limits.maxPastelZones,
   maxAllWireWidthRatio:prof.max_all_wire_ratio??limits.maxAllWireWidthRatio,
   ...(isTeaser?{maxTextWords:prof.max_label_words??11,maxTotalProseWords:prof.max_total_words??58}:{})
  }:{};
  const config={...limits,...profileOverrides,...options},issues=[],keys=new Set();let capped=false;
  function add(code,severity,ids,message,magnitude=1){const key=code+':'+[...ids].sort().join(',');if(keys.has(key)){const old=issues.find(i=>i.key===key);if(old&&magnitude>old.magnitude)Object.assign(old,{message,magnitude});return;}keys.add(key);if(issues.length>=config.maxIssues){capped=true;return;}issues.push({key,code,severity,ids,message,magnitude});}
  for(const leaf of leaves){const b=leaf.box;if(b.x<-.5||b.y<-.5||b.x+b.w>width+.5||b.y+b.h>height+.5)add('outside','error',[leaf.id],`${leaf.name||leaf.id} 超出画板，导出时可能被裁切`,Math.max(0,-b.x,-b.y,b.x+b.w-width,b.y+b.h-height));}
  const sorted=texts.filter(t=>t.box.w>0&&t.box.h>0).sort((a,b)=>a.box.x-b.box.x);
  let proseWords=0,totalTokens=0,visibleChars=0;const verdictIds=[],hypeIds=[],overexplainIds=[],plainFormulaIds=[],archIds=[...(Array.isArray(measurement.architectureMarkers)?measurement.architectureMarkers:[])],methodSolIds=[...(Array.isArray(measurement.methodSolutionMarkers)?measurement.methodSolutionMarkers:[])],internalMechIds=[...(Array.isArray(measurement.internalMechanismMarkers)?measurement.internalMechanismMarkers:[])],competitorNameIds=[...(Array.isArray(measurement.competitorNameMarkers)?measurement.competitorNameMarkers:[])],benchResIds=[...(Array.isArray(measurement.benchmarkResultMarkers)?measurement.benchmarkResultMarkers:[])],qualIds=[...(Array.isArray(measurement.qualitativeMarkers)?measurement.qualitativeMarkers:[])],downstreamTaskHits=new Map();
  const rawQuarantineTerms=Array.isArray(options.forbiddenMethodTerms)?options.forbiddenMethodTerms:Array.isArray(measurement.forbiddenMethodTerms)?measurement.forbiddenMethodTerms:[];
  const quarantinePatterns=rawQuarantineTerms.map(x=>String(x||'').trim()).filter(s=>s.length>=2).map(term=>{const esc=term.replace(/\s+/g,' ').replace(/[.*+?^${}()|[\]\\]/g,'\\$&').replace(/ /g,'\\s+'),pre=/^[A-Za-z0-9]/.test(term)?'\\b':'',suf=/[A-Za-z0-9]$/.test(term)?'\\b':'';return{term,re:new RegExp(pre+esc+suf,'i')};});
  const rawCompetitorNames=Array.isArray(options.forbiddenCompetitorNames)?options.forbiddenCompetitorNames:Array.isArray(measurement.forbiddenCompetitorNames)?measurement.forbiddenCompetitorNames:[];
  const competitorPatterns=rawCompetitorNames.map(x=>String(x||'').trim()).filter(s=>s.length>=2).map(term=>{const esc=term.replace(/\s+/g,' ').replace(/[.*+?^${}()|[\]\\]/g,'\\$&').replace(/ /g,'\\s+'),pre=/^[A-Za-z0-9]/.test(term)?'\\b':'',suf=/[A-Za-z0-9]$/.test(term)?'\\b':'';return{term,re:new RegExp(pre+esc+suf,'i')};});
  for(let i=0;i<sorted.length;i++){
   const t=sorted[i],rawText=String(t.text||''),normText=rawText.replace(/\s+/g,' ').trim(),label=normText.slice(0,40),purpose=t.purpose||'',tokens=normText?normText.split(' '):[];
   visibleChars+=rawText.replace(/\s+/g,'').length;
   totalTokens+=tokens.length;
   proseWords+=(rawText.match(/[A-Za-z]{2,}/g)||[]).length+Math.round((rawText.match(/[\u4e00-\u9fff]/g)||[]).length*.6);
   if(VERDICT_BADGE_RE.test(rawText))verdictIds.push(t.id);
   if(purpose!=='research-sample'&&(HYPE_SLOGAN_RE.test(rawText)||isTeaser&&EXCLAMATION_RE.test(rawText)))hypeIds.push(t.id);
   if(isTeaser&&purpose!=='research-sample'){
    const maxLblW=prof.max_label_words??11,maxSentW=prof.max_sentence_words??10;
    const termSent=tokens.length>maxSentW&&(normText.endsWith('。')||normText.endsWith('.')&&!TERMINAL_ABBR_RE.test(normText));
    if(tokens.length>maxLblW||termSent)overexplainIds.push(t.id);
    if(ARCHITECTURE_LEAKAGE_RE.test(normText))archIds.push(t.id);
    if(METHOD_SOLUTION_LEAKAGE_RE.test(normText))methodSolIds.push(t.id);
    for(const qp of quarantinePatterns){if(qp.re.test(normText)){internalMechIds.push(t.id);break;}}
    for(const cp of competitorPatterns){if(cp.re.test(normText)){competitorNameIds.push(t.id);break;}}
    if(BENCHMARK_RESULTS_LEAKAGE_RE.test(normText))benchResIds.push(t.id);
    if(QUALITATIVE_GALLERY_HEADER_RE.search?QUALITATIVE_GALLERY_HEADER_RE.test(normText):QUALITATIVE_GALLERY_HEADER_RE.test(normText))qualIds.push(t.id);
    for(const dm of normText.matchAll(DOWNSTREAM_TASK_LABEL_RE)){const k=dm[0].trim().toLowerCase();if(!downstreamTaskHits.has(k))downstreamTaskHits.set(k,t.id);}
   }
   if(isTeaser&&purpose!=='research-sample'&&(FORMULA_OP_RE.test(rawText)||PLAIN_TEXT_FORMULA_RE.test(rawText)))plainFormulaIds.push(t.id);
   if(t.fontPt<config.minFontPt)add('small-text','warning',[t.id],`“${label}”约 ${t.fontPt.toFixed(1)} pt，小于 ${config.minFontPt} pt 检查阈值`,config.minFontPt-t.fontPt);
   if(t.foreground&&t.background){const ratio=contrast(t.foreground,t.background);if(ratio<config.minContrast)add('contrast','warning',[t.id],`“${label}”与已知纯色背景对比度约 ${ratio.toFixed(1)}:1，建议检查可读性`,config.minContrast-ratio);}
   const bloat=isTeaser&&overexplainIds.includes(t.id)?0:textBloatMagnitude(rawText,config),slide=bloat>0||isTeaser&&overexplainIds.includes(t.id)?0:slideProseMagnitude(rawText);
   if(bloat>0)add('long-text','warning',[t.id],`“${label}”包含较长说明文字，论文图建议仅保留简短标签并用图形表达机制，详细解释留给正文或图注`,bloat);
   else if(slide>0)add('slide-prose','warning',[t.id],`“${label}”包含 PPT 解说式动词短语或括号免责声明，建议改为 1–2 词名词/符号并将解释移入图注`,slide);
   for(let j=i+1;j<sorted.length&&sorted[j].box.x<t.box.x+t.box.w;j++){
    const other=sorted[j];if(t.owner===other.owner)continue;
    const area=intersect(t.box,other.box),minArea=Math.min(t.box.w*t.box.h,other.box.w*other.box.h);
    if(area>4&&area/minArea>.2)add('text-overlap','warning',[...new Set([t.id,other.id])],`“${label}”与“${other.text.replace(/\s+/g,' ').slice(0,40)}”的文字区域可能重叠`,area/minArea);
   }
  }
  if(!isTeaser&&(proseWords>config.maxTotalProseWords||sorted.length>config.maxTextNodes))add('excessive-text-density','warning',sorted.slice(0,12).map(t=>t.id),`全图包含 ${sorted.length} 处文字（约 ${proseWords} 个说明词，超过建议上限 ${config.maxTextNodes} 处 / ${config.maxTotalProseWords} 词），近似 PPT 解说页；建议改用开放白底与算子结构（⊕/⊗/σ），将解释下沉到图注`,Math.max((proseWords-config.maxTotalProseWords)/10,(sorted.length-config.maxTextNodes)/8,1));
  else if(isTeaser&&sorted.length>config.maxTextNodes)add('excessive-text-density','warning',sorted.slice(0,12).map(t=>t.id),`Teaser 图包含 ${sorted.length} 处文字节点（超过上限 ${config.maxTextNodes} 处）`,Math.max((sorted.length-config.maxTextNodes)/8,1));
  if(isTeaser&&overexplainIds.length>0)add('teaser-over-explanation',strictSev,overexplainIds,`Teaser 图检测到 ${overexplainIds.length} 处超长标签或 >10 词完整解说句（T-AI-02），建议改为 4–8 词开放白底现象/冲突短语`,overexplainIds.length);
  if(isTeaser&&prof.max_total_words!=null&&totalTokens>prof.max_total_words)add('teaser-word-budget',strictSev,sorted.slice(0,8).map(t=>t.id),`Teaser 全图总词数 ${totalTokens} 超过导读微文案上限 ${prof.max_total_words}`,totalTokens-prof.max_total_words);
  else if(isTeaser&&prof.warn_total_words!=null&&totalTokens>prof.warn_total_words)add('teaser-word-budget','warning',sorted.slice(0,8).map(t=>t.id),`Teaser 全图总词数 ${totalTokens} 超过导读微文案预警线 ${prof.warn_total_words}`,totalTokens-prof.warn_total_words);
  const formulaEquations=equations.filter(e=>!['inline_symbol','operator'].includes(e.role)||FORMULA_OP_RE.test(String(e.source||'')));
  const totalFormulas=formulaEquations.length+plainFormulaIds.length;
  if(totalFormulas>config.maxEquations)add('excessive-equations',prof?strictSev:'warning',[...formulaEquations.map(e=>e.id),...plainFormulaIds],`图内包含 ${totalFormulas} 个带算符公式或参数赋值（超过建议上限 ${config.maxEquations} 个），建议省略画布公式，改用真实图像对比或几何长度直观展示`,totalFormulas-config.maxEquations);
  if(equations.length>config.maxMathFragments)add('math-fragment-overload',prof?strictSev:'warning',equations.slice(0,12).map(e=>e.id),`全图嵌入 ${equations.length} 处数学符号节点（超过上限 ${config.maxMathFragments} 处），易产生严重公式堆砌与 AI 制图痕迹`,equations.length-config.maxMathFragments);
  const pillBadges=Array.isArray(measurement.pillBadges)?measurement.pillBadges:[];
  if(pillBadges.length>config.maxPillBadges)add('ui-pill-badges',prof?strictSev:'warning',pillBadges.slice(0,12),`检测到 ${pillBadges.length} 个 UI 胶囊标签框（超过上限 ${config.maxPillBadges} 个），建议去除多余圆角小外框，直接使用开放白底标签或真实对象`,pillBadges.length-config.maxPillBadges);
  const pastelZones=Array.isArray(measurement.pastelZones)?measurement.pastelZones:[];
  if(pastelZones.length>config.maxPastelZones)add('pastel-zone-cards',prof?strictSev:'warning',pastelZones.slice(0,8),`检测到 ${pastelZones.length} 块大面积底色分区卡片（超过上限 ${config.maxPastelZones} 块），建议优先使用纯白开放画布与留白对齐`,pastelZones.length-config.maxPastelZones);
  if(prof&&verdictIds.length>(prof.max_verdict_badges??0))add('teaser-verdict-badge',strictSev,verdictIds,`Teaser 图检测到 ${verdictIds.length} 处 ❌/✅ 裁判徽章符号，建议用同输入对比结果或比例误差条直接证明优劣`,verdictIds.length);
  if(prof&&hypeIds.length>(prof.max_hype_slogans??0))add('teaser-hype-slogan',strictSev,hypeIds,`Teaser 图检测到 ${hypeIds.length} 处感叹号宣传式口号（如 SOTA! / Collapse!），建议改为可验证的定量读数`,hypeIds.length);
  if(prof&&prof.max_visible_char_proxy!=null&&visibleChars>prof.max_visible_char_proxy)add('symbol-budget',strictSev,sorted.slice(0,8).map(t=>t.id),`全图可见非空字符数 ${visibleChars} 超过当前配置上限 ${prof.max_visible_char_proxy}`,visibleChars-prof.max_visible_char_proxy);
  else if(prof&&prof.warn_visible_char_proxy!=null&&visibleChars>prof.warn_visible_char_proxy)add('symbol-budget','warning',sorted.slice(0,8).map(t=>t.id),`全图可见非空字符数 ${visibleChars} 超过预警线 ${prof.warn_visible_char_proxy}`,visibleChars-prof.warn_visible_char_proxy);
  const roundedClips=Array.isArray(measurement.roundedMediaClips)?measurement.roundedMediaClips:[];
  if(prof&&prof.max_rounded_media_clips!=null&&roundedClips.length>prof.max_rounded_media_clips)add('T24-rounded-media-clip',strictSev,roundedClips.slice(0,8),`检测到 ${roundedClips.length} 处圆角实验图像裁剪（rx/ry > 0），论文实拍/掩码图须采用 0 px 直角边界`,roundedClips.length-prof.max_rounded_media_clips);
  const mediaPanels=Array.isArray(measurement.mediaPanels)?measurement.mediaPanels:[];
  let clonedKpiIds=[];
  if(prof&&prof.max_cloned_kpi_headers!=null&&mediaPanels.length>=3){
   for(const p0 of mediaPanels){
    if(!(p0.w>40))continue;
    const peers=mediaPanels.filter(p=>Math.abs(p.y-p0.y)<=Math.max(10,width*.006)&&Math.abs(p.w-p0.w)<=p0.w*.08);
    if(peers.length>=3){
     const matched=[];
     for(const p of peers){
      const hTexts=sorted.filter(t=>t.box.y+t.box.h<=p.y+4&&t.box.y>=p.y-Math.max(160,width*.095)&&t.box.x>=p.x-25&&t.box.x<=p.x+p.w+25);
      const rows=[];for(const ht of [...hTexts].sort((a,b)=>a.box.y-b.box.y))if(!rows.length||Math.abs(ht.box.y-rows.at(-1))>8)rows.push(ht.box.y);
      let hasJustify=false;
      for(const tl of hTexts)for(const tr of hTexts){if(tl.id===tr.id||Math.abs(tl.box.y-tr.box.y)>6)continue;const nearL=Math.abs(tl.box.x-p.x)<=45,nearR=Math.abs(tr.box.x+tr.box.w-(p.x+p.w))<=30;if(nearL&&nearR&&tr.box.x-(tl.box.x+tl.box.w)>=p.w*.12&&(/\d/.test(tl.text)||/\d/.test(tr.text)))hasJustify=true;}
      if(rows.length>=2&&hasJustify)matched.push(p.id);
     }
     if(matched.length>=3){clonedKpiIds=matched;break;}
    }
   }
   if(clonedKpiIds.length>prof.max_cloned_kpi_headers)add('T24-cloned-kpi-header',strictSev,clonedKpiIds,`检测到 ${clonedKpiIds.length} 列克隆式前端 KPI 统计抬头（T24-02），建议改用图像底部居中的 (a)/(b)/(c) 学术子图注`,clonedKpiIds.length);
  }
  const maskPolygons=Array.isArray(measurement.maskPolygons)?measurement.maskPolygons:[];
  if(prof&&prof.max_coarse_mask_polygons!=null){
   const minVerts=prof.min_mask_contour_vertices??36,coarseIds=[];
   for(const mp of maskPolygons){
    const raw=Array.isArray(mp.points)?mp.points:[];const pts=[];
    for(const pt of raw)if(!pts.length||Math.hypot(pt.x-pts.at(-1).x,pt.y-pts.at(-1).y)>1e-3)pts.push(pt);
    let turns=0;const m=pts.length;
    if(m>=3)for(let k=0;k<m;k++){const a=pts[(k+m-1)%m],b=pts[k],c=pts[(k+1)%m],v1x=b.x-a.x,v1y=b.y-a.y,v2x=c.x-b.x,v2y=c.y-b.y,l1=Math.hypot(v1x,v1y),l2=Math.hypot(v2x,v2y);if(l1>1e-4&&l2>1e-4&&Math.abs(v1x*v2y-v1y*v2x)>.015*l1*l2)turns++;}
    if(turns<minVerts)coarseIds.push(mp.id);
   }
   if(coarseIds.length>prof.max_coarse_mask_polygons)add('T24-coarse-mask-polygon',strictSev,coarseIds,`检测到 ${coarseIds.length} 处低顶点直线折线伪装分割轮廓（有效转折点 < ${minVerts}，T24-03），请使用像素级派生掩码边界`,coarseIds.length);
  }
  const axislessCharts=Array.isArray(measurement.axislessBarCharts)?measurement.axislessBarCharts:[];
  if(prof&&prof.max_axisless_bar_charts!=null&&axislessCharts.length>prof.max_axisless_bar_charts)add('T24-axisless-bar-chart',strictSev,axislessCharts,`检测到 ${axislessCharts.length} 处无坐标轴悬空进度条（T24-04），请使用带定量轴脊线与数值刻度的科学图表`,axislessCharts.length);
  const coordPlots=Array.isArray(measurement.coordinatePlots)?[...measurement.coordinatePlots]:[];
  const openSegs=Array.isArray(measurement.openAxisSegments)?measurement.openAxisSegments:[],uPerMm=measurement.unitsPerMm||(width>0?width/177:6.6667);
  if(!coordPlots.length&&openSegs.length){
   const hSegs=[],vSegs=[],numTxts=sorted.filter(t=>/^[-+\u2212]?\d+(?:\.\d+)?%?$/.test(String(t.text||'').trim()));
   for(const sg of openSegs){const dx=Math.abs(sg.x2-sg.x1)/uPerMm,dy=Math.abs(sg.y2-sg.y1)/uPerMm;if(dy<=.25&&dx>=.20)hSegs.push({id:sg.id||'seg',x0:Math.min(sg.x1,sg.x2)/uPerMm,x1:Math.max(sg.x1,sg.x2)/uPerMm,y:(sg.y1+sg.y2)*.5/uPerMm,len:dx});else if(dx<=.25&&dy>=.20)vSegs.push({id:sg.id||'seg',y0:Math.min(sg.y1,sg.y2)/uPerMm,y1:Math.max(sg.y1,sg.y2)/uPerMm,x:(sg.x1+sg.x2)*.5/uPerMm,len:dy});}
   for(const h of hSegs){if(h.len<8)continue;const ticks=vSegs.filter(v=>v.len>=.20&&v.len<=3.2&&v.x>=h.x0-.6&&v.x<=h.x1+.6&&(Math.abs(v.y0-h.y)<=.8||Math.abs(v.y1-h.y)<=.8||v.y0<=h.y&&h.y<=v.y1)),nums=numTxts.filter(t=>{const cx=(t.box.x+t.box.w*.5)/uPerMm,cy=(t.box.y+t.box.h*.5)/uPerMm;return cx>=h.x0-3&&cx<=h.x1+3&&Math.abs(cy-h.y)<=6.5;});if(ticks.length>=3&&nums.length>=2){coordPlots.push(`geometric-x-axis:${h.id}`);break;}}
   if(!coordPlots.length)for(const v of vSegs){if(v.len<8)continue;const ticks=hSegs.filter(h=>h.len>=.20&&h.len<=3.2&&h.y>=v.y0-.6&&h.y<=v.y1+.6&&(Math.abs(h.x0-v.x)<=.8||Math.abs(h.x1-v.x)<=.8||h.x0<=v.x&&v.x<=h.x1)),nums=numTxts.filter(t=>{const cx=(t.box.x+t.box.w*.5)/uPerMm,cy=(t.box.y+t.box.h*.5)/uPerMm;return cy>=v.y0-3&&cy<=v.y1+3&&Math.abs(cx-v.x)<=7.5;});if(ticks.length>=3&&nums.length>=2){coordPlots.push(`geometric-y-axis:${v.id}`);break;}}
  }
  const mediaFragments=Array.isArray(measurement.mediaFragments)?measurement.mediaFragments:[];
  if(isTeaser&&downstreamTaskHits.size>=3&&(mediaPanels.length+mediaFragments.length)>=3)qualIds.push(`multi-task-downstream-outputs:${[...downstreamTaskHits.keys()].slice(0,4).join(',')}`);
  if(prof&&prof.max_coordinate_plots!=null&&coordPlots.length>prof.max_coordinate_plots){
   if(prof.max_coordinate_plots===0)add('T25-unexpected-chart-in-pure-teaser',strictSev,coordPlots.slice(0,8),`检测到 ${coordPlots.length} 处定量坐标轴/图表区域（T25）：纯视觉 Teaser 图应直接通过受控图像/现象对比展现核心发现，将实验数据图表留给正文实验图`,coordPlots.length-prof.max_coordinate_plots);
   else add('T29-experiment-dashboard-in-teaser',strictSev,coordPlots.slice(0,8),`检测到 ${coordPlots.length} 处定量坐标轴/图表区域（超过上限 ${prof.max_coordinate_plots}，T29）：首页 Teaser 聚焦“问题痛点 + 核心思想对比”，请勿画成多子图实验结果页`,coordPlots.length-prof.max_coordinate_plots);
  }
  if(prof&&prof.forbid_architecture_modules&&archIds.length>(prof.max_architecture_leakage??0))add('T29-architecture-leakage',strictSev,archIds.slice(0,8),`检测到 ${archIds.length} 处方法架构/实现模块痕迹（T29-01）：编码器、解码器、主干网络、LoRA/适配器与训练流程属于 Figure 2/3 方法图，不应出现在 Teaser 中`,archIds.length-(prof.max_architecture_leakage??0));
  if(prof&&prof.forbid_method_solution_claims&&methodSolIds.length>(prof.max_method_solution_leakage??0))add('T30-method-solution-leakage',strictSev,methodSolIds.slice(0,8),`检测到 ${methodSolIds.length} 处“我们的方法/核心思想/Ours”方案内容（T30-01）：默认 Teaser 只聚焦问题痛点与反直觉现象（最多对照理想目标状态），请把全部方法与核心思想移至 Figure 2/3`,methodSolIds.length-(prof.max_method_solution_leakage??0));
  if(prof&&(prof.forbid_internal_mechanism_leakage??isTeaser)&&internalMechIds.length>(prof.max_internal_mechanism_leakage??0))add('T31-internal-mechanism-leakage',strictSev,internalMechIds.slice(0,8),`检测到 ${internalMechIds.length} 处论文第 3/4 章内部算法/数学机制剧透（T31-01）：Figure 1 必须将本文方法严格封闭在黑盒内，请将内部几何空间、算子与公式结构留给 Figure 2/3`,internalMechIds.length-(prof.max_internal_mechanism_leakage??0));
  if(prof&&(prof.forbid_competitor_names??isTeaser)&&competitorNameIds.length>(prof.max_competitor_name_leakage??0))add('T31-competitor-name-leakage',strictSev,competitorNameIds.slice(0,8),`检测到 ${competitorNameIds.length} 处直接点名对比基线论文（T31-03）：Figure 1 画布应使用泛指名称（如 Prior defenses / Previous works），将具体方法点名对比留给实验章节`,competitorNameIds.length-(prof.max_competitor_name_leakage??0));
  if(prof&&prof.forbid_benchmark_results&&benchResIds.length>(prof.max_benchmark_result_leakage??0))add('T31-benchmark-results-leakage',strictSev,benchResIds.slice(0,8),`检测到 ${benchResIds.length} 处实验章节数据集基准对比（T31-02）：请将 Ours vs. Baselines 数据集跑分图/表移回实验章节，Figure 1 仅展示威胁/场景与视觉效果闭环`,benchResIds.length-(prof.max_benchmark_result_leakage??0));
  if(prof&&prof.forbid_qualitative_results&&qualIds.length>(prof.max_qualitative_result_leakage??0))add('T29-qualitative-result-leakage',strictSev,qualIds.slice(0,8),`检测到 ${qualIds.length} 处下游定性结果展示墙痕迹（T29-02）：多任务定性结果或基线对比墙属于实验章节，Teaser 应聚焦问题痛点与现象揭示`,qualIds.length-(prof.max_qualitative_result_leakage??0));
  const allEvidenceRects=[...mediaPanels,...mediaFragments];
  const canvasArea=width>0&&height>0?width*height:0,measuredPhenomRatio=measurement.phenomenonAreaRatio!=null?Number(measurement.phenomenonAreaRatio):canvasArea>0?rectUnionArea(allEvidenceRects)/canvasArea:null;
  const measuredEvidenceRatio=measurement.visualEvidenceAreaRatio!=null?Number(measurement.visualEvidenceAreaRatio):canvasArea>0?rectUnionArea(allEvidenceRects)/canvasArea:null;
  const fragmentAreaRatio=canvasArea>0?Number((rectUnionArea(mediaFragments)/canvasArea).toFixed(4)):0;
  if(prof&&prof.min_phenomenon_area_ratio!=null&&measuredPhenomRatio!=null&&measuredPhenomRatio<prof.min_phenomenon_area_ratio)add('T25-insufficient-phenomenon-area',strictSev,mediaPanels.length?mediaPanels.slice(0,8).map(p=>p.id):['canvas'],`纯视觉现象面积占比 ${(measuredPhenomRatio*100).toFixed(1)}% 低于当前配置下限 ${(prof.min_phenomenon_area_ratio*100).toFixed(0)}%`,prof.min_phenomenon_area_ratio-measuredPhenomRatio);
  if(prof&&prof.min_visual_evidence_area_ratio!=null&&measuredEvidenceRatio!=null&&measuredEvidenceRatio<prof.min_visual_evidence_area_ratio)add('T27-insufficient-visual-evidence',strictSev,allEvidenceRects.length?allEvidenceRects.slice(0,8).map(p=>p.id||'evidence'):['canvas'],`可见视觉证据总面积（主图/对照图 + 源图像实体块/域几何）占比 ${(measuredEvidenceRatio*100).toFixed(1)}% 低于 T27 下限 ${(prof.min_visual_evidence_area_ratio*100).toFixed(0)}%`,prof.min_visual_evidence_area_ratio-measuredEvidenceRatio);
  const conceptSurfaces=Array.isArray(measurement.conceptSurfaces)?measurement.conceptSurfaces:[];
  if(prof&&prof.max_concept_surfaces!=null&&conceptSurfaces.length>prof.max_concept_surfaces)add('concept-surfaces',strictSev,conceptSurfaces.slice(0,8).map(c=>c.id||c),`Teaser 概念图元数 ${conceptSurfaces.length} 超过上限 ${prof.max_concept_surfaces}，避免缩微流程图化`,conceptSurfaces.length-prof.max_concept_surfaces);
  else if(prof&&prof.warn_concept_surfaces!=null&&conceptSurfaces.length>prof.warn_concept_surfaces)add('concept-surfaces','warning',conceptSurfaces.slice(0,8).map(c=>c.id||c),`Teaser 概念图元数 ${conceptSurfaces.length} 超过预警线 ${prof.warn_concept_surfaces}`,conceptSurfaces.length-prof.warn_concept_surfaces);
  const conceptRects=conceptSurfaces.filter(c=>c&&typeof c==='object'&&c.w>0&&c.h>0);
  const rawConceptAreaRatio=canvasArea>0&&conceptRects.length?rectUnionArea(conceptRects)/canvasArea:0;
  if(prof&&prof.max_concept_area_ratio!=null&&rawConceptAreaRatio>prof.max_concept_area_ratio)add('T26-concept-area-overflow',strictSev,conceptRects.slice(0,8).map(c=>c.id||'concept'),`概念点题图元面积占比 ${(rawConceptAreaRatio*100).toFixed(1)}% 超过上限 ${(prof.max_concept_area_ratio*100).toFixed(0)}%（T26-04）`,rawConceptAreaRatio-prof.max_concept_area_ratio);
  if(prof&&prof.max_concept_corner_radius_mm!=null){const maxCr=Number(prof.max_concept_corner_radius_mm);const roundedConcepts=conceptSurfaces.filter(c=>c&&typeof c==='object'&&(Number(c.rxMm||0)>maxCr+.01||maxCr<=0&&(Number(c.rx||0)>.01||c.rounded===true))).map(c=>c.id||'concept');if(roundedConcepts.length)add('T26-rounded-concept-surface',strictSev,roundedConcepts.slice(0,8),`检测到 ${roundedConcepts.length} 处超出圆角上限(${maxCr}mm)的概念图元（T26-04）`,roundedConcepts.length);}
  if(prof&&prof.max_weak_single_scene_repetitions!=null&&mediaPanels.length>prof.max_weak_single_scene_repetitions){const taggedPanels=mediaPanels.filter(p=>p.sceneId);if(taggedPanels.length){const counts=new Map();for(const p of taggedPanels)counts.set(p.sceneId,(counts.get(p.sceneId)||0)+1);const maxRep=Math.max(...counts.values());if(counts.size<2&&maxRep>prof.max_weak_single_scene_repetitions&&conceptSurfaces.length===0)add('T26-single-scene-monotony',strictSev,taggedPanels.slice(0,8).map(p=>p.id),`检测到同一单场景实拍图重复出现 ${maxRep} 次（超过上限 ${prof.max_weak_single_scene_repetitions} 次）且缺乏多场景或概念锚点（T26-01）`,maxRep-prof.max_weak_single_scene_repetitions);}}
  let allWire=0,countedConns=0;
  if(width>0&&Array.isArray(measurement.connections)&&measurement.connections.length){
   let totalWire=0;
   for(const conn of measurement.connections){
    if(!isTeaser&&['callout','annotation'].includes(conn.role))continue;
    countedConns++;
    const pts=conn.points||[];let len=0;for(let k=1;k<pts.length;k++)len+=Math.hypot(pts[k].x-pts[k-1].x,pts[k].y-pts[k-1].y);
    const bends=Math.max(0,pts.length-2),span=pts.length>1?Math.abs(pts.at(-1).x-pts[0].x)+Math.abs(pts.at(-1).y-pts[0].y):0;
    allWire+=len;
    if(conn.role!=='bypass'&&conn.role!=='feedback')totalWire+=len;
    if(conn.role!=='bypass'&&conn.role!=='feedback'&&measurement.connections.length>=4&&bends>=2&&len>width*config.maxWireSpanRatio&&len>Math.max(120,span)*2)add('spaghetti-wire','warning',[conn.id],`${conn.name||conn.id} 绕行折线过长（约 ${Math.round(len)} 单位，${bends} 次折弯），易呈电路板飞线感；建议拉近相邻模块或改用空间邻接表达`,len/(width*config.maxWireSpanRatio));
   }
   if(measurement.connections.length>=4&&totalWire>width*config.maxTotalWireWidthRatio)add('wire-dominance','warning',measurement.connections.slice(0,12).map(c=>c.id),`全图绑定连线总长约 ${Math.round(totalWire)} 单位（画板宽度的 ${(totalWire/width).toFixed(2)} 倍），连线视觉占比偏大`,totalWire/(width*config.maxTotalWireWidthRatio));
  }
  const rawAllWireRatio=width>0?allWire/width:0,allWireRatio=width>0?Number(rawAllWireRatio.toFixed(2)):0;
  if(prof&&prof.max_all_wire_ratio!=null&&rawAllWireRatio>prof.max_all_wire_ratio)add('all-wire-burden',strictSev,(measurement.connections||[]).slice(0,8).map(c=>c.id|| 'wire'),`全图可见连线总长比为 ${rawAllWireRatio.toFixed(3)}（超过上限 ${prof.max_all_wire_ratio}）`,rawAllWireRatio-prof.max_all_wire_ratio);
  else if(prof&&prof.warn_all_wire_ratio!=null&&rawAllWireRatio>prof.warn_all_wire_ratio)add('all-wire-burden','warning',(measurement.connections||[]).slice(0,8).map(c=>c.id||'wire'),`全图可见连线总长比为 ${rawAllWireRatio.toFixed(3)}（超过预警线 ${prof.warn_all_wire_ratio}）`,rawAllWireRatio-prof.warn_all_wire_ratio);
  if(prof&&prof.max_visible_connectors!=null&&countedConns>prof.max_visible_connectors)add('visible-connectors',strictSev,(measurement.connections||[]).slice(0,8).map(c=>c.id||'wire'),`Teaser 图可见连接线数 ${countedConns} 超过上限 ${prof.max_visible_connectors}，避免缩微流程图化`,countedConns-prof.max_visible_connectors);
  else if(prof&&prof.warn_visible_connectors!=null&&countedConns>prof.warn_visible_connectors)add('visible-connectors','warning',(measurement.connections||[]).slice(0,8).map(c=>c.id||'wire'),`Teaser 图可见连接线数 ${countedConns} 超过预警线 ${prof.warn_visible_connectors}`,countedConns-prof.warn_visible_connectors);
  const compMode=measurement.compositionMode||prof?.default_composition_mode||'narrative_visual';
  let flatGridMonotony=false,dominantPanelAreaRatio=1,largestUniformGridCount=0;
  const dedupPanels=[];
  for(const mp of mediaPanels){
   if(!(mp.w>0&&mp.h>0))continue;
   const xm=mp.x/uPerMm,ym=mp.y/uPerMm,wm=mp.w/uPerMm,hm=mp.h/uPerMm;
   if(wm<=8.5&&hm<=8.5||mp.isFragment)continue;
   if(!dedupPanels.some(o=>Math.abs(o.xm-xm)<.5&&Math.abs(o.ym-ym)<.5&&Math.abs(o.wm-wm)<.5))dedupPanels.push({id:mp.id||'panel',x:mp.x,y:mp.y,w:mp.w,h:mp.h,xm,ym,wm,hm,areaMm2:wm*hm});
  }
  if(dedupPanels.length>=2){const areasDesc=[...dedupPanels].map(p=>p.areaMm2).sort((a,b)=>b-a);if(areasDesc[1]>0)dominantPanelAreaRatio=Number((areasDesc[0]/areasDesc[1]).toFixed(2));}
  const gridCfg=prof?.flat_image_grid;
  if(gridCfg?.enabled&&dedupPanels.length>=(gridCfg.min_panels??6)){
   const minGP=gridCfg.min_panels??6,maxDev=gridCfg.max_relative_size_deviation??.12,maxAr=gridCfg.max_panel_area_ratio??1.35,tolR=gridCfg.center_alignment_tolerance_ratio??.08,minOcc=gridCfg.min_grid_occupancy??.80,minShare=gridCfg.min_grid_media_share??.75,minHero=gridCfg.min_meaningful_hero_ratio??1.60,minCA=gridCfg.min_transformational_concept_area_ratio??.015,minTC=gridCfg.min_transformational_connectors??3;
   let bestCluster=[];
   for(const p0 of dedupPanels){
    const cand=dedupPanels.filter(p=>Math.abs(p.wm-p0.wm)<=maxDev*p0.wm&&Math.abs(p.hm-p0.hm)<=maxDev*p0.hm);
    if(cand.length>=minGP){const cAreas=cand.map(p=>p.areaMm2),minA=Math.min(...cAreas),maxA=Math.max(...cAreas);if(minA>0&&maxA/minA<maxAr&&cand.length>bestCluster.length)bestCluster=cand;}
   }
   if(bestCluster.length>=minGP){
    largestUniformGridCount=bestCluster.length;
    const ws=[...bestCluster].map(p=>p.wm).sort((a,b)=>a-b),hs=[...bestCluster].map(p=>p.hm).sort((a,b)=>a-b),as=[...bestCluster].map(p=>p.areaMm2).sort((a,b)=>a-b);
    const medW=ws[Math.floor(ws.length/2)],medH=hs[Math.floor(hs.length/2)],medA=as[Math.floor(as.length/2)];
    const cluster1D=(vals,tol)=>{const gs=[];for(const v of [...vals].sort((a,b)=>a-b))if(!gs.length||Math.abs(v-gs.at(-1))>tol)gs.push(v);return gs.length;};
    const nCols=cluster1D(bestCluster.map(p=>p.xm+p.wm*.5),tolR*medW),nRows=cluster1D(bestCluster.map(p=>p.ym+p.hm*.5),tolR*medH);
    const occ=bestCluster.length/Math.max(1,nRows*nCols),totUnion=rectUnionArea(dedupPanels),clUnion=rectUnionArea(bestCluster),gShare=clUnion/Math.max(1e-9,totUnion);
    if(nRows>=(gridCfg.min_rows??2)&&nCols>=(gridCfg.min_columns??2)&&occ>=minOcc&&gShare>=minShare){
     const clSet=new Set(bestCluster.map(p=>p.id)),nonGrid=dedupPanels.filter(p=>!clSet.has(p.id));
     const hasHero=nonGrid.some(p=>p.areaMm2>=minHero*medA);
     const allowLocusExcuse=gridCfg.allow_concept_locus_excuse??true;
     const maxCS=prof.max_concept_surfaces??5,hasLocus=allowLocusExcuse&&conceptSurfaces.length>=1&&conceptSurfaces.length<=maxCS&&rawConceptAreaRatio>=minCA&&countedConns>=minTC;
     const isProg=compMode==='progressive_transformation'&&(measurement.progressiveStepCount||0)>=3;
     if(!(hasHero||hasLocus||isProg)){
      flatGridMonotony=true;
      add('T27-flat-image-grid-monotony',strictSev,bestCluster.slice(0,8).map(p=>p.id),`检测到 ${nRows}×${nCols} 等尺寸图像矩阵堆砌（${bestCluster.length} 幅近似等大面板，面积比 ${(Math.max(...as)/Math.min(...as)).toFixed(2)}×），缺乏 ≥1.6× 主图主角或关联概念转换锚点（T27-02）：请提炼主视觉对象并展现理念转换，而非平铺对比表`,bestCluster.length-(minGP-1));
     }
    }
   }
  }
  const connections=ConnectionChecks.analyze(measurement,{...options,maxIssues:Math.max(0,config.maxIssues-issues.length)});issues.push(...connections.issues);
  const origin=measurement.origin||{x:0,y:0};for(const issue of connections.issues){const r=issue.region,x=Math.max(0,Math.min(width-1,r.x)),y=Math.max(0,Math.min(height-1,r.y));issue.region={x:x+origin.x,y:y+origin.y,w:Math.max(1,Math.min(width,r.x+r.w)-x),h:Math.max(1,Math.min(height,r.y+r.h)-y)};}
  return{issues,skipped:skipped+connections.skipped,truncated:truncated||capped||connections.truncated,figureRole:prof?.figure_role||'method_overview',profile:prof?.name||'default',measurementComplete:!truncated&&!capped&&!connections.truncated,counts:{leaves:leaves.length,texts:texts.length,equations:equations.length,formulaEquations:totalFormulas,pillBadges:pillBadges.length,pastelZones:pastelZones.length,verdictBadges:verdictIds.length,hypeSlogans:hypeIds.length,overexplainLabels:overexplainIds.length,totalWords:totalTokens,visibleChars,connections:connections.counts.connections},aiTrace:{measurementVersion:'visual-first-v2.4',compositionMode:compMode,figureRole:prof?.figure_role||'method_overview',profile:prof?.name||'default',mathFragments:equations.length,formulaExpressions:totalFormulas,pillBadges:pillBadges.length,pastelZones:pastelZones.length,verdictBadges:verdictIds.length,hypeSlogans:hypeIds.length,overexplainLabels:overexplainIds.length,architectureLeakageCount:archIds.length,methodSolutionLeakageCount:methodSolIds.length,internalMechanismLeakageCount:internalMechIds.length,qualitativeResultLeakageCount:qualIds.length,totalWords:totalTokens,visibleChars,allWireRatio,independentMediaPanelCount:dedupPanels.length,fragmentAreaRatio,visualEvidenceAreaRatio:measuredEvidenceRatio!=null?Number(measuredEvidenceRatio.toFixed(4)):0,conceptSurfaceCount:conceptSurfaces.length,conceptAreaRatio:Number(rawConceptAreaRatio.toFixed(4)),dominantPanelAreaRatio,largestUniformGridCount,flatImageGridMonotony:flatGridMonotony},limits:config,connections:{...connections,issues:undefined}};
 }
 function measure(svg){
  const vb=svg.viewBox.baseVal,rawWidthAttr=svg.getAttribute('data-physical-width-mm')||svg.getAttribute('width')||'',mmMatch=String(rawWidthAttr).match(/^([\d.]+)(?:mm)?$/),hasMm=/mm$/i.test(String(svg.getAttribute('width')||''))||svg.hasAttribute('data-physical-width-mm'),unitsPerMm=hasMm&&mmMatch&&vb.width>0&&Number(mmMatch[1])>0?vb.width/Number(mmMatch[1]):1200/180,rootInverse=svg.getScreenCTM().inverse(),leaves=[],texts=[],equations=[],backgrounds=[],modules=[],connections=[],pillBadges=[],pastelZones=[],roundedMediaClips=[],mediaPanels=[],mediaFragments=[],maskPolygons=[],axislessBarCharts=[],coordinatePlots=[],openAxisSegments=[],conceptSurfaces=[],architectureMarkers=[],methodSolutionMarkers=[],qualitativeMarkers=[],progressiveSteps=new Set(),compositionMode=svg.getAttribute('data-composition-mode')||'';let skipped=0,truncated=false,order=0;const equationIds=new Set(),canvasArea=vb.width*vb.height,roundedClipDefs=new Set(),defsImageScenes=new Map();
  for(const di of svg.querySelectorAll('defs image[id]')){const did=di.getAttribute('id'),ih=di.getAttribute('href')||di.getAttribute('xlink:href')||'',sc=di.getAttribute('data-scene-id')||'';defsImageScenes.set(did,sc||(ih?`len:${ih.length}:${ih.slice(0,48)}`:did));}
  for(const cp of svg.querySelectorAll('defs clipPath[id]')){const cid=cp.getAttribute('id'),r0=cp.querySelector('rect');if(r0&&(Number(r0.getAttribute('rx')||0)>.01||Number(r0.getAttribute('ry')||0)>.01))roundedClipDefs.add(cid);for(const pt of cp.querySelectorAll('path'))if(/[AaQqCcSsTt]/.test(pt.getAttribute('d')||''))roundedClipDefs.add(cid);}
  const ancestors=el=>{const ids=[];for(let p=el.parentElement;p&&p!==svg;p=p.parentElement)if(p.hasAttribute('data-id')&&p.getAttribute('data-type')!=='leaf')ids.push(p.getAttribute('data-id'));return ids;};
  const wireElements=[...svg.querySelectorAll('[data-type="leaf"][data-connection-from]')],boundWires=wireElements.map(el=>({id:el.getAttribute('data-id'),parent:el.parentElement.closest('[data-id]')?.getAttribute('data-id')}));
  const elements=[...svg.querySelectorAll('*')];if(elements.length>limits.maxElements)truncated=true;
  const box=(el,m)=>{const b=el.getBBox(),ps=[[b.x,b.y],[b.x+b.width,b.y],[b.x,b.y+b.height],[b.x+b.width,b.y+b.height]].map(([x,y])=>({x:m.a*x+m.c*y+m.e,y:m.b*x+m.d*y+m.f})),x=Math.min(...ps.map(p=>p.x)),y=Math.min(...ps.map(p=>p.y));return{x:x-vb.x,y:y-vb.y,w:Math.max(...ps.map(p=>p.x))-x,h:Math.max(...ps.map(p=>p.y))-y};};
  for(const el of elements.slice(0,limits.maxElements)){
   if(el.closest('defs,[data-editor]'))continue;order++;
   const style=getComputedStyle(el);if(style.display==='none'||style.visibility==='hidden')continue;
   let opacity=1,complex=false;for(let p=el;p&&p!==svg.parentElement;p=p.parentElement){const css=getComputedStyle(p);opacity*=Number(css.opacity);if(css.display==='none')opacity=0;if(css.filter!=='none'||css.clipPath!=='none'||css.maskImage!=='none')complex=true;}
   if(opacity===0)continue;
   let m,b;try{m=rootInverse.multiply(el.getScreenCTM());b=box(el,m);}catch{skipped++;continue;}
   const id=el.closest('[data-type="leaf"][data-id]')?.getAttribute('data-id');
   if(el.localName==='svg'&&id&&(el.querySelector('[data-mml-node="math"]')||el.hasAttribute('data-math-role'))){const cid=el.closest('[data-type="component"][data-id]')?.getAttribute('data-id')||id;if(!equationIds.has(cid)){equationIds.add(cid);equations.push({id:cid,leafId:id,source:el.getAttribute('aria-label')||'',role:el.getAttribute('data-math-role')||'display_equation'});}}
   if(el.matches('[data-type="leaf"],[data-type="component"]')){const record={id:el.getAttribute('data-id'),name:el.getAttribute('data-name')||el.getAttribute('data-id'),parent:el.parentElement.closest('[data-id]')?.getAttribute('data-id'),ancestors:ancestors(el),box:b};if(el.matches('[data-type="leaf"]'))leaves.push(record);else modules.push(record);
    if(el.hasAttribute('data-connection-from')){try{const path=el.querySelector('path'),css=path&&getComputedStyle(path),points=path&&ConnectionChecks.parsePolyline(path.getAttribute('d'));let visible=true;for(let p=path;p&&p!==el;p=p.parentElement){const style=getComputedStyle(p);if(style.display==='none'||style.visibility==='hidden'||Number(style.opacity)===0||style.filter!=='none'||style.clipPath!=='none'||style.maskImage!=='none')visible=false;}if(points&&visible&&!complex&&css.stroke!=='none'&&parseFloat(css.strokeWidth)>0&&Number(css.strokeOpacity)>0){const matrix=rootInverse.multiply(path.getScreenCTM());connections.push({...record,from:el.getAttribute('data-connection-from'),to:el.getAttribute('data-connection-to'),role:el.getAttribute('data-connection-role')||'flow',points:points.map(p=>({x:matrix.a*p.x+matrix.c*p.y+matrix.e-vb.x,y:matrix.b*p.x+matrix.d*p.y+matrix.f-vb.y}))});}}catch{}}
   }
   if(el.hasAttribute('data-progression-step'))progressiveSteps.add(el.getAttribute('data-progression-step'));
   const isAtomicConceptRect=el.localName==='rect'&&el.getAttribute('data-visual-purpose')==='concept'&&Number(el.getAttribute('rx')||0)/unitsPerMm<=.01&&Number(el.getAttribute('ry')||0)/unitsPerMm<=.01&&canvasArea>0&&b.w*b.h<=.12*canvasArea;
   if(el.localName==='rect'&&canvasArea>0&&b.w*b.h>=.03*canvasArea&&b.w*b.h<.85*canvasArea&&el.getAttribute('data-zone')!=='sleeve'&&el.getAttribute('data-chart-role')!=='metric-bar'&&!isAtomicConceptRect){const c=rgb(style.fill);if(c&&!(c[0]>250&&c[1]>250&&c[2]>250)&&Math.max(...c)>=218)pastelZones.push(id||el.getAttribute('data-id')||'zone');}
   if(el.localName==='g'&&el.hasAttribute('data-id')){const gprim=el.getAttribute('data-primitive')||'',directRects=[...el.children].filter(ch=>ch.localName==='rect'),rx=directRects.length===1?Number(directRects[0].getAttribute('rx')||0):0,rh=directRects.length===1?Number(directRects[0].getAttribute('height')||0):0,rw=directRects.length===1?Number(directRects[0].getAttribute('width')||0):0,hMm=rh/unitsPerMm;if(!['patch_chip','patch_strip','scope_sleeve','teaser_contrast_panel','teaser_metric_strip'].includes(gprim)&&rh>0&&hMm>=2.2&&hMm<=5.5&&rw/rh>=.85&&rw/rh<=5.5&&rx/rh>=.18&&el.querySelectorAll('text,svg[data-math-role]').length===1)pillBadges.push(el.getAttribute('data-id'));if(gprim==='teaser_metric_strip'&&el.getAttribute('data-has-axis-spines')!=='true'&&el.querySelectorAll('rect[data-chart-role="metric-bar"]').length>=2)axislessBarCharts.push(el.getAttribute('data-id'));}
   const ePrim=el.getAttribute('data-primitive')||'',rawElId=el.getAttribute('id')||'',plotOwnerId=el.getAttribute('data-id')||rawElId||id||'plot';
   if((ARCHITECTURE_PRIMITIVES.has(ePrim)||el.getAttribute('data-visual-purpose')==='architecture')&&!architectureMarkers.includes(plotOwnerId))architectureMarkers.push(plotOwnerId);
   if((ePrim==='teaser_concept_switch'||el.getAttribute('data-visual-purpose')==='method-solution')&&!methodSolutionMarkers.includes(plotOwnerId))methodSolutionMarkers.push(plotOwnerId);
   if(el.getAttribute('data-visual-purpose')==='qualitative-result'&&!qualitativeMarkers.includes(plotOwnerId))qualitativeMarkers.push(plotOwnerId);
   if(el.hasAttribute('data-plot-bbox')||el.getAttribute('data-visual-purpose')==='quantitative-evidence'||ePrim.startsWith('scientific_plot')||['chart','teaser_metric_strip'].includes(ePrim)||['metric-bar','zero-axis','axis-spine'].includes(el.getAttribute('data-chart-role')||'')||el.localName==='g'&&/(?:^|[-_])(?:axes|xtick|ytick|PathCollection|line2d)_1$/.test(rawElId)){if(!coordinatePlots.includes(plotOwnerId))coordinatePlots.push(plotOwnerId);}
   if(el.localName==='line'&&style.stroke!=='none'&&!el.hasAttribute('data-connection-from')&&el.getAttribute('data-grid-line')!=='true'){const x1=Number(el.getAttribute('x1')||0),y1=Number(el.getAttribute('y1')||0),x2=Number(el.getAttribute('x2')||0),y2=Number(el.getAttribute('y2')||0);openAxisSegments.push({id:plotOwnerId,x1:m.a*x1+m.c*y1+m.e-vb.x,y1:m.b*x1+m.d*y1+m.f-vb.y,x2:m.a*x2+m.c*y2+m.e-vb.x,y2:m.b*x2+m.d*y2+m.f-vb.y});}
   if(el.localName==='path'&&style.fill==='none'&&style.stroke!=='none'&&!el.hasAttribute('data-connection-from')&&!el.hasAttribute('data-outcome-overlay')&&!el.hasAttribute('data-frost-mask')&&!el.hasAttribute('data-mask-role')&&!/[zZ]/.test(el.getAttribute('d')||'')){const pts=ConnectionChecks.parsePolyline(el.getAttribute('d')||'');if(pts&&pts.length>=2&&pts.length<=4)for(let k=1;k<pts.length;k++)openAxisSegments.push({id:plotOwnerId,x1:m.a*pts[k-1].x+m.c*pts[k-1].y+m.e-vb.x,y1:m.b*pts[k-1].x+m.d*pts[k-1].y+m.f-vb.y,x2:m.a*pts[k].x+m.c*pts[k].y+m.e-vb.x,y2:m.b*pts[k].y+m.d*pts[k].y+m.f-vb.y});}
   if(el.getAttribute('data-visual-purpose')==='concept'){const cid=el.getAttribute('data-id')||el.getAttribute('id')||id||`concept-${conceptSurfaces.length+1}`,rEl=el.localName==='rect'?el:el.querySelector('rect'),pEl=el.localName==='path'?el:el.querySelector('path'),rxVal=rEl?Math.max(Number(rEl.getAttribute('rx')||0),Number(rEl.getAttribute('ry')||0)):0,pathCurve=Boolean(pEl&&/[AaQqCcSsTt]/.test(pEl.getAttribute('d')||''));conceptSurfaces.push({id:cid,...b,rx:rxVal,rxMm:rxVal/unitsPerMm,rounded:pathCurve});}
   if((el.localName==='image'||el.hasAttribute('clip-path')&&el.querySelector('image,use'))&&el.closest('[data-visual-purpose="phenomenon"]')){const cm=String(el.getAttribute('clip-path')||'').match(/#([^\s)'"]+)/),mpId=el.closest('[data-id]')?.getAttribute('data-id')||id||'media',uEl=el.localName==='use'?el:el.querySelector('use'),iEl=el.localName==='image'?el:el.querySelector('image'),uRef=uEl?(uEl.getAttribute('href')||uEl.getAttribute('xlink:href')||'').replace(/^#/,''):'',iHref=iEl?(iEl.getAttribute('href')||iEl.getAttribute('xlink:href')||''):'',sceneId=el.getAttribute('data-scene-id')||el.closest('[data-scene-id]')?.getAttribute('data-scene-id')||(uRef&&defsImageScenes.get(uRef))||(iHref?`len:${iHref.length}:${iHref.slice(0,48)}`:''),isFrag=Boolean(el.closest('[data-evidence-role="fragment"],[data-token-fragment="true"]')||b.w/unitsPerMm<=8.5&&b.h/unitsPerMm<=8.5);if(b.w>0&&b.h>0){if(isFrag)mediaFragments.push({id:mpId,...b});else if(!mediaPanels.some(p=>Math.abs(p.x-b.x)<1&&Math.abs(p.y-b.y)<1))mediaPanels.push({id:mpId,...b,...(sceneId?{sceneId}:{})});}if(cm&&roundedClipDefs.has(cm[1])&&!roundedMediaClips.includes(mpId))roundedMediaClips.push(mpId);}
   if(el.localName==='polygon'&&(el.getAttribute('data-outcome-overlay')==='contour'||el.getAttribute('data-mask-role')==='semantic-contour')){const nums=(el.getAttribute('points')||'').match(/[-+]?\d*\.?\d+/g)?.map(Number)||[],pts=[];for(let k=0;k+1<nums.length;k+=2)pts.push({x:nums[k],y:nums[k+1]});maskPolygons.push({id:el.getAttribute('data-id')||id||'contour',points:pts});}
   const fill=style.fill,solid=opacity===1&&Number(style.fillOpacity)===1&&!complex;
   if(['rect','circle','ellipse','path','polygon','polyline','image','use','foreignObject'].includes(el.localName)&&!el.hasAttribute('data-component-hit')&&(fill!=='none'||['image','use','foreignObject'].includes(el.localName))){backgrounds.push({box:b,order,color:el.localName==='rect'&&solid&&Math.abs(m.b)+Math.abs(m.c)<.001&&!Number(el.getAttribute('rx'))&&!Number(el.getAttribute('ry'))?rgb(fill):null});}
   if(el.localName!=='text'||!id||!el.textContent.trim())continue;
   if(texts.length>=limits.maxText){truncated=true;continue;}
   const fontPt=parseFloat(style.fontSize)*Math.hypot(m.c,m.d)/(unitsPerMm*25.4/72);
   let background=[255,255,255],unknown=!solid||!rgb(fill)||el.querySelector('tspan[fill],tspan[style]')!==null;
   for(let j=backgrounds.length-1;j>=0;j--){const bg=backgrounds[j];if(!intersect(b,bg.box))continue;const covers=bg.box.x<=b.x&&bg.box.y<=b.y&&bg.box.x+bg.box.w>=b.x+b.w&&bg.box.y+bg.box.h>=b.y+b.h;if(bg.color&&covers){background=bg.color;break;}unknown=true;break;}
   if(unknown)skipped++;
   texts.push({id,owner:order,box:b,text:el.textContent,purpose:el.getAttribute('data-text-purpose')||'',fontPt,foreground:solid&&!unknown?rgb(fill):null,background:unknown?null:background});
  }
  return{width:vb.width,height:vb.height,unitsPerMm,origin:{x:vb.x,y:vb.y},compositionMode,progressiveStepCount:progressiveSteps.size,leaves,texts,equations,modules,connections,pillBadges,pastelZones,roundedMediaClips,mediaPanels,mediaFragments,maskPolygons,axislessBarCharts,coordinatePlots,openAxisSegments,conceptSurfaces,architectureMarkers,methodSolutionMarkers,qualitativeMarkers,boundWires,connectionSkipped:wireElements.length-connections.length,skipped,truncated};
 }
 async function inspect(source,{includeMeasurement=false,...checkOptions}={}){
  const doc=new DOMParser().parseFromString(source,'image/svg+xml');if(doc.querySelector('parsererror')||doc.documentElement.localName!=='svg')throw Error('图稿无法读取');
  const svg=document.importNode(doc.documentElement,true),host=document.createElement('div');host.style.cssText='position:fixed;left:-100000px;top:0;pointer-events:none';host.setAttribute('aria-hidden','true');
  const origW=String(svg.getAttribute('width')||'').match(/^([\d.]+)\s*mm$/i);if(origW)svg.setAttribute('data-physical-width-mm',origW[1]);
  // Sources come from the editor or the server's validated SVG output.
  svg.querySelectorAll('[data-editor],[data-component-hit]').forEach(n=>n.remove());host.append(svg);document.body.append(host);
  try{svg.setAttribute('width',svg.viewBox.baseVal.width);svg.setAttribute('height',svg.viewBox.baseVal.height);await document.fonts.ready;const measurement=measure(svg),checks=analyze(measurement,checkOptions);return includeMeasurement?{measurement,checks}:checks;}finally{host.remove();}
 }
 function regressions(before,after){const previous=new Map(before.issues.map(i=>[i.key,i]));return after.issues.filter(i=>{const old=previous.get(i.key);return !old||i.severity==='error'&&old.severity!=='error'||i.magnitude>(old.magnitude??0)+.05;});}
 return{analyze,inspect,measure,contrast,rgb,limits,profiles,regressions};
});
