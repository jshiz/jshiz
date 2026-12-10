// Dev tool: turn the card SVG sources from build_art.py into PNGs at 2x.
// Needs playwright-core (or set PLAYWRIGHT to its folder) and installed Chrome.
//   node scripts/render_cards.cjs <folder with svg files> <folder for png files>
// Then scripts/build_art.py --webp <png folder> writes assets/*.webp.
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright-core');
const fs = require('fs'), path = require('path');
(async () => {
  const [src, out] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  for (const f of fs.readdirSync(src).filter((f) => f.endsWith('.svg'))) {
    const svg = fs.readFileSync(path.join(src, f), 'utf8');
    const [, w, h] = svg.match(/viewBox="0 0 (\d+) (\d+)"/).map(Number);
    const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2 });
    const page = await ctx.newPage();
    await page.setContent(`<body style="margin:0;background:transparent"><img src="data:image/svg+xml;base64,${Buffer.from(svg).toString('base64')}" width="${w}" height="${h}" style="display:block">`);
    await page.waitForTimeout(300);
    await page.screenshot({ path: path.join(out, f.replace('.svg', '.png')), omitBackground: true });
    await ctx.close();
  }
  await browser.close();
})();
