/* Test font selection separately from the demo. A browser can accept the
 * CSS family name while silently rendering another font for a Unicode range.
 * Compare each character to a named desktop face at the same master. */
'use strict';
const assert = require('node:assert/strict');
const { spawn } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const { chromium, firefox, webkit } = require('playwright');
const { styles } = require('../assets/math-variants.json');
const greek = require('../assets/greek-math-styles.json');
const root = path.resolve(__dirname, '..');
const base = 'http://127.0.0.1:8776';
const engine = process.argv[2] || 'chromium';
const useWebKit = engine === 'webkit';

// Kerning cannot cross a font boundary. These runs exercise the complete
// family, including pairs that span two of the text stylesheet's ranges.
const mixedRuns = [
  'AV', 'AṼ', 'Tą', 'Ta', '€–€', '₣]', '₣⌋', '₹]', '¥]', '₾–€', '₸}', '$₿',
  '£4', '£3.42', '€1.02', '2€', '₤4', '₽9', '2₹9', '𝑓⌉', '⌉𝑗', '𝒜[1]',
  '𝒵∥', '𝒱¼', '𝔙𝔚𝔉', '𝛽∥𝜈', '𝒴𝜇', '𝒱∥𝒴', '𝔄𝔄', 'ℬ𝒱', '𝒵»', '𝔙𝔤',
  '𝒜(𝒞)', '𝔃𝔉', '𝙰𝙱𝙲', '𝑔𝒜', '∛[x]', '√[x]', '𝑓𝔤', 'A9', '𝒱∖𝒲', '𝒞(𝒟)'
];

// A system fallback can supply both measurements for an unsupported
// character. Check every sample against both inventories.
function encoded(slant) {
  const file = path.join(root, 'review', slant + '.tsv');
  const [header, ...rows] = fs.readFileSync(file, 'utf8').trimEnd().split(/\r?\n/);
  const column = header.split('\t').indexOf('Unicode');
  assert.ok(column >= 0);
  const chars = new Set();
  for (const row of rows) {
    for (const code of row.split('\t')[column].split(' ')) {
      if (code) chars.add(String.fromCodePoint(parseInt(code.slice(2), 16)));
    }
  }
  return chars;
}

const covered = encoded('Roman');
assert.deepEqual(covered, encoded('Italic'));
const mathLetters = Object.values(styles).flatMap(map => Object.values(map));
// The conversion table also contains the Unicode 18 long-s ligature.
assert.deepEqual(mathLetters.filter(c => !covered.has(c)), ['\u{1D6A6}']);

function samples(math) {
  const cases = [];
  const add = (letters, tag = '') => {
    for (const letter of letters) cases.push([letter, tag]);
  };
  add('IiJjWw0ŐłȘ ЃЖθώɐ');
  add(mathLetters.filter(c => covered.has(c)));
  add('ßẞſﬅ');
  add(Object.values(styles.script), 'ss01');
  add('∂∇∫≤⌘→∅𞸀𞸃𞸓');
  const letters = 'ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρστυφχψω'
    + 'ςϵϑϰϕϱϖϴ∂∇ϜϝϐϒϹϲ϶ϳἄΐ';
  for (const style of Object.values(greek.styles)) {
    add(letters, style.tag);
    add(['ABC abc', 'aefijryHKPQRZ', 'ȘșȚț ǘḯ Ĵé', 'Á ợ ë ' + 'Ģģ ệ ứ'.normalize('NFD'), 'ABC αβγ 0123456789'], style.tag);
  }
  if (math) add(mixedRuns);
  for (const [text] of cases) {
    for (const c of text) assert.ok(covered.has(c), 'Missing browser sample ' + c);
  }
  return cases;
}

// A substituted comma or misplaced mark may leave the advance unchanged.
// Compare both spellings at exactly the same screen coordinates.
async function checkSpellings(page, style, label) {
  const accented = 'Ģģ Ķķ Ļļ Ņņ Ŗŗ ḯ ǘ Ậậ Ệệ Ộộ Ớớ Ờờ Ỡỡ Ứứ Ừừ';
  const ordinary = 'ABCabcEHILQRYZghijkxy';
  const rows = Object.entries(greek.styles).flatMap(([name, {tag}]) => {
    const chancery = name === 'chancery';
    const map = styles[chancery ? 'script' : name];
    const mathematical = Array.from(ordinary, c => map[c]).join('');
    assert.equal(Array.from(mathematical).length, ordinary.length);
    return [
      [[accented, tag], [accented.normalize('NFD'), tag]],
      [[ordinary, tag], [mathematical, chancery ? 'ss01' : '']]
    ];
  });
  const lines = page.locator('main');
  async function render(column) {
    await page.evaluate(async ({column, style}) => {
      const current = document.querySelector('main');
      current.style.cssText = 'background:white;color:black;padding:8px;white-space:pre;'
        + 'font: ' + style + ' 30px/46px Anodyne; font-optical-sizing:none;'
        + 'word-break:keep-all;text-rendering:geometricPrecision';
      current.replaceChildren(...column.map(([text, tag]) => {
        const node = document.createElement('div');
        if (tag) node.style.fontFeatureSettings = '"' + tag + '" 1';
        node.textContent = text;
        return node;
      }));
      await document.fonts.load(style + ' 30px Anodyne', column.map(r => r[0]).join(''));
      await document.fonts.ready;
    }, {column, style});
    return lines.screenshot();
  }
  const ordinaryRows = await render(rows.map(r => r[0]));
  const alternateRows = await render(rows.map(r => r[1]));
  assert.ok(ordinaryRows.equals(alternateRows),
    label + ' drew equivalent accented or mathematical Latin differently');
}

async function check(browser, italic, math, forceFallback = false) {
  const face = italic ? 'Italic' : 'Regular';
  const family = math ? 'Anodyne Math' : 'Anodyne';
  const css = math ? 'mathwebfonts/anodyne-math.css' : 'webfonts/anodyne.css';
  const style = italic ? 'italic' : 'normal';
  const reference = 'fonts/static/Anodyne-' + face + '.ttf';
  const page = await browser.newPage();
  const requests = [];
  page.on('request', r => { if (r.resourceType() === 'font') requests.push(r.url()); });
  try {
    await page.route(base + '/probe', route => route.fulfill({
      contentType: 'text/html; charset=utf-8',
      body: '<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="fonts/' + css
        + '"><style>@font-face {font-family:Reference; font-style:' + style
        + ';src:url("' + reference + '")} span{display:inline-block;white-space:pre;position:absolute;'
        + 'font-size:200px;font-weight:400;font-style:' + style
        + ';font-optical-sizing:none;font-kerning:normal;word-break:keep-all;text-rendering:geometricPrecision;'
        + 'font-variation-settings:"opsz" 14,"wght" 400,"wdth" 100,"GRAD" 0}</style><main></main>'
    }));
    if (forceFallback) {
      await page.route(/\/anodyne-math(-italic)?\.woff2$/, route => route.abort());
    }
    await page.goto(base + '/probe', {waitUntil:'load'});
    const result = await page.evaluate(async ({family, cases, style, mixedCount}) => {
      const current = document.querySelector('main');
      function cell(text, tag, name) {
        const node = document.createElement('span');
        node.textContent = text;
        node.style.fontFamily = name;
        if (tag) node.style.fontFeatureSettings = '"' + tag + '" 1';
        current.append(node);
        return node;
      }
      const pairs = cases.map(([c, tag]) => [cell(c, tag, family), cell(c, tag, 'Reference')]);
      const width = n => n.getBoundingClientRect().width;
      width(current);
      await document.fonts.ready;
      await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
      // A line break opportunity may split a pair in both DOM samples.
      // Compare short expressions to a single canvas run as well.
      const canvas = document.createElement('canvas').getContext('2d');
      // At one pixel per design unit the static font's integer advances
      // survive engines that round each canvas glyph to the nearest pixel.
      canvas.font = style + ' 1000px Reference';
      canvas.textRendering = 'geometricPrecision';
      canvas.fontKerning = 'normal';
      const errors = [];
      for (let i = 0; i < pairs.length; i++) {
        const [measured, reference] = pairs[i].map(width);
        if (Math.abs(measured - reference) > 0.1) errors.push([...cases[i], measured, reference]);
        if (i >= pairs.length - mixedCount) {
          const runWidth = canvas.measureText(cases[i][0]).width / 5;
          if (Math.abs(measured - runWidth) > 0.1) errors.push([cases[i][0], 'canvas', measured, runWidth]);
        }
      }
      const loaded = Array.from(document.fonts).filter(f => f.status === 'loaded').map(f => f.family);
      return {loaded, count:cases.length, errors:errors.slice(0, 10), differences:errors.length};
    }, {family, cases:samples(math), style, mixedCount:math ? mixedRuns.length : 0});
    const label = [engine, family, face, forceFallback ? 'fallback' : ''].join(' ').trim();
    assert.ok(result.loaded.includes(family) && result.loaded.includes('Reference'), label);
    assert.deepEqual(result.errors, [], label + ' has ' + result.differences + ' different advances');
    const ttf = requests.some(s => s.includes('/variable/'));
    if (!useWebKit || !math) assert.equal(ttf, forceFallback, label);
    if (!math) {
      await checkSpellings(page, style, label);
      for (const part of ['latin', 'math-alpha', 'math-letters', 'greek']) {
        assert.ok(requests.some(n => n.endsWith('-' + part + '.woff2')), label + ' must load ' + part);
      }
    }
    console.log(label + ' matched ' + result.count + ' advances via ' + (ttf ? 'TrueType' : 'WOFF2'));
  } finally { await page.close(); }
}

// Below the fold WebKit can capture just the placeholder of a section
// using content-visibility: auto. Check that the formula is on screen.
async function showMath(panel) {
  const visible = await panel.evaluate(async box => {
    box.scrollIntoView({block: 'center', behavior: 'instant'});
    await document.fonts.ready;
    await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    const bounds = box.getBoundingClientRect();
    return box.contains(document.elementFromPoint(bounds.left + bounds.width / 2, bounds.top + bounds.height / 2));
  });
  assert.ok(visible, 'The formula must be on screen before measuring its ink');
}

// Read the horizontal bar over x in the first example. The outline may
// change weight while the renderer still draws a Regular bar.
async function barInk(root) {
  await root.evaluate(() => document.fonts.ready);
  const png = await root.screenshot();
  return root.evaluate(async (sign, image) => {
    const img = new Image();
    img.src = 'data:image/png;base64,' + image;
    await img.decode();
    const canvas = document.createElement('canvas');
    canvas.width = img.width;
    canvas.height = img.height;
    const context = canvas.getContext('2d');
    context.drawImage(img, 0, 0);
    const child = sign.firstElementChild.getBoundingClientRect();
    const x = Math.round((child.left - sign.getBoundingClientRect().left + child.width / 2) * devicePixelRatio);
    // Stop above the x so its strokes cannot stand in for a missing rule.
    const em = parseFloat(getComputedStyle(sign).fontSize) * devicePixelRatio;
    const pixels = context.getImageData(x, 0, 1, Math.ceil(.30 * em)).data;
    let ink = 0;
    for (let i = 0; i < pixels.length; i += 4) {
      const contrast = Math.abs(pixels[i] - pixels[0]);
      if (contrast > 32) ink += contrast / 255;
      else if (ink) break;
    }
    return ink;
  }, png.toString('base64'));
}

function waitForVariableMath(page) {
  return page.waitForFunction(() => Array.from(document.fonts).some(font =>
    font.family.replace(/["']/g, '') === 'Anodyne Math' && font.style === 'normal' && font.status === 'loaded'));
}

async function checkControls(browser) {
  const page = await browser.newPage({viewport: {width: 1280, height: 1000}});
  const errors = [];
  page.on('pageerror', error => errors.push(String(error)));
  let release;
  try {
    await page.goto(base + '/', {waitUntil:'domcontentloaded'});
    await page.evaluate(() => document.fonts.ready);
    for (const id of ['opsz-h', 'alphabets', 'math-live', 'charset', 'sample']) {
      await page.locator('#' + id).scrollIntoViewIfNeeded();
      if (id === 'opsz-h') await page.waitForFunction(() => !document.querySelector('.defer-opsz'));
      await page.evaluate(() => document.fonts.ready);
    }
    for (const selector of ['#sample', '.measure', '.alphabet-row span']) {
      const mode = await page.locator(selector).first().evaluate(n => getComputedStyle(n).wordBreak);
      assert.equal(mode, 'keep-all', selector + ' must preserve kerning across break opportunities');
    }
    const change = (axis, value) => page.locator('#' + axis).evaluate((input, value) => {
      input.value = String(value);
      input.dispatchEvent(new Event('input'));
    }, value);
    const width = async () => {
      const pair = await page.locator('#readout').evaluate(node => [
        parseFloat(node.textContent),
        Number(document.querySelector('.measure').getBoundingClientRect().width.toFixed(1))
      ]);
      assert.equal(pair[0], pair[1], engine + ' must display the current measured width');
      return pair[0];
    };
    const regular = await width();
    if (!useWebKit) {
      // Hold the first request long enough to inspect the loading message.
      const hold = new Promise(resolve => { release = resolve; });
      await page.route('**/fonts/mathwebfonts/anodyne-math.woff2', async route => {
        await hold;
        await route.continue();
      });
    }
    await change('wght', 700);
    if (!useWebKit) {
      await page.waitForFunction(() => document.getElementById('stage-font').textContent.includes('Loading'));
      assert.equal(await page.locator('#readout').getAttribute('aria-busy'), 'true');
      // Return to the text master while the first variable request is in
      // flight. The next selection must resume that request and remeasure.
      await change('wght', 400);
      assert.equal(await page.locator('#readout').getAttribute('aria-busy'), null);
      assert.equal(await page.locator('#stage-font').textContent(), '');
      assert.equal(await width(), regular);
      await change('wght', 700);
      assert.equal(await page.locator('#readout').getAttribute('aria-busy'), 'true');
      release();
    }
    await waitForVariableMath(page);
    await page.waitForFunction(() => !document.getElementById('readout').hasAttribute('aria-busy'));
    assert.equal(await page.locator('#stage-font').textContent(), '');
    const bold = await width();
    assert.ok(bold > regular, engine + ' must refresh measurements after the variable font loads');
    await change('grad', 150);
    assert.equal(await width(), bold);
    await change('wdth', 62.5);
    const narrow = await width();
    assert.ok(narrow < bold);
    await change('opsz', 72);
    assert.notEqual(await width(), narrow);
    const math = page.locator('#math-render');
    await showMath(math);
    const before = await math.screenshot();
    await change('math-wght', 900);
    assert.ok(!before.equals(await math.screenshot()), engine + ' must redraw the formula');
    await page.locator('#math-preset').selectOption('roots');
    await page.waitForFunction(() => document.querySelectorAll('#math-render msqrt, #math-render mroot').length === 8);
    await showMath(math);
    const sign = math.locator('msqrt').first();
    const heavy = await barInk(sign);
    await change('math-wght', 100);
    const thin = await barInk(sign);
    assert.ok(thin > 0 && heavy - thin > .7, engine + ' root thickness in Black and Thin ' + [heavy, thin]);
    await change('math-wght', 400);
    if (!useWebKit) {
      // Fail both sources. Returning to the static master clears the warning.
      await page.route('**/fonts/mathwebfonts/anodyne-math-italic.woff2', route => route.abort());
      await page.route('**/fonts/variable/Anodyne-Italic*', route => route.abort());
      await page.locator('#alphabet-face').selectOption('Italic');
      await page.locator('#alphabet-master').selectOption('700,62.5,150,6');
      await page.waitForFunction(() => document.getElementById('alphabet-list-font').textContent.includes('unavailable'));
      await page.locator('#alphabet-reset').click();
      assert.equal(await page.locator('#alphabet-list-font').textContent(), '');
    }
    assert.deepEqual(errors, []);
    console.log(engine + ' passed scrolling, all four axes, grade spacing and native formula controls');
  } finally {
    if (release) release();
    await page.close();
  }
}

// A variable math face can finish loading through its fallback URL
// without emitting loadingdone. Fit the first narrow root before a resize.
async function checkRootLoad(browser) {
  const page = await browser.newPage({viewport: {width: 320, height: 800}, deviceScaleFactor: 2});
  try {
    // Reproduce WebKit's missing notification in every engine.
    await page.addInitScript(() => {
      document.fonts.addEventListener('loadingdone', event => event.stopImmediatePropagation());
    });
    await page.goto(base + '/?math=roots#math-lab', {waitUntil: 'domcontentloaded'});
    await page.waitForFunction(() => document.querySelectorAll('#math-render msqrt, #math-render mroot').length === 8);
    const panel = page.locator('#math-render');
    await showMath(panel);
    await page.evaluate(() => {
      for (const [id, value] of [['math-wght', 100], ['math-wdth', 62.5]]) {
        const input = document.getElementById(id);
        input.value = value;
        input.dispatchEvent(new Event('input'));
      }
    });
    await waitForVariableMath(page);
    await showMath(panel);
    const inset = await panel.locator('msqrt').first().evaluate(sign => {
      const row = sign.firstElementChild.getBoundingClientRect();
      return row.left - sign.getBoundingClientRect().left - parseFloat(getComputedStyle(sign).getPropertyValue('--inner'));
    });
    assert.ok(Math.abs(inset) < 1, engine + ' must refit the cap when the narrow font loads, inset ' + inset);
  } finally { await page.close(); }
}

async function checkAlphabetLoading(browser) {
  // While Italic is in flight a system fallback may make every set look
  // identical. Warn on both controls and clear the message on a slant change.
  const page = await browser.newPage();
  page.setDefaultTimeout(90000);
  let release;
  try {
    const hold = new Promise(resolve => { release = resolve; });
    await page.route('**/fonts/static/Anodyne-Italic.ttf', async route => {
      await hold;
      await route.abort();
    });
    await page.goto(base + '/?sample=alphabets&style=ss10#try', {waitUntil:'domcontentloaded'});
    await page.locator('#t-italic').click();
    await page.locator('#alphabet-face').selectOption('Italic');
    const messages = ['stage-font', 'alphabet-list-font'];
    await page.waitForFunction(ids => ids.every(id =>
      document.getElementById(id).textContent.includes('Loading Anodyne Italic')), messages);
    assert.equal(await page.locator('#readout').getAttribute('aria-busy'), 'true');
    release();
    await page.waitForFunction(ids => ids.every(id =>
      document.getElementById(id).textContent.includes('fallback')), messages);
    await page.locator('#t-italic').click();
    await page.locator('#alphabet-reset').click();
    await page.waitForFunction(ids => ids.every(id => !document.getElementById(id).textContent), messages);
    assert.equal(await page.locator('#readout').getAttribute('aria-busy'), null);
    assert.equal(await page.locator('#greek-style').inputValue(), 'ss10');
    assert.match(await page.locator('#sample').textContent(), /^ABC abc · ΑΒΓ αβγ/);
  } finally {
    release();
    await page.close();
  }
}

async function main() {
  const server = spawn('python3', ['-m', 'http.server', '8776', '--bind', '127.0.0.1'],
    { cwd: root, stdio: 'ignore' });
  let browser;
  try {
    browser = await ({ chromium, firefox, webkit })[engine].launch({
      headless:true, executablePath:useWebKit ? process.env.ANODYNE_WEBKIT : undefined
    });
    for (const italic of [false, true]) {
      await check(browser, italic, false);
      await check(browser, italic, true);
      if (!useWebKit) await check(browser, italic, true, true);
    }
    await checkControls(browser);
    await checkRootLoad(browser);
    await checkAlphabetLoading(browser);
  } finally {
    server.kill();
    if (browser) await browser.close();
  }
}

main().catch(e => { console.error(e); process.exitCode = 1; });
