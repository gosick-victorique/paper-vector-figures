const {test}=require('node:test'),assert=require('node:assert/strict'),sharp=require('sharp');
const {importMedia,normalizeSvg}=require('./media-import.cjs'),Safety=require('./svg-safety.cjs');
test('normalizes ordinary exported SVG classes, inline styles and nonzero viewBox',()=>{
 const result=normalizeSvg('<?xml version="1.0"?><svg xmlns="http://www.w3.org/2000/svg" viewBox="10 20 200 100"><style>.main {fill:#416f89;stroke:#23313c} rect{fill:red}</style><g transform="translate(12 5)"><rect class="main" width="80" height="30" style="fill:#ce713a"/></g></svg>');
 assert.deepEqual(result.viewBox,[10,20,200,100]);assert.match(result.svg,/fill="#ce713a"/);assert.match(result.svg,/stroke="#23313c"/);assert.doesNotMatch(result.svg,/<style/);Safety.parse(result.svg);
});
test('preserves gradients and clips; converts physical SVG sizes',()=>{
 const result=normalizeSvg('<svg xmlns="http://www.w3.org/2000/svg" width="25.4mm" height="1in"><defs><linearGradient id="paint"><stop offset="0" stop-color="red"/></linearGradient></defs><rect width="90" height="90" fill="url(#paint)"/></svg>');assert.equal(result.width,96);assert.equal(result.height,96);assert.match(result.svg,/url\(#paint\)/);
});
test('rejects scripts, external images, entities and unsupported rendering instead of executing or silently dropping them',()=>{
 for(const body of ['<script>alert(1)</script>','<image href="https://example.com/private.png"/>','<rect onclick="alert(1)"/>','<foreignObject/>','<filter/>','<style>@import "https://example.com/a.css";</style>'])assert.throws(()=>normalizeSvg(`<svg viewBox="0 0 100 100">${body}</svg>`));
 assert.throws(()=>normalizeSvg('<!DOCTYPE svg><svg viewBox="0 0 10 10"/>'));assert.throws(()=>normalizeSvg('<svg/>'));assert.throws(()=>normalizeSvg('<svg viewBox="0 0 10 10"><style>.a:hover{fill:red}</style></svg>'));
});
test('raster import embeds pixels, retains alpha and constrains large dimensions',async()=>{
 const raw=await sharp({create:{width:2200,height:400,channels:4,background:{r:12,g:30,b:80,alpha:.4}}}).png().toBuffer();const result=await importMedia({name:'photo.png',type:'image/png',data:raw.toString('base64')});assert.equal(result.kind,'image');assert.equal(result.width,2048);assert.equal(result.resized,true);const meta=await sharp(Buffer.from(result.url.split(',')[1],'base64')).metadata();assert.equal(meta.hasAlpha,true);assert.ok(result.height<400);
 await assert.rejects(importMedia({name:'bad.png',data:Buffer.from('not an image').toString('base64')}));
});

test('imports standard Matplotlib declarations, namespace aliases, reusable glyphs and Origin annotations',()=>{
 const source=`<?xml version="1.0" encoding="UTF-8"?>
 <!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
 <svg xmlns="http://www.w3.org/2000/svg" xmlns:ns4="http://www.w3.org/1999/xlink" xmlns:olab="http://www.originlab.com/namespaces/olab" viewBox="0 0 120 70">
 <metadata><olab:note>Exporter-only data</olab:note></metadata><defs><style>* {stroke-linejoin:round;stroke-linecap:butt}</style><path id="glyph.1" d="M0 0L10 20L20 0"/></defs>
 <g olab:comment="notes" olab:scope="layer"><use ns4:href="#glyph.1" x="20" y="30"/><text xml:space="preserve" x="20" y="60" style="font-kerning:normal;white-space:pre">A  B<tspan dx="2" dy="-5" baseline-shift="super">2</tspan></text></g></svg>`;
 const result=normalizeSvg(source),doc=Safety.parse(result.svg);
 assert.doesNotMatch(result.svg,/DOCTYPE|metadata|olab:|ns4:/);assert.match(result.svg,/href="#glyph.1"/);
 assert.equal(doc.getElementsByTagName('use')[0].getAttribute('stroke-linecap'),'butt');
 const text=doc.getElementsByTagName('text')[0];assert.equal(text.getAttribute('xml:space'),'preserve');assert.match(text.getAttribute('style'),/white-space:pre/);
 assert.equal(doc.getElementsByTagName('tspan')[0].getAttribute('dy'),'-5');
});

test('normalizes quoted local resources and keeps CSS cascade precedence',()=>{
 const result=normalizeSvg(`<svg viewBox="0 0 100 100"><defs><linearGradient id="paint.1"><stop offset="0" stop-color="red"/></linearGradient></defs><style>* {fill:blue} .shape {stroke:red} #box {stroke:green} rect {stroke:orange}</style><rect id="box" class="shape" width="80" height="80" style="fill:url('#paint.1');stroke:purple;stroke-dashoffset:2;stroke-miterlimit:5" shape-rendering="geometricPrecision" vector-effect="non-scaling-stroke"/></svg>`);
 const rect=Safety.parse(result.svg).getElementsByTagName('rect')[0];assert.equal(rect.getAttribute('fill'),'url(#paint.1)');assert.equal(rect.getAttribute('stroke'),'purple');assert.equal(rect.getAttribute('stroke-miterlimit'),'5');
 Safety.validateMarkup('<defs><linearGradient id="a"/></defs><rect style="fill:url(#a);stroke:black;stroke-dashoffset:2"/>');
 assert.throws(()=>normalizeSvg('<svg viewBox="0 0 10 10"><rect style="made-up-prop:1"/></svg>'),/made-up-prop/);
});

test('renames only unreferenced duplicate IDs after applying styles',()=>{
 const result=normalizeSvg('<svg viewBox="0 0 40 40"><style>#same{fill:red}</style><rect id="same" width="20" height="20"/><rect id="same" x="20" width="20" height="20"/></svg>');
 const rects=Array.from(Safety.parse(result.svg).getElementsByTagName('rect'));assert.notEqual(rects[0].getAttribute('id'),rects[1].getAttribute('id'));assert.ok(rects.every(e=>e.getAttribute('fill')==='red'));
 assert.throws(()=>normalizeSvg('<svg viewBox="0 0 40 40"><path id="a"/><path id="a"/><use href="#a"/></svg>'),/重复且被引用/);
});

test('preserves the declared viewport ratio when it differs from the viewBox',()=>{
 const result=normalizeSvg('<svg width="4in" height="2in" viewBox="-10 20 100 100"><circle cx="40" cy="70" r="20"/></svg>');
 assert.equal(result.width/result.height,2);assert.deepEqual(result.viewBox,[-10,20,100,100]);assert.equal(Safety.parse(result.svg).documentElement.getAttribute('height'),'50');
});

test('local use accepts nested reuse but rejects missing, cyclic and excessive instances',()=>{
 Safety.parse('<svg><defs><path id="a" d="M0 0L10 10"/><use id="b" href="#a"/></defs><use href="#b" x="20"/></svg>');
 for(const content of ['<use href="#missing"/>','<use id="a" href="#a"/>','<g id="a"><use href="#a"/></g>','<use id="a" href="#b"/><use id="b" href="#a"/>','<use href="https://example.com/a.svg#id"/>'])assert.throws(()=>Safety.parse('<svg>'+content+'</svg>'));
 const bomb='<path id="a0"/>'+Array.from({length:18},(_,i)=>`<g id="a${i+1}"><use href="#a${i}"/><use href="#a${i}"/></g>`).join('');
 assert.throws(()=>Safety.parse('<svg><defs>'+bomb+'</defs><use href="#a18"/></svg>'),/元素过多/);
});

test('import compatibility does not permit external DTDs, aliased URLs or active content',()=>{
 for(const source of [
  '<!DOCTYPE svg SYSTEM "https://example.com/evil.dtd"><svg viewBox="0 0 10 10"/>',
  '<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd" [<!ENTITY secret SYSTEM "file:///private">]><svg viewBox="0 0 10 10"/>',
  '<svg xmlns:ref="http://www.w3.org/1999/xlink" viewBox="0 0 10 10"><image ref:href="https://example.com/a.png"/></svg>',
  '<svg xmlns="http://www.w3.org/1999/xhtml" viewBox="0 0 10 10"><script/></svg>',
  '<svg viewBox="0 0 10 10"><text xml:base="https://example.com/">x</text></svg>',
  '<svg viewBox="0 0 10 10"><rect style="fill:url(https://example.com/x);stroke:red"/></svg>',
  '<svg viewBox="0 0 10 10"><use href="#a" onload="alert(1)"/><path id="a"/></svg>'
 ])assert.throws(()=>normalizeSvg(source));
});
