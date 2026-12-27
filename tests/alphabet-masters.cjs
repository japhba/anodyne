/* sources/verify_demo.py uses the encoded Latin maths alphabets as an
 * independent reference for the same letters selected by stylistic sets.
 * Keep the actual controls, CSS and font selection in the loop. */
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const { chromium, firefox, webkit } = require('playwright');

async function measure(page, input) {
  const { url, face, latin, greek, groups, masters, size } = input;
  const errors = [];
  page.on('pageerror', err => errors.push(String(err)));
  await page.goto(url, {waitUntil:'networkidle'});
  await page.locator('#alphabet-entry').waitFor();
  await page.locator('#alphabet-face').selectOption(face);
  await page.locator('#alphabet-latin').fill(latin);
  await page.locator('#alphabet-greek').fill(greek);
  const menu = await page.locator('#alphabet-master option').evaluateAll(nodes => nodes.map(n => n.value));
  assert.deepEqual(menu.sort(), [...masters].sort());
  assert.equal(await page.locator('#alphabet-master').inputValue(), masters[0]);

  // Measure each run twice. The single-line measurement includes pair
  // positioning. The isolated boxes catch compensating changes of width.
  await page.addStyleTag({ content:
    '#alphabet-list {position:absolute; left:0; top:0; width:900px; height:400px; overflow:hidden; opacity:0}' +
    '#alphabet-list .alphabet-row span {font-size:' + size + 'px; white-space:pre; overflow-wrap:normal}' +
    '#alphabet-list bdi {position:absolute; top:0; left:0; width:max-content; white-space:pre; unicode-bidi:normal}'
  });
  const boxes = await page.evaluateHandle(({groups, latin}) => {
    const cells = Array.from(document.querySelectorAll('#alphabet-list .alphabet-row > span'));
    if (cells.length !== groups.length) throw Error('Wrong number of alphabet samples');
    return cells.map((cell, index) => {
      const letters = cell.lang === 'el' ? groups[index] : Array.from(latin);
      const run = letters.join('');
      if (cell.textContent !== run) throw Error('Unicode mismatch in alphabet sample ' + index);
      cell.replaceChildren();
      return [run, ...letters].map(text => {
        const node = document.createElement('bdi');
        node.textContent = text;
        cell.append(node);
        return node;
      });
    });
  }, {groups, latin});

  const results = [];
  for (const [index, master] of masters.entries()) {
    for (const level of ['0', '1', '2']) {
      const widths = await page.evaluate(async ({boxes, master, level, index, face}) => {
        for (const [id, value] of [['alphabet-master', master], ['alphabet-size', level]]) {
          const menu = document.getElementById(id);
          if (menu.value === value) continue;
          menu.value = value;
          if (menu.value !== value) throw Error('Unknown option in ' + id);
          menu.dispatchEvent(new Event('change'));
        }
        // The text master uses the static font. The next selection loads
        // the complete face. Force layout before awaiting either download.
        if (index <= 1 && level === '0') {
          boxes[0][0].getBoundingClientRect();
          await document.fonts.ready;
          await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
        }
        const requested = master.split(',').map(Number);
        return boxes.map(nodes => {
          const style = getComputedStyle(nodes[0]);
          if (style.fontStyle !== (face === 'Italic' ? 'italic' : 'normal')) throw Error('Wrong slant');
          if (index) {
            // Grade cannot be inferred from widths. Check every declared
            // coordinate, even when two masters have the same advances.
            const axes = Object.fromEntries([...style.fontVariationSettings.matchAll(/"(\w+)"\s+(-?[\d.]+)/g)]
              .map(match => [match[1], Number(match[2])]));
            if (['wght', 'wdth', 'GRAD', 'opsz'].some((tag, i) => axes[tag] !== requested[i])) {
              throw Error('Wrong coordinates for ' + master + ' in ' + style.fontVariationSettings);
            }
          }
          return nodes.map(n => n.getBoundingClientRect().width);
        });
      }, {boxes, master, level, index, face});
      results.push(widths);
    }
    if ((index + 1) % 12 === 0) console.error(input.engine, face, index + 1, 'of', masters.length, 'masters');
  }
  assert.deepEqual(errors, []);
  return results;
}

async function main() {
  const input = JSON.parse(fs.readFileSync(0, 'utf8'));
  const useWebKit = input.engine === 'webkit';
  const browser = await ({chromium, firefox, webkit})[input.engine].launch({
    headless: true, executablePath: useWebKit ? process.env.ANODYNE_WEBKIT : undefined
  });
  try {
    const page = await browser.newPage({viewport: {width: 1280, height: 1000}});
    const widths = await measure(page, input);
    process.stdout.write(JSON.stringify({version: browser.version(), widths}));
  } finally { await browser.close(); }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
