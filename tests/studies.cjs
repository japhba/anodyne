// Test both editions with the network disabled. Check every deep link without
// loading the much larger viewer or its variable fonts.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium, firefox, webkit} = require('playwright');

const root = path.resolve(__dirname, '..');
const engine = process.argv[2] || 'chromium';
const hands = ['text', 'lowercase', 'script', 'bold-script', 'fraktur',
  'bold-fraktur', 'double-struck', 'monospace', 'chancery'];
const names = [
  ['b', 'W'], ['a', 'a'], ['e', 'e'], ['n', 'n'], ['uni212C', 'u1D4C0'],
  ['u1D4FA', 'u1D4D1'], ['uni212D', 'u1D528'], ['uni03BA.ss11', 'u1D57A'],
  ['u1D7DF', 'uni03F4.ss12'], ['uni03A9.ss13', 'u1D690'], ['uni03BE.ss14', 'uni03BD.ss14'],
];

function checkStudy({hand, destination}) {
  const {studies, steps} = JSON.parse(document.getElementById('data').textContent);
  const articles = document.querySelectorAll('section:not([hidden]) article');
  const expected = studies.filter(s => s.hand === hand).flatMap(s => s.samples);
  if (expected.length !== articles.length || steps !== 30) throw Error(hand);
  let paths = 0;
  articles.forEach((article, i) => {
    const {style, name, frames} = expected[i];
    const slider = article.querySelector('input');
    const fail = msg => { throw Error(hand + ' ' + style + ' ' + name + ' ' + msg); };
    if (frames.length !== 31 || new Set(frames.map(f => f[0].join())).size !== 31 ||
        frames[0][0].join() !== '400,100,0,14') fail('invalid range');
    frames.forEach(([axes, ...pair], step) => {
      if (step === 0) article.querySelector('.left').click();
      else if (step === steps) article.querySelector('.right').click();
      else {
        slider.value = step;
        slider.dispatchEvent(new Event('input'));
      }
      const href = new URL(article.querySelector('.view').href);
      const params = new URLSearchParams(href.hash.slice(1));
      href.hash = '';
      if (href.href !== destination || params.get('face') !== style || params.get('glyph') !== name ||
          params.get('overlay') !== '1' || ['wght', 'wdth', 'GRAD', 'opsz'].some((tag, j) =>
            params.get(tag) !== String(axes[j]))) fail('wrong viewer link at ' + step);
      const values = Array.from(article.querySelectorAll('dd'), d => d.textContent);
      const [w, d, g, o] = axes;
      const actual = [String(w), d + '%', (g > 0 ? '+' : '') + String(g).replace('-', '−'), o + ' pt'];
      if (slider.valueAsNumber !== step || values.join() !== actual.join() ||
          !slider.getAttribute('aria-valuetext').includes('Weight ' + w)) fail('wrong controls');
      article.querySelectorAll('.plate').forEach((plate, j) => {
        const [, parts, counters, outline] = pair[j];
        const ink = plate.querySelector('.ink');
        const box = ink.getBBox();
        const view = plate.querySelector('svg').viewBox.baseVal;
        if (!box.width || !box.height || box.x <= view.x || box.y <= view.y ||
            box.x + box.width >= view.x + view.width || box.y + box.height >= view.y + view.height ||
            ink.getAttribute('d') !== outline) fail('clipped or mismatched outline at ' + step);
        const counts = parts + ' part' + (parts === 1 ? '' : 's') + ' · ' +
          counters + ' counter' + (counters === 1 ? '' : 's');
        if (plate.querySelector('.counts').textContent !== counts) fail('wrong ink counts');
        paths++;
      });
    });
  });
  return paths;
}

async function checkPage(browser, file, viewer) {
  const page = await browser.newPage({viewport: {width: 1360, height: 900}});
  const url = pathToFileURL(path.resolve(root, file)).href;
  const destination = new URL(viewer, url).href;
  const errors = [];
  page.on('pageerror', err => errors.push(err.message));
  page.on('request', req => {
    if (req.url().split('#')[0] !== url) errors.push(req.url().slice(0, 100));
  });
  await page.context().setOffline(true);
  await page.goto(url + '#script');
  await page.evaluate(() => document.fonts.ready);
  assert.deepEqual(await page.evaluate(() => Array.from(document.fonts, f => f.status)), ['loaded', 'loaded']);
  assert.equal(await page.locator('section:visible').getAttribute('data-key'), 'script');
  assert.equal(await page.locator('pre').textContent(), fs.readFileSync(path.join(root, 'OFL.txt'), 'utf8'));
  assert.equal(await page.locator('#viewer').getAttribute('href'), viewer);
  if (viewer === 'index.html') {
    assert.equal(await page.locator('.brand a').getAttribute('href'), '../');
    assert.equal(await page.locator('a[href="../OFL.txt"]').count(), 1);
    assert.equal(await page.locator('a[href="../?sample=lowercase#try"]').count(), 1);
  } else {
    assert.equal(await page.locator('a[href^="../"]').count(), 0);
  }
  assert.deepEqual(await page.evaluate(() => JSON.parse(document.getElementById('data').textContent)
    .studies.map(s => s.samples.map(a => a.name))), names);
  assert.deepEqual(await page.locator('nav a').evaluateAll(as => as.map(a => a.hash.slice(1))), hands);
  let paths = 0;
  for (const hand of hands) {
    await page.locator('nav a[href="#' + hand + '"]').press('Enter');
    await page.waitForSelector('section[data-key="' + hand + '"]:visible');
    assert.equal(await page.locator('nav a[aria-current]').getAttribute('href'), '#' + hand);
    paths += await page.evaluate(checkStudy, {hand, destination});
  }
  assert.equal(paths, 1364);

  await page.locator('#guides').check();
  assert.equal(await page.locator('section:visible .guide:visible').count(), 4);
  await page.locator('#guides').uncheck();
  assert.equal(await page.locator('section:visible .guide:visible').count(), 0);
  const sliders = page.locator('section:visible input');
  await sliders.first().press('ArrowLeft');
  assert.equal(await sliders.first().inputValue(), '29');
  assert.equal(await sliders.last().inputValue(), '30');
  await sliders.first().press('Home');
  assert.equal(await sliders.first().inputValue(), '0');
  await sliders.first().press('End');
  assert.equal(await sliders.first().inputValue(), '30');

  await page.locator('summary').click();
  for (const width of [1360, 1081, 1024, 941, 940, 768, 767, 600, 390, 320]) {
    await page.setViewportSize({width, height: 900});
    const overflow = await page.evaluate(() => {
      const hidden = Array.from(document.querySelectorAll('section[hidden]'));
      hidden.forEach(s => s.hidden = false);
      const bad = Array.from(document.querySelectorAll(
        'html,body,header,nav,a,section,article,.plate,.label,.controllers,.counts,dd,footer,pre'
      )).filter(e => e.clientWidth && e.scrollWidth > e.clientWidth + 1).map(e => e.outerHTML.slice(0, 50));
      hidden.forEach(s => s.hidden = true);
      return bad;
    });
    assert.deepEqual(overflow, [], 'overflow at ' + width + 'px ' + overflow.join());
  }
  await page.locator('nav a[href="#lowercase"]').click();
  await page.waitForSelector('section[data-key="lowercase"]:visible');
  await page.locator('#back').click();
  assert.equal(await page.locator('nav a:focus').getAttribute('href'), '#lowercase');
  assert.equal(await page.locator('section:visible').count(), 3);
  if (engine === 'chromium') {
    const links = () => page.locator('#series a.view').evaluateAll(nodes => nodes.map(n => n.href));
    const local = await links();
    assert.equal(local.length, 22);
    const pdf = await page.pdf({preferCSSPageSize: true, printBackground: true});
    const bytes = pdf.toString('latin1');
    assert.equal(bytes.match(/\/Type\s*\/Page\b/g)?.length, 11);
    assert(!bytes.includes('file:///'), 'A local path leaked into the portable proof');
    for (const url of local) {
      assert(bytes.includes('https://japhba.github.io/anodyne/review/' + new URL(url).hash));
    }
    assert.deepEqual(await links(), local, 'Printing changed the on-screen viewer links');
  }
  assert.deepEqual(errors, []);
  console.log(engine, file, paths, 'outlines, counts, links, keyboard controls and 10 viewport widths');
  await page.close();
}

async function main() {
  assert(['chromium', 'firefox', 'webkit'].includes(engine));
  const browser = await ({chromium, firefox, webkit})[engine].launch({
    executablePath: engine === 'webkit' ? process.env.ANODYNE_WEBKIT : undefined
  });
  try {
    await checkPage(browser, 'review/studies.html', 'index.html');
    await checkPage(browser, 'build/dist/Anodyne-studies.html', 'Anodyne-review.html');
  } finally {
    await browser.close();
  }
}
main().catch(error => { console.error(error); process.exitCode = 1; });
