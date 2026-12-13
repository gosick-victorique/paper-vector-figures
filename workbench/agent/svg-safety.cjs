const {DOMParser,XMLSerializer}=require('@xmldom/xmldom');
const SVG='http://www.w3.org/2000/svg',XLINK='http://www.w3.org/1999/xlink';
const tags=new Set('svg g defs symbol use marker linearGradient radialGradient stop clipPath mask path rect circle ellipse line polygon polyline text tspan textPath title desc image'.split(' '));
// Import and scene validation use the same presentation vocabulary. CSS-only
// properties remain inline styles so browsers do not ignore them as attributes.
const presentationProperties=Object.freeze(('fill stroke fill-opacity stroke-opacity opacity fill-rule clip-rule stroke-width stroke-dasharray stroke-dashoffset stroke-linejoin stroke-linecap stroke-miterlimit '+
 'font-size font-family font-weight font-style font-variant font-stretch text-anchor dominant-baseline alignment-baseline baseline-shift letter-spacing word-spacing text-decoration direction unicode-bidi writing-mode '+
 'clip-path mask marker-start marker-mid marker-end stop-color stop-opacity color pointer-events overflow visibility display shape-rendering text-rendering image-rendering color-interpolation vector-effect paint-order').split(' '));
const cssProperties=Object.freeze(['font-kerning','white-space','font-feature-settings','font-variant-ligatures','text-transform']);
const styleProps=new Set([...presentationProperties,...cssProperties]);
const attrs=new Set(('xmlns xmlns:xlink version baseProfile id class viewBox width height x y dx dy rotate x1 x2 y1 y2 cx cy r rx ry fx fy fr d points pathLength transform textLength lengthAdjust '+
 'markerWidth markerHeight markerUnits refX refY orient preserveAspectRatio href xlink:href offset gradientUnits gradientTransform spreadMethod clipPathUnits maskUnits maskContentUnits '+
 'startOffset method spacing side style aria-label role xml:space xml:lang lang focusable').split(' ').concat(presentationProperties));
const localReference=/^#[\w.:-]+$/;
function valueCheck(value){
 if(/[\\\u0000-\u0008]/.test(value)||/javascript:|@import|expression\s*\(/i.test(value))throw Error('SVG 包含主动内容');
 if(/url\s*\(/i.test(value)&&!/^url\(\s*(?:#[\w.:-]+|'#[\w.:-]+'|"#[\w.:-]+")\s*\)$/.test(value.trim()))throw Error('SVG 资源引用无效：只支持文件内的资源');
}
function declarations(text){
 return text.split(';').filter(v=>v.trim()).map(part=>{
  const colon=part.indexOf(':'),key=part.slice(0,colon).trim().toLowerCase(),value=part.slice(colon+1).trim();
  if(colon<0||!styleProps.has(key)||!value||/!important|[{}@]/i.test(value))throw Error('SVG 样式不受支持：'+(key||part.trim()));
  valueCheck(value);return[key,value];
 });
}
function validateUses(root,elements){
 const ids=new Map(),ambiguous=new Set();for(const e of elements){const id=e.getAttribute('id');if(id){if(ids.has(id))ambiguous.add(id);else ids.set(id,e);}}
 const links=new Map(),targets=new Set('svg g symbol use path rect circle ellipse line polygon polyline text image'.split(' '));
 for(const e of elements)if(e.tagName==='use'){
  const href=e.hasAttribute('href')?e.getAttribute('href'):e.getAttribute('xlink:href'),target=ids.get(href?.slice(1));
  if(!href||!localReference.test(href)||!target||ambiguous.has(href.slice(1))||!targets.has(target.tagName))throw Error('SVG use 引用无效或目标不唯一：'+(href||'缺少 href'));
  links.set(e,target);
 }
 // Walk containment and reference edges together: a use of an ancestor is a
 // cycle too. Memoized sizes also bound exponential instance expansion.
 const active=new Set(),sizes=new Map();
 function visit(e,depth=0){
  if(active.has(e))throw Error('SVG use 存在循环引用');
  if(depth>128)throw Error('SVG 引用或分组嵌套过深');
  if(sizes.has(e))return sizes.get(e);
  active.add(e);let count=1;
  for(const child of Array.from(e.childNodes).filter(n=>n.nodeType===1))count+=visit(child,depth+1);
  if(links.has(e))count+=visit(links.get(e),depth+1);
  if(count>100000)throw Error('SVG use 展开后元素过多');
  active.delete(e);sizes.set(e,count);return count;
 }
 visit(root);
}
function parse(text){
 if(typeof text!=='string'||text.length>16000000||/<!DOCTYPE|<!ENTITY|<\?/i.test(text))throw Error('SVG 内容无效');
 let bad=false;const doc=new DOMParser({errorHandler:{warning:()=>bad=true,error:()=>bad=true,fatalError:()=>bad=true}}).parseFromString(text,'image/svg+xml');
 if(bad||!doc.documentElement)throw Error('SVG XML 无法解析');
 const elements=Array.from(doc.getElementsByTagName('*'));
 for(const e of elements){
  if(!tags.has(e.tagName)||e.namespaceURI&&e.namespaceURI!==SVG)throw Error('不支持的 SVG 元素：'+e.tagName);
  for(const a of Array.from(e.attributes)){
   if(!attrs.has(a.name)&&!/^data-[\w-]+$/.test(a.name)&&!/^aria-[\w-]+$/.test(a.name))throw Error('不支持的 SVG 属性：'+a.name);
   const v=a.value;
   if(a.name==='xmlns'&&v!==SVG||a.name==='xmlns:xlink'&&v!==XLINK)throw Error('SVG 命名空间无效');
   // Labels, exporter annotations and language tags are inert text.
   if(/^(?:aria-|data-)/.test(a.name)||['role','xml:lang','lang'].includes(a.name))continue;
   if(a.name==='style'){declarations(v);continue;}
   valueCheck(v);
   if(a.name==='href'||a.name==='xlink:href'){
    if(!localReference.test(v)&&!(e.tagName==='image'&&/^data:image\/(png|jpeg|webp);base64,[A-Za-z0-9+/=\s]+$/.test(v)))throw Error('SVG 不能引用外部资源');
   }
  }
 }
 if(elements.some(e=>e.tagName==='use'))validateUses(doc.documentElement,elements);
 return doc;
}
function validateMarkup(s,nodeId){const d=parse('<svg xmlns="http://www.w3.org/2000/svg">'+s+'</svg>');if(!Array.from(d.documentElement.childNodes).some(n=>n.nodeType===1))throw Error('图元内容为空');if(nodeId)for(const e of Array.from(d.getElementsByTagName('*'))){const id=e.getAttribute('id');if(id&&!id.startsWith(nodeId+'--'))throw Error('新增 SVG 资源 ID 必须以图元 ID 加 -- 为前缀，避免影响其他对象');}return s;}
module.exports={parse,validateMarkup,declarations,presentationProperties,cssProperties,serialize:d=>new XMLSerializer().serializeToString(d)};
