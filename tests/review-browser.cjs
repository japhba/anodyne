/* Test both ways of opening a variable font: HTTP byte ranges and a
 * development server that always returns the complete TTF. */
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const http = require('node:http');
const path = require('node:path');
const { chromium } = require(process.env.ANODYNE_PLAYWRIGHT_MODULE || 'playwright');

const root = path.resolve(__dirname, '..');
const output = path.join(root,'build','browser-proofs');
const summary = JSON.parse(fs.readFileSync(path.join(root,'review','summary.json')));
const requests = [];
const types = {'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript',
  '.json':'application/json','.ttf':'font/ttf','.woff2':'font/woff2','.gz':'application/gzip',
  '.tsv':'text/tab-separated-values; charset=utf-8'};
const server = http.createServer((req,res) => {
  let name = decodeURIComponent(new URL(req.url,'http://localhost').pathname);
  if (name.endsWith('/')) name += 'index.html';
  const file = path.resolve(root,'.'+name);
  if (!file.startsWith(root+path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) {
    res.writeHead(404).end();
    return;
  }
  const bytes = fs.statSync(file).size;
  const range = /^bytes=(\d+)-(\d+)$/.exec(req.headers.range || '');
  const partial = range && !name.includes('-Italic');
  const start = partial ? +range[1] : 0;
  const end = partial ? Math.min(+range[2],bytes-1) : bytes-1;
  const headers = {'Content-Type':types[path.extname(file)] || 'application/octet-stream',
    'Content-Length':end-start+1};
  if (partial) headers['Content-Range'] = 'bytes ' + start + '-' + end + '/' + bytes;
  res.writeHead(partial ? 206 : 200,headers);
  if (name.includes('/variable/') || name.endsWith('.ttf.bin')) requests.push([name,start,end]);
  const stream = fs.createReadStream(file,{start,end});
  stream.pipe(res);
  res.on('close',() => stream.destroy());
});

async function main() {
  fs.mkdirSync(output, {recursive:true});
  await new Promise(resolve => server.listen(0,'127.0.0.1',resolve));
  const base = 'http://127.0.0.1:' + server.address().port + '/review/';
  const browser = await chromium.launch({headless:true});
  try {
    const page = await browser.newPage({viewport:{width:1376,height:1100}});
    const errors = [];
    page.on('pageerror', e => errors.push(String(e)));
    page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
    page.on('response', r => { if (r.status()>=400) errors.push(r.url()+' '+r.status()); });
    const text = sel => page.locator('#'+sel).textContent();
    const ready = async name => {
      await page.waitForFunction(n => document.getElementById('name').textContent === n &&
        document.querySelector('#stage[aria-busy=false] #after path.shape'),name,{timeout:20000});
      assert.deepEqual(errors,[]);
    };
    const trace = () => page.locator('#after path.shape').getAttribute('d');
    const capture = name => page.screenshot({path:path.join(output,'review-'+name+'.png'),fullPage:true});
    const layout = async () => {
      await page.evaluate(() => document.fonts.ready);
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
      assert.ok(overflow <= 1, 'Page overflows by ' + overflow + 'px');
    };
    await page.goto(base,{waitUntil:'networkidle'});
    assert.deepEqual(errors,[]);
    await ready('u1D49C');
    await layout();
    assert.equal(requests.length,0,'The initial view must not fetch the variable file');
    assert.equal(await page.locator('#grid button').count(),36);
    assert.equal(await page.locator('#preset option').count(),91);
    assert.match(await text('codes'),/U\+1D49C/);
    const original = await trace();
    const before = await page.locator('#before path.shape').getAttribute('d');
    assert.notEqual(original,before,'The comparison must contain different outlines');
    await capture('script');
    const readSource = async (target,extension) => {
      const file = (await target.getAttribute('href')).replace(/^\.\.\//,'');
      assert.ok(file.startsWith('sources/') && file.endsWith(extension));
      await target.click();
      const mark = page.locator('#sourceReader mark');
      await mark.waitFor();
      const line = Number(await mark.getAttribute('data-line'));
      const lines = fs.readFileSync(path.join(root,file),'utf8').split(/\r?\n/);
      assert.equal(await mark.textContent(),lines[line-1]);
      assert.equal(await page.locator('#sourceInfo.changed').count(),0);
      assert.ok(await mark.evaluate(row => {
        const area = document.querySelector('#sourceLines').getBoundingClientRect();
        const active = row.getBoundingClientRect();
        return active.bottom > area.top && active.top < area.bottom;
      }));
      await layout();
      return file;
    };
    assert.equal(await readSource(page.locator('#parts .source a').first(),'.py'),
      'sources/heros/roundhand_caps.py');
    await page.keyboard.press('ArrowRight');
    assert.equal(await text('name'),'u1D49C','Source navigation must preserve the drawing');
    await page.locator('#sourceReader').screenshot({path:path.join(output,'review-source.png')});
    await page.keyboard.press('Escape');
    await readSource(page.locator('#text .noteLine').first(),'.md');
    await page.click('#sourceReader button');
    await page.evaluate(() => window.scrollTo(0,0));
    await page.check('#points');
    assert.ok(await page.locator('#after rect').count()>4);
    assert.ok(await page.locator('#after circle').count()>4);
    await page.check('#overlay');
    assert.equal(await page.isVisible('#old'),false);
    assert.equal(await page.locator('#after .sample').getAttribute('d'),before);
    await page.uncheck('#guides');
    assert.equal(await page.locator('#after .guide').count(),0);
    await page.selectOption('#preset','71');
    await ready('u1D49C');
    assert.notEqual(await trace(),original);
    const previousTrace = () => page.locator('#after .sample').getAttribute('d');
    const matched = await previousTrace();
    assert.notEqual(matched,before,'The original outline must follow the same axes');
    assert.equal(await text('previousLabel'),await text('instance'));
    for (const legacy of [false,true]) {
      const reads = requests.filter(([name]) => name.endsWith('.ttf.bin') === legacy);
      assert.ok(reads.length >= 3);
      const total = reads.reduce((n,[,a,b]) => n+b-a+1,0);
      const bytes = legacy ? summary.styles.Roman.previous.variableBytes : summary.styles.Roman.bytes;
      assert.ok(total < bytes/3,'The range request loaded too much data');
    }
    await page.uncheck('#match');
    await ready('u1D49C');
    assert.equal(await previousTrace(),before,'The fixed reference must return to the default drawing');
    assert.match(page.url(), /match=0/);
    await page.check('#match');
    await ready('u1D49C');
    assert.equal(await previousTrace(),matched);
    assert.doesNotMatch(page.url(), /match=/);
    await capture('points');
    await page.click('#masters summary');
    await page.waitForSelector('#matrix button[data-sample="71"][aria-pressed=true]');
    const cells = page.locator('#matrix button');
    assert.equal(await cells.count(),72);
    assert.equal(await page.locator('#matrix section').count(),6);
    const locations = await cells.evaluateAll(bs => bs.map(b => +b.dataset.sample));
    assert.deepEqual(locations.sort((a,b) => a-b),Array.from({length:72},(_,i) => i));
    assert.equal(await page.locator('#matrix [data-sample="71"] path').getAttribute('d'), await trace());
    assert.equal(await page.locator('#matrix [data-sample="0"] path').getAttribute('d'), original);
    await layout();
    await page.locator('#masters').screenshot({path:path.join(output,'review-masters.png')});
    await page.pdf({path:path.join(output,'review-masters.pdf'),format:'A4',
      margin:{top:'14mm',bottom:'14mm',left:'15mm',right:'15mm'}});
    await page.click('#matrix [data-sample="56"]');
    await ready('u1D49C');
    assert.equal(await page.locator('#preset').inputValue(),'56');
    assert.equal(await page.locator('#matrix [data-sample="56"] path').getAttribute('d'), await trace());
    await page.click('#masters summary');
    await page.click('#extremes summary');
    const inkButton = page.locator('#locations button').filter({hasText:'Most ink'});
    const inkSample = await inkButton.getAttribute('data-sample');
    await inkButton.click();
    await ready('u1D49C');
    assert.equal(await page.locator('#preset').inputValue(),inkSample);
    await page.click('#extremes summary');
    await page.click('#reset');
    assert.equal(await trace(),original);
    await page.uncheck('#overlay');
    await page.uncheck('#points');
    await page.check('#guides');
    await page.click('[data-size="2"]');
    await ready('u1D49C.ssty2');
    await page.click('#pageNext');
    assert.match(await text('pages'),/Page 2/);
    await page.click('#pageBack');

    await page.fill('#query','U+03B1');
    await ready('alpha');
    await page.click('#related');
    await page.selectOption('#group','fraktur');
    await ready('uni03B1.ss10');
    assert.equal(await text('sourceGlyph'), 'uni03B1.anodyne.grk.fraktur');
    assert.equal(await page.locator('#match').isEnabled(), true);
    const alpha = await trace();
    await page.goto(base + '#face=Roman&glyph=uni03B1.anodyne.grk.fraktur');
    await ready('uni03B1.ss10');
    assert.equal(await trace(),alpha);
    assert.match(await text('exportGlyph'),/--glyphs uni03B1\.ss10/);
    await page.selectOption('#group','fraktur');
    await ready('uni03B1.ss10');
    assert.match(await text('access'),/ss10/);
    await page.fill('#query','ΐ');
    await ready('uni0390.ss10');
    await page.fill('#query','ι\u0308\u0301');
    await ready('uni0390.ss10');
    await page.click('#all');
    await page.selectOption('#feature','ss10');
    assert.match(await text('access'),/ss10/);
    for (const [letter, glyph] of [['A','u1D504'], ['C','uni212D'], ['α','uni03B1.ss10']]) {
      await page.fill('#query',letter);
      await ready(glyph);
      assert.match(await text('access'),/ss10/);
    }
    await page.fill('#query','0-no-such-name-cde');
    assert.ok(await page.isVisible('#empty'));
    await page.fill('#query','#0');
    await ready('.notdef');
    await page.fill('#query',' ');
    await ready('space');
    assert.equal(await trace(),'');
    assert.equal(await page.isVisible('#extremes'),false);
    await page.fill('#query','uni0958094D0930');
    await ready('uni0958094D0930');
    const qa = page.locator('#parts button:not(.uses)');
    assert.equal(await qa.count(),2);
    assert.match(await qa.nth(1).textContent(),/uni093C \(\d+, \d+\)/);
    await qa.first().click();
    await ready('uni0915094D0930');
    await page.click('#parts .uses');
    assert.equal(await page.locator('#query').inputValue(),'uses:uni0915094D0930');
    await ready('uni0958094D0930');
    await page.click('#all');
    await page.selectOption('#focus','named');
    assert.equal(await text('access'),'By name only');
    await page.click('#all');
    await page.fill('#query','𝖨');
    await ready('u1D5A8');
    assert.equal(await text('previousLabel'),'I');
    await page.fill('#query','uni1F80.sc.ad.ss06');
    await ready('uni1F80.sc.ad.ss06');
    assert.equal(await page.locator('#parts button').count(),3);
    assert.match(await text('text'), /ss06/);
    assert.match(await text('text'), /standing iota/);
    assert.doesNotMatch(await text('text'), /low iota|remove the high signs/i);
    await page.selectOption('#preset','76');
    await ready('uni1F80.sc.ad.ss06');
    await page.click('#editing summary');
    assert.match(await text('exportGlyph'), /STYLE=Roman .*--glyphs uni1F80.sc.ad.ss06/);
    assert.match(await text('exportHand'), /--hand smallcaps --packed/);
    await layout();
    await page.click('#editing summary');
    const compound = await trace();
    assert.ok(compound.length > 50);
    const url = page.url();
    await page.click('#parts button:first-child');
    await ready('alpha.sc');
    await page.goto(url);
    await ready('uni1F80.sc.ad.ss06');
    assert.equal(await trace(),compound);
    await page.click('#Italic');
    await page.waitForSelector('#Italic[aria-pressed=true]');
    await ready('uni1F80.sc.ad.ss06');
    for (const legacy of [false,true]) {
      assert.ok(requests.some(([name,a,b]) => name.includes('-Italic') &&
        name.endsWith('.ttf.bin') === legacy && a===0 && b+1===fs.statSync(path.join(root,name)).size));
    }
    assert.equal(await text('previousLabel'),await text('instance'));
    assert.match(await text('exportGlyph'), /STYLE=Italic/);
    await page.click('#theme');
    await page.setViewportSize({width:390,height:844});
    await layout();
    await capture('greek-mobile');
    await readSource(page.locator('#parts .source a').first(),'.py');
    await page.locator('#sourceReader').screenshot({path:path.join(output,'review-source-mobile.png')});
    await page.click('#sourceReader button');
    await readSource(page.locator('#text .noteLine').first(),'.md');
    await page.click('#sourceReader button');
    await page.click('#masters summary');
    await page.waitForSelector('#matrix [data-sample="0"]');
    await layout();
    assert.equal(await page.locator('#matrix button').count(),72);
    await page.click('#matrix [data-sample="69"]');
    await ready('uni1F80.sc.ad.ss06');
    assert.equal(await page.locator('#matrix [data-sample="69"] path').getAttribute('d'),await trace());
    await page.click('#masters summary');
    await page.click('#reset');
    await page.click('#all');
    await page.selectOption('#focus','counter');
    assert.match(await text('total'),new RegExp('^'+summary.styles.Italic.previous.observations['counter closes']+' '));
    await page.click('#all');
    await page.fill('#query','uni04BF');
    await ready('uni04BF');
    await page.uncheck('#match');
    const former = page.locator('#olderLocations button').filter({hasText:'A counter closes'});
    assert.match(await former.textContent(), /11 of 90/);
    await former.click();
    await ready('uni04BF');
    assert.equal(await page.locator('#preset').inputValue(),'18');
    assert.equal(await page.isChecked('#match'),true);
    assert.equal(await former.getAttribute('aria-pressed'),'true');
    assert.equal(await text('previousLabel'),await text('instance'));
    await layout();
    await page.click('#reset');
    await page.click('#all');
    await page.fill('#query','uni03B1030603140301.anodyne.grk.double-struck.ssty2');
    await ready('uni03B1030603140301.ss12.ssty2');
    assert.equal(await text('sourceGlyph'), 'uni03B1030603140301.anodyne.grk.double-struck.ssty2');
    await page.fill('#query','uni03B1030603140301.ss12.ssty2');
    await ready('uni03B1030603140301.ss12.ssty2');
    for (const width of [320,540,640,790,801,1024,1136,1550]) {
      await page.setViewportSize({width,height:820});
      await layout();
    }
    await page.fill('#query','helix001missing');
    await page.click('#all');
    await page.click('#grid button:first-child');
    await page.keyboard.press('ArrowRight');
    await ready('.null');
    await page.keyboard.press('/');
    assert.ok(await page.locator('#query').evaluate(node => document.activeElement===node));
    assert.deepEqual(errors,[]);
    console.log('Glyph finder, both slants, controls, URL, range loading, notes, mobile and keyboard passed.');
  } finally { await browser.close(); }
}

main().catch(e => { console.error(e); process.exitCode = 1; })
  .finally(() => { server.close(); server.closeAllConnections(); });
