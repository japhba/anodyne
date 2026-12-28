/* Test the eight overlay sheets, including measurements, URLs and navigation. */
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {createHash} = require('node:crypto');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium, firefox, webkit} = require('playwright');

const root = path.resolve(__dirname, '..');
const out = path.join(root, 'build/browser-proofs');
const engine = process.argv[2] || 'chromium';
const live = process.env.ANODYNE_BASE_URL;
const offline = process.argv[3] === 'offline';
const base = offline ? pathToFileURL(path.join(root, 'build/dist/Anodyne-heros.html')) :
  new URL('review/heros.html', live || 'https://local.invalid/');
const cuts = ['regular','italic','bold','bold-italic',
  'condensed-regular','condensed-italic','condensed-bold','condensed-bold-italic'];

async function check(browser) {
  fs.mkdirSync(out, {recursive:true});
  const page = await browser.newPage({viewport:{width:1360,height:890}});
  const errors = [];
  if (offline) {
    await page.route(/^https?:/, route => {
      errors.push('External resource in offline proof: '+route.request().url());
      return route.abort();
    });
  } else if (!live) {
    await page.route('**/*', route => {
      const url = new URL(route.request().url());
      const file = path.resolve(root, '.' + decodeURIComponent(url.pathname));
      if (url.origin !== base.origin || !file.startsWith(root+path.sep) || !fs.existsSync(file)) {
        return route.abort();
      }
      return route.fulfill({path:file});
    });
  }
  const digests = new Map();
  async function checkFile(directory, record) {
    const file = path.resolve(root, directory, record.file);
    if (!digests.has(file)) {
      const digest = createHash('sha256');
      for await (const chunk of fs.createReadStream(file)) digest.update(chunk);
      digests.set(file,digest.digest('hex'));
    }
    assert.equal(record.sha256,digests.get(file),record.file+' differs from the overlay source');
  }
  page.on('pageerror', e => errors.push(e.message));
  page.on('response', r => { if (r.status() >= 400) errors.push(r.url()); });
  const ready = () => page.waitForSelector('#proof[aria-busy=false]:visible');
  const address = expected => page.waitForFunction(values => {
    const params = new URLSearchParams(location.hash.slice(1));
    return Object.entries(values).every(([key, value]) => params.get(key) === value);
  }, expected, {timeout: 3000});
  const capture = key => page.screenshot({path:path.join(out,'heros-'+engine+(offline ? '-offline-' : '-')+key+'.png')});
  const q = key => page.locator('#'+key);
  await page.goto(base.href+'#cut=regular&glyph=a');
  await ready();
  await page.evaluate(() => document.fonts.ready);
  if (offline) {
    const licences = await page.locator('footer pre').allTextContents();
    assert.deepEqual(licences, ['OFL.txt', 'sources/heros/texgyreheros/GUST-FONT-LICENSE.txt']
      .map(name => fs.readFileSync(path.join(root, name), 'utf8')));
    assert.equal(await page.locator('script[src],link[rel="stylesheet"]').count(), 0);
    await page.locator('footer details').evaluateAll(nodes => nodes.forEach(n => n.open = true));
  } else {
    assert.equal(await page.locator('a[download]').getAttribute('href'), 'Anodyne-heros.zip');
  }
  await capture('initial');
  const quick = letter => page.locator('[data-letter="' + letter + '"]');
  await quick('e').click();
  assert.equal(await quick('e').getAttribute('aria-pressed'),'true');
  await quick('n').click();
  assert.match(page.url(), /glyph=n$/);
  await q('forward').click();
  assert.match(page.url(), /glyph=o$/);
  await q('forward').press('ArrowLeft');
  assert.match(page.url(), /glyph=n$/);
  await q('back').click();
  assert.match(page.url(), /glyph=m$/);
  await quick('a').click();
  assert.match(page.url(), /glyph=a$/);
  const mask = q('overlap').locator('svg');
  const paths = () => page.locator('#a .contour,#h .contour').evaluateAll(nodes => nodes.map(n => n.getAttribute('d')));
  const previous = new Set();
  for (const [i,cut] of cuts.entries()) {
    for (const [bit,name] of ['style','weight','width'].entries()) {
      // Use the visible label so WebKit dispatches a real radio change.
      const option = page.locator('input[name="'+name+'"]').nth((i>>bit)&1);
      if (!await option.isChecked()) {
        await option.locator('..').click();
        await ready();
      }
    }
    const expected = JSON.parse(fs.readFileSync(path.join(root,'review/heros',cut+'.json')));
    await checkFile(process.env.ANODYNE_FONTS || 'fonts', {...expected.anodyne,
      file:path.join('variable', expected.anodyne.file)});
    await checkFile('sources/heros/texgyreheros', expected.heros);
    const row = expected.items.find(x => x.a.name === 'a');
    await address({cut});
    assert.deepEqual(await paths(),[row.a.path,row.h.path]);
    assert.equal(await mask.locator('clipPath').count(),1);
    const link = new URL(await q('inspect').evaluate(n => n.href));
    const params = new URLSearchParams(link.hash.slice(1));
    assert.deepEqual(['face','glyph','wght','wdth','GRAD','opsz'].map(k => params.get(k)),
      [expected.style,'a',String(expected.weight),String(expected.width),'0','14']);
    assert(!previous.has(row.a.path));
    previous.add(row.a.path);
    const overlap = r => {
      const area = r.a.area+r.h.area-r.shared;
      return area ? r.shared/area : 1;
    };
    assert.ok((await q('axes').textContent()).includes('Overlap '+(100*overlap(row)).toFixed(1)+'%'));
    await q('sort').selectOption('overlap');
    const first = await page.locator('.tile').first().getAttribute('data-name');
    assert.equal(overlap(expected.items.find(x => x.a.name === first)),
      Math.min(...expected.items.map(overlap)));
    await q('reset').click();
    assert.equal(expected.items.length,899);
    assert.equal(expected.items.filter(r => !r.feature).length,668);
    assert.equal(expected.items.filter(r => r.group === 'Small caps').length,200);
    const count = await page.evaluate(() => {
      const seen = new Set();
      for (let j = 0; j < 20; j++) {
        for (const el of document.querySelectorAll('.tile')) {
          if (el.querySelectorAll('path').length !== 4) throw Error('Missing layer');
          seen.add(el.dataset.name);
        }
        const next = document.getElementById('next');
        if (next.disabled) break;
        next.click();
      }
      document.getElementById('reset').click();
      return seen.size;
    });
    assert.equal(count,899,cut+' unique tiles');
    for (const letter of 'aen') {
      await quick(letter).click();
      const item = expected.items.find(x => x.a.name === letter);
      for (const key of Object.keys(item.a.strokes)) {
        await q('direction').selectOption(key);
        await address({glyph:letter, measure:key});
        const state = new URLSearchParams(new URL(page.url()).hash.slice(1));
        assert.equal(state.get('measure'), key);
        assert.equal(state.get('glyph'), letter);
        assert(!state.has('at'));
        assert(await q('stroke-note').isVisible());
        assert(await q('ruler').isHidden());
        for (const side of ['a','h']) {
          const stroke = item[side].strokes[key];
          const line = q(side).locator('.cut');
          assert.equal(await line.getAttribute('d'), 'M'+stroke.start.join(' ')+'L'+stroke.end.join(' '));
          assert(Math.abs((await line.evaluate(n => n.getTotalLength())) - stroke.thickness) < 0.06);
          assert((await q(side).locator('.reading').textContent()).endsWith(stroke.thickness.toFixed(1)+' units'));
        }
      }
    }
    await quick('a').click();
    assert.equal(await q('direction').inputValue(), 'join');
    await address({glyph:'a', measure:'join'});
    if (!i) await capture('join');

  }
  await page.reload();
  await ready();
  assert.equal(await q('direction').inputValue(), 'join');
  await quick('n').click();
  assert.equal(await q('direction').inputValue(), 'shoulder');
  await q('forward').click();
  assert.equal(await q('direction').inputValue(), 'off');
  assert(await q('stroke-note').isHidden());
  await page.goto(base.href + '#cut=regular&glyph=e');
  await page.waitForFunction(() => document.title && document.querySelector('#selected').textContent.includes('U+0065'));
  await ready();
  await q('direction').selectOption('y');
  for (const key of ['a','h']) {
    const readings = (await q(key).locator('.reading').textContent()).match(/\d+/g).map(Number);
    assert.equal(readings.length,3, 'A vertical cut through e crosses three strokes');
    assert(readings.every(n => n > 50 && n < 100));
  }
  const before = await q('level').textContent();
  await q('position').press('ArrowRight');
  await q('position').press('ArrowRight');
  await page.waitForFunction(old => document.getElementById('level').textContent !== old,before);
  await capture('measure');
  const measurement = new URLSearchParams(new URL(page.url()).hash.slice(1));
  assert.equal(measurement.get('measure'), 'vertical');
  assert.equal(measurement.get('at'), '502');
  const reading = await q('a').locator('.reading').textContent();
  await page.reload();
  await ready();
  assert.equal(await q('direction').inputValue(), 'y');
  assert.equal(await q('position').inputValue(), '502');
  assert.equal(await q('a').locator('.reading').textContent(), reading);
  await q('direction').selectOption('x');
  await q('query').fill('U+0301');
  await page.locator('.tile').first().click();
  assert(await q('mark-note').isVisible());
  await q('reset').click();
  await q('query').fill('a');
  assert.equal(await page.locator('.tile').count(),2);
  await q('group').selectOption('Small caps');
  assert.equal(await page.locator('.tile').count(),1);
  await page.locator('.tile').first().press('Enter');
  assert.match(page.url(), /glyph=a\.sc/);
  await q('reset').click();
  await q('sort').selectOption('width');
  await q('group').selectOption('Greek');
  assert.equal(await page.locator('.tile').count(),54);
  await q('query').fill('nonsense');
  assert(await q('next').isDisabled());
  assert(await q('forward').isDisabled());
  assert(await q('back').isDisabled());
  assert.equal(await page.locator('.tile').count(),0);
  await quick('e').click();
  assert.equal(await q('query').inputValue(), '');
  assert.equal(await q('group').inputValue(), '');
  assert.equal(await q('position').inputValue(), '502');
  assert.equal(await page.locator('.tile[aria-pressed=true]').getAttribute('data-name'), 'e');
  await q('reset').click();
  await page.goto(base.href+'#cut=condensed-bold-italic&glyph=zero.osf');
  await page.waitForFunction(() => document.getElementById('selected').textContent.includes('Oldstyle proportional'));
  await ready();
  for (const width of [1360,1121,1120,980,866,865,768,651,650,519,390,360,320]) {
    await page.setViewportSize({width,height:900});
    const overflow = await page.evaluate(() =>
      Array.from(document.querySelectorAll('html,body,header,main,.controls,figure,.reading,fieldset,.tile,.title,footer'))
        .filter(n => n.scrollWidth > n.clientWidth + 1).map(n => n.outerHTML.slice(0,40)));
    assert.deepEqual(overflow,[],width+'px');
    if (width === 390 || width === 320) await capture(String(width));
  }
  // A held key can select more than 100 drawings inside WebKit's limit.
  // Both the immediate link and the address bar must end on the final glyph.
  const finalLink = await page.evaluate(() => {
    const buttons = ['a','e','n'].map(c => document.querySelector('[data-letter="'+c+'"]'));
    for (let i = 0; i < 120; i++) buttons[i % 3].click();
    return AnodyneBookmark.href();
  });
  assert.equal(new URLSearchParams(new URL(finalLink).hash.slice(1)).get('glyph'), 'n');
  await address({glyph:'n'});
  assert.equal(page.url(),finalLink);
  assert.deepEqual(errors,[]);
  console.log(engine,offline ? 'offline' : 'web','passed all eight cuts, 7,192 tiles, 128 stroke lengths, movable cuts, filters, links and 13 widths.');
}

async function main() {
  assert(['chromium', 'firefox', 'webkit'].includes(engine));
  const browser = await ({chromium, firefox, webkit})[engine].launch({
    executablePath: engine === 'webkit' ? process.env.ANODYNE_WEBKIT : undefined
  });
  try { await check(browser); } finally { await browser.close(); }
}
main().catch(e => { console.error(e); process.exitCode = 1; });
