window.FigureBoardReady=(async () => {
'use strict';
const $=s=>document.querySelector(s),M=FigureModel,T=FigureTemplates,NS='http://www.w3.org/2000/svg',esc=T.escape;
const palettes=[['蓝灰 · 陶土','#416f89','#ce713a','#dfeaf0','#f7e8dc'],['松绿 · 琥珀','#4d7360','#ba8746','#e1ebe1','#f6eddb'],['靛蓝 · 玫瑰','#636a94','#b96b7a','#e8e9f2','#f5e5ea']];
const storeKey='figure-studio-editor-3',assets={},W=FigureBoardWorkspace,boardHistory=new Map();let workspace,workspaceLoadFailed=false;let state,initial,versions=[],undo=[],redo=[],mode='component',boxTool=false,drag=null,scaleBefore=null;
let foundationSizedId=null,drawController=null;
const canvas=()=>M.canvas(state);
let snapping=true;
let templateId='network',expanded=new Set(['custom']),expandedComponents=new Set(),search='',activeTab='templates',libraryPage=0;
const libraryPageSize=24;
const stage=$('#stage');stage.innerHTML='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 740" aria-label="论文绘图画板"><defs/><rect width="1200" height="740" fill="white"/></svg>';const svg=stage.querySelector('svg');
function se(tag,attrs={},parent){const node=document.createElementNS(NS,tag);for(const [k,v]of Object.entries(attrs))node.setAttribute(k,v);if(parent)parent.append(node);return node;}
function bbox(el){const b=el.getBBox();return{x:b.x,y:b.y,w:Math.max(1,b.width),h:Math.max(1,b.height)};}
initial=FigureScene.blank();state=M.clone(initial);
const projectStorage=FigureStorage.create({onStatus(status,error){const label=$('#save-state');label.textContent=status==='saved'?'● 项目已保存':status==='pending'?'正在保存…':'保存失败 · 点击重试';label.title=error?.message||'';label.classList.toggle('error',status==='error');}});
let loadNotice='';
try{const loaded=await projectStorage.load(()=>JSON.parse(localStorage.getItem(storeKey)),saved=>W.load(saved,initial,FigurePatch.validateScene));workspace=loaded.workspace;if(loaded.migrated){try{localStorage.removeItem(storeKey);}catch{}loadNotice='旧画板已迁移到项目存储';}if(loaded.migrationError)loadNotice='旧画板已载入，迁移保存失败；原记录保留，请下载完整项目备份';if(loaded.recovered)loadNotice='已从上次保存的副本恢复，请检查画板并下载备份';}
catch(error){workspaceLoadFailed=true;workspace=W.load(null,initial,FigurePatch.validateScene);loadNotice=error.message;$('#save-state').textContent='原项目未载入 · 请导入备份';$('#save-state').title=error.message;}
state=M.clone(W.current(workspace).state);versions=M.clone(W.current(workspace).versions||[]);
 for(const n of Object.values(state.nodes))if(n.chartContent&&state.nodes[n.parent]?.chart&&!n.markup?.includes('data-chart-part')){try{n.markup=FigureCharts.replaceMarkup(n.markup,FigureCharts.render(state.nodes[n.parent].chart).markup);}catch{}}
state.selection=M.roots(state,state.selection.map(id=>M.idAtLevel(state,id,mode)).filter(Boolean));
const groupTargets=se('g',{'data-editor':'true',id:'group-targets'},svg),scene=se('g',{id:'scene','font-family':'Arial, Helvetica, sans-serif','stroke-linejoin':'round','stroke-linecap':'round'},svg),overlay=se('g',{'data-editor':'true'},svg);
let dom={},renderedMode=null;
const selected=()=>M.roots(state,state.selection),draftKey=()=>selected().sort().join('|');
const nodeText=n=>{if(n.textOverride!==undefined)return n.textOverride;const g=se('g');g.innerHTML=leafMarkup(n);const text=g.querySelector('text');return text?FigureCanvasText.read(text):assets[n.asset]?.text??n.name;};
function checkpoint(before){undo.push(before||M.clone(state));if(undo.length>35)undo.shift();redo=[];}
function storeWorkspace(next){workspace=next;if(workspaceLoadFailed){$('#save-state').textContent='未保存 · 请下载项目备份';return true;}projectStorage.save(next);return true;}
function persist(){return storeWorkspace(W.snapshot(workspace,state,versions));}
$('#save-state').onclick=()=>projectStorage.flush().catch(e=>toast(e.message));
window.addEventListener('beforeunload',e=>{if(projectStorage.isPending()||workspaceLoadFailed){e.preventDefault();e.returnValue='';}});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&!workspaceLoadFailed)void projectStorage.flush().catch(()=>{});});
function renderBoards(){const select=$('#board-select'),signature=JSON.stringify(workspace.boards.map(b=>[b.id,b.name]));if(select.dataset.signature!==signature){select.replaceChildren(...workspace.boards.map(b=>{const option=document.createElement('option');option.value=b.id;option.textContent=b.name;return option;}));select.dataset.signature=signature;}select.value=workspace.activeBoardId;$('#board-name').textContent=W.current(workspace).name;}
function switchBoard(id,create=false){
 if(window.FigureAgent?.isBusy()){toast('AI 任务运行中，请完成或取消后切换画板');renderBoards();return;}
 if(drag||scaleBefore){toast('请先完成当前编辑');renderBoards();return;}
 drawController?.activate(null);
 const beforeId=workspace.activeBoardId;let next=W.snapshot(workspace,state,versions);next=create?W.create(next,FigureScene.blank()):W.select(next,id);
 if(!storeWorkspace(next)){renderBoards();return;}
 boardHistory.set(beforeId,{undo,redo});const saved=W.current(workspace),history=boardHistory.get(saved.id)||{undo:[],redo:[]};state=M.clone(saved.state);versions=M.clone(saved.versions||[]);undo=history.undo;redo=history.redo;
 mode='component';boxTool=false;search='';$('#layer-search').value='';state.selection=[];expanded=new Set(Object.values(state.nodes).filter(n=>n.type==='section').map(n=>n.id));expandedComponents=new Set();
 render();$('#fit').click();window.dispatchEvent(new Event('figure-board-change'));toast(create?'已新建 '+saved.name:'已切换至 '+saved.name);
}
$('#new-board').onclick=()=>switchBoard(null,true);$('#board-select').onchange=e=>switchBoard(e.target.value);
const boardNameDialog=document.createElement('dialog');boardNameDialog.id='board-name-dialog';boardNameDialog.innerHTML='<form method="dialog"><h2>重命名画板</h2><input aria-label="画板名称" maxlength="60" required><div><button value="cancel" formnovalidate>取消</button><button value="save" class="primary">保存</button></div></form>';document.body.append(boardNameDialog);
$('#rename-board').onclick=()=>{boardNameDialog.querySelector('input').value=W.current(workspace).name;boardNameDialog.showModal();boardNameDialog.querySelector('input').select();};boardNameDialog.addEventListener('keydown',e=>e.stopPropagation());boardNameDialog.addEventListener('close',()=>{const name=boardNameDialog.querySelector('input').value.trim();if(boardNameDialog.returnValue!=='save'||!name)return;const next=W.snapshot(workspace,state,versions);W.current(next).name=name;if(storeWorkspace(next))renderBoards();});

function change(fn){const before=M.clone(state);try{const result=fn();if(result===false){state=before;return;}FigureConnections.sync(state,{baseline:before});checkpoint(before);render();persist();}catch(error){state=before;render();toast(error.message);throw error;}}
function toast(t){$('#toast').textContent=t;$('#toast').classList.add('visible');clearTimeout(toast.timer);toast.timer=setTimeout(()=>$('#toast').classList.remove('visible'),3000);}
function applyPalette(element){const p=palettes[state.palette],map={'#416f89':p[1],'#ce713a':p[2],'#dfeaf0':p[3],'#f7e8dc':p[4]};element.querySelectorAll('[fill],[stroke]').forEach(e=>{for(const attr of ['fill','stroke']){const old=e.getAttribute(attr);if(map[old])e.setAttribute(attr,map[old]);}});}
function renderScene(){const c=canvas(),changed=svg.getAttribute('viewBox')!==c.viewBox.join(' ');svg.setAttribute('viewBox',c.viewBox.join(' '));svg.querySelector(':scope>rect').setAttribute('width',c.width);svg.querySelector(':scope>rect').setAttribute('height',c.height);$('#board-size').textContent=c.widthMm+' × '+c.heightMm+' mm';if(changed)window.dispatchEvent(new Event('figure-canvas-change'));FigureConnections.sync(state);svg.querySelector('defs').innerHTML=state.svgDefs||'';scene.innerHTML='';groupTargets.innerHTML='';dom={};renderedMode=mode;const byParent={};Object.values(state.nodes).sort((a,b)=>(a.zIndex||0)-(b.zIndex||0)).forEach(n=>(byParent[n.parent||'root']??=[]).push(n));
 if(mode==='group')M.selectionIdsAtLevel(state,'group').forEach(id=>{const b=M.bounds(state,id);se('rect',{x:b.x-3,y:b.y-3,width:b.w+6,height:b.h+6,fill:'transparent','data-id':id,class:'group-hit'},groupTargets);});
 function draw(n,parent){const g=se('g',{'data-id':n.id,'data-type':n.type,'data-name':n.name,transform:`translate(${n.x} ${n.y}) scale(${n.scale})`},parent);if(n.connection){g.setAttribute('data-connection-from',n.connection.from.node);g.setAttribute('data-connection-to',n.connection.to.node);}dom[n.id]=g;
  if(n.type==='leaf'){const content=se('g',{transform:`translate(${-n.originX||0} ${-n.originY||0})`},g);content.innerHTML=n.markup||assets[n.asset]?.markup||'';if(n.textOverride!==undefined){const text=content.querySelector('text');if(text)FigureCanvasText.write(text,n.textOverride);}
   content.querySelectorAll('*').forEach(e=>e.style.pointerEvents='all');if(!n.customPaint)applyPalette(content);if(n.appearance)FigureObjectEdit.paint(content,n.appearance);
  }else{if(n.type==='component'&&mode==='component')se('rect',{x:0,y:0,width:n.w,height:n.h,fill:'transparent','data-component-hit':n.id},g);(byParent[n.id]||[]).forEach(c=>draw(c,g));}
 }
 (byParent.root||[]).forEach(n=>draw(n,scene));drawOverlay();window.dispatchEvent(new Event('figure-scene-change'));
}
function drawOverlay(){overlay.innerHTML='';const ids=selected();if(ids.length>1){const b=M.selectionBounds(state);se('rect',{x:b.x-5,y:b.y-5,width:b.w+10,height:b.h+10,class:'selection-union'},overlay);}ids.forEach(id=>{const b=M.bounds(state,id);se('rect',{x:b.x-3,y:b.y-3,width:b.w+6,height:b.h+6,class:'selection-outline','data-locked':!M.movable(state,[id])},overlay);});state.comments.forEach((c,i)=>{const targets=c.targets.filter(id=>state.nodes[id]);if(!targets.length)return;const b=M.union(targets.map(id=>M.bounds(state,id))),g=se('g',{class:'comment-marker','data-comment':c.id},overlay),x=Math.min(canvas().width-12,b.x+b.w+7),y=Math.max(12,b.y-7);se('circle',{cx:x,cy:y,r:10},g);se('text',{x,y:y+4},g).textContent=i+1;});
 for(const guide of drag?.guides||[]){const vertical=guide.dimension==='x';se('line',{x1:vertical?guide.coordinate:guide.from,y1:vertical?guide.from:guide.coordinate,x2:vertical?guide.coordinate:guide.to,y2:vertical?guide.to:guide.coordinate,class:'snap-guide','data-snap-guide':guide.dimension},overlay);}
 for(const id of ids){const n=state.nodes[id],wire=n.connection?n:Object.values(state.nodes).find(c=>c.parent===id&&c.connection);if(wire)for(const end of [wire.connection.from,wire.connection.to]){const p=FigureConnections.anchor(state,end);se('circle',{cx:p.x,cy:p.y,r:4,fill:'#fff',stroke:'#416f89','stroke-width':1.5,'pointer-events':'none'},overlay);}}
 if(drag?.type==='box'&&drag.current){const b=boxBetween(drag.start,drag.current);se('rect',{x:b.x,y:b.y,width:b.w,height:b.h,class:'marquee'},overlay);}}
function icon(n){return n.type==='leaf'?(n.kind==='text'?'T':n.kind==='image'?'▧':'◇'):(n.kind==='arrow'?'↗':n.kind==='image'?'▧':n.kind==='label'?'T':'◈');}
function renderTree(){const ids=selected(),filter=search.toLowerCase();let html='';
 for(const {id:group,name}of Object.values(state.nodes).filter(n=>n.type==='section')){const all=Object.values(state.nodes).filter(n=>n.parent===group);if(!all.length)continue;const rows=all.filter(n=>!filter||n.name.toLowerCase().includes(filter)||M.descendants(state,n.id).some(id=>state.nodes[id].name.toLowerCase().includes(filter)));if(!rows.length)continue;const open=expanded.has(group)||!!filter,allSelected=ids.includes(group)||all.every(n=>ids.includes(n.id));html+=`<div class="layer-group"><div class="group-row ${allSelected?'group-selected':''}"><button class="group-toggle" data-expand-group="${group}" aria-label="展开${name}" aria-expanded="${open}">${open?'▾':'▸'}</button><button class="group-select" data-select-group="${group}" title="选中整个分组">${name}<span>${state.nodes[group].locked?'锁 · ':''}${all.length}</span></button></div>`;
  if(open)for(const n of rows){const children=Object.values(state.nodes).filter(c=>c.parent===n.id),openChild=expandedComponents.has(n.id)||filter&&children.some(c=>c.name.toLowerCase().includes(filter));html+=`<div class="component-row"><button class="expand" data-expand="${n.id}" aria-expanded="${!!openChild}" aria-label="展开${esc(n.name)}">${openChild?'▾':'▸'}</button><button class="layer ${ids.includes(n.id)?'selected':''} ${M.commentsFor(state,[n.id]).length?'has-comment':''}" data-select="${n.id}"><span class="type-icon">${icon(n)}</span><span class="label">${esc(n.name)}</span><span class="layer-lock">${M.locked(state,n.id)?'锁':''}</span></button></div>`;
   if(openChild)for(const child of children)html+=`<button class="layer primitive-row ${ids.includes(child.id)?'selected':''}" data-select="${child.id}"><span class="type-icon">${icon(child)}</span><span class="label">${esc(child.name)}</span><span class="layer-lock">${M.locked(state,child.id)?'锁':''}</span></button>`;
  }html+='</div>';
 }
 const oldScroll=$('#layers').scrollTop;$('#layers').innerHTML=html;$('#layers').scrollTop=oldScroll;$('#object-count').textContent=Object.values(state.nodes).filter(n=>n.type==='component').length+' 组件';
}
function renderComments(){const related=new Set(M.commentsFor(state,selected()).map(c=>c.id));$('#comment-count').textContent=state.comments.length;$('#comment-list').innerHTML=state.comments.length?state.comments.map((c,i)=>`<div class="comment-card ${related.has(c.id)?'selected-comment':''}"><span class="comment-badge">${i+1}</span><div class="comment-body"><button class="comment-locate" data-locate="${c.id}">${c.targets.map(id=>esc(state.nodes[id]?.name||'已删除对象')).join(' ＋ ')} ↗</button><p>${esc(c.text)}</p></div><button class="delete-comment" data-delete-comment="${c.id}" aria-label="删除意见 ${i+1}">×</button></div>`).join(''):'<div class="empty-comments">暂无意见</div>';}
function renderInspector(){const ids=selected(),n=ids.length===1?state.nodes[ids[0]]:null,b=M.selectionBounds(state),canMove=ids.length&&M.movable(state,ids);
 $('#object-width').value=ids.length?Number(b.w.toFixed(1)):'';$('#object-height').value=ids.length?Number(b.h.toFixed(1)):'';
 $('#object-appearance').querySelectorAll('input,button').forEach(e=>e.disabled=!canMove);if(ids.length&&ids.every(id=>!M.locked(state,id)))$('#object-appearance .object-paints').querySelectorAll('input,button').forEach(e=>e.disabled=false);
 $('#selected-title').textContent=n?n.name:ids.length?`已选 ${ids.length} 项`:'选择一个对象';$('#selection-tag').textContent=n?.type==='leaf'?'ELEMENT':n?.type==='section'?'GROUP':ids.length>1?'MULTI':'COMPONENT';
 $('#selected-chips').innerHTML=ids.length>1?ids.map(id=>`<span class="selection-chip">${esc(state.nodes[id].name)}<button data-deselect="${id}" aria-label="取消选择${esc(state.nodes[id].name)}">×</button></span>`).join(''):'';
 $('#lock').disabled=!ids.length;$('#lock').setAttribute('aria-checked',ids.length&&ids.every(id=>state.nodes[id].locked)?'true':ids.some(id=>M.locked(state,id))?'mixed':'false');
 $('#position-x').value=ids.length?Math.round(b.x):'';$('#position-y').value=ids.length?Math.round(b.y):'';$('#position-x').disabled=$('#position-y').disabled=!canMove;
 $('#scale').disabled=!n||!canMove;$('#scale').value=n?n.scale*100:100;$('#scale-value').textContent=n?Math.round(n.scale*100)+'%':'拖动控制点缩放';
 $('#text-controls').hidden=!(n?.type==='leaf'&&n.kind==='text');if(!$('#text-controls').hidden)$('#element-text').value=nodeText(n);
 $('#note-label').textContent=ids.length>1?`共同意见 · ${ids.length} 项`:'修改意见';$('#note').value=state.drafts[draftKey()]||'';$('#note').disabled=$('#add-comment').disabled=!ids.length;
 const relatedComments=M.commentsFor(state,ids).length;$('#scope-note').textContent=relatedComments?`${relatedComments} 条相关意见`:'';$('#scope-note').hidden=!relatedComments;
 $('#selection-status').textContent=`${{group:'分组',component:'组件',primitive:'图元'}[mode]}模式 · 已选 ${ids.length} 项`;
 $('#mode-group').classList.toggle('active',mode==='group');$('#mode-component').classList.toggle('active',mode==='component');$('#mode-primitive').classList.toggle('active',mode==='primitive');$('#box-select').classList.toggle('active',boxTool);
 $('#replace-template').disabled=!(n?.type==='component')||!canMove;$('#replace-template').title=n?.type==='section'?'切换组件模式后，选择组内一个组件替换':n?.type==='leaf'?'请先选择所属组件':ids.length>1?'模板替换一次作用于一个组件':'';
 $('#replace-template').textContent=n?.type==='section'?'选择组内组件后替换':'替换所选组件';
 $('#undo').disabled=!undo.length;$('#redo').disabled=!redo.length;
}
function renderVersions(){$('#version-count').textContent=versions.length+1;$('#versions').innerHTML='<button class="version" data-version="initial">空白画板</button>'+versions.map((v,i)=>`<button class="version" data-version="${i}">画板版本 ${i+1}<span>${v.time}</span></button>`).reverse().join('');}
function renderUI(){renderBoards();const title=state.document?.title||'未命名';$('#project-title').textContent=title;$('#paper-name').textContent=title;$('#purpose').value=state.purpose||initial.purpose;$('#board-purpose').textContent=$('#purpose').value.split(' · ')[0];drawOverlay();renderTree();renderInspector();renderComments();renderVersions();renderPalettes();window.dispatchEvent(new Event('figure-selection-change'));}
function render(){renderScene();renderUI();}
function pick(ids,add=false){M.choose(state,ids,add);if(renderedMode!==mode)renderScene();renderUI();persist();}
function setMode(next){mode=next;boxTool=false;state.selection=M.roots(state,state.selection.map(id=>M.idAtLevel(state,id,next)).filter(Boolean));render();}
function targetId(target,level=mode){const g=target.closest('[data-id]');return g?M.idAtLevel(state,g.dataset.id,level):null;}
function point(e){return new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse());}
function boxBetween(a,b){return{x:Math.min(a.x,b.x),y:Math.min(a.y,b.y),w:Math.abs(a.x-b.x),h:Math.abs(a.y-b.y)};}
function locateComment(id){const c=state.comments.find(c=>c.id===id);if(c){FigureWorkbench.showComments();pick(c.targets);}}
svg.addEventListener('pointerdown',e=>{if(e.button!==0)return;const marker=e.target.closest('[data-comment]');if(marker){locateComment(marker.dataset.comment);return;}const p=point(e),id=boxTool?null:targetId(e.target);if(!id){drag={type:'box',pointerId:e.pointerId,start:p,current:p,add:e.shiftKey,beforeSelection:[...state.selection]};svg.setPointerCapture(e.pointerId);e.preventDefault();return;}
 if(e.shiftKey){pick([id],true);return;}if(!state.selection.includes(id))pick([id]);if(!M.movable(state,selected())){toast('选区包含锁定对象，请解锁后再移动。');return;}drag={type:'move',pointerId:e.pointerId,start:p,before:M.clone(state),bounds:M.selectionBounds(state),targets:FigureArrange.targets(state,selected(),mode),moved:false,guides:[],origins:selected().map(id=>({id,x:state.nodes[id].x,y:state.nodes[id].y,parentScale:state.nodes[id].parent?M.world(state,state.nodes[id].parent).scale:1}))};svg.setPointerCapture(e.pointerId);e.preventDefault();
});
let dragFrame=0,pendingDrag=null;
function updateDrag(){
 dragFrame=0;const e=pendingDrag;pendingDrag=null;if(!drag||!e)return;const p=point(e);
 if(drag.type==='box'){drag.current=p;drawOverlay();return;}
 const dx=p.x-drag.start.x,dy=p.y-drag.start.y;if(!drag.moved&&Math.abs(dx)+Math.abs(dy)<1)return;
 const matrix=svg.getScreenCTM(),z=Math.hypot(matrix.a,matrix.b)||1,c=canvas(),move=FigureArrange.snap(drag.bounds,dx,dy,drag.targets,z,{width:c.width,height:c.height,enabled:snapping&&!e.ctrlKey&&!e.metaKey,axis:e.shiftKey?(Math.abs(dx)>=Math.abs(dy)?'x':'y'):null});
 const previous=drag.origins.map(({id})=>({id,x:state.nodes[id].x,y:state.nodes[id].y}));
 for(const origin of drag.origins){const n=state.nodes[origin.id];n.x=origin.x+move.dx/origin.parentScale;n.y=origin.y+move.dy/origin.parentScale;}
 try{FigureConnections.sync(state,{baseline:drag.before});}catch(error){for(const origin of previous)Object.assign(state.nodes[origin.id],origin);toast(error.message);return;}
 for(const origin of drag.origins){const n=state.nodes[origin.id];dom[n.id].setAttribute('transform',`translate(${n.x} ${n.y}) scale(${n.scale})`);}
 for(const n of Object.values(state.nodes))if(n.connection){const g=dom[n.id],content=g?.firstElementChild;if(content){g.setAttribute('transform',`translate(${n.x} ${n.y}) scale(${n.scale})`);content.setAttribute('transform',`translate(${-n.originX||0} ${-n.originY||0})`);if(content.__connectionMarkup!==n.markup){content.innerHTML=n.markup;if(!n.customPaint)applyPalette(content);if(n.appearance)FigureObjectEdit.paint(content,n.appearance);content.__connectionMarkup=n.markup;}}}
 drag.guides=move.guides;drag.moved=true;
 M.withGeometry(state,()=>{if(mode==='group')for(const hit of groupTargets.children){const b=M.bounds(state,hit.dataset.id);for(const[k,v]of Object.entries({x:b.x-3,y:b.y-3,width:b.w+6,height:b.h+6}))hit.setAttribute(k,v);}drawOverlay();window.dispatchEvent(new Event('figure-scene-change'));});
}
svg.addEventListener('pointermove',e=>{if(!drag)return;pendingDrag={clientX:e.clientX,clientY:e.clientY,ctrlKey:e.ctrlKey,metaKey:e.metaKey,shiftKey:e.shiftKey};if(!dragFrame)dragFrame=requestAnimationFrame(updateDrag);});
function finishDrag(e,cancel=false){if(!drag)return;if(dragFrame){cancelAnimationFrame(dragFrame);dragFrame=0;}if(!cancel)updateDrag();pendingDrag=null;const d=drag;drag=null;if(svg.hasPointerCapture(d.pointerId))svg.releasePointerCapture(d.pointerId);if(cancel){if(d.type==='move')state=d.before;else state.selection=d.beforeSelection;}else if(d.type==='move'&&d.moved)checkpoint(d.before);else if(d.type==='box'){const b=boxBetween(d.start,d.current),ids=b.w+b.h>5?M.marquee(state,b,mode):[];state.selection=d.add?M.roots(state,[...d.beforeSelection,...ids]):ids;boxTool=false;}renderScene();renderUI();persist();}
svg.addEventListener('pointerup',e=>finishDrag(e));svg.addEventListener('pointercancel',e=>finishDrag(e,true));
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&drag){e.preventDefault();e.stopImmediatePropagation();finishDrag(null,true);}},true);
window.addEventListener('blur',()=>{if(drag)finishDrag(null,true);});
svg.addEventListener('dblclick',e=>{const next=mode==='group'?'component':'primitive',id=targetId(e.target,next);if(id){mode=next;const n=state.nodes[id],component=n.type==='leaf'?state.nodes[n.parent]:n;expanded.add(component.parent);if(next==='primitive')expandedComponents.add(component.id);pick([id]);}else if(mode==='group'){setMode('component');toast('组件模式');}});
$('#layers').onclick=e=>{const group=e.target.closest('[data-expand-group]'),expand=e.target.closest('[data-expand]'),selectGroup=e.target.closest('[data-select-group]'),select=e.target.closest('[data-select]');if(group){const id=group.dataset.expandGroup;expanded.has(id)?expanded.delete(id):expanded.add(id);renderTree();}else if(expand){const id=expand.dataset.expand;expandedComponents.has(id)?expandedComponents.delete(id):expandedComponents.add(id);renderTree();}else if(selectGroup){mode='group';pick([selectGroup.dataset.selectGroup],e.shiftKey);}else if(select){const id=select.dataset.select;if(state.nodes[id].type==='leaf')mode='primitive';else mode='component';pick([id],e.shiftKey);}};
$('#layer-search').oninput=e=>{search=e.target.value;renderTree();};$('#selected-chips').onclick=e=>{const b=e.target.closest('[data-deselect]');if(b)pick([b.dataset.deselect],true);};
$('#mode-group').onclick=()=>setMode('group');$('#mode-component').onclick=()=>setMode('component');$('#mode-primitive').onclick=()=>setMode('primitive');$('#box-select').onclick=()=>{boxTool=!boxTool;renderInspector();};
const snapButton=document.createElement('button');snapButton.id='snap-toggle';snapButton.textContent='吸附';snapButton.title='对齐吸附 · 拖动时 Ctrl 临时关闭，Shift 限定方向';snapButton.setAttribute('aria-label','对齐吸附');snapButton.setAttribute('aria-pressed','true');$('#box-select').after(snapButton);snapButton.onclick=()=>{snapping=!snapping;snapButton.setAttribute('aria-pressed',String(snapping));};
$('#lock').onclick=()=>change(()=>{const ids=selected();if(ids.some(id=>M.ancestors(state,id).some(a=>state.nodes[a].locked))){toast('父组件已锁定，请先在图层中解锁父组件。');return false;}M.setLocks(state,ids,!ids.every(id=>state.nodes[id].locked));});
for(const axis of ['x','y'])$('#position-'+axis).onchange=e=>{const value=Number(e.target.value);if(!Number.isFinite(value))return;change(()=>{const b=M.selectionBounds(state);return M.move(state,selected(),axis==='x'?value-b.x:0,axis==='y'?value-b.y:0);});};
$('#object-position').onclick=()=>{const x=Number($('#position-x').value),y=Number($('#position-y').value);if(!Number.isFinite(x)||!Number.isFinite(y))return;change(()=>{const b=M.selectionBounds(state);return M.move(state,selected(),x-b.x,y-b.y);});};
$('#scale').oninput=e=>{const ids=selected();if(ids.length!==1||!M.movable(state,ids))return;const previous=M.clone(state);if(!scaleBefore)scaleBefore=previous;M.resize(state,ids[0],Number(e.target.value)/100);try{FigureConnections.sync(state,{baseline:scaleBefore});}catch(error){state=previous;toast(error.message);}const n=state.nodes[ids[0]];e.target.value=n.scale*100;renderScene();$('#scale-value').textContent=Math.round(n.scale*100)+'%';};$('#scale').onchange=()=>{if(scaleBefore){if(FigureCommands.diff(scaleBefore,state).length)checkpoint(scaleBefore);scaleBefore=null;render();persist();}};
$('#apply-text').onclick=()=>{const n=state.nodes[selected()[0]];if(!n||n.kind!=='text'||M.locked(state,n.id))return;const value=$('#element-text').value;change(()=>{const g=se('g');g.innerHTML=leafMarkup(n);const text=g.querySelector('text');if(!text)return false;FigureCanvasText.write(text,value);n.markup=g.innerHTML;delete n.textOverride;n.name=value||'空标签';renderScene();measureLeaf(n.id);});};
function measureLeaf(id){const n=state.nodes[id],g=dom[id];if(!g||n.type!=='leaf')return;const b=g.firstElementChild.getBBox();n.x+=(b.x-n.originX)*n.scale;n.y+=(b.y-n.originY)*n.scale;n.originX=b.x;n.originY=b.y;n.w=Math.max(1,b.width);n.h=Math.max(1,b.height);}
function leafMarkup(n){return n.markup||assets[n.asset]?.markup||'';}
for(const axis of ['width','height'])$('#object-'+axis).oninput=()=>{if(!$('#object-ratio').checked)return;const b=M.selectionBounds(state),v=Number($('#object-'+axis).value);if(b.w&&b.h)$('#object-'+(axis==='width'?'height':'width')).value=Number((axis==='width'?v*b.h/b.w:v*b.w/b.h).toFixed(2));};
$('#object-resize').onclick=()=>{change(()=>{const ok=FigureObjectEdit.resize(state,selected(),Number($('#object-width').value),Number($('#object-height').value),leafMarkup);if(!ok)toast('尺寸无效、超出画布或选区已锁定');return ok;});};
function paintSelected(options){change(()=>{if(!selected().length||selected().some(id=>[id,...M.descendants(state,id)].some(k=>M.locked(state,k))))return false;for(const id of FigureObjectEdit.leaves(state,selected())){const n=state.nodes[id];if(n.equationContent&&state.nodes[n.parent]?.equation&&/^#[0-9a-f]{6}$/i.test(options.fill||''))state.nodes[n.parent].equation.color=options.fill;if(n.connection){if(options.stroke)n.connection.color=options.stroke;if(options.strokeWidth!=null)n.connection.width=options.strokeWidth;if(options.opacity!=null)n.connection.opacity=options.opacity;n.customPaint=true;continue;}const container=document.createElementNS(NS,'g');container.innerHTML=leafMarkup(n);if(n.appearance){FigureObjectEdit.paint(container,n.appearance);delete n.appearance;}let wrapper=container;if(container.children.length===1&&container.firstElementChild.hasAttribute('data-object-paint'))wrapper=container.firstElementChild;wrapper.setAttribute('data-object-paint','true');FigureObjectEdit.paint(wrapper,options);n.markup=new XMLSerializer().serializeToString(wrapper);n.customPaint=true;}return true;});}
$('#object-split').onclick=()=>{const ids=selected();if(ids.length!==1||state.nodes[ids[0]].type!=='leaf'){toast('请在图元模式选中一个含多个形状的图元');return;}const id=ids[0],n=state.nodes[id];if(n.connection){toast('绑定连线请通过模块接口调整');return;}if(!M.movable(state,ids)||state.comments.some(c=>c.targets.includes(id))){toast('请先解除锁定并处理该图元上的意见');return;}const pieces=[...dom[id].querySelectorAll('path,rect,circle,ellipse,line,polygon,polyline,text,image')].filter(e=>!e.closest('defs,clipPath,mask,marker'));if(pieces.length<2){toast('这个图元已经是单个形状');return;}if(dom[id].querySelector('defs,clipPath,mask,filter')||dom[id].querySelector('[clip-path],[mask],[filter]')){toast('含裁剪或特效，暂不支持拆分');return;}change(()=>{const parentWorld=n.parent?M.world(state,n.parent):{x:0,y:0,scale:1},newNodes=[];for(const e of pieces){const matrix=svg.getScreenCTM().inverse().multiply(e.getScreenCTM()),b=M.transformBox(bbox(e),matrix),copy=e.cloneNode(true);for(const attr of ['fill','fill-opacity','stroke','stroke-opacity','stroke-width','stroke-linejoin','stroke-linecap','font-size','font-family','font-weight','text-anchor'])copy.setAttribute(attr,getComputedStyle(e).getPropertyValue(attr));let opacity=1;for(let ancestor=e;ancestor&&ancestor!==dom[id];ancestor=ancestor.parentElement)opacity*=Number(getComputedStyle(ancestor).opacity)||0;copy.setAttribute('opacity',opacity);copy.removeAttribute('transform');const local=`matrix(${matrix.a/parentWorld.scale} ${matrix.b/parentWorld.scale} ${matrix.c/parentWorld.scale} ${matrix.d/parentWorld.scale} ${(matrix.e-parentWorld.x)/parentWorld.scale} ${(matrix.f-parentWorld.y)/parentWorld.scale})`,x=(b.x-parentWorld.x)/parentWorld.scale,y=(b.y-parentWorld.y)/parentWorld.scale,leafId='split-element-'+state.nextId++;newNodes.push({id:leafId,parent:n.parent,type:'leaf',kind:e.localName,name:e.localName==='text'?e.textContent:'拆分 · '+e.localName,x,y,w:b.w/parentWorld.scale,h:b.h/parentWorld.scale,originX:x,originY:y,scale:1,locked:false,customPaint:true,markup:`<g transform="${local}">${new XMLSerializer().serializeToString(copy)}</g>`});}const ordered={};for(const[k,v]of Object.entries(state.nodes)){if(k===id)newNodes.forEach(n=>ordered[n.id]=n);else ordered[k]=v;}state.nodes=ordered;state.selection=newNodes.map(n=>n.id);mode='primitive';});toast('图元已拆分');};
$('#object-set-fill').onclick=()=>paintSelected({fill:$('#object-fill').value});$('#object-no-fill').onclick=()=>paintSelected({fill:'none'});
$('#object-set-stroke').onclick=()=>paintSelected({stroke:$('#object-stroke').value});$('#object-set-text').onclick=()=>paintSelected({textColor:$('#object-text-color').value});
$('#object-set-line').onclick=()=>{const v=Number($('#object-stroke-width').value);if(Number.isFinite(v)&&v>=0&&v<=20)paintSelected({strokeWidth:v});};
$('#object-set-opacity').onclick=()=>{const v=Number($('#object-opacity').value);if(Number.isFinite(v)&&v>=0&&v<=100)paintSelected({opacity:v/100});};
$('#note').oninput=e=>{state.drafts[draftKey()]=e.target.value;persist();};
$('#add-comment').onclick=()=>{const text=$('#note').value;if(!text.trim()){toast('请先写下修改意见。');return;}change(()=>{M.addComment(state,selected(),text);delete state.drafts[draftKey()];});toast('意见已保存');};
$('#comment-list').onclick=e=>{const locate=e.target.closest('[data-locate]'),del=e.target.closest('[data-delete-comment]');if(locate)locateComment(locate.dataset.locate);if(del)change(()=>state.comments=state.comments.filter(c=>c.id!==del.dataset.deleteComment));};
function undoAction(){if(!undo.length)return;redo.push(M.clone(state));state=undo.pop();render();persist();window.dispatchEvent(new Event('figure-document-change'));}function redoAction(){if(!redo.length)return;undo.push(M.clone(state));state=redo.pop();render();persist();window.dispatchEvent(new Event('figure-document-change'));}$('#undo').onclick=undoAction;$('#redo').onclick=redoAction;
document.addEventListener('keydown',e=>{if(e.target.matches('input,textarea,select')||$('#task-dialog').open||$('#library-dialog').open||$('#inspiration-dialog').open)return;if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='z'){e.preventDefault();e.shiftKey?redoAction():undoAction();return;}if(e.key==='Escape'){boxTool=false;pick([]);return;}const dirs={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]};if(dirs[e.key]&&selected().length){e.preventDefault();const d=dirs[e.key],step=e.shiftKey?10:1;change(()=>M.move(state,selected(),d[0]*step,d[1]*step));}});
$('#save-version').onclick=()=>{versions.push({time:new Date().toLocaleTimeString('zh-CN',{hour:'2-digit',minute:'2-digit'}),state:M.clone(state)});if(versions.length>10)versions.shift();persist();renderVersions();toast('版本已保存');};$('#versions').onclick=e=>{const b=e.target.closest('[data-version]');if(!b)return;change(()=>state=b.dataset.version==='initial'?M.clone(initial):M.clone(versions[Number(b.dataset.version)].state));};$('#reset-view').onclick=()=>{change(()=>{const {document,purpose,palette,canvas}=state;state={...FigureScene.blank(),document,purpose,palette,canvas};});toast('画板已清空');};
function templateOptions(){const base={label:$('#template-label').value,depth:Number($('#template-depth').value),color:$('#template-color').value,accent:palettes[state.palette][2]};if(T.foundationIndex?.has(templateId))Object.assign(base,{strokeWidth:Number($('#foundation-stroke').value),fillOpacity:Number($('#foundation-fill').value)/100,lineStyle:$('#foundation-line').value});return base;}
function templateRecord(){const t=T.catalog.find(t=>t.id===templateId);return{id:templateId,...templateOptions(),semanticType:t.semanticType,invariant:t.invariant||t.recipe?.invariant||t.hint,inputs:t.inputs||null,outputs:t.outputs||null,relations:t.edges||null,source:t.source?T.sources[t.source]:null,visualReference:t.visualReference||null,semanticReview:t.semanticType==='foundation'?'not_applicable':'pending'};}
function renderTemplates(){const filter=$('#template-filter').value||'all',query=$('#template-search').value.trim().toLowerCase(),source=$('#library-source-filter').value||'all',view=$('#library-view-filter').value||'all';
 const items=T.selectCatalog({category:filter,query,source,view});
 $('#library-source-filter').disabled=['foundations','paper-patterns'].includes(view);
 const pages=Math.max(1,Math.ceil(items.length/libraryPageSize));libraryPage=Math.min(libraryPage,pages-1);const visible=items.slice(libraryPage*libraryPageSize,(libraryPage+1)*libraryPageSize);
 const cards=visible.map(t=>`<button class="template-card ${t.id===templateId?'selected-template':''}" data-template="${t.id}" title="${esc(t.hint)}">${T.markup(t.id,{label:t.id==='label'?'Label':'',color:'#65815a'})}<strong>${esc(t.name)}</strong><span class="template-category">${T.categories[t.category]} · ${t.semanticType==='component'?'基础组件':t.semanticType==='foundation'?'基础要素':t.semanticType==='visual-pattern'?'画法重构':'机制'}${t.source?' · '+esc(T.sources[t.source].venue):''}</span></button>`).join('')||'<p class="library-empty">没有匹配方案，请调整关键词、论文或构图筛选。</p>';
 $('#templates').innerHTML=cards;$('#library-grid').innerHTML=cards;$('#library-count').textContent=`${items.length} 个匹配条目`;$('#library-results').textContent=`${items.length} 个匹配方案`;
 for(const prefix of ['template','library']){$('#'+prefix+'-page').textContent=`${libraryPage+1} / ${pages}`;$('#'+prefix+'-prev').disabled=libraryPage===0;$('#'+prefix+'-next').disabled=libraryPage>=pages-1;}
 $('#library-filter').value=filter;$('#library-search').value=$('#template-search').value;previewTemplate();}
function previewTemplate(){const t=T.catalog.find(t=>t.id===templateId);$('#insert-template').textContent=t.semanticType==='foundation'?'在画板绘制':'插入为新组件 ＋';$('#foundation-options').hidden=t.semanticType!=='foundation';if(t.semanticType==='foundation'&&foundationSizedId!==t.id){foundationSizedId=t.id;$('#foundation-width').value=t.preferredSize.w;$('#foundation-height').value=t.preferredSize.h;}$('#foundation-fill-value').textContent=$('#foundation-fill').value+'%';$('#template-preview').innerHTML=T.markup(t.id,templateOptions());$('#template-name').textContent=t.name+' · '+t.ref;$('#template-hint').textContent=t.hint+(t.inputs?'\n输入：'+t.inputs.join('、')+'\n输出：'+t.outputs.join('、'):'')+(t.edges?.some(e=>e.role!=="data")?'\n实线：前向数据；虚线：'+[...new Set(t.edges.filter(e=>e.role!=="data").map(e=>({constraint:'约束',supervision:'监督',parameter:'参数更新',schedule:'阶段控制',control:'控制条件'}[e.role])))].join(' / '):'');$('#template-depth').disabled=!t.depth;const source=t.source&&T.sources[t.source];$('#template-source').innerHTML=t.semanticType==='foundation'?'<small>基础要素</small>':t.visualReference?`<a href="${esc(t.visualReference.sourceUrl)}" target="_blank" rel="noopener">${esc(t.visualReference.sourceTitle)} ↗</a><small>${esc(t.visualReference.figure)}</small>`:source?`<a href="${esc(source.url)}" target="_blank" rel="noopener noreferrer">${esc(source.title)} ↗</a><small>${source.venue} ${source.year}</small>`:`<small>${t.semanticType==='component'?'基础组件':'通用机制'}</small>`;}
function chooseTemplate(e){const b=e.target.closest('[data-template]');if(!b)return;templateId=b.dataset.template;const t=T.catalog.find(t=>t.id===templateId);$('#template-label').value=t.semanticType==='foundation'?t.label:(t.label||t.name);renderTemplates();drawController?.activate(t.semanticType==='foundation'?t:null);if($('#library-dialog').open){$('#library-dialog').close();$('#template-detail').scrollIntoView({block:'nearest'});}}
function resetLibrary(){libraryPage=0;renderTemplates();}
function chooseCategory(value){$('#template-filter').value=value;if(value.startsWith('f-'))$('#library-view-filter').value='foundations';else if(value==='paper-inspired')$('#library-view-filter').value='paper-patterns';else if(value!=='all'&&['foundations','paper-patterns'].includes($('#library-view-filter').value))$('#library-view-filter').value='families';resetLibrary();}
$('#templates').onclick=chooseTemplate;$('#library-grid').onclick=chooseTemplate;$('#template-filter').onchange=e=>chooseCategory(e.target.value);$('#template-search').oninput=resetLibrary;
$('#library-filter').onchange=e=>chooseCategory(e.target.value);$('#library-search').oninput=e=>{$('#template-search').value=e.target.value;resetLibrary();};
$('#library-source-filter').onchange=resetLibrary;$('#library-view-filter').onchange=()=>{$('#template-filter').value='all';resetLibrary();};
for(const prefix of ['template','library']){for(const [direction,delta]of [['prev',-1],['next',1]])$('#'+prefix+'-'+direction).onclick=()=>{libraryPage+=delta;renderTemplates();$('#templates').scrollTop=0;$('#library-grid').scrollTop=0;};}
$('#open-library').onclick=()=>{$('#library-dialog').showModal();};$('#close-library').onclick=()=>$('#library-dialog').close();$('#library-dialog').onclick=e=>{if(e.target===$('#library-dialog'))$('#library-dialog').close();};
$('#open-foundations').onclick=()=>{switchTab('templates');$('#template-filter').value='all';$('#template-search').value='';$('#library-source-filter').value='all';$('#library-view-filter').value='foundations';resetLibrary();$('#library-dialog').showModal();};
for(const field of ['template-label','template-depth','template-color','foundation-stroke','foundation-fill','foundation-line'])$('#'+field).oninput=previewTemplate;
function materializeTemplate(parentId,box,source=null,native=false){const scratch=se('g',{opacity:0,'pointer-events':'none'},svg);scratch.innerHTML=source||T.markup(templateId,templateOptions());const inner=scratch.querySelector('svg');inner.setAttribute('width',320);inner.setAttribute('height',240);
 const inverse=inner.getScreenCTM().inverse(),pieces=[...inner.querySelectorAll('path,rect,circle,ellipse,line,polygon,polyline,text')].map(e=>{const b=bbox(e),m=inverse.multiply(e.getScreenCTM()),clone=e.cloneNode(true);clone.removeAttribute('transform');return{e,b:M.transformBox(b,m),markup:`<g transform="matrix(${m.a} ${m.b} ${m.c} ${m.d} ${m.e} ${m.f})">${clone.outerHTML}</g>`};});
 const natural=M.union(pieces.map(p=>p.b)),scale=native?1:Math.min(box.w/natural.w,box.h/natural.h),nodes=[];
 for(const {e,b,markup}of pieces){const tag=e.localName,id='insert-element-'+state.nextId++;nodes.push({id,parent:parentId,type:'leaf',kind:tag,name:tag==='text'?e.textContent:({path:'路径',rect:'矩形'}[tag]||tag)+' · 模板',x:(b.x-(native?0:natural.x))*scale,y:(b.y-(native?0:natural.y))*scale,w:b.w,h:b.h,originX:b.x,originY:b.y,scale,locked:false,markup});}scratch.remove();return nodes;}
$('#replace-template').onclick=()=>{const ids=selected(),n=state.nodes[ids[0]];if(ids.length!==1||n?.type!=='component')return;const old=M.descendants(state,n.id);if(state.comments.some(c=>c.targets.some(id=>old.includes(id)))){toast('内部图元已有意见，请先处理这些意见；组件级意见会保留。');return;}change(()=>{const newNodes=materializeTemplate(n.id,{w:n.w,h:n.h}),result=M.replaceChildren(state,n.id,newNodes);if(!result.ok){toast(result.reason);return false;}n.template=templateRecord();n.kind=T.catalog.find(t=>t.id===templateId).kind;mode='component';});toast('组件已替换');};
$('#insert-template').onclick=()=>{const chosen=T.catalog.find(t=>t.id===templateId);if(chosen.semanticType==='foundation'){drawController.activate(chosen);return;}change(()=>{const t=T.catalog.find(t=>t.id===templateId),size=t.semanticType==='foundation'?{w:Math.max(16,Math.min(500,Number($('#foundation-width').value)||t.preferredSize.w)),h:Math.max(16,Math.min(400,Number($('#foundation-height').value)||t.preferredSize.h))}:{w:160,h:120};const id='custom-component-'+state.nextId++,label=$('#template-label').value||T.catalog.find(t=>t.id===templateId).name;const b=selected().length?M.selectionBounds(state):{x:450,y:260,w:0,h:0};const n={id,parent:'custom',name:label,kind:T.catalog.find(t=>t.id===templateId).kind,type:'component',x:Math.min(canvas().width-size.w,b.x+b.w+20),y:Math.min(canvas().height-size.h,Math.max(20,b.y)),w:size.w,h:size.h,scale:1,locked:false,template:templateRecord()};state.nodes[id]=n;materializeTemplate(id,size).forEach(leaf=>state.nodes[leaf.id]=leaf);fitInsertedComponent(id,{x:b.x+b.w+20,y:b.y});state.selection=[id];expanded.add('custom');mode='component';});};
function fitInsertedComponent(id,at){const n=state.nodes[id],c=canvas(),p=M.world(state,n.parent);let b=M.bounds(state,id);n.scale*=Math.min(1,c.width/b.w,c.height/b.h);b=M.bounds(state,id);n.x+=(Math.max(0,Math.min(c.width-b.w,at.x))-b.x)/p.scale;n.y+=(Math.max(0,Math.min(c.height-b.h,at.y))-b.y)/p.scale;}
function renderPalettes(){$('#palettes').innerHTML=palettes.map((p,i)=>`<button class="palette ${state.palette===i?'active':''}" data-palette="${i}" aria-label="${p[0]}" title="${p[0]}">${['#293930',p[1],p[2]].map(c=>`<i style="background:${c}"></i>`).join('')}</button>`).join('');}
$('#palettes').onclick=e=>{const b=e.target.closest('[data-palette]');if(b)change(()=>state.palette=Number(b.dataset.palette));};
function switchTab(tab){FigureWorkbench.showPanel(tab==='templates'?'assets':'properties');}
function snapshot(){const copy=svg.cloneNode(true);copy.querySelectorAll('[data-editor]').forEach(n=>n.remove());copy.querySelectorAll('[data-component-hit]').forEach(n=>n.remove());copy.setAttribute('width',canvas().widthMm+'mm');copy.setAttribute('height',canvas().heightMm+'mm');return new XMLSerializer().serializeToString(copy);}
function task(taskType='edit'){const ids=taskType==='generate'?Object.values(state.nodes).filter(n=>!n.parent).map(n=>n.id):selected(),expandedIds=[...new Set(ids.flatMap(id=>[id,...M.descendants(state,id)]))],comments=M.commentsFor(state,ids),pending=state.drafts[draftKey()]?.trim();return{schema:'paper-figure-workbench/0.5',skill:'paper-vector-figures',taskType,paper:state.document?.title||'',paperContent:state.document?.content||'',generationPrompt:state.document?.prompt||'',stage:'prepared_not_submitted',scope:ids.map(id=>({id,name:state.nodes[id].name,type:state.nodes[id].type,parent:state.nodes[id].parent,bounds:M.bounds(state,id)})),editableObjectIds:expandedIds,comments,pendingSelectionNote:taskType==='generate'?(state.document?.prompt||''):pending||null,relatedContext:[...new Set(comments.flatMap(c=>c.targets).filter(id=>!expandedIds.includes(id)))],preserveUnselected:true,instructions:(taskType==='generate'?'根据文档、提示词与当前画板生成图片。空画板从零开始；已有组件表达布局和内容意图。':'')+'结合论文与 skill 修改 scope 内的对象。选中分组或组件时，editableObjectIds 包含其内部对象；其中的位置与尺寸锁定仍须遵守。connection 描述模块接口与关系，程序会自动更新绑定连线，不要直接重绘或删除这些连线。共同意见须整体理解；若意见关联范围超出本次选区，先指出冲突，不自动扩大修改范围。模板只提供示意结构，不代表论文事实。保留未选对象。',scene:state.nodes,canvas:FigureCanvasSize.read(state),currentSvg:snapshot()};}
let preparedTask=null;function showTask(){if(!selected().length){toast('请先选择一个或多个对象。');return;}preparedTask=task();const {currentSvg,scene,...brief}=preparedTask;$('#task-content').textContent=JSON.stringify({...brief,lockedObjects:Object.values(scene).filter(n=>n.locked).map(n=>({id:n.id,name:n.name})),attachedSvg:`当前 SVG 已附加到下载任务（${Math.round(currentSvg.length/1024)} KB），预览省略图像编码。`},null,2);$('#copy-status').textContent='';$('#task-dialog').showModal();}
$('#make-task').onclick=showTask;$('#preview-task').onclick=showTask;$('#close-dialog').onclick=()=>$('#task-dialog').close();$('#task-dialog').onclick=e=>{if(e.target===$('#task-dialog'))$('#task-dialog').close();};
$('#copy-task').onclick=async()=>{try{await navigator.clipboard.writeText($('#task-content').textContent);$('#copy-status').textContent='摘要已复制';}catch{$('#copy-status').textContent='请选中上方文本手动复制';}};$('#download-task').onclick=()=>{const url=URL.createObjectURL(new Blob([JSON.stringify(preparedTask,null,2)],{type:'application/json'})),a=document.createElement('a');a.href=url;a.download='figure-task.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1500);};
const categoryOptions='<option value="all">全部类别</option>'+Object.entries(T.categories).map(([id,name])=>`<option value="${id}">${name} · ${(id.startsWith('f-')?[...T.foundationIndex.values()]:id==='paper-inspired'?[...T.inspiredIndex.values()]:T.independentCatalog()).filter(t=>t.category===id).length}</option>`).join('');
$('#template-filter').innerHTML=categoryOptions;$('#library-filter').innerHTML=categoryOptions;
$('#library-source-filter').innerHTML='<option value="all">全部论文背景</option><option value="generic">通用组件与机制</option>'+Object.entries(T.sources).map(([id,s])=>`<option value="${id}">${esc(s.title)} · ${s.year}</option>`).join('');
const stats=T.libraryStats();
$('#library-accounting').textContent=`${stats.components} 基础组件 + ${stats.mechanisms} 机制 / 对象关系 · 另有 ${T.foundationIndex.size} 基础要素`;
$('#library-summary').textContent=`${stats.independent} 个条目 · ${T.foundationIndex.size} 个基础要素 · ${T.inspiredIndex.size} 个论文组件`;

$('#open-inspiration').onclick=()=>$('#inspiration-dialog').showModal();
$('#close-inspiration').onclick=()=>$('#inspiration-dialog').close();
$('#inspiration-dialog').onclick=e=>{if(e.target===$('#inspiration-dialog'))$('#inspiration-dialog').close();};
mountPaperInspiration($('#inspiration-gallery'),{
 onBind(r){if(!selected().length){toast('请先在画板选择一个或多个对象。');return;}
  change(()=>{const c=M.addComment(state,selected(),`参考《${r.sourceTitle}》${r.figure} 的「${r.name}」画法：${r.prompt} 使用边界：${r.limit}`);c.visualReferences=[M.clone(T.inspiredIndex.get('inspired-'+r.id).visualReference)];});
  toast('画法已应用');
 },
 onPrototype(r){templateId='inspired-'+r.id;$('#template-label').value=r.name;$('#inspiration-dialog').close();switchTab('templates');previewTemplate();$('#template-detail').scrollIntoView({block:'nearest'});}
});

// Agent integration uses the same scene model and undo stack as manual editing.
$('#purpose').onchange=()=>{state.purpose=$('#purpose').value;renderUI();persist();};
window.FigureBoard={
  snapshot,canvas,
  executeCommand(command){let next;change(()=>{next=FigureCommands.execute(state,command);state=next;mode="component";for(const id of next.selection||[])if(next.nodes[id]?.parent)expanded.add(next.nodes[id].parent);});return M.clone(next);},
  async repairConnections(options){
   if(window.FigureAgent?.isBusy()||drag||scaleBefore)throw Error('请完成当前任务或拖动后再修复连线');
   const before=M.clone(state),boardId=workspace.activeBoardId,revision=FigurePatch.revision(before),original=snapshot();
   const repaired=await FigureConnectionRepair.run(before,options,{measure:async next=>{
    const doc=new DOMParser().parseFromString(original,'image/svg+xml'),groups=new Map([...doc.querySelectorAll('[data-type="leaf"][data-id]')].map(g=>[g.getAttribute('data-id'),g]));
    for(const n of Object.values(next.nodes)){if(!n.connection)continue;const group=groups.get(n.id);if(!group)throw Error('连线预览缺少对象：'+n.id);group.setAttribute('transform',`translate(${n.x} ${n.y}) scale(${n.scale})`);group.setAttribute('data-connection-from',n.connection.from.node);group.setAttribute('data-connection-to',n.connection.to.node);const content=doc.createElementNS(NS,'g');content.setAttribute('transform',`translate(${-n.originX||0} ${-n.originY||0})`);content.innerHTML=n.markup;if(!n.customPaint)applyPalette(content);if(n.appearance)FigureObjectEdit.paint(content,n.appearance);group.replaceChildren(content);}
    return FigureChecks.inspect(new XMLSerializer().serializeToString(doc),{includeMeasurement:true});
   }});
   if(boardId!==workspace.activeBoardId||revision!==FigurePatch.revision(state)||window.FigureAgent?.isBusy()||drag||scaleBefore)throw Error('检查期间图稿或任务状态已变化，未应用修复，请重试');
   if(repaired.report.changed.length)change(()=>{state=repaired.state;mode='primitive';});return M.clone(repaired.report);
  },
  importDocument(content){if(window.FigureAgent?.isBusy())throw Error('请完成当前 AI 任务后导入正文');change(()=>{state.document={...state.document,content};});},
  resizeCanvas(widthMm,heightMm){if(window.FigureAgent?.isBusy()||drag||scaleBefore)throw Error('请完成当前任务或编辑后调整画板');change(()=>M.setCanvas(state,widthMm,heightMm));$('#fit').click();},
  project(){return W.snapshot(workspace,state,versions);},
  flush:()=>workspaceLoadFailed?Promise.reject(Error('原项目未载入，请先导入备份恢复保存')):projectStorage.flush(),
  async importProject(incoming){
   incoming=W.load(incoming,initial,FigurePatch.validateScene);
   if(window.FigureAgent?.isBusy()||drag||scaleBefore)throw Error('请完成当前任务或编辑后导入项目');
   const next=W.merge(W.snapshot(workspace,state,versions),incoming);if(workspaceLoadFailed){await projectStorage.recover(next);workspaceLoadFailed=false;}storeWorkspace(next);boardHistory.clear();
   const saved=W.current(workspace);state=M.clone(saved.state);versions=M.clone(saved.versions);undo=[];redo=[];mode='component';state.selection=[];
   expanded=new Set(Object.values(state.nodes).filter(n=>n.type==='section').map(n=>n.id));expandedComponents.clear();drawController?.activate(null);render();persist();window.dispatchEvent(new Event('figure-board-change'));toast('项目已导入，原有画板已保留');
  },
 saveEquation(id,config,result){
  if(!id){if(!result||result.w>canvas().width||result.h>canvas().height)throw Error('公式超出画板，请减小字号');const p=M.world(state,'custom'),key='equation-component-'+state.nextId;this.executeCommand({type:'save_equation',id:key,parent:'custom',config,rendered:result,x:(Math.max(0,Math.min(480,canvas().width-result.w))-p.x)/p.scale,y:(Math.max(0,Math.min(300,canvas().height-result.h))-p.y)/p.scale,scale:1/p.scale});state.nextId++;persist();return;}
  const old=id?state.nodes[id]:null;if(id&&!old?.equation)throw Error('公式不存在');if(!M.movable(state,[id||'custom']))throw Error('公式或分组已锁定');
  if(!result?.markup||![result.w,result.h].every(v=>Number.isFinite(v)&&v>0))throw Error('公式渲染无效');
  const next=M.clone(state),componentId=id||'equation-component-'+next.nextId++;
  if(!old){const p=M.world(next,'custom');next.nodes[componentId]={id:componentId,parent:'custom',type:'component',kind:'equation',name:'公式',x:(Math.max(0,Math.min(480,canvas().width-result.w))-p.x)/p.scale,y:(Math.max(0,Math.min(300,canvas().height-result.h))-p.y)/p.scale,w:result.w,h:result.h,scale:1/p.scale,locked:false};}
  const n=next.nodes[componentId],previous=Object.values(next.nodes).find(v=>v.parent===componentId&&v.equationContent),leafId=previous?.id||'equation-element-'+next.nextId++;
  let markup=result.markup;
  if(previous){const holder=se('g');holder.innerHTML=leafMarkup(state.nodes[leafId]);const original=holder.querySelector('svg'),fresh=se('g');fresh.innerHTML=markup;if(!original)throw Error('公式图元已改变，请重新插入');for(const attr of ['x','y','transform'])if(original.hasAttribute(attr))fresh.firstElementChild.setAttribute(attr,original.getAttribute(attr));original.replaceWith(fresh.firstElementChild);markup=holder.innerHTML;}
  const leaf={id:leafId,parent:componentId,type:'leaf',kind:'svg',name:'公式',x:0,y:0,originX:0,originY:0,w:result.w,h:result.h,scale:1,locked:false,customPaint:true,...previous,equationContent:true,markup};delete leaf.appearance;
  const scratch=se('g',{visibility:'hidden','pointer-events':'none'},svg);scratch.innerHTML=markup;const bounds=bbox(scratch);scratch.remove();leaf.x+=(bounds.x-(leaf.originX||0))*leaf.scale;leaf.y+=(bounds.y-(leaf.originY||0))*leaf.scale;leaf.originX=bounds.x;leaf.originY=bounds.y;leaf.w=bounds.w;leaf.h=bounds.h;
  next.nodes[leafId]=leaf;n.equation=M.clone(config);n.name='公式 · '+String(config.source).slice(0,32);n.w=Math.max(1,leaf.x+leaf.w*leaf.scale);n.h=Math.max(1,leaf.y+leaf.h*leaf.scale);
  const b=M.bounds(next,componentId);if(b.w>canvas().width||b.h>canvas().height)throw Error('公式超出画板，请减小字号');M.move(next,[componentId],0,0);next.selection=[componentId];
  drawController?.activate(null);change(()=>{state=next;mode='component';expanded.add(n.parent);});
 },
 arrangeCharts(ids,options){
  ids=[...new Set(ids)];if(ids.some(id=>!state.nodes[id]?.chart))throw Error('请选择数据图表');
  if(!M.movable(state,ids))throw Error('所选图表包含锁定对象');
  const panels=FigureCharts.layout(ids.map(id=>state.nodes[id].chart),{...options,canvas:canvas()}),box=M.union(ids.map(id=>M.bounds(state,id))),width=Number(options.widthMm)*FigureCharts.unitsPerMm,height=Number(options.heightMm)*FigureCharts.unitsPerMm;
  const x=Math.max(0,Math.min(box.x,canvas().width-width)),y=Math.max(0,Math.min(box.y,canvas().height-height));
  change(()=>{panels.forEach((p,i)=>writeSizedChart(state.nodes[ids[i]],p.config,p.result,x+p.x,y+p.y));state.selection=ids;mode='component';});
 },
 saveChart(id,config){
  if(!id){const result=FigureCharts.render(config),scale=config.publication?1:Math.min(1,canvas().width/result.w,canvas().height/result.h);if(result.w*scale>canvas().width||result.h*scale>canvas().height)throw Error('图表出版尺寸超出当前画板');const key='chart-component-'+state.nextId;this.executeCommand({type:'save_chart',id:key,parent:'custom',config,scale});state.nextId++;persist();return;}
  const result=FigureCharts.render(config),old=id?state.nodes[id]:null,resize=!!(config.publication||old?.chart?.publication);
  if(id&&!old?.chart)throw Error('图表不存在');if(resize&&(result.w>canvas().width||result.h>canvas().height))throw Error('图表出版尺寸超出当前画板');
  if(M.locked(state,id||'custom')||old&&!M.movable(state,[id]))throw Error('图表已锁定');
  drawController?.activate(null);
  change(()=>{const componentId=id||'chart-component-'+state.nextId++;
   if(!old)state.nodes[componentId]={id:componentId,parent:'custom',type:'component',kind:'chart',name:config.title||'数据图表',x:0,y:0,w:result.w,h:result.h,scale:Math.min(1,canvas().width/result.w,canvas().height/result.h),locked:false};
   const n=state.nodes[componentId];n.chart=M.clone(config);n.name=config.title||'数据图表';
   if(resize){const p=M.world(state,componentId);writeSizedChart(n,config,result,Math.max(0,Math.min(p.x,canvas().width-result.w)),Math.max(0,Math.min(p.y,canvas().height-result.h)));state.selection=[componentId];mode='component';expanded.add('custom');return;}
   const leaf=Object.values(state.nodes).find(x=>x.parent===componentId&&x.chartContent),leafId=leaf?.id||'chart-element-'+state.nextId++;
   let markup=result.markup;
   if(leaf)markup=FigureCharts.replaceMarkup(leaf.markup,markup);
   state.nodes[leafId]={id:leafId,parent:componentId,type:'leaf',kind:'svg',name:'图表数据',x:0,y:0,w:result.w,h:result.h,scale:1,locked:false,customPaint:true,chartContent:true,...leaf,markup};
   const box=M.bounds(state,componentId);if(box.w>canvas().width||box.h>canvas().height)throw Error('图表超出当前画板，请缩小尺寸');M.move(state,[componentId],0,0);state.selection=[componentId];mode='component';expanded.add('custom');
  });
 },
 setDocument(document){state.document={...state.document,...document};$('#project-title').textContent=state.document.title||'未命名';$('#paper-name').textContent=state.document.title||'未命名';persist();},
 editConnection(id,connection){
  const old=id?state.nodes[id]:null;if(id&&!old?.connection)throw Error('找不到绑定连线');
  if(!connection){if(old)this.executeCommand({type:'remove',ids:[old.parent]});return;}
  const key=id||'link-element-'+state.nextId;this.executeCommand({type:'connect',id:key,parent:'custom',connection:{...old?.connection,...connection}});if(!old){state.nextId++;persist();}
 },
 importMedia(data){
  drawController?.activate(null);
  if(M.locked(state,'custom'))throw Error('画板分组已锁定，请先解锁');
  const factor=Math.min(1,500/data.width,360/data.height,canvas().width/data.width,canvas().height/data.height),w=data.width*factor,h=data.height*factor;
  if(![w,h].every(v=>Number.isFinite(v)&&v>0))throw Error('图片尺寸无效');
  const prefix='media-'+crypto.randomUUID(),parsed=new DOMParser().parseFromString(data.kind==='svg'?data.svg:'<svg xmlns="http://www.w3.org/2000/svg"/>','image/svg+xml'),root=parsed.documentElement;
  if(data.kind==='image'){root.setAttribute('viewBox',`0 0 ${w} ${h}`);const image=parsed.createElementNS(NS,'image');for(const[k,v]of Object.entries({width:w,height:h,href:data.url,preserveAspectRatio:'xMidYMid meet'}))image.setAttribute(k,v);root.append(image);}
  const refs=new Map();for(const e of [root,...root.querySelectorAll('[id]')]){if(!e.hasAttribute('id'))continue;if(refs.has(e.id))throw Error('SVG 存在重复资源 ID');refs.set(e.id,prefix+'--'+refs.size);}
  for(const e of [root,...root.querySelectorAll('*')])for(const a of [...e.attributes]){let value=a.value;if(a.name==='id')value=refs.get(value)||prefix+'--root';else{value=value.replace(/url\(#[^)]+\)/g,v=>refs.has(v.slice(5,-1))?'url(#'+refs.get(v.slice(5,-1))+')':v);if(value.startsWith('#')&&refs.has(value.slice(1)))value='#'+refs.get(value.slice(1));}e.setAttribute(a.name,value);}
  root.setAttribute('width',w);root.setAttribute('height',h);root.setAttribute('x',0);root.setAttribute('y',0);
  const scratch=se('g',{'pointer-events':'none'},svg);scratch.style.opacity='0';scratch.append(document.importNode(root,true));const inner=scratch.firstElementChild;
  let pieces=[];
  try{
   const shapes=[...inner.querySelectorAll('path,rect,circle,ellipse,line,polygon,polyline,text,image')].filter(e=>!e.closest('defs,clipPath,mask,marker'));
   const simple=data.kind==='svg'&&shapes.length>0&&shapes.length<=400&&!inner.querySelector('defs,symbol,use,clipPath,mask,marker,[clip-path],[mask],[opacity],[display="none"]')&&!inner.hasAttribute('opacity');
   if(simple){const inv=svg.getScreenCTM().inverse();for(const e of shapes){const matrix=inv.multiply(e.getScreenCTM()),b=M.transformBox(bbox(e),matrix),copy=e.cloneNode(true);if(b.x<0||b.y<0||b.x+b.w>w+.5||b.y+b.h>h+.5){pieces=[];break;}
    const computed=getComputedStyle(e);
    for(const attr of ['fill','fill-opacity','fill-rule','clip-rule','stroke','stroke-opacity','stroke-width','stroke-dasharray','stroke-dashoffset','stroke-linejoin','stroke-linecap','stroke-miterlimit','font-size','font-family','font-weight','font-style','font-variant','font-stretch','text-anchor','dominant-baseline','alignment-baseline','baseline-shift','letter-spacing','word-spacing','text-decoration','direction','unicode-bidi','writing-mode','color','visibility','shape-rendering','text-rendering','vector-effect','paint-order'])copy.setAttribute(attr,computed.getPropertyValue(attr));
    for(const prop of ['font-kerning','white-space','font-feature-settings','font-variant-ligatures','text-transform'])copy.style.setProperty(prop,computed.getPropertyValue(prop));
    copy.removeAttribute('transform');pieces.push({kind:e.localName,name:e.localName==='text'?e.textContent:e.localName,x:b.x,y:b.y,w:b.w,h:b.h,originX:b.x,originY:b.y,markup:`<g transform="matrix(${matrix.a} ${matrix.b} ${matrix.c} ${matrix.d} ${matrix.e} ${matrix.f})">${copy.outerHTML}</g>`});
   }}
   if(!pieces.length)pieces=[{kind:data.kind==='image'?'image':'svg',name:data.name,x:0,y:0,w,h,originX:0,originY:0,markup:root.outerHTML}];
  }finally{scratch.remove();}
  if(pieces.some(p=>![p.x,p.y,p.w,p.h,p.originX,p.originY].every(Number.isFinite)))throw Error('SVG 图元尺寸无法读取，请检查文件');
  change(()=>{const id='media-component-'+state.nextId++,center=data.point||{x:canvas().width/2,y:canvas().height/2};state.nodes[id]={id,parent:'custom',type:'component',kind:data.kind,name:data.name,x:Math.max(0,Math.min(canvas().width-w,center.x-w/2)),y:Math.max(0,Math.min(canvas().height-h,center.y-h/2)),w,h,scale:1,locked:false};for(const piece of pieces){const leafId='media-element-'+state.nextId++;state.nodes[leafId]={...piece,id:leafId,parent:id,type:'leaf',scale:1,locked:false,customPaint:true};}state.selection=[id];mode='component';expanded.add('custom');expandedComponents.add(id);});
 },
 insertComponent(data){
  const id='custom-component-'+state.nextId,b=selected().length?M.selectionBounds(state):{x:350,y:250,w:0,h:0};
  change(()=>{state=FigureCommands.execute(state,{type:'create_component',id,parent:'custom',name:data.name||'AI 组件',w:data.w,h:data.h,leaves:data.leaves});state.nextId++;fitInsertedComponent(id,{x:b.x+b.w+20,y:b.y});mode='component';expanded.add('custom');expandedComponents.add(id);});toast('组件已添加');
 },
 capture(taskType='edit'){const t=task(taskType);return{...M.clone(t),boardId:workspace.activeBoardId,allComments:M.clone(state.comments),palette:state.palette,svgDefs:state.svgDefs||'',purpose:$('#purpose').value};},
 getState(){return M.clone(state);},
 locate(ids){ids=ids.filter(id=>state.nodes[id]);if(!ids.length){toast('对象已不存在');return;}mode=ids.every(id=>state.nodes[id].type==='leaf')?'primitive':'component';pick(ids);window.dispatchEvent(new CustomEvent('figure-focus-region',{detail:M.selectionBounds(state)}));},
 assessAdoption(submitted){if(submitted.boardId&&submitted.boardId!==workspace.activeBoardId)return{ok:false,reason:'任务属于另一张画板，请返回原画板'};return FigureAdoption.assess(state,submitted);},
 importTask(t){
  FigurePatch.validateScene(t.scene);
  if(t.reviewRecord)FigureEvidence.validateRecord(t.reviewRecord);
  if(![0,1,2].includes(t.palette))throw Error('画板配色数据不受支持');
  t=M.clone(t);const imported=new DOMParser().parseFromString(t.currentSvg||'<svg/>','image/svg+xml');
  for(const n of Object.values(t.scene))if(n.type==='leaf'&&!n.markup){const source=[...imported.querySelectorAll('[data-id]')].find(e=>e.getAttribute('data-id')===n.id)?.firstElementChild;if(!source)throw Error('画板缺少图元素材');n.markup=source.innerHTML;delete n.asset;n.customPaint=true;}
  if(!t.scene.custom)t.scene.custom=FigureScene.blank().nodes.custom;
  const comments=t.allComments||t.comments||[];
  if(comments.some(c=>!Array.isArray(c.targets)||c.targets.some(id=>!t.scene[id])||typeof c.text!=='string'))throw Error('批注数据无效');
  change(()=>{state={schema:3,canvas:FigureCanvasSize.read(t),svgDefs:imported.querySelector('defs')?.innerHTML||'',document:{title:t.paper||'',content:t.paperContent||'',prompt:t.generationPrompt||''},purpose:t.purpose||initial.purpose,...(t.reviewRecord?{reviewRecord:M.clone(t.reviewRecord)}:{}),nodes:M.clone(t.scene),comments:M.clone(comments),palette:t.palette,selection:(t.scope||[]).map(s=>s.id).filter(id=>t.scene[id]),drafts:{},nextId:Math.max(state.nextId,...Object.keys(t.scene).map(id=>Number(id.match(/(\d+)$/)?.[1])||0),...comments.map(c=>Number(c.id?.match(/(\d+)$/)?.[1])||0))+1};});
  toast('画板已导入');
 },
 adopt(result,submitted){
  if(submitted.boardId&&submitted.boardId!==workspace.activeBoardId)throw Error('任务属于另一张画板，请返回原画板');
  const assessment=this.assessAdoption(submitted);if(!assessment.ok)throw Error(assessment.reason);
  const next=result.draft?FigureCommands.adopt(state,submitted,result):FigurePatch.apply(state,submitted,result);
  change(()=>{versions.push({time:new Date().toLocaleTimeString('zh-CN',{hour:'2-digit',minute:'2-digit'}),state:M.clone(state)});if(versions.length>10)versions.shift();state.nodes=next.nodes;if(result.draft?.dossier)state.reviewRecord=M.clone(result.draft.dossier);state.selection=submitted.taskType==='generate'?Object.values(next.nodes).filter(n=>n.type==='component'&&!submitted.scene[n.id]).map(n=>n.id):submitted.scope.map(s=>s.id).filter(id=>next.nodes[id]);if(!state.selection.length&&submitted.taskType==='generate')state.selection=Object.values(next.nodes).filter(n=>n.type==='component').map(n=>n.id);mode=state.selection.every(id=>next.nodes[id].type==='leaf')?'primitive':'component';for(const id of state.selection){const n=next.nodes[id];if(n.parent)expanded.add(n.parent);expandedComponents.add(n.type==='leaf'?n.parent:id);}});
  toast('已采纳');
 },
 showTask,toast
};
function writeSizedChart(n,config,result,x,y){
 const parent=n.parent?M.world(state,n.parent):{x:0,y:0,scale:1};n.x=(x-parent.x)/parent.scale;n.y=(y-parent.y)/parent.scale;n.scale=1/parent.scale;n.w=result.w;n.h=result.h;n.chart=M.clone(config);n.name=config.title||'数据图表';
 const old=Object.values(state.nodes).find(v=>v.parent===n.id&&v.chartContent),id=old?.id||'chart-element-'+state.nextId++;
 state.nodes[id]={id,parent:n.id,type:'leaf',kind:'svg',name:'图表数据',x:0,y:0,originX:0,originY:0,w:result.w,h:result.h,scale:1,locked:false,customPaint:true,chartContent:true,markup:result.markup};
}
render();renderTemplates();FigureCanvasView.mount();
drawController=FigureCanvasDraw.mount({svg,toast,canvas,
 choose(id){templateId=id;const t=T.catalog.find(t=>t.id===id);$('#template-label').value=t.label||'';renderTemplates();drawController.activate(t);},
 canDraw:()=>!M.locked(state,'custom'),options:templateOptions,
 fallback(){const scratch=se('g',{opacity:0,'pointer-events':'none'},svg);scratch.innerHTML=T.markup(templateId,templateOptions());const inner=scratch.querySelector('svg'),b=inner.getBBox();inner.setAttribute('viewBox',`${b.x} ${b.y} ${Math.max(1,b.width)} ${Math.max(1,b.height)}`);const raw=inner.outerHTML;scratch.remove();return raw;},
 commit(sample,t,options){change(()=>{if(M.locked(state,'custom'))return false;const before=M.clone(state),id='custom-component-'+state.nextId++,b=sample.g;state.nodes[id]={id,parent:'custom',type:'component',kind:t.kind,name:options.label||t.name,x:b.x,y:b.y,w:b.w,h:b.h,scale:1,locked:false,template:templateRecord()};materializeTemplate(id,b,sample.raw,sample.native).forEach(n=>state.nodes[n.id]=n);
  if(!sample.native&&!FigureDirectEdit.resizeBox(state,[id],{x:b.x,y:b.y,w:b.w,h:b.h},leafMarkup)){state=before;toast('绘制范围无效');return false;}
  let actual=M.bounds(state,id);if(actual.w>canvas().width-2||actual.h>canvas().height-2){state.nodes[id].scale=Math.min((canvas().width-2)/actual.w,(canvas().height-2)/actual.h);actual=M.bounds(state,id);}M.move(state,[id],0,0);state.selection=[id];expanded.add('custom');mode='component';return true;});}
});
FigureCanvasEdit.mount({
 svg,overlay,read:()=>state,dom:id=>dom[id],markup:leafMarkup,target:targetId,toast,change,paint:paintSelected,
 remeasure(id){renderScene();measureLeaf(id);renderScene();},
 select(ids,level){if(level)mode=level;pick(ids);},
 preview(next){try{FigureConnections.sync(next,{baseline:state});state=next;renderScene();return true;}catch(error){toast(error.message);return false;}},restore(before){state=before;render();persist();},
 commit(before){try{FigureConnections.sync(state,{baseline:before});if(FigureCommands.diff(before,state).length)checkpoint(before);render();persist();return true;}catch(error){state=before;render();toast(error.message);return false;}},
 text(id,index,value){change(()=>{const n=state.nodes[id];if(!n||M.locked(state,id))return false;const g=se('g');g.innerHTML=leafMarkup(n);const labels=g.querySelectorAll('text');if(n.textOverride!==undefined&&labels[0])FigureCanvasText.write(labels[0],n.textOverride);if(!labels[index])return false;const rendered=dom[id]?.querySelectorAll('text')[index];if(rendered)labels[index].setAttribute('font-size',parseFloat(getComputedStyle(rendered).fontSize)||16);FigureCanvasText.write(labels[index],value);n.markup=g.innerHTML;delete n.textOverride;if(labels.length===1)n.name=value||'空标签';renderScene();measureLeaf(id);});},
 fontSize(size){change(()=>{const ids=selected();if(ids.some(id=>[id,...M.descendants(state,id)].some(k=>M.locked(state,k))))return false;const changed=[];for(const id of FigureObjectEdit.leaves(state,ids)){const n=state.nodes[id];if(n.connection)continue;const g=se('g');g.innerHTML=leafMarkup(n);const texts=g.querySelectorAll('text,tspan');if(!texts.length)continue;texts.forEach(e=>{e.setAttribute('font-size',size);e.style.removeProperty('font-size');});g.querySelectorAll('text').forEach(t=>{if(t.querySelector('[data-text-line]'))FigureCanvasText.write(t,FigureCanvasText.read(t));});n.markup=g.innerHTML;changed.push(id);}if(!changed.length)return false;renderScene();changed.forEach(measureLeaf);});},
 remapCopies(map){const containers=Object.values(map).filter(id=>state.nodes[id].type==='leaf').map(id=>{const g=se('g');g.innerHTML=leafMarkup(state.nodes[id]);return{id,g};}),refs=new Map();for(const {id,g}of containers)g.querySelectorAll('[id]').forEach(e=>refs.set(e.id,id+'--'+e.id));for(const {id,g}of containers){for(const e of g.querySelectorAll('*'))for(const a of [...e.attributes]){let value=a.value;if(a.name==='id')value=refs.get(value)||value;else{value=value.replace(/url\(["']?#([^)'" ]+)["']?\)/g,(all,key)=>refs.has(key)?'url(#'+refs.get(key)+')':all);if(value.startsWith('#')&&refs.has(value.slice(1)))value='#'+refs.get(value.slice(1));}e.setAttribute(a.name,value);}state.nodes[id].markup=g.innerHTML;}},
 connection(id,value){try{FigureBoard.editConnection(id,value);}catch(e){toast(e.message);}}
});
if(loadNotice)toast(loadNotice);
})();
