/* Native MathML/TeX editor checks. npm run test:math-browser */
const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require('playwright');

const root = path.resolve(__dirname, '..');
const base = process.env.ANODYNE_BASE_URL || 'http://127.0.0.1:8771';
const output = path.join(root, 'build/browser-proofs');
let server;

// Layout boxes and the replacement rule can survive a face switch even
// when the native sign itself has vanished. Check the actual printed ink.
async function checkRoots(pane, weight) {
  await pane.evaluate(() => document.fonts.ready);
  const png = await pane.screenshot({path: path.join(output, 'math-roots-' + weight + '.png')});
  const measures = await pane.evaluate(async (panel, data) => {
    const image = new Image();
    image.src = 'data:image/png;base64,' + data;
    await image.decode();
    const canvas = document.createElement('canvas');
    canvas.width = image.width;
    canvas.height = image.height;
    const context = canvas.getContext('2d');
    context.drawImage(image, 0, 0);
    const {width, data: pixels} = context.getImageData(0, 0, image.width, image.height);
    const panelBox = panel.getBoundingClientRect();
    const ink = (x, y, threshold = 60) => Math.abs(pixels[4 * (y * width + x)] - pixels[0]) > threshold;
    // At 1x Playwright captures the enclosing integer rectangle. Pixels
    // start at the outer edge even when a reflow leaves the panel between rows.
    const originX = Math.floor(panelBox.left);
    const originY = Math.floor(panelBox.top);
    const left = box => Math.round(box.left) - originX;
    const top = box => Math.round(box.top) - originY;
    // Trace adjacent ink from the bar down the rising stroke. Allow
    // partially covered pixels on the diagonal of the lightest signs.
    function joined(x, y, box, base, em) {
      const bottom = y + Math.round(.4 * em);
      const stack = [[x, y]], seen = new Set();
      while (stack.length) {
        const [i, j] = stack.pop();
        if (i < left(box) || i > x || j < y - 1 || j > bottom) continue;
        const key = j * width + i;
        if (seen.has(key) || !ink(i, j, 36)) continue;
        if (j === bottom && i < left(base)) return true;
        seen.add(key);
        for (let dx = -1; dx <= 1; dx++) {
          for (let dy = -1; dy <= 1; dy++) stack.push([i + dx, j + dy]);
        }
      }
      return false;
    }
    return Array.from(panel.querySelectorAll('msqrt, mroot'), sign => {
      const box = sign.getBoundingClientRect();
      const base = sign.firstElementChild.getBoundingClientRect();
      const rule = sign.querySelector(':scope > [data-radicand] > [data-root-rule]');
      const bar = rule?.getBoundingClientRect();
      let body = 0;
      for (let x = left(box); x < left(base) - 1; x++) {
        for (let y = top(base) + 1; y < top(box) + box.height; y++) {
          if (ink(x, y)) body++;
        }
      }
      // An engine that ends the root flush with its base needs no repair.
      if (!bar) {
        const last = sign.localName === 'msqrt' ? sign.lastElementChild.getBoundingClientRect() : base;
        return {body, native: Math.abs(box.right - last.right) < 2};
      }
      // The border extends past the clip on purpose. Inspect the visible
      // top and bottom, including the small 2 inside the superscript.
      const style = getComputedStyle(sign);
      const start = box.top + parseFloat(style.getPropertyValue('--bar-top'));
      const end = box.top + parseFloat(style.getPropertyValue('--bar-bottom'));
      const first = Math.round(start) - originY;
      const edge = [];
      for (let x = left(bar) + 1; x < Math.round(bar.right) - originX - 1; x++) {
        let y = first - 2;
        while (y <= first + 1 && !ink(x, y)) y++;
        if (y > first + 1) return {body, missingColumn: x};
        edge.push(y - first);
      }
      const child = sign.firstElementChild.firstElementChild.getBoundingClientRect();
      const low = Math.min(...edge), high = Math.max(...edge);
      const connected = edge.length > 0 && joined(left(bar) + 1, first + edge[0], box, base, parseFloat(style.fontSize));
      return {body, connected, gap: child.top - end, worst: Math.max(-low, high), step: high - low};
    });
  }, png.toString('base64'));
  assert.equal(measures.length, 8);
  for (const [i, result] of measures.entries()) {
    const label = 'root ' + i + ' at weight ' + weight + ' ' + JSON.stringify(result);
    assert.ok(result.body >= 5, 'Missing radical ' + label);
    assert.equal(result.missingColumn, undefined, 'Missing bar ink ' + label);
    assert.ok(result.native || result.connected, 'Detached bar ' + label);
    assert.ok(result.native || result.gap >= 1, 'Bar touches the radicand ' + label);
    assert.ok(result.native || result.worst <= 1 && result.step <= 1, 'Uneven bar ' + label);
  }
}

async function main() {
  fs.mkdirSync(output, {recursive: true});
  if (!process.env.ANODYNE_BASE_URL) {
    server = spawn('python3', ['-m', 'http.server', '8771', '--bind', '127.0.0.1'], {cwd: root, stdio: 'ignore'});
    for (let i = 0; i < 40; i++) {
      try { if ((await fetch(base)).ok) break; } catch (_) {}
      await new Promise(resolve => setTimeout(resolve, 100));
    }
  }
  const browser = await chromium.launch({headless: true});
  try {
    const page = await browser.newPage({viewport: {width: 1280, height: 1050}});
    const errors = [];
    const external = [];
    const failedAssets = [];
    page.on('pageerror', error => errors.push(String(error)));
    page.on('request', request => { if (!request.url().startsWith(base) && !request.url().startsWith('data:')) external.push(request.url()); });
    page.on('response', response => {
      if (response.status() >= 400 && /\/(fonts|assets)\//.test(response.url())) failedAssets.push(response.url());
    });
    // Optional pre-release fixture: exercise the UI before the complete axis
    // masters finish building, using independently compiled feature test faces.
    if (process.env.ANODYNE_DIAGNOSTIC_FONTS) {
      await page.route('**/fonts/mathwebfonts/anodyne-math.css', route => route.fulfill({
        contentType: 'text/css',
        body: '@font-face{font-family:"Anodyne Math";src:url("/build/math-feature-test.woff2")}@font-face{font-family:"Anodyne Math Upright";src:url("/build/math-upright-test.woff2")}@font-face{font-family:"Anodyne Math Chancery";src:url("/build/math-chancery-test.woff2")}',
      }));
    }
    await page.goto(base, {waitUntil: 'networkidle'});
    await page.locator('#math-live').scrollIntoViewIfNeeded();
    await page.evaluate(() => document.fonts.ready);
    await page.waitForFunction(() => window.AnodyneTeX && !document.getElementById('math-render-button').disabled);
    assert.equal(await page.evaluate(() => window.AnodyneTeX.version), '4.1.3');
    await page.evaluate(async () => {
      await document.fonts.load('27px "Anodyne Math"');
      await document.fonts.load('27px "Anodyne Math Upright"');
      await document.fonts.load('27px "Anodyne Math Chancery"');
      await document.fonts.ready;
    });
    for (const tag of ['ss02', 'ss03', 'ss04', 'ss05', 'cv01', 'cv02', 'ss01']) {
      const example = page.locator(`[data-math-example="${tag}"]`);
      const before = await example.screenshot();
      await page.locator(`[data-math-feature="${tag}"]`).click();
      await page.evaluate(() => document.fonts.ready);
      const after = await example.screenshot({path: path.join(output, `math-feature-${tag}.png`)});
      assert.equal(before.equals(after), false, `${tag} must change actual formula pixels`);
      if (tag === 'ss02') {
        assert.match(await example.locator('mo').first().evaluate(node => getComputedStyle(node).fontFamily), /Anodyne Math Upright/);
      }
      await page.locator(`[data-math-feature="${tag}"]`).click();
    }
    await page.locator('#math-tex').fill(String.raw`\frac{1}{1+x^2}+\sqrt[3]{y}=\hbar\omega`);
    await page.locator('#math-render-button').click();
    await page.waitForFunction(() => document.querySelector('#math-render mfrac') && document.querySelector('#math-render mroot'));
    assert.equal(await page.locator('#math-render math').count(), 1);
    assert.match(await page.locator('#math-render').textContent(), /ℏ/);
    assert.equal(await page.locator('#math-render mjx-container, #math-render svg').count(), 0, 'The browser must render native MathML');
    const lastGood = await page.locator('#math-render').innerHTML();
    await page.locator('#math-tex').fill(String.raw`\frac{1}{`);
    await page.locator('#math-render-button').click();
    await page.waitForFunction(() => document.getElementById('math-editor-status').dataset.error === 'true');
    assert.match(await page.locator('#math-editor-status').textContent(), /last valid formula/);
    assert.equal(await page.locator('#math-render').innerHTML(), lastGood);
    for (const unsafe of [String.raw`\href{javascript:alert(1)}{x}`, String.raw`\require{html}`, String.raw`\htmlClass{x}{y}`]) {
      await page.locator('#math-tex').fill(unsafe);
      await page.locator('#math-render-button').click();
      await page.waitForFunction(() => document.getElementById('math-editor-status').dataset.error === 'true');
      assert.equal(await page.locator('#math-render').innerHTML(), lastGood);
    }
    const setAxis = async (axis, value) => page.locator('#math-' + axis).evaluate((input, value) => {
      input.value = String(value); input.dispatchEvent(new Event('input'));
    }, value);
    for (const preset of ['roots', 'sets', 'quantum', 'delimiters', 'calculus', 'alphabets', 'fullfont']) {
      await page.locator('#math-preset').selectOption(preset);
      await page.waitForFunction(() => !document.getElementById('math-render').hasAttribute('aria-busy'));
      assert.equal(await page.locator('#math-tex').getAttribute('aria-invalid'), 'false', preset);
      assert.equal(await page.locator('#math-render math').count(), 1);
      if (preset === 'roots' && !process.env.ANODYNE_DIAGNOSTIC_FONTS) {
        const pane = page.locator('#math-render');
        const text = await pane.textContent();
        for (const weight of [100, 900, 400]) {
          await setAxis('wght', weight);
          await checkRoots(pane, weight);
          assert.equal(await pane.textContent(), text);
          assert.equal(await pane.locator('mroot > :nth-child(2):last-child').count(), 2);
          assert.equal(await pane.locator('[data-radicand] > [data-radicand]').count(), 0);
        }
        await page.setViewportSize({width: 320, height: 760});
        await pane.scrollIntoViewIfNeeded();
        await checkRoots(pane, 'mobile');
        assert.ok(await pane.evaluate(node => node.scrollWidth <= node.clientWidth),
                  'All eight roots fit across a phone screen');
        // Recreate a shift after fitting, from 34/64 to 63/64 of a pixel
        // below a whole row at the top of the mobile panel.
        await pane.evaluate(node => {
          const fraction = node.getBoundingClientRect().top % 1;
          node.style.marginTop = (34 / 64 - fraction) + 'px';
          window.dispatchEvent(new Event('resize'));
          node.style.marginTop = (63 / 64 - fraction) + 'px';
        });
        await checkRoots(pane, 'mobile-shift');
        await pane.evaluate(node => node.style.removeProperty('margin-top'));
        await page.setViewportSize({width: 1280, height: 1050});
        await page.emulateMedia({forcedColors: 'active'});
        await checkRoots(pane, 'contrast');
        await page.emulateMedia({forcedColors: 'none', media: 'print'});
        await checkRoots(pane, 'print');
        await page.emulateMedia({media: 'screen'});
      }
      if (preset === 'sets') {
        const text = await page.locator('#math-render').textContent();
        assert.ok(text.includes('𝒜') && text.includes('ℬ') && text.includes('𝒞'), 'TeX mathcal must become real Unicode script letters');
        const before = await page.locator('#math-render').screenshot();
        await page.locator('[data-math-feature="ss01"]').click();
        await page.evaluate(() => document.fonts.ready);
        const after = await page.locator('#math-render').screenshot({path: path.join(output, 'math-tex-chancery.png')});
        assert.equal(before.equals(after), false, 'Chancery must change actual mathcal glyphs produced from TeX');
        await page.locator('[data-math-feature="ss01"]').click();
      }
      if (preset === 'alphabets') {
        const pane = page.locator('#math-render');
        const text = await pane.textContent();
        for (const pair of ['𝒜𝒶𝒢ℊ', '𝓐𝓪𝓖𝓰', '𝔄𝔞𝔊𝔤', '𝕬𝖆𝕲𝖌', '𝔸𝕒𝔾𝕘', '𝙰𝚊𝙶𝚐']) {
          assert.ok(text.includes(pair), 'Missing Latin pair ' + pair);
        }
        assert.ok(await pane.locator('msub msub').count() > 0);
        const greek = pane.locator('[data-anodyne-greek-style="script"]');
        assert.match((await greek.allTextContents()).join(''), /ΑαΓγ.*ἄᾧ/);
        await page.locator('[data-math-feature="ss01"]').click();
        assert.ok(await greek.evaluateAll(nodes => nodes.every(node => node.style.fontFamily.includes('Anodyne Greek Chancery'))));
        assert.equal(await pane.textContent(), text, 'Alternate alphabets must preserve the formula text');
        await pane.screenshot({path: path.join(output, 'math-tex-pairs.png')});
        await page.locator('[data-math-feature="ss01"]').click();
      }
      if (preset === 'fullfont') {
        assert.match(await page.locator('#math-render').textContent(), /Res/);
        assert.ok(await page.locator('#math-render mfrac').count() >= 6);
        assert.ok(await page.locator('#math-render msqrt, #math-render mroot').count() >= 2);
        assert.ok(await page.locator('#math-render mover').count() >= 24);
        assert.deepEqual(await page.locator('#math-render [data-anodyne-greek-style]').evaluateAll(nodes =>
          Array.from(new Set(nodes.map(node => node.dataset.anodyneGreekStyle))).sort()),
          ['bold-fraktur', 'bold-script', 'double-struck', 'fraktur', 'monospace', 'script']);
        await page.evaluate(() => document.fonts.ready);
        await page.locator('#math-render').screenshot({path: path.join(output, 'math-full-font-preview.png')});
      }
    }
    await page.locator('#math-tex').fill(String.raw`\mathcal{A}+\mathcal{a}`);
    await page.locator('#math-render-button').click();
    await page.waitForFunction(() => document.getElementById('math-render').textContent.includes('𝒜') && document.getElementById('math-render').textContent.includes('𝒶'));
    const scripts = page.locator('#math-render mi');
    assert.equal(await scripts.count(), 2);
    const roundhand = [await scripts.first().screenshot(), await scripts.last().screenshot()];
    await page.locator('[data-math-feature="ss01"]').click();
    for (const i of [0, 1]) {
      assert.match(await scripts.nth(i).evaluate(node => node.style.fontFamily), /Anodyne Math Chancery/);
      assert.ok(!roundhand[i].equals(await scripts.nth(i).screenshot()), 'Chancery must change ' + (i ? 'lowercase' : 'uppercase') + ' script');
    }
    await page.locator('[data-math-feature="ss01"]').click();
    await page.locator('#math-tex').fill(String.raw`\mathcal{ABC}+\mathbb{AHC}+\mathfrak{g}+\mathbf{A}+\mathit{h}+\mathrm{ABC}`);
    await page.locator('#math-render-button').click();
    await page.waitForFunction(() => document.getElementById('math-render').textContent.includes('𝔸'));
    const alphabets = await page.locator('#math-render').textContent();
    for (const literal of ['𝒜ℬ𝒞', '𝔸ℍℂ', '𝔤', '𝐀', 'ℎ', 'ABC']) assert.ok(alphabets.includes(literal), `Missing actual math alphabet ${literal}`);
    assert.equal(await page.locator('#math-render [mathvariant]:not([mathvariant="normal"])').count(), 0);
    await page.locator('#math-render').screenshot({path: path.join(output, 'math-tex-alphabets.png')});
    const variantEvidence = await page.evaluate(() => {
      const root = new DOMParser().parseFromString('<math xmlns="http://www.w3.org/1998/Math/MathML"><mstyle mathvariant="bold"><mi>αϑ</mi><mi mathvariant="normal">A</mi></mstyle><mi mathvariant="bold-script">A</mi><mi mathvariant="bold-fraktur">A</mi><mi mathvariant="bold-italic">A</mi><mi mathvariant="sans-serif">A</mi><mi mathvariant="bold-sans-serif">A</mi><mi mathvariant="sans-serif-italic">A</mi><mi mathvariant="sans-serif-bold-italic">A</mi><mn mathvariant="monospace">01</mn></math>', 'application/xml').documentElement;
      window.AnodyneTeX.normalizeMathVariants(root);
      return Array.from(root.querySelectorAll('mi, mn'), token => token.textContent);
    });
    assert.deepEqual(variantEvidence, ['𝛂𝛝', 'A', '𝓐', '𝕬', '𝑨', '𝖠', '𝗔', '𝘈', '𝘼', '𝟶𝟷']);
    await page.evaluate(() => {
      const styles = ['bold', 'italic', 'bold-italic', 'script', 'bold-script', 'fraktur', 'bold-fraktur', 'double-struck', 'sans-serif', 'bold-sans-serif', 'sans-serif-italic', 'sans-serif-bold-italic', 'monospace'];
      const rows = styles.map(style => `<mtr><mtd columnalign="left"><mtext>${style}</mtext></mtd><mtd><mi mathvariant="${style}">ABCabc</mi></mtd><mtd><mi mathvariant="${style}">αϑ</mi></mtd><mtd><mn mathvariant="${style}">012</mn></mtd></mtr>`).join('');
      const math = new DOMParser().parseFromString(`<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mtable rowspacing=".3em" columnspacing="1em">${rows}</mtable></math>`, 'application/xml').documentElement;
      window.AnodyneTeX.normalizeMathVariants(math);
      document.getElementById('math-render').replaceChildren(document.importNode(math, true));
    });
    await page.locator('#math-render').screenshot({path: path.join(output, 'math-alphabet-styles.png')});
    await page.locator('#math-preset').selectOption('sets');
    await page.locator('#math-preset').selectOption('calculus');
    await page.waitForFunction(() => document.querySelector('#math-render mo') && document.getElementById('math-render').textContent.includes('∫'));
    await page.locator('[data-math-feature="ss02"]').click();
    assert.match(await page.locator('#math-render mo').filter({hasText: '∫'}).evaluateAll(nodes => nodes.map(node => node.style.fontFamily).join(',')), /Anodyne Math Upright/);
    // A style declaration can be accepted while the wrong face is rendered.
    // Compare actual formula pixels for every axis in the final variable fonts.
    if (!process.env.ANODYNE_DIAGNOSTIC_FONTS) {
      const defaults = {wght: 400, wdth: 100, grad: 0, opsz: 14};
      const regular = await page.locator('#math-render').screenshot();
      for (const [axis, value] of [['wght', 800], ['wdth', 75], ['grad', 150], ['opsz', 72]]) {
        await setAxis(axis, value);
        const changed = await page.locator('#math-render').screenshot({path: path.join(output, 'math-axis-' + axis + '.png')});
        assert.equal(regular.equals(changed), false, axis + ' must change actual rendered mathematics');
        await setAxis(axis, defaults[axis]);
      }
    }
    await page.locator('#math-wght').evaluate(input => {input.value = '800'; input.dispatchEvent(new Event('input'));});
    await page.locator('#math-wdth').evaluate(input => {input.value = '75'; input.dispatchEvent(new Event('input'));});
    assert.match(await page.locator('#math-live').evaluate(node => getComputedStyle(node).fontVariationSettings), /"wdth" 75/);
    await page.locator('#math-editor').scrollIntoViewIfNeeded();
    await page.locator('#math-live').screenshot({path: path.join(output, 'math-live-desktop.png')});
    await page.setViewportSize({width: 390, height: 844});
    await page.locator('#math-preset').selectOption('fullfont');
    await page.waitForFunction(() => document.querySelectorAll('#math-render mfrac').length >= 6);
    assert.ok(await page.locator('#math-render').evaluate(node => node.scrollWidth > node.clientWidth), 'Wide formulas scroll inside the editor');
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false);
    await page.locator('#math-editor').screenshot({path: path.join(output, 'math-editor-mobile.png')});
    assert.deepEqual(errors, []);
    assert.deepEqual(failedAssets, [], 'Every local script, stylesheet and font must load');
    assert.deepEqual(external, [], 'The editor must not load third-party runtime code or fonts');
    const context = await browser.newContext({javaScriptEnabled: false});
    const fallback = await context.newPage();
    await fallback.goto(base);
    assert.equal(await fallback.locator('#math-editor').isVisible(), false);
    assert.equal(await fallback.locator('#math-live math').count(), 9);
    await context.close();
    console.log('Native math checks passed for seven feature switches, radicals in screen, print and high contrast, TeX mathcal/chancery, presets, error recovery, unsafe-macro rejection, axes, mobile, offline assets and no-JS formulas.');
  } finally { await browser.close(); }
}

main().catch(error => {console.error(error); process.exitCode = 1;}).finally(() => {if (server) server.kill();});
