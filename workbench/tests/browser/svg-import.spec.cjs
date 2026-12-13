const {test,expect}=require('@playwright/test');
const exported=`<?xml version="1.0"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<svg xmlns="http://www.w3.org/2000/svg" xmlns:ref="http://www.w3.org/1999/xlink" xmlns:olab="http://www.originlab.com/namespaces/olab" id="export-root" width="240" height="140" viewBox="0 0 240 120">
<defs><style>* {stroke-linejoin:round;stroke-linecap:butt}</style><path id="glyph.1" d="M0 0L20 30L40 0Z"/><clipPath id="crop.1"><rect width="240" height="120"/></clipPath></defs>
<g clip-path="url('#crop.1')" olab:comment="export metadata"><use ref:href="#glyph.1" x="20" y="20" fill="#416f89"/><use ref:href="#glyph.1" x="80" y="20" fill="#ce713a"/>
<text x="20" y="90" xml:space="preserve" font-family="Arial" font-size="22" style="font-kerning:normal;white-space:pre">A  B<tspan dx="3" dy="-3" baseline-shift="super" font-size="12">2</tspan></text></g></svg>`;
async function ready(page){await page.goto('/');await page.waitForFunction(()=>window.FigureBoard&&document.querySelector('#media-file-input'));}
test('SVG file import preserves reused glyphs, typography and references across duplicate imports and reload',async({page},info)=>{
 const errors=[];page.on('pageerror',e=>errors.push(e.message));await ready(page);
 await page.locator('#media-file-input').setInputFiles([{name:'export.svg',mimeType:'image/svg+xml',buffer:Buffer.from(exported)},{name:'copy.svg',mimeType:'image/svg+xml',buffer:Buffer.from(exported)}]);
 await expect.poll(()=>page.evaluate(()=>Object.values(FigureBoard.getState().nodes).filter(n=>n.type==='component').length)).toBe(2);
 const check=()=>page.evaluate(()=>{
  const source=FigureBoard.snapshot(),doc=new DOMParser().parseFromString(source,'image/svg+xml'),ids=[...doc.querySelectorAll('[id]')].map(e=>e.id),uses=[...doc.querySelectorAll('use')];
  return{source,unique:ids.length===new Set(ids).size,uses:uses.length,linked:uses.every(e=>ids.includes(e.getAttribute('href').slice(1))),spaces:[...doc.querySelectorAll('text')].map(e=>e.style.whiteSpace)};
 });
 const before=await check();expect(before.unique).toBe(true);expect(before.uses).toBe(4);expect(before.linked).toBe(true);expect(before.spaces).toEqual(['pre','pre']);
 const samePixels=await page.evaluate(async source=>{
  const imported=document.querySelector('#stage [data-type="leaf"] svg').outerHTML;
  async function raster(svg){const img=new Image();img.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg);await img.decode();const c=document.createElement('canvas');c.width=480;c.height=240;c.getContext('2d').drawImage(img,0,0,480,240);return c.toDataURL();}
  return await raster(source)===await raster(imported);
 },exported);expect(samePixels).toBe(true);
 await page.evaluate(()=>FigureBoard.flush());await page.reload();await page.waitForFunction(()=>window.FigureBoard&&document.querySelector('#media-file-input'));expect(await check()).toEqual(before);
 await page.evaluate(()=>document.querySelector('#export-figure').click());await page.locator('#export-format').selectOption('svg');const pending=page.waitForEvent('download');await page.locator('#export-submit').click();await(await pending).saveAs(info.outputPath('imported.svg'));
 await page.screenshot({path:info.outputPath('imported.png')});expect(errors).toEqual([]);
});

test('simple SVG keeps spacing and inherited typography when split into editable shapes',async({page})=>{
 await ready(page);const source='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 100" style="font-kerning:normal" fill="#123456" font-family="Arial" font-size="22" word-spacing="4" text-rendering="geometricPrecision"><text x="20" y="50" xml:space="preserve" style="white-space:pre">A  B<tspan dx="2" dy="-4" baseline-shift="super">2</tspan></text></svg>';
 await page.locator('#media-file-input').setInputFiles({name:'spacing.svg',mimeType:'image/svg+xml',buffer:Buffer.from(source)});
 await expect.poll(()=>page.evaluate(()=>Object.values(FigureBoard.getState().nodes).filter(n=>n.type==='leaf').length)).toBe(1);
 expect(await page.evaluate(()=>{const text=document.querySelector('#stage [data-type="leaf"] text'),style=getComputedStyle(text);return{space:style.whiteSpace,words:style.wordSpacing,render:style.textRendering,kerning:style.fontKerning,dx:text.querySelector('tspan').getAttribute('dx'),dy:text.querySelector('tspan').getAttribute('dy')};})).toEqual({space:'pre',words:'4px',render:'geometricprecision',kerning:'normal',dx:'2',dy:'-4'});
 expect(await page.locator('#stage [data-type="leaf"] text').evaluate(e=>getComputedStyle(e).visibility)).toBe('visible');
});
