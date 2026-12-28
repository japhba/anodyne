/* Browser checks for the type tester and comparison controls. Run npm ci, npx playwright install
 * chromium, then npm run test:browser. ANODYNE_BASE_URL can target an existing
 * server; otherwise this script serves the repository on localhost:8766.
 */
const assert = require('node:assert/strict');
const { spawn } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require(process.env.ANODYNE_PLAYWRIGHT_MODULE || 'playwright');

const root = path.resolve(__dirname, '..');
const output = path.join(root, 'build', 'browser-proofs');
const base = process.env.ANODYNE_BASE_URL || 'http://127.0.0.1:8766';
let server;

async function serve() {
  if (process.env.ANODYNE_BASE_URL) return;
  server = spawn('python3', ['-m', 'http.server', '8766', '--bind', '127.0.0.1'], { cwd: root, stdio: 'ignore' });
  for (let i = 0; i < 40; i++) {
    try { if ((await fetch(base)).ok) return; } catch (_) {}
    await new Promise(resolve => setTimeout(resolve, 100));
  }
  throw new Error('The local preview server did not become ready');
}

const styles = ['ss08', 'ss09', 'ss10', 'ss11', 'ss12', 'ss13', 'ss14'];

// On a busy machine the network can go quiet while the browser is still
// parsing the gallery above the script that initializes the sample controls.
async function openTester(page, url) {
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  await page.evaluate(() => document.fonts.ready);
}

async function checkTester(page, prefix = 'text') {
  const sample = page.locator('#sample');
  const preset = name => page.locator('#text-preset').selectOption(name);
  const press = tag => page.locator('#t-' + tag).click();
  const settings = () => sample.evaluate(node => getComputedStyle(node).fontFeatureSettings);
  const capture = () => sample.screenshot({caret: 'hide'});
  const edit = async text => { await sample.fill(text); await sample.blur(); };
  const reset = () => page.locator('#clear-features').click();

  // CSS can show the requested family while a missing mark in a split webfont
  // makes Chromium use a system face for the whole cluster.
  const session = await page.context().newCDPSession(page);
  await session.send('DOM.enable');
  await session.send('CSS.enable');
  const {root} = await session.send('DOM.getDocument');
  const {nodeId} = await session.send('DOM.querySelector', {nodeId: root.nodeId, selector: '#sample'});
  async function glyphCount(face) {
    await page.evaluate(() => document.fonts.ready);
    const {fonts} = await session.send('CSS.getPlatformFontsForNode', {nodeId});
    assert.ok(fonts.length > 0);
    for (const font of fonts) assert.equal(font.postScriptName, 'Anodyne-' + face, 'No fallback in ' + await sample.textContent());
    return fonts.reduce((n, font) => n + font.glyphCount, 0);
  }

  await page.locator('.play').screenshot({path: path.join(output, prefix + '-defaults.png')});
  for (const face of ['Regular', 'Italic']) {
    if (face === 'Italic') await press('italic');
    await preset('text');
    const defaults = await capture();
    await glyphCount(face);
    for (const tag of ['cv03', 'cv04', 'cv06', 'cv07', 'cv08', 'cv09', 'dlig', 'ss01', 'ss15', 'smcp', 'frac', 'pnum', 'onum', 'zero']) {
      await press(tag);
      assert.match(await settings(), new RegExp(tag));
      assert.ok(!defaults.equals(await capture()), face + ' ' + tag + ' must change actual glyphs');
      await press(tag);
      assert.equal(await settings(), 'normal');
    }

    await preset('lowercase');
    assert.match(await sample.textContent(), /An evening in Annecy\nHannah and René/);
    await glyphCount(face);
    const roundHeel = await capture();
    await press('cv07');
    assert.ok(!roundHeel.equals(await capture()), face + ' flat heel must change the lowercase proof');
    await press('cv07');
    await preset('accents');
    assert.match(await sample.textContent(), /Ç ç.*Ş ş.*Ţ ţ/);
    assert.match(await sample.textContent(), /Buổi sáng ở biển/);
    await glyphCount(face);
    await preset('letters');
    const forms = [await capture()];
    for (const value of ['1', '2', '3']) {
      await page.locator('#t-cv05').selectOption(value);
      const current = await capture();
      assert.ok(forms.every(image => !current.equals(image)), face + ' capital Eng ' + value + ' must be distinct');
      forms.push(current);
    }
    await reset();
    assert.equal(await page.locator('#t-cv05').inputValue(), '0');
    const style = page.locator('#greek-style');
    async function checkAlphabet(language) {
      const text = await sample.textContent();
      const drawings = [await capture()];
      for (const tag of styles) {
        await style.selectOption(tag);
        assert.equal(await sample.textContent(), text);
        assert.match(await settings(), new RegExp(tag));
        await glyphCount(face);
        const current = await capture();
        assert.ok(drawings.every(image => !current.equals(image)),
          face + ' ' + tag + ' must select a distinct ' + language + ' alphabet');
        drawings.push(current);
      }
      return drawings[0];
    }
    await preset('alphabets');
    const mixed = await sample.textContent();
    assert.match(mixed, /ABC abc · ΑΒΓ αβγ/);
    await edit('ABC abc Gg Hh Qq');
    await checkAlphabet('Latin');
    await press('cv07');
    assert.equal(await style.inputValue(), '');
    await style.selectOption('ss12');
    assert.equal(await page.locator('#t-cv07').getAttribute('aria-pressed'), 'false');
    await edit(mixed);
    assert.equal(await sample.innerText(), mixed);
    await glyphCount(face);
    await reset();
    await preset('greek');
    const greek = await checkAlphabet('Greek');
    await press('smcp');
    assert.equal(await page.locator('#greek-style').inputValue(), '');
    const smallCaps = await capture();
    await press('ss06');
    assert.ok(!smallCaps.equals(await capture()), 'Accents must change Greek small capitals');
    await reset();
    await press('ss07');
    assert.ok(!greek.equals(await capture()), 'Adscript iota must change Greek capitals');
    await page.locator('#greek-style').selectOption('ss12');
    assert.equal(await page.locator('#t-ss07').getAttribute('aria-pressed'), 'false');
    await reset();

    for (const name of ['script', 'devanagari', 'phonetics', 'figures', 'cyrillic']) {
      await preset(name);
      await glyphCount(face);
      if (name === 'phonetics') {
        const original = await sample.innerText();
        await edit('ə˞ɜ˞');
        assert.equal(await glyphCount(face), 2, 'The IPA hooks must join across the webfont subsets');
        const joined = await capture();
        await edit('ɚɝ');
        assert.ok(joined.equals(await capture()), 'IPA pairs and single letters must look alike');
        await edit(original);
      }
    }
    const cyrillic = await capture();
    await press('ss15');
    assert.ok(!cyrillic.equals(await capture()), face + ' ss15 must change Cyrillic І and Ї');
    await reset();
  }
  await press('italic');
  await preset('script');
  const lines = (await sample.textContent()).split('\n');
  assert.deepEqual(lines.map(line => Array.from(line).length), [26, 26]);
  for (const letters of lines) {
    await edit(letters);
    const roundhand = await capture();
    await press('ss01');
    assert.ok(!roundhand.equals(await capture()), 'Chancery must change each case separately');
    await reset();
  }
  await edit(lines.join('\n'));
  await preset('letters');
  await preset('script');
  assert.equal(await sample.textContent(), lines.join('\n'), 'Switching presets must preserve multiline edits');

  const alphabets = page.locator('#alphabet-list');
  assert.equal(await alphabets.locator('.alphabet-row').count(), 7);
  const sizes = [await alphabets.screenshot({path: path.join(output, prefix + '-alphabets.png')})];
  for (const level of ['1', '2']) {
    await page.locator('#alphabet-size').selectOption(level);
    const current = await alphabets.screenshot();
    assert.ok(sizes.every(image => !current.equals(image)), 'ssty ' + level + ' must change the glyphs');
    sizes.push(current);
  }
  await page.locator('#alphabet-size').selectOption('0');
  for (const face of ['Regular', 'Italic']) {
    if (face === 'Italic') await press('italic');
    await edit('ff fi fl ffi ffl ſt st');
    assert.equal(await glyphCount(face), 22);
    await press('dlig');
    assert.equal(await glyphCount(face), 13, face + ' must join all seven ligatures, including long s + t');
    await press('smcp');
    assert.equal(await page.locator('#t-dlig').getAttribute('aria-pressed'), 'false');
    assert.equal(await glyphCount(face), 22);
    await reset();
    await edit('α\u0304\u0313\u0301ι\u0308\u0304\u0301');
    assert.equal(await glyphCount(face), 2, face + ' must compose Greek length marks');
    await edit('𝒾̂ д́ ɡ́ t̠');
    await glyphCount(face);

    // Format 14 must work in the desktop cuts and across the Latin,
    // mathematical-letter and operator subsets when served through CSS.
    for (const [base, tag] of [['0', 'zero'], ['𝒜ℋℬ𝒬', 'ss01'], ['∅⊊⊋', '']]) {
      await edit(base);
      await glyphCount(face);
      const original = await capture();
      await edit(Array.from(base, c => c + '\uFE00').join(''));
      assert.equal(await glyphCount(face), Array.from(base).length);
      const selected = await capture();
      assert.ok(!selected.equals(original), face + ' must display the variation of ' + base);
      if (tag) {
        await edit(base);
        await press(tag);
        assert.ok(selected.equals(await capture()), tag + ' and U+FE00 must agree for ' + base);
        await reset();
      }
    }
  }
  await session.detach();
  await press('italic');
  await preset('text');
}

async function checkAlphabetComparison(page) {
  const panel = page.locator('section[aria-labelledby="alphabets"]');
  const first = panel.locator('.alphabet-row').first();
  const archives = () => page.evaluate(() => performance.getEntriesByType('resource')
    .filter(r => r.name.includes('/review/0.700/')).map(r => r.name.split('/').pop()));
  assert.deepEqual(await archives(), [], '0.700 is only needed on request');
  const presets = await panel.locator('#alphabet-master option').evaluateAll(opts => opts.map(o => o.value));
  const summary = JSON.parse(fs.readFileSync(path.join(root, 'review', 'summary.json')));
  const expected = summary.samples.slice(0, summary.masters).map(p => p.join(','));
  assert.equal(presets.length, 72);
  assert.deepEqual(presets.sort(), expected.sort());
  const latin = panel.locator('#alphabet-latin'), greek = panel.locator('#alphabet-greek');
  const words = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';
  const variants = JSON.parse(fs.readFileSync(path.join(root, 'assets', 'math-variants.json')));
  const hands = ['script','bold-script','fraktur','bold-fraktur','double-struck','monospace','script'];
  await latin.fill(words);
  const runs = await panel.locator('.alphabet-row span:not([lang])').allTextContents();
  assert.deepEqual(runs, styles.map(() => words));
  const settings = await panel.locator('.alphabet-row span').evaluateAll(cells =>
    cells.map(cell => getComputedStyle(cell).fontFeatureSettings));
  styles.forEach((tag, i) => {
    assert.match(settings[2*i], new RegExp(tag));
    assert.equal(settings[2*i], settings[2*i + 1]);
  });
  // Compare the actual pixels in the ordinary-text column with a typeset
  // mathematical Unicode run. Only Chancery needs ss01 in the latter.
  const phrase = 'ABC abc 07';
  const encoded = hands.map(h => Array.from(phrase, c => variants.styles[h][c] || c).join(''));
  const column = panel.locator('.alphabet-row span:not([lang])');
  const grid = panel.locator('#alphabet-list');
  await latin.fill(phrase);
  const regularText = await grid.screenshot();
  await column.evaluateAll((cells, words) => cells.forEach((cell, i) => {
    cell.textContent = words[i];
    cell.style.fontFeatureSettings = i === 6 ? '"ss01" 1' : 'normal';
  }), encoded);
  assert.ok(regularText.equals(await grid.screenshot()), 'Styled Latin must match mathematical Unicode');
  await column.evaluateAll(cells => cells.forEach(cell => cell.style.removeProperty('font-feature-settings')));
  await latin.fill('Á Ĳ ﬁ ą ư ḯ · ὕψος');
  assert.deepEqual(await column.allTextContents(), styles.map(() => 'Á Ĳ ﬁ ą ư ḯ · ὕψος'));
  assert.equal(await panel.locator('.archive').count(), 0);
  assert.deepEqual(await archives(), [], 'Typing on its own must not download 0.700');
  await latin.fill('Áℬℍ𝓌 · ἄᾧ');
  assert.equal(await first.locator('span').first().textContent(), 'ÁBHw · ἄᾧ');
  await latin.fill('Anodyne');
  await greek.fill('ἄνθρωπος');
  const current = await first.screenshot();
  await panel.locator('#alphabet-master').selectOption('700,62.5,150,6');
  assert.ok(!current.equals(await first.screenshot()), 'Selected master must change the drawings');
  const toggle = panel.locator('#alphabet-compare');
  await toggle.check();
  await first.locator('.archive').first().waitFor();
  assert.equal(await panel.locator('.archive').count(), 14);
  assert.deepEqual(await archives(), ['Anodyne-Roman.ttf.bin']);
  assert.deepEqual(await first.locator('span').allTextContents(),
    ['Anodyne','ἄνθρωπος','𝒜𝓃ℴ𝒹𝓎𝓃ℯ','ἄνθρωπος']);
  await panel.screenshot({path: path.join(output, 'alphabet-comparison.png')});
  await latin.fill(words);
  const old = await panel.locator('.archive:not([lang])').allTextContents();
  assert.deepEqual(old, hands.map(h => Array.from(words, c => variants.styles[h][c] || c).join('')));
  await latin.fill('Á Ĳ ﬁ ą ư ḯ · ὕψος');
  assert.equal(await panel.locator('.archive:not([lang])').nth(2).textContent(),
    '𝔄\u0301 ℑ𝔍 𝔣𝔦 𝔞\u0328 𝔲\u031b 𝔦\u0308\u0301 · ὕψος');
  await latin.fill('Áℬℍ𝓌 · ἄᾧ');
  assert.equal(await first.locator('.archive').first().textContent(), '𝒜\u0301ℬℋ𝓌 · ἄᾧ');
  await latin.fill('Anodyne');
  await panel.locator('#alphabet-face').selectOption('Italic');
  await first.locator('.archive').first().waitFor();
  assert.deepEqual(await archives(), ['Anodyne-Roman.ttf.bin','Anodyne-Italic.ttf.bin']);
  await greek.fill('ᾱ̔́');
  await panel.locator('#alphabet-size').selectOption('2');
  const cells = await first.locator('span').evaluateAll(cells => cells.map(c => {
    const s = getComputedStyle(c);
    return [s.fontStyle,s.fontVariationSettings,s.fontFeatureSettings,c.textContent];
  }));
  assert.deepEqual(cells[0].slice(0,3), cells[2].slice(0,3));
  assert.deepEqual(cells[1], cells[3]);
  assert.equal(cells[3][0], 'italic');
  assert.match(cells[3][1], /"GRAD" 150/);
  assert.match(cells[3][2], /"ssty" 2/);
  assert.equal(cells[3][3], 'ᾱ̔́');
  await page.setViewportSize({width:320,height:680});
  const boxes = await first.locator('span').evaluateAll(nodes => nodes.map(n => n.getBoundingClientRect().top));
  assert.ok(boxes[0] < boxes[2] && boxes[2] < boxes[1] && boxes[1] < boxes[3], 'Pair old and new lines on mobile');
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false);
  await page.setViewportSize({width:1280,height:1000});
  await panel.locator('#alphabet-reset').click();
  assert.equal(await panel.locator('.archive').count(), 0);
  assert.equal(await latin.inputValue(), 'Aa Bb Gg Hh Qq');
  assert.equal(await panel.locator('#alphabet-master').inputValue(), '400,100,0,14');

  await page.check('#text-compare');
  const former = page.locator('#earlier-sample');
  await former.waitFor();
  const input = page.locator('#sample'), initial = await input.innerText();
  await input.fill('𝒜 𝒶 · ΐ\nᾱ̔́');
  await page.click('#t-italic');
  await former.waitFor();
  assert.equal(await former.textContent(), await input.innerText());
  assert.equal(await former.evaluate(node => getComputedStyle(node).fontStyle), 'italic');
  await page.click('#t-italic');
  const mixed = 'ABC abc 𝒜ℍ · ἄᾧ';
  await input.fill(mixed);
  await page.locator('#greek-style').selectOption('ss14');
  assert.equal(await input.innerText(), mixed);
  assert.equal(await former.textContent(), '𝒜ℬ𝒞 𝒶𝒷𝒸 𝒜ℍ · ἄᾧ');
  const features = await former.evaluate(node => getComputedStyle(node).fontFeatureSettings);
  assert.match(features, /ss01/);
  assert.match(features, /ss14/);
  await page.locator('#clear-features').click();
  assert.equal(await former.textContent(), mixed);
  await input.fill(initial);
  await page.uncheck('#text-compare');
  assert.ok(await former.isHidden());
  assert.equal((await archives()).length, 2, 'The same two files serve both comparisons');
}

async function checkDownloads(page) {
  assert.equal(await page.locator('header .primary').getAttribute('href'), '#use');
  await page.locator('header .primary').click();
  await page.waitForFunction(() => {
    const title = document.querySelector('#use').getBoundingClientRect();
    return location.hash === '#use' && title.top >= -1 && title.bottom <= innerHeight;
  });
  const links = await page.locator('#downloads a[download]').evaluateAll(nodes =>
    nodes.map(n => [decodeURIComponent(n.getAttribute('href')), n.href]));
  const files = ['static', 'variable'].flatMap(dir =>
    fs.readdirSync(path.join(root, 'fonts', dir))
      .filter(name => name.endsWith('.ttf')).map(name => 'fonts/' + dir + '/' + name));
  assert.equal(files.length, 6);
  files.push('images/Anodyne-office.odp', 'sources/specimen/Anodyne-example.tex');
  assert.deepEqual(links.map(([file]) => file).sort(), files.sort());
  for (const [file, url] of links) {
    // Pages can gzip TrueType downloads. Compare the size on disk with
    // the uncompressed representation, even when testing a live server.
    const response = await page.request.head(url, { headers: { 'Accept-Encoding': 'identity' } });
    assert.ok(response.ok(), file);
    const length = response.headers()['content-length'];
    if (length) assert.equal(Number(length), fs.statSync(path.join(root, file)).size, file);
  }
  await page.locator('section[aria-labelledby="use"]').screenshot({
    path: path.join(output, 'downloads.png')
  });
}

async function main() {
  fs.mkdirSync(output, { recursive: true });
  await serve();
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 1280, height: 1000 } });
    const errors = [];
    const fonts = new Set();
    page.on('request', request => {
      if (request.resourceType() === 'font') fonts.add(new URL(request.url()).pathname.split('/').pop());
    });
    page.on('pageerror', error => errors.push(String(error)));
    await openTester(page, base);
    assert.deepEqual([...fonts].sort(), ['Anodyne-Regular.ttf', 'anodyne-ui.woff2'],
      'At the top, request only the full Regular and the small heading font');
    assert(await page.evaluate(() => document.fonts.check('800 64px "Anodyne Site"', 'Anodyne')));
    assert.match(await page.locator('.mark').evaluate(n => getComputedStyle(n).fontFamily), /Anodyne Site/);
    assert.doesNotMatch(await page.locator('#sample').evaluate(n => getComputedStyle(n).fontFamily), /Anodyne Site/);
    assert.equal(await page.locator('#opsz-out').textContent(), '14');
    await checkTester(page);
    assert.ok(!fonts.has('anodyne-math.woff2'), 'Feature changes at text size use the matching desktop faces');
    await checkAlphabetComparison(page);
    assert.ok(fonts.has('anodyne-math.woff2'), 'Changing masters must load the complete variable font');
    await checkDownloads(page);
    await page.locator('#opsz-h').scrollIntoViewIfNeeded();
    await page.waitForFunction(() => !document.querySelector('.defer-opsz'));
    await page.evaluate(() => document.fonts.ready);
    assert.ok(fonts.has('anodyne-roman-greek.woff2'), 'Optical-size samples need the variable outlines');
    const lineWidths = () => page.locator('.vtext').evaluateAll(cols => cols.map(col => {
      const range = document.createRange();
      range.selectNodeContents(col);
      return Array.from(range.getClientRects(), rect => rect.width);
    }));
    const [normal] = await lineWidths();
    await page.locator('#t-versus').click();
    await page.evaluate(() => document.fonts.ready);
    const [weight, grade] = await lineWidths();
    assert.deepEqual(grade, normal, 'Grade must preserve every line of the paragraph');
    assert.notDeepEqual(weight, normal, 'The weight example must change the line widths');
    await page.locator('#t-versus').click();
    const opticalPreset = value => page.locator(`[data-for="opsz"] button[data-v="${value}"]`);
    await opticalPreset('6').click();
    assert.equal(await page.locator('#opsz').inputValue(), '6');
    const caption = await page.locator('#sample').screenshot();
    await opticalPreset('72').click();
    assert.equal(await page.locator('#opsz').inputValue(), '72');
    assert.equal(caption.equals(await page.locator('#sample').screenshot()), false,
      'The optical-size presets must change the rendered glyphs');
    await opticalPreset('auto').click();
    assert.equal(await page.locator('#opsz').inputValue(), await page.locator('#size').inputValue());
    const normalWidth = await page.locator('#readout').textContent();
    await page.locator('[data-for="grad"] button[data-v="150"]').click();
    assert.equal(await page.locator('#readout').textContent(), normalWidth, 'Grade must preserve line width');
    await page.locator('[data-for="grad"] button[data-v="0"]').click();
    const selected = () => page.locator('#mf-comparisons .mf-compare').evaluateAll(nodes => nodes.map(n => n.dataset.font));
    const visibleChoices = () => page.locator('#mf-pick-list .mf-pick:visible').count();
    assert.deepEqual(await selected(), ['anodyne', 'lisnoti', 'notosansmath']);
    assert.equal(await page.locator('.mf-catalog .mf-font').count(), 35);
    assert.equal(await visibleChoices(), 35);
    assert.equal(await page.locator('#mf-catalog').getAttribute('open'), null);

    await page.locator('#mf-search').fill('xits');
    assert.equal(await visibleChoices(), 1);
    await page.locator('#mf-pick-list input[value="xits"]').check();
    assert.equal((await selected()).length, 4);
    await page.locator('#mf-search').fill('');
    assert.equal(await page.locator('#mf-pick-list input:not(:checked):disabled').count(), 31);
    await page.getByRole('button', { name: 'Remove Lisnoti from comparison', exact: true }).click();
    assert.equal(await page.locator('#mf-pick-list input:disabled').count(), 0);
    await page.locator('#mf-group').selectOption('serif');
    assert.equal(await visibleChoices(), 23);
    assert.match(await page.locator('#mf-results').textContent(), /outside these filters/);

    await page.locator('#mf-feature').selectOption('upright-integrals');
    assert.ok(await visibleChoices() > 0);
    const filterEvidence = await page.locator('#mf-catalog .mf-font:not([hidden])').evaluateAll(nodes => nodes.every(n => n.dataset.capabilities.split(' ').includes('upright-integrals') && n.dataset.group === 'serif'));
    assert.ok(filterEvidence);
    await page.locator('#mf-search').fill('no-such-font-name');
    assert.equal(await visibleChoices(), 0);
    assert.equal(await page.locator('#mf-empty').isVisible(), true);

    await page.getByRole('button', { name: 'Reset comparison', exact: true }).click();
    assert.deepEqual(await selected(), ['anodyne', 'lisnoti', 'notosansmath']);
    const sizes = await page.locator('#mf-comparisons .mf-shelf img').evaluateAll(nodes => nodes.map(n => n.getBoundingClientRect().width / Number(n.getAttribute('width'))));
    assert.ok(sizes.every(size => Math.abs(size - 1) < .001));
    await page.locator('#mf-zoom').evaluate(input => { input.value = '150'; input.dispatchEvent(new Event('input', { bubbles: true })); });
    const enlarged = await page.locator('#mf-comparisons .mf-shelf img').evaluateAll(nodes => nodes.map(n => n.getBoundingClientRect().width / Number(n.getAttribute('width'))));
    assert.ok(enlarged.every(size => Math.abs(size - 1.5) < .001));
    await page.getByRole('button', { name: 'Clear selection', exact: true }).click();
    assert.deepEqual(await selected(), []);
    assert.equal(await page.locator('#mf-no-selection').isVisible(), true);
    await page.getByRole('button', { name: 'Reset comparison', exact: true }).click();
    await page.locator('#mf-focus').screenshot({ path: path.join(output, 'comparison-desktop.png') });

    await page.locator('#mf-comparisons a[href="#mf-anodyne"]').click();
    assert.notEqual(await page.locator('#mf-catalog').getAttribute('open'), null);
    assert.equal(await page.locator('#mf-anodyne').isVisible(), true);
    const duplicates = await page.locator('[id]').evaluateAll(nodes => {
      const ids = nodes.map(n => n.id); return ids.filter((id, i) => ids.indexOf(id) !== i);
    });
    assert.deepEqual(duplicates, []);
    assert.deepEqual(errors, []);

    await page.setViewportSize({ width: 320, height: 640 });
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false);
    await page.setViewportSize({ width: 390, height: 844 });
    await opticalPreset('6').click();
    await opticalPreset('14').click();
    assert.equal(await page.locator('#opsz').inputValue(), '14');
    await opticalPreset('auto').click();
    await page.locator('#t-dark').click();
    await page.locator('#t-cv03').click();
    await page.locator('#t-ss01').click();
    await page.locator('#t-cv05').selectOption('2');
    await page.locator('#greek-style').selectOption('ss12');
    await page.locator('#t-italic').click();
    const preview = await page.locator('#sample').boundingBox();
    assert.ok(preview.y >= 0 && preview.y + preview.height <= page.viewportSize().height,
      'Mobile controls must leave the sample visible');
    // Capture the sticky preview at both scroll positions. A single tall
    // screenshot would place the preview over buttons outside the viewport.
    await page.screenshot({path: path.join(output, 'text-mobile-controls.png')});
    await page.locator('#try').evaluate(heading => heading.scrollIntoView({block: 'start'}));
    await page.screenshot({path: path.join(output, 'text-mobile.png')});
    await page.getByRole('button', { name: 'Reset comparison', exact: true }).click();
    await page.locator('#mf-tools').scrollIntoViewIfNeeded();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > innerWidth);
    assert.equal(overflow, false, 'The comparison page must fit a mobile viewport');
    await page.locator('#mf-comparisons .mf-shelf').first().focus();
    await page.keyboard.press('ArrowRight');
    await page.locator('#mf-tools').screenshot({ path: path.join(output, 'comparison-mobile-controls.png') });
    await page.locator('#mf-focus').screenshot({ path: path.join(output, 'comparison-mobile.png') });

    assert.deepEqual(errors, []);
    await page.close();

    // Run the same real text, mark and variation-selector samples against
    // the Unicode-range stylesheet shipped for external websites.
    const subsets = await browser.newPage({ viewport: { width: 1280, height: 1000 } });
    subsets.on('pageerror', error => errors.push(String(error)));
    const fraktur = new URL('?sample=alphabets&style=ss10#try', base);
    await openTester(subsets, fraktur.href);
    assert.equal(await subsets.locator('#text-preset').inputValue(), 'alphabets');
    assert.equal(await subsets.locator('#greek-style').inputValue(), 'ss10');
    const original = await subsets.locator('#sample').textContent();
    assert.match(original, /^ABC abc · ΑΒΓ αβγ/);
    const styled = await subsets.locator('#sample').screenshot();
    await subsets.locator('#clear-features').click();
    assert.equal(await subsets.locator('#sample').textContent(), original);
    assert.ok(!styled.equals(await subsets.locator('#sample').screenshot()));
    const lowercase = new URL(base);
    lowercase.searchParams.set('sample', 'lowercase');
    lowercase.hash = 'try';
    await openTester(subsets, lowercase.href);
    assert.equal(await subsets.locator('#text-preset').inputValue(), 'lowercase');
    assert.match(await subsets.locator('#sample').textContent(), /An evening in Annecy/);
    await subsets.addStyleTag({ content:
      '#sample, .measure, .variant-glyph, .alphabet-list { font-family: Anodyne, sans-serif; }' });
    await checkTester(subsets, 'subsets');
    assert.deepEqual(errors, []);
    await subsets.close();

    const plain = await browser.newContext({ javaScriptEnabled: false });
    const fallback = await plain.newPage();
    await fallback.goto(base);
    assert.equal(await fallback.locator('.mf-catalog .mf-font:visible').count(), 35);
    assert.equal(await fallback.locator('#mf-tools').isVisible(), false);
    assert.equal(await fallback.locator('#sample').isVisible(), true);
    assert.equal(await fallback.locator('.play button:visible').count(), 0);
    assert.equal(await fallback.locator('.alphabet-row:visible').count(), 7);
    assert.deepEqual(await fallback.locator('.alphabet-row span:not([lang])').allTextContents(),
      styles.map(() => 'Aa Bb Gg Hh Qq'));
    await plain.close();
    console.log('Type tester and comparisons passed for Roman, Italic, variants, ligatures, marks, alphabet styles, desktop, mobile, filters and no-JS fallback.');
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; }).finally(() => { if (server) server.kill(); });
