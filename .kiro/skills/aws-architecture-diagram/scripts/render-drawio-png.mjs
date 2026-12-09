#!/usr/bin/env node
// Render .drawio files to PNG with the public draw.io viewer (viewer.diagrams.net) in headless Chromium.
// Local addition to this skill (not part of the upstream plugin): the draw.io desktop CLI is not
// available in the Kiro Web sandbox. Needs network access to viewer.diagrams.net.
//
// Usage: node render-drawio-png.mjs <out-dir> <file.drawio> [more.drawio ...]
// Env:   PLAYWRIGHT_CORE  path to the playwright-core package (default: the one bundled with @playwright/mcp)
//        CHROMIUM_PATH    path to a Chromium/Chrome executable (default: Playwright's own headless shell)
//        PLAYWRIGHT_BROWSERS_PATH  where Playwright browsers are installed (default: /inner_container/opt/playwright if present)
//        SCALE            device scale factor (default 2)
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);

function findFirst(candidates) {
  return candidates.find((p) => p && fs.existsSync(p));
}

function findPlaywrightCore() {
  if (process.env.PLAYWRIGHT_CORE) return process.env.PLAYWRIGHT_CORE;
  const roots = [
    process.execPath ? path.resolve(path.dirname(process.execPath), '..', 'lib', 'node_modules') : null,
    '/usr/local/lib/node_modules',
    '/usr/lib/node_modules',
  ];
  for (const root of roots) {
    if (!root) continue;
    const p = findFirst([
      path.join(root, '@playwright/mcp/node_modules/playwright-core'),
      path.join(root, 'playwright-core'),
      path.join(root, 'playwright/node_modules/playwright-core'),
    ]);
    if (p) return p;
  }
  throw new Error('playwright-core not found; set PLAYWRIGHT_CORE');
}

// Returns an explicit executable path, or undefined to let Playwright pick its own headless shell.
function findChromium() {
  if (process.env.CHROMIUM_PATH) return process.env.CHROMIUM_PATH;
  const base = process.env.PLAYWRIGHT_BROWSERS_PATH || '/inner_container/opt/playwright';
  if (fs.existsSync(base)) {
    process.env.PLAYWRIGHT_BROWSERS_PATH = base; // Playwright resolves chromium_headless_shell-* from here
  }
  return undefined;
}

const [outDir, ...files] = process.argv.slice(2);
if (!outDir || files.length === 0) {
  console.error('usage: node render-drawio-png.mjs <out-dir> <file.drawio> [...]');
  process.exit(2);
}
fs.mkdirSync(outDir, { recursive: true });

const executablePath = findChromium(); // must run before playwright-core is loaded (reads PLAYWRIGHT_BROWSERS_PATH)
const { chromium } = require(findPlaywrightCore());
const browser = await chromium.launch({
  ...(executablePath ? { executablePath } : {}),
  args: ['--no-sandbox', '--disable-gpu', '--disable-crash-reporter', '--disable-breakpad'],
});
const scale = Number(process.env.SCALE || 2);
let failed = 0;

for (const file of files) {
  const xml = fs.readFileSync(file, 'utf8');
  const config = JSON.stringify({ highlight: '#0000ff', nav: false, resize: false, toolbar: '', xml, 'auto-fit': false });
  const html = `<!doctype html><html><head><meta charset="utf-8"><style>body{margin:0;background:#fff}</style></head>
<body><div class="mxgraph" style="max-width:100%" data-mxgraph='${config.replace(/&/g, '&amp;').replace(/'/g, '&#39;')}'></div>
<script src="https://viewer.diagrams.net/js/viewer-static.min.js"></script></body></html>`;
  const page = await browser.newPage({ viewport: { width: 2400, height: 1600 }, deviceScaleFactor: scale });
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  try {
    await page.setContent(html, { waitUntil: 'networkidle', timeout: 60000 });
    await page.waitForSelector('.mxgraph svg', { timeout: 30000 });
    await page.waitForTimeout(1500); // stencils and fonts load lazily
    const box = await page.evaluate(() => {
      const svg = document.querySelector('.mxgraph svg');
      const r = svg.getBoundingClientRect();
      return { x: r.x, y: r.y, width: Math.ceil(r.width), height: Math.ceil(r.height) };
    });
    await page.setViewportSize({ width: Math.max(box.width + 40, 800), height: Math.max(box.height + 40, 600) });
    await page.waitForTimeout(300);
    const out = path.join(outDir, path.basename(file).replace(/\.drawio(\.xml)?$/, '.png'));
    const svgEl = await page.$('.mxgraph svg');
    await svgEl.screenshot({ path: out });
    console.log(`ok  ${out}  ${box.width}x${box.height}`);
  } catch (e) {
    failed++;
    console.error(`FAIL ${file}: ${e.message}`);
  } finally {
    if (errors.length) console.error(`  page errors: ${errors.slice(0, 3).join(' | ')}`);
    await page.close();
  }
}
await browser.close();
process.exit(failed ? 1 : 0);
