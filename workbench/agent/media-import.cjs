const {DOMParser,XMLSerializer}=require('@xmldom/xmldom');
const Safety=require('./svg-safety.cjs');
const sharp=require('sharp');
const SVG='http://www.w3.org/2000/svg',XLINK='http://www.w3.org/1999/xlink',XML='http://www.w3.org/XML/1998/namespace';
const annotations=new Set(['http://www.inkscape.org/namespaces/inkscape','http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd','http://www.originlab.com/namespaces/olab']);
const cssOnly=new Set(Safety.cssProperties),declarations=Safety.declarations;
function canonicalize(doc,source){
 function copy(e,depth=0){
  if(depth>128)throw Error('SVG 分组嵌套过深');
  if(e.localName==='metadata'&&(!e.namespaceURI||e.namespaceURI===SVG)||e.localName==='namedview'&&annotations.has(e.namespaceURI))return null;
  if(e.namespaceURI&&e.namespaceURI!==SVG)throw Error('不支持的 SVG 元素：'+e.tagName);
  const next=doc.createElementNS(SVG,e.localName);
  for(const a of Array.from(e.attributes)){
   if(a.name==='xmlns'||a.prefix==='xmlns'||annotations.has(a.namespaceURI))continue;
   if(a.namespaceURI===XLINK&&a.localName==='href'){if(!e.hasAttribute('href'))next.setAttribute('href',a.value);continue;}
   if(a.namespaceURI===XML){next.setAttributeNS(XML,'xml:'+a.localName,a.value);continue;}
   if(a.prefix)throw Error('不支持的 SVG 属性：'+a.name);
   next.setAttribute(a.name,a.value);
  }
  for(const child of Array.from(e.childNodes)){const c=child.nodeType===1?copy(child,depth+1):child.cloneNode(true);if(c)next.appendChild(c);}
  return next;
 }
 const root=copy(source);root.setAttribute('xmlns',SVG);doc.replaceChild(root,source);return root;
}
function uniqueIds(elements){
 const ids=new Map(),references=new Set();
 for(const e of elements){
  const id=e.getAttribute('id');if(id){if(!ids.has(id))ids.set(id,[]);ids.get(id).push(e);}
  for(const a of Array.from(e.attributes)){
   if(a.name==='href'&&a.value.startsWith('#'))references.add(a.value.slice(1));
   for(const match of a.value.matchAll(/url\(\s*["']?#([\w.:-]+)["']?\s*\)/g))references.add(match[1]);
  }
 }
 let serial=0;for(const [id,nodes] of ids){
  if(nodes.length<2)continue;
  if(references.has(id))throw Error('SVG 资源 ID 重复且被引用，无法确定目标：'+id);
  for(const node of nodes.slice(1)){let next;do{next='import-id-'+(++serial);}while(ids.has(next));node.setAttribute('id',next);}
 }
}
function normalizeSvg(text){
 if(typeof text!=='string'||text.length>16000000)throw Error('SVG 内容无效或过大');
 text=text.replace(/^\uFEFF/,'').replace(/^\s*<\?xml[^?]*\?>/,'');
 // Matplotlib/Origin emit this standard declaration. Remove it without fetching
 // the DTD; custom declarations and all entity subsets remain forbidden.
 text=text.replace(/<!DOCTYPE\s+svg\s+PUBLIC\s+(["'])-\/\/W3C\/\/DTD SVG 1\.1\/\/EN\1\s+(["'])https?:\/\/www\.w3\.org\/Graphics\/SVG\/1\.1\/DTD\/svg11\.dtd\2\s*>/,'');
 if(/<!DOCTYPE|<!ENTITY|<\?/i.test(text))throw Error('SVG 不支持文档实体或外部指令');
 let bad=false;const doc=new DOMParser({errorHandler:{warning:()=>bad=true,error:()=>bad=true,fatalError:()=>bad=true}}).parseFromString(text,'image/svg+xml');
 if(bad||doc.documentElement?.localName!=='svg')throw Error('不是有效的 SVG 文件');
 if(doc.getElementsByTagName('*').length>6000)throw Error('SVG 元素过多，请简化后导入');
 const root=canonicalize(doc,doc.documentElement),elements=Array.from(doc.getElementsByTagName('*'));
 const rules=[];let order=0;
 for(const style of elements.filter(e=>e.tagName==='style')){
  const css=style.textContent.replace(/\/\*[\s\S]*?\*\//g,'');let consumed='';const regex=/([^{}]+)\{([^{}]*)\}/g;let match;
  while((match=regex.exec(css))){consumed+=match[0];for(const selector of match[1].split(',').map(v=>v.trim())){if(!/^(?:\*|[.#][\w-]+|[a-zA-Z]+)$/.test(selector))throw Error('SVG 样式选择器不受支持：'+selector+'；请导出为内联样式');rules.push({selector,values:declarations(match[2]),rank:selector[0]==='#'?100:selector[0]==='.'?10:selector==='*'?0:1,order:order++});}}
  if(consumed.replace(/\s/g,'')!==css.replace(/\s/g,''))throw Error('SVG 样式表不受支持');style.parentNode.removeChild(style);
 }
 rules.sort((a,b)=>a.rank-b.rank||a.order-b.order);
 for(const e of elements){if(e.tagName==='style')continue;
  const matches=rules.filter(r=>r.selector==='*'||(r.selector[0]==='.'?(e.getAttribute('class')||'').split(/\s+/).includes(r.selector.slice(1)):r.selector[0]==='#'?e.getAttribute('id')===r.selector.slice(1):e.tagName===r.selector));
  const inline=e.hasAttribute('style')?declarations(e.getAttribute('style')):[];
  const styles=new Map();for(const [key,value] of [...matches.flatMap(r=>r.values),...inline]){if(cssOnly.has(key))styles.set(key,value);else e.setAttribute(key,value);}e.removeAttribute('style');
  if(styles.size)e.setAttribute('style',[...styles].map(([key,value])=>key+':'+value).join(';'));
  for(const a of Array.from(e.attributes))a.value=a.value.replace(/url\(\s*(?:#([\w.:-]+)|'#([\w.:-]+)'|"#([\w.:-]+)")\s*\)/g,(_,plain,single,double)=>'url(#'+(plain||single||double)+')');
 }
 uniqueIds(Array.from(doc.getElementsByTagName('*')));
 let box=(root.getAttribute('viewBox')||'').trim().split(/[\s,]+/).map(Number);
 const length=value=>{const m=String(value).match(/^([\d.]+)(px|pt|mm|cm|in)?$/);return m?Number(m[1])*({px:1,pt:96/72,mm:96/25.4,cm:96/2.54,in:96}[m[2]]||1):NaN;};
 if(box.length!==4)box=[0,0,length(root.getAttribute('width')),length(root.getAttribute('height'))];
 if(!box.every(Number.isFinite)||box[2]<=0||box[3]<=0||box.some(v=>Math.abs(v)>100000))throw Error('SVG 缺少有效的 viewBox 或宽高');
 // An explicit viewport can have a different aspect ratio from its viewBox.
 // Keep that ratio (and the resulting meet/slice padding) when fitting it on
 // the board; replacing both dimensions with the viewBox stretches the image.
 const declaredWidth=length(root.getAttribute('width')),declaredHeight=length(root.getAttribute('height'));
 const width=box[2],height=declaredWidth>0&&declaredHeight>0?width*declaredHeight/declaredWidth:box[3];
 if(!Number.isFinite(height)||height<=0||height>100000)throw Error('SVG 宽高比例无效');
 root.setAttribute('viewBox',box.join(' '));root.setAttribute('width',width);root.setAttribute('height',height);root.setAttribute('xmlns','http://www.w3.org/2000/svg');
 const serialized=new XMLSerializer().serializeToString(root);Safety.parse(serialized);
 return{kind:'svg',svg:serialized,width,height,viewBox:box};
}
async function importMedia(input){
 if(typeof input.data!=='string'||input.data.length>14500000||!input.data.length||!/^[A-Za-z0-9+/]*={0,2}$/.test(input.data))throw Error('文件数据无效或超过 10 MB');
 const buffer=Buffer.from(input.data,'base64');if(buffer.length>10*1024*1024)throw Error('文件超过 10 MB');
 if(input.type==='image/svg+xml'||/\.svg$/i.test(input.name||''))return normalizeSvg(buffer.toString('utf8'));
 const image=sharp(buffer,{limitInputPixels:40000000}),meta=await image.metadata();
 if(!['png','jpeg','webp'].includes(meta.format))throw Error('支持 PNG、JPEG、WebP 和 SVG');
 if(meta.pages>1)throw Error('请先将动画转换为静态图片');
 if(!meta.orientation&&meta.width<=2048&&meta.height<=2048&&buffer.length<=2*1024*1024)return{kind:'image',width:meta.width,height:meta.height,url:'data:image/'+meta.format+';base64,'+buffer.toString('base64'),resized:false};
 const {data,info}=await image.rotate().resize({width:2048,height:2048,fit:'inside',withoutEnlargement:true}).webp({quality:92}).toBuffer({resolveWithObject:true});
 return{kind:'image',width:info.width,height:info.height,url:'data:image/webp;base64,'+data.toString('base64'),resized:meta.width>2048||meta.height>2048};
}
module.exports={importMedia,normalizeSvg};
