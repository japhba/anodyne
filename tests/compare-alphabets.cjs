// Open the single-file proof as a local document with the network disabled.
'use strict';
const assert = require('node:assert/strict');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium, firefox, webkit } = require('playwright');

const engine = process.argv[2] || 'chromium';
const file = process.argv[3] || path.resolve(__dirname, '../build/dist/Anodyne-alphabets.html');

async function proof(page) {
  const errors = [];
  page.on('pageerror', err => errors.push(err.message));
  page.on('request', req => {
    if (!req.url().startsWith('file:')) errors.push(req.url().slice(0, 100));
  });
  await page.context().setOffline(true);
  await page.goto(pathToFileURL(file).href);
  await page.waitForFunction(() => document.querySelectorAll('.sample').length === 14 ||
    document.getElementById('status').textContent.startsWith('Could'));
  assert.equal(await page.textContent('#status'), '');
  const faces = await page.evaluate(() => Array.from(document.fonts, f => [f.family, f.status]));
  assert.deepEqual(faces.sort(), [
    'NewItalic','NewRoman','OldItalic','OldRoman'
  ].map(f => [f, 'loaded']));
  for (const width of [1440, 1024, 768, 681, 680, 390, 320]) {
    await page.setViewportSize({width, height: 900});
    await page.click('#reset');
    for (const mode of ['old', 'masters', 'single']) {
      await page.selectOption('#mode', mode);
      assert.equal(await page.locator('.sample:visible').count(), mode === 'single' ? 7 : 14);
      const overflow = await page.evaluate(() =>
        document.documentElement.scrollWidth - document.documentElement.clientWidth);
      assert(overflow <= 1, 'Overflow at ' + width + ' in ' + mode);
    }
  }
  await page.setViewportSize({width: 1440, height: 1000});
  await page.click('#reset');
  await page.fill('#word', 'Aa ὕψος 03');
  const samples = page.locator('.sample');
  for (let i = 0; i < 14; i += 2) {
    assert.equal(await samples.nth(i).textContent(), 'Aa ὕψος 03');
  }
  assert.equal(await samples.nth(1).textContent(), '𝒜𝒶 ὕψος 03');
  assert.equal(await samples.nth(9).textContent(), '𝔸𝕒 ὕψος 𝟘𝟛');
  assert.match(await samples.nth(13).evaluate(el => getComputedStyle(el).fontFeatureSettings), /ss01/);
  await page.fill('#word', 'Á Ĳ ﬁ ą ư ḯ · ὕψος');
  assert.equal(await page.locator('#notice').isVisible(), false);
  assert.equal(await samples.nth(4).textContent(), 'Á Ĳ ﬁ ą ư ḯ · ὕψος');
  assert.equal(await samples.nth(5).textContent(),
    '𝔄\u0301 ℑ𝔍 𝔣𝔦 𝔞\u0328 𝔲\u031b 𝔦\u0308\u0301 · ὕψος');
  await page.fill('#word', 'Aa ὕψος');
  const widths = () => samples.evaluateAll(cells => cells.map(el => {
    const range = document.createRange();
    range.selectNodeContents(el);
    return range.getBoundingClientRect().width;
  }));
  function match(row) {
    return row.every((w, i) => i % 2 || Math.abs(w - row[i+1]) < 0.02);
  }
  assert(!match(await widths()), 'Both releases have identical sample widths');
  await page.selectOption('#mode', 'masters');
  for (const [id, value] of Object.entries({
    face: 'Italic', wght: '900', wdth: '62.5', GRAD: '150', opsz: '72'
  })) await page.selectOption('#a-' + id, value);
  await page.selectOption('#level', '2');
  assert(!match(await widths()), 'Changing the master did not affect the sample');
  await page.click('#b-panel button');
  assert(match(await widths()), 'Copied settings gave different widths');
  const styles = await samples.evaluateAll(cells => cells.map(el => {
    const s = getComputedStyle(el);
    return [s.fontFamily, s.fontFeatureSettings, s.fontVariationSettings];
  }));
  for (const [i, [family, tags, axes]] of styles.entries()) {
    assert.match(family, /NewItalic/);
    assert(tags.includes('ss' + String(8 + Math.floor(i / 2)).padStart(2, '0')));
    assert.match(tags, /ssty["']? 2/);
    assert(!tags.includes('ss01'), 'Chancery needs only ss14 in 0.800');
    assert.equal(await samples.nth(i).textContent(), 'Aa ὕψος');
    for (const tag of ['wght', 'wdth', 'GRAD', 'opsz']) assert(axes.includes(tag));
  }
  await page.click('#reset');
  assert.equal(await page.inputValue('#level'), '0');
  assert.equal(await page.inputValue('#a-face'), 'Roman');
  assert.deepEqual(errors, []);
  console.log(engine + ' · 4 embedded fonts, 7 alphabets, 3 modes and 7 viewport widths');
}

async function main() {
  assert(['chromium', 'firefox', 'webkit'].includes(engine));
  const wk = engine === 'webkit';
  const browser = await ({chromium, firefox, webkit})[engine].launch({
    headless: true, executablePath: wk ? process.env.ANODYNE_WEBKIT : undefined
  });
  try {
    await proof(await browser.newPage());
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
