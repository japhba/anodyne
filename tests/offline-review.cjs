/* Open the glyph catalogue directly, with no server and no installed fonts. */
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const {createHash} = require('node:crypto');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium, firefox, webkit} = require('playwright');

const engine = process.argv[2] || 'chromium';
const file = process.argv[3] || path.resolve(__dirname, '../build/dist/Anodyne-review.html');

async function review(page) {
  const errors = [];
  page.on('pageerror', err => errors.push(err.message));
  page.on('console', msg => {
    if (msg.type() === 'error') errors.push(msg.text().slice(0,200));
  });
  const url = pathToFileURL(file).href;
  page.on('request', req => {
    const address = req.url().split('#')[0];
    if (address !== url && !/^(data:|blob:)/.test(address)) errors.push(address.slice(0,100));
  });
  const ready = async name => {
    await page.waitForFunction(n => document.getElementById('name').textContent === n &&
      document.querySelector('#stage[aria-busy=false] #after path.shape'), name);
    assert.deepEqual(errors, []);
  };
  const pathData = (selector = '#after path.shape') => page.locator(selector).getAttribute('d');
  const save = async (target, key) => {
    const task = page.waitForEvent('download');
    await target.click();
    const download = await task;
    const name = download.suggestedFilename();
    assert.equal(name, key.split('/').pop());
    const data = await fs.readFile(await download.path());
    const expected = await page.evaluate(k =>
      JSON.parse(document.getElementById('fileIndex').textContent).files[k].sha256, key);
    assert.equal(createHash('sha256').update(data).digest('hex'), expected);
    await download.delete();
  };
  await page.context().setOffline(true);
  try {
    await page.goto(url, {timeout:90000});
    await ready('u1D49C');
    await page.evaluate(() => document.fonts.ready);
    assert.equal(await page.evaluate(() => [...document.fonts][0].status), 'loaded');
    assert.doesNotMatch(await page.textContent('#download'), /download/i);
    assert.equal(await page.locator('#grid button').count(),36);
    assert.equal(await page.locator('#preset option').count(),91);
    const after = await pathData(), before = await pathData('#before path.shape');
    assert.notEqual(after, before);
    await page.check('#overlay');
    await page.check('#points');
    await page.selectOption('#preset','71');
    await ready('u1D49C');
    assert.notEqual(after, await pathData());
    assert.notEqual(before, await pathData('#after .sample'));
    await page.click('#masters summary');
    await page.waitForSelector('#matrix button[data-sample="71"][aria-pressed=true]');
    assert.equal(await page.locator('#matrix button').count(),72);
    assert.equal(await pathData('#matrix [data-sample="71"] path'), await pathData());
    assert.equal(await pathData('#matrix [data-sample="0"] path'), after);
    await page.click('#masters summary');
    const source = page.locator('#parts .source a').first();
    const sourcePath = await source.getAttribute('href');
    await source.click();
    await page.locator('#sourceReader mark').waitFor();
    assert.equal(await page.locator('#sourceInfo.changed').count(),0);
    await save(page.locator('#rawSource'),sourcePath);
    await page.click('#sourceReader button');
    await page.locator('#text .noteLine').first().click();
    await page.locator('#sourceReader mark').waitFor();
    assert.equal(await page.locator('#sourceInfo.changed').count(),0);
    await page.click('#sourceReader button');
    await save(page.locator('#sheet'),'Roman.tsv');
    await save(page.locator('a[href="../OFL.txt"]').first(),'../OFL.txt');
    await page.goto(url + '#face=Italic&glyph=uni03B1.anodyne.grk.fraktur&opsz=6&wdth=62.5');
    await ready('uni03B1.ss10');
    assert.equal(await page.inputValue('#opsz'), '6');
    assert.equal(await page.inputValue('#wdth'), '62.5');
    assert.ok((await pathData('#before path.shape')).length > 20);
    const first = await pathData();
    await page.selectOption('#preset','89');
    await ready('uni03B1.ss10');
    assert.notEqual(first, await pathData());
    await save(page.locator('#sheet'),'Italic.tsv');
    for (const width of [1440, 980, 801, 800, 390, 320]) {
      await page.setViewportSize({width,height:900});
      const extra = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
      assert.ok(extra <= 1, 'Overflow by ' + extra + 'px at ' + width);
    }
    assert.deepEqual(errors, []);
    console.log(engine, '· offline review, both variable pairs, source links, 72 drawings, four downloads');
  } catch (error) {
    console.error(await page.locator('#status').textContent().catch(() => ''),errors.slice(0,4));
    throw error;
  }
}

(async () => {
  assert(['chromium', 'firefox', 'webkit'].includes(engine));
  const browser = await ({chromium, firefox, webkit})[engine].launch({headless:true,
    executablePath:engine === 'webkit' ? process.env.ANODYNE_WEBKIT : undefined});
  try {
    const page = await browser.newPage({viewport:{width:1376,height:1100}});
    page.setDefaultTimeout(90000);
    await review(page);
  } finally {
    await browser.close();
  }
})().catch(err => {console.error(err); process.exitCode = 1;});
