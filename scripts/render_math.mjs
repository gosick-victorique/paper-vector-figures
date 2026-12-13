/**
 * Offline batch MathJax TeX -> SVG glyph renderer using bundled workbench MathJax 3.2.2.
 * Zero network access; runs a single headless Edge/Chromium session per batch.
 *
 * Usage:
 *   node scripts/render_math.mjs --input requests.json --output results.json
 *   (or pipe JSON array via stdin)
 */
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const workbenchDir = path.resolve(__dirname, '../workbench');
const require = createRequire(path.join(workbenchDir, 'package.json'));
const { chromium } = require('playwright-core');

function parseArgs(argv) {
  const out = { input: null, output: null };
  for (let i = 2; i < argv.length; i++) {
    if (argv[i] === '--input' && argv[i + 1]) out.input = argv[++i];
    else if (argv[i] === '--output' && argv[i + 1]) out.output = argv[++i];
  }
  return out;
}

const args = parseArgs(process.argv);
const raw = args.input ? fs.readFileSync(args.input, 'utf8') : fs.readFileSync(0, 'utf8');
const items = JSON.parse(raw);
if (!Array.isArray(items)) throw new Error('Expected JSON array of math render items');

const edgePaths = [
  process.env.FIGURE_BROWSER_PATH,
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
].filter(Boolean);
const executablePath = edgePaths.find(p => fs.existsSync(p));

const launchOpts = { headless: true };
if (executablePath) launchOpts.executablePath = executablePath;
else launchOpts.channel = 'msedge';

const browser = await chromium.launch(launchOpts);
try {
  const page = await browser.newPage();
  await page.setContent('<!doctype html><html><head><meta charset="utf-8"></head><body></body></html>');
  await page.evaluate(() => {
    window.MathJax = {
      startup: { typeset: false },
      tex: {
        packages: ['base', 'ams', 'newcommand'],
        maxBuffer: 12000,
        maxMacros: 1000,
        formatError: (_jax, error) => { throw new Error(error?.message || 'TeX error'); },
      },
      svg: { fontCache: 'none' },
      options: { enableMenu: false },
    };
  });
  await page.addScriptTag({ path: path.join(workbenchDir, 'vendor/mathjax/tex-svg.js') });
  await page.evaluate(() => window.MathJax.startup.promise);
  await page.addScriptTag({ path: path.join(workbenchDir, 'equation-renderer.js') });

  const rendered = await page.evaluate(async (batch) => {
    const out = {};
    for (const item of batch) {
      const key = item.key ?? `${item.source}|${item.fontPt}|${item.color}|${item.display}|${item.unitsPerMm}`;
      const res = await window.FigureEquation.render({
        source: item.source,
        fontPt: item.fontPt ?? 8.5,
        color: item.color ?? '#22303E',
        display: item.display ?? false,
        role: item.role ?? (item.display ? 'display_equation' : 'inline_symbol'),
        unitsPerMm: item.unitsPerMm ?? (1200 / 180),
      });
      // Also measure tight ink bounding box inside the rendered SVG
      const host = document.createElement('div');
      host.style.cssText = 'position:fixed;left:-10000px;top:0';
      host.innerHTML = res.markup;
      document.body.appendChild(host);
      let inkBounds = { x: 0, y: 0, w: res.w, h: res.h };
      try {
        const svgEl = host.querySelector('svg');
        const g = svgEl.querySelector('g');
        if (g) {
          const bb = g.getBBox();
          const vb = res.viewBox;
          const sx = res.w / vb[2], sy = res.h / vb[3];
          inkBounds = {
            x: (bb.x - vb[0]) * sx,
            y: (bb.y - vb[1]) * sy,
            w: bb.width * sx,
            h: bb.height * sy,
          };
        }
      } finally {
        host.remove();
      }
      out[key] = { ...res, inkBounds, source: item.source, fontPt: item.fontPt ?? 8.5, color: item.color ?? '#22303E' };
    }
    return out;
  }, items);

  const jsonOut = JSON.stringify(rendered, null, 2);
  if (args.output) fs.writeFileSync(args.output, jsonOut, 'utf8');
  else process.stdout.write(jsonOut);
} finally {
  await browser.close();
}
