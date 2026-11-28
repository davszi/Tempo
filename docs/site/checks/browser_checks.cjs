// Browser checks for one built page, run from the project root (the kit is ./.docs-kit).
// Usage: node docs/site/checks/browser_checks.cjs <baseUrl> <page.html> <outDir>
// Example: node docs/site/checks/browser_checks.cjs http://127.0.0.1:8331 fsrs-memory.html /tmp/x
// Needs Node 22 and NODE_PATH pointing at a node_modules with playwright; the project does not install it.
// Serve .build/docs on loopback first. Uses the kit reusable browser checks (assertSlideFaces, assertTextSize).
// For each width (1600x1000, 390x844) and each reader chapter:
//   - assertSlideFaces within the chapter (expects one face per chapter),
//   - captures every face unclipped to <outDir>/<page>--<chapter>--face--<width>.png,
//   - captures the chapter viewport to <outDir>/<page>--<chapter>--<width>.png.
// Then smallText over the page with every chapter shown and folds open. Below a 1280 px window it
// leaves out the labels of drawings in the content: the kit's figure rule asks 11 px of them only
// at 1280 px or wider; in a narrower column a drawing shrinks to fit and the reader enlarges it.
// Writes <outDir>/<page>--checks.json and exits 1 when any check fails.
const path = require('node:path');
const fs = require('node:fs');
const {chromium} = require('playwright');
const bc = require(path.resolve('.docs-kit/tooling/browser_checks.cjs'));
const [base, pageName, out] = process.argv.slice(2);
fs.mkdirSync(out, {recursive: true});
const stem = pageName.replace(/\.html$/, '');
(async () => {
  const browser = await chromium.launch();
  const result = {page: pageName, widths: {}, failures: []};
  for (const [w, h] of [[1600, 1000], [390, 844]]) {
    const ctx = await browser.newContext({viewport: {width: w, height: h}, colorScheme: 'dark'});
    const page = await ctx.newPage();
    const url = `${base}/html/${pageName}`;
    await page.goto(url, {waitUntil: 'networkidle'});
    await bc.settle(page);
    const ids = await page.evaluate(() => [...document.querySelectorAll('[data-reader-chapter]')].map(c => c.id));
    const r = {chapters: {}, layout: null, smallText: null};
    for (const id of ids) {
      const c = {};
      try {
        // Fresh load per chapter: captureElement({unclip}) leaves styles on ancestors,
        // which made later chapters measure ~681 px sideways overflow (fixed 2026-11-26).
        await page.goto('about:blank');
        await bc.goHash(page, url, id);
        await page.waitForTimeout(400);
        c.faces = await bc.slideFaces(page, {within: '#' + id});
        try { await bc.assertSlideFaces(page, {within: '#' + id, expectShown: 1}); c.ok = true; }
        catch (e) { c.ok = false; result.failures.push(`${w}px ${id}: ${e.message.slice(0, 600)}`); }
        await page.screenshot({path: path.join(out, `${stem}--${id}--${w}.png`)});
        const n = await page.locator(`#${id} [data-slide-face]`).count();
        for (let i = 0; i < n; i++) {
          const file = path.join(out, `${stem}--${id}--face${n > 1 ? i + 1 : ''}--${w}.png`);
          await bc.captureElement(page, `#${id} [data-slide-face] >> nth=${i}`, file, {unclip: true});
        }
      } catch (e) { c.error = e.message.slice(0, 400); result.failures.push(`${w}px ${id}: ${c.error}`); }
      r.chapters[id] = c;
    }
    await page.goto(url, {waitUntil: 'networkidle'});
    await bc.settle(page);
    try { r.layout = await bc.checkLayout(page); }
    catch (e) { r.layout = {error: e.message.slice(0, 400)}; result.failures.push(`${w}px layout: ${r.layout.error}`); }
    // Show every chapter and open folds before the text-size check.
    await page.evaluate(() => {
      document.querySelectorAll('details').forEach(d => d.open = true);
      document.querySelectorAll('[data-reader-chapter]').forEach(c => { c.inert = false; c.classList.add('topic-active'); });
    });
    const textOpts = w < 1280 ? {ignore: 'main svg'} : {};
    try { await bc.assertTextSize(page, textOpts); r.smallText = []; }
    catch (e) { r.smallText = await bc.smallText(page, textOpts); result.failures.push(`${w}px smallText: ${e.message.slice(0, 600)}`); }
    result.widths[w] = r;
    await ctx.close();
  }
  await browser.close();
  fs.writeFileSync(path.join(out, `${stem}--checks.json`), JSON.stringify(result, null, 1));
  console.log(result.failures.length ? 'FAIL\n' + result.failures.join('\n') : `PASS ${pageName}: faces and text size at 1600 and 390`);
  process.exit(result.failures.length ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
