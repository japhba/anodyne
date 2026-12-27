/* Read the binary by GID, so a mark, an extender or an alternate can be
   inspected independently of the browser's shaping and font fallback. */
'use strict';

(() => {
  const {Face, open, path, bounds} = AnodyneOutlines;
  const archive = window.AnodyneArchive;
  const $ = id => document.getElementById(id);
  const el = (name, text) => {
    const node = document.createElement(name);
    if (text !== undefined) node.textContent = text;
    return node;
  };
  function svg(name, attributes) {
    const node = document.createElementNS('http://www.w3.org/2000/svg', name);
    for (const [k,v] of Object.entries(attributes)) node.setAttribute(k, v);
    return node;
  }
  const compact = matchMedia('(max-width: 800px)');
  const pageSize = () => compact.matches ? 24 : 36;
  const number = n => Number(n).toLocaleString('en-US');
  const fields = ['group','feature','focus'];
  const sizes = [...document.querySelectorAll('[data-size]')];
  const toggles = ['overlay','points','guides','match'];
  const labels = {
    text:'Text', smallcaps:'Small capitals', script:'Script', 'bold-script':'Bold Script',
    fraktur:'Fraktur', 'bold-fraktur':'Bold Fraktur', 'double-struck':'Double-struck',
    chancery:'Chancery', monospace:'Monospace', 'double-struck-italic':'Double-struck italic',
    'math-upright':'Upright variables', 'math-italic':'Italic variables',
    'math-bold':'Bold variables', 'math-bolditalic':'Bold italic variables',
    fraction:'Fractions', punctuation:'Punctuation', separator:'Separators', special:'Special forms',
    historical:'Historical Latin', historicalgreek:'Historical Greek', slavonic:'Slavonic',
    devanagari:'Devanagari', arabicsigns:'Arabic signs', matharabic:'Arabic math letters',
    extended:'Extended letters', additional:'Additional letters', phonetics:'Phonetics',
    modsigns:'Modifiers and tone marks', mark:'Accents', titlo:'Cyrillic marks',
    diacritics:'Other diacritics', relations:'Relations', integrals:'Integrals',
    largeops:'Large operators', arrows:'Arrows', delimiters:'Delimiters',
    stretch:'Radicals and wide accents', technical:'Technical signs', pictorial:'Shapes and symbols',
    supplements:'Supplementary signs', boxrules:'Box drawing', control:'Control glyphs', spaces:'Spaces',
  };
  const display = key => labels[key] || key;
  const alphabetOrder = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789' +
    'ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρσςτυφχψω';
  const hands = new Set(['script','bold-script','fraktur','bold-fraktur',
                        'chancery','double-struck','monospace']);
  let summary, notes, face, result = [], index = 0, page = 0, level = '0';
  let requestID = 0, paintID = 0, followDefault = true;
  const loaded = new Map();
  const members = value => value ? value.split(' ') : [];
  const textFlags = {
    'counter closes':'a counter closes', 'extra counter':'an extra counter appears',
    'islands merge':'separate areas touch', 'islands separate':'a join opens',
    'outline arithmetic':'the outline scan could not resolve a path',
    'winding changes':'the winding changes', 'grade advance':'grade changes the advance',
    'no ink':'the drawing loses its ink', 'constant ink area':'the ink area stays constant',
  };
  const filters = {
    new:r => !r.same, encoded:r => r.Unicode, unencoded:r => !r.Unicode,
    composite:r => r.type === 'composite', used:r => r.uses, old:r => r.previous?.observations,
    named:r => !r.Unicode && !r.features && !r.uses && r.gid !== '0',
    counter:r => r.previous?.observations.includes('counter closes'),
    join:r => r.previous?.observations.includes('islands'), flag:r => r.observations,
  };

  function showError(reason) {
    $('status').hidden = false;
    $('status').textContent = location.protocol === 'file:' && !archive ?
      'Open this review over HTTP. From the project folder run python3 -m http.server and visit http://localhost:8000/review/.' :
      'Unable to open the proof. ' + reason.message;
    console.error(reason);
  }

  async function fetchFile(url) {
    if (archive) return new Response(await archive.file(url));
    const response = await fetch(url);
    if (!response.ok) throw Error(url + ' returned HTTP ' + response.status + '.');
    return response;
  }
  async function table(url) {
    // These are literal tab-separated fields. A quotation mark can be a
    // character, and the last column of a row may be empty.
    const lines = (await (await fetchFile(url)).text()).split(/\r?\n/);
    const headers = lines.shift().split('\t');
    if (!lines.at(-1)) lines.pop();
    return lines.map(line => {
      const row = {}, cells = line.split('\t');
      if (headers.length !== cells.length) throw Error('Incorrect row in ' + url + '.');
      headers.forEach((key,i) => { row[key] = cells[i]; });
      return row;
    });
  }
  async function staticFace(url) {
    let binary = await (await fetchFile(url)).arrayBuffer();
    if (new DataView(binary).getUint16(0) === 0x1f8b) {
      const stream = new Blob([binary]).stream().pipeThrough(new DecompressionStream('gzip'));
      binary = await new Response(stream).arrayBuffer();
    }
    return new Face(binary);
  }
  async function load(style) {
    const meta = summary.styles[style], old = meta.previous;
    const prefix = old.version + '/';
    const [rows, previous, current, reference] = await Promise.all([
      table(style + '.tsv'), table(prefix + style + '.tsv'),
      staticFace('../fonts/static/Anodyne-' + (style === 'Roman' ? 'Regular' : style) + '.ttf'),
      staticFace(prefix + old.reference),
    ]);
    if (current.count !== rows.length || reference.count !== previous.length) {
      throw Error('The review and font versions do not agree.');
    }
    const byName = new Map(rows.map(r => [r.glyph, r]));
    const original = new Map(previous.map(r => [r.glyph, r]));
    const codes = new Map();
    for (const r of previous) for (const key of members(r.Unicode)) codes.set(key, r);
    const features = new Set();
    for (const r of rows) {
      if (r.sourceGlyph) byName.set(r.sourceGlyph, r);
      r.same = original.get(r.sourceGlyph || r.glyph);
      // A mathematical code can now have an independent outline. Compare
      // it to the code's former drawing, and disclose that name change.
      r.previous = r.same || members(r.Unicode).map(key => codes.get(key)).find(Boolean);
      r.tags = members(r.features);
      for (const t of r.tags) features.add(t);
      r.references = members(r.notes).map(id => notes.get(id));
      r.literal = members(r.Unicode).map(v => String.fromCodePoint(parseInt(v.slice(2),16)));
      r.rank = [...r.character].length === 1 ? alphabetOrder.indexOf(r.character) : -1;
      r.key = [r.glyph, r.sourceGlyph, r.variant, r.position, r.features, r.hand, display(r.hand),
               r.source, r.sites, r.parts].join(' ').toLowerCase();
    }
    for (const r of rows) {
      r.children = members(r.parts).map(part => part.split('/')[0]);
      for (const name of new Set(r.children)) {
        const child = byName.get(name);
        if (!child) throw Error('Missing component ' + name + ' in ' + r.glyph);
        child.uses = (child.uses || 0) + 1;
      }
    }
    return {style, rows, meta, current, reference, byName, features:[...features].sort()};
  }

  function locationValues() {
    return Object.fromEntries(summary.axes.map(tag => [tag, +$(tag).value]));
  }
  function presetIndex() {
    return summary.samples.findIndex(sample => sample.every((n,i) => +$(summary.axes[i]).value === n));
  }
  function showAxes() {
    for (const tag of summary.axes) $(tag).nextElementSibling.value = $(tag).value;
    $('preset').value = String(presetIndex());
  }
  function setAxes(values) {
    summary.axes.forEach((tag,i) => { $(tag).value = values[i]; });
    showAxes();
  }
  function makePresets() {
    const custom = new Option('Custom location', '-1');
    custom.disabled = true;
    $('preset').add(custom);
    const group = [el('optgroup'), el('optgroup')];
    group[0].label = summary.masters + ' masters';
    group[1].label = (summary.samples.length - summary.masters) + ' interpolations';
    summary.samples.forEach(([w,d,g,o], i) => {
      const middle = i >= summary.masters;
      const title = i === 0 ? 'Regular' : (middle ? 'Intermediate ' + (i + 1 - summary.masters) : 'Master ' + (i + 1));
      group[+middle].append(new Option(title + '  ·  ' + [w, d + '%', g > 0 ? '+'+g : g, o + ' pt'].join('   '), i));
    });
    $('preset').append(...group);
  }
  function syncURL() {
    if (!result[index]) return;
    const params = new URLSearchParams({face:face.style, glyph:result[index].glyph});
    summary.axes.forEach((tag,i) => {
      if (+$(tag).value !== summary.samples[0][i]) params.set(tag,$(tag).value);
    });
    for (const id of toggles) {
      if ($(id).checked !== $(id).defaultChecked) params.set(id, Number($(id).checked));
    }
    for (const id of fields) if ($(id).value) params.set(id, $(id).value);
    if (level !== '') params.set('size', level);
    if ($('query').value) params.set('q',$('query').value);
    history.replaceState(null, '', '#' + params.toString());
  }

  function chooseSize(value) {
    level = value;
    for (const b of sizes) b.setAttribute('aria-pressed', b.dataset.size === level);
  }
  function clear(preserveQuery = false) {
    if (!preserveQuery) $('query').value = '';
    for (const id of fields) $(id).value = '';
    chooseSize('');
    followDefault = false;
  }
  // Prefer an encoded character, then the same letter in the other hands.
  // Search prose only once per note, not once per dependent glyph.
  function matcher(value) {
    if (!value) return () => 1;
    const q = value.toLowerCase();
    if (q.startsWith('uses:')) {
      const component = face.byName.get(value.slice(5));
      return r => r.children.includes(component?.glyph) ? 1 : 0;
    }
    if (/^#\d+$/.test(value)) return r => +r.gid === +value.slice(1) ? 1 : 0;
    if (/^u\+[0-9a-f]{1,6}$/.test(q)) {
      const code = 'U+' + q.slice(2).padStart(4,'0').toUpperCase();
      return r => members(r.Unicode).includes(code) ? 1 : 0;
    }
    const normalized = value.normalize();
    if ([...value].length === 1 || /[\u0300-\u036f]/.test(value)) {
      return r => r.literal.includes(value) ? 1 : r.character.normalize() === normalized ? 2 : 0;
    }
    const found = new Set();
    for (const n of notes.values()) if (n.key.includes(q)) found.add(n);
    const exact = face.byName.get(value);
    return r => r === exact ? 1 : r.glyph.toLowerCase() === q || r.sourceGlyph?.toLowerCase() === q ? 2 :
      r.tags.includes(value) || r.glyph.toLowerCase().startsWith(q) ? 3 :
      r.key.includes(q) ? 4 : r.references.some(n => found.has(n)) ? 5 : 0;
  }
  function apply(prefer, relax = false) {
    const value = $('query').value;
    const query = value === ' ' ? value : value.trim();
    const [group, tag, focus] = fields.map(id => $(id).value);
    const match = matcher(query);
    result = [];
    for (const r of face.rows) {
      if ((level && level !== r.level) || (group && r.hand !== group)
          || (tag && !r.tags.includes(tag)) || (focus && !filters[focus](r))) continue;
      r.score = match(r);
      if (r.score) result.push(r);
    }
    if (!result.length && relax && (level || group || tag || focus)) {
      clear(true);
      apply(prefer);
      return;
    }
    if (query || hands.has(group)) {
      const order = r => r.rank < 0 ? 500 : r.rank;
      result.sort((a,b) => a.score - b.score || +a.level - +b.level ||
        (hands.has(group) ? order(a) - order(b) : 0) || a.gid - b.gid);
    }
    index = Math.max(0, result.indexOf(face.byName.get(prefer)));
    page = Math.floor(index / pageSize());
    $('total').textContent = number(result.length) + ' of ' + number(face.rows.length);
    $('detail').hidden = result.length === 0;
    $('empty').hidden = result.length > 0;
    if (!result.length) paintID++;
    showGrid();
    if (result.length) detail();
  }
  function icon(row) {
    const glyph = face.current.at(+row.gid);
    if (!glyph.points.length) return document.createTextNode('#' + row.gid);
    const [l,b,r,t] = bounds(glyph);
    const w = Math.max(1000, (r-l)*1.24, (t-b)*1.24);
    const y = Math.max(t + w*.09, Math.min(b + w*.91, 336 + w/2));
    const s = svg('svg', {viewBox:[(l+r-w)/2, -y, w, w].join(' '),'aria-hidden':'true'});
    s.append(svg('path', {d:path(glyph),transform:'scale(1,-1)'}));
    return s;
  }
  function showGrid() {
    const grid = $('grid'), count = pageSize();
    const pages = Math.ceil(result.length / count);
    grid.replaceChildren();
    for (const [k, r] of result.slice(page*count, (page+1)*count).entries()) {
      const b = el('button');
      b.type = 'button';
      b.title = [r.glyph,r.Unicode,'#' + r.gid].filter(Boolean).join('  ·  ');
      b.setAttribute('aria-label',b.title);
      if (page*count+k === index) b.setAttribute('aria-current', 'true');
      b.append(icon(r));
      b.onclick = () => select(page*count+k, true);
      grid.append(b);
    }
    if (!pages) grid.append(el('p','No matches'));
    $('pages').textContent = pages ? 'Page ' + number(page+1) + ' of ' + number(pages) : '—';
    $('pageBack').disabled = page === 0;
    $('pageNext').disabled = page + 1 >= pages;
    $('prev').disabled = index === 0;
    $('next').disabled = index + 1 >= result.length;
  }
  function select(i, cell = false) {
    if (i < 0 || i >= result.length) return;
    const hadFocus = $('grid').contains(document.activeElement);
    index = i;
    page = Math.floor(index / pageSize());
    showGrid();
    if (hadFocus) $('grid').querySelector('[aria-current]')?.focus({preventScroll:true});
    detail();
    if (cell && compact.matches) $('detail').scrollIntoView({block:'start'});
  }

  function draw(target, glyph, box, overlay) {
    const [x,y,w,h] = box;
    const plot = svg('svg', {viewBox:box.join(' '), 'aria-hidden':'true'});
    const frame = svg('g', {transform:'scale(1,-1)'});
    if ($('guides').checked) {
      const guide = (x1,y1,x2,y2,cls) => frame.append(svg('line',
        {class:'guide ' + cls,x1,y1,x2,y2}));
      const ref = face.meta;
      guide(x, 0, x+w, 0, 'base');
      for (const height of [ref.xHeight || 524, ref.capHeight || 729]) {
        guide(x, height, x+w, height, '');
      }
      for (const side of new Set([0,glyph.width])) guide(side,-y,side,-y-h,'side');
    }
    const show = $('points').checked;
    // A translucent old outline over the new one keeps both the gains and
    // losses of ink visible, including when one drawing contains the other.
    frame.append(svg('path', {class:'shape' + (show ? ' skeleton' : ''),d:path(glyph)}));
    if (overlay) frame.append(svg('path',{class:'sample',d:path(overlay)}));
    if (show) {
      const radius = Math.max(w/139,h/128,5);
      let start = 0, polygon = '';
      for (const last of glyph.ends) {
        const points = glyph.points.slice(start,last+1);
        polygon += 'M' + points.map(p => p[0] + ' ' + p[1]).join('L') + 'Z';
        start = last+1;
      }
      frame.append(svg('path',{class:'polygon',d:polygon}));
      for (const [a,b,on] of glyph.points) {
        frame.append(on ? svg('rect',{x:a-radius,y:b-radius,width:radius*2,height:radius*2}) :
          svg('circle',{cx:a,cy:b,r:radius}));
      }
    }
    plot.append(frame);
    $(target).replaceChildren(plot);
  }

  function proof(current, old) {
    const together = old && $('overlay').checked;
    const entries = old ? [current, old] : [current];
    const boxes = entries.map(bounds);
    // Use a single horizontal origin, baseline and scale in both panels.
    // Include ink outside the advance, plus isolated marks and tall fences.
    const left = Math.min(0,...boxes.map(b => b[0]));
    const right = Math.max(...entries.map(g => g.width),...boxes.map(b => b[2]));
    const bottom = Math.min(-98,...boxes.map(b => b[1]));
    const top = Math.max(775,...boxes.map(b => b[3]));
    const margin = Math.max(78,Math.max(right-left,top-bottom)*0.065);
    const box = [left-margin, -top-margin, right-left+2*margin, top-bottom+2*margin];
    const size = g => 'Advance ' + Math.round(g.width).toLocaleString('en-US') +
      (g.points.length ? '  ·  [' + bounds(g).map(v => Math.round(v)).join(' ') + ']' : '  ·  no ink');
    $('charts').classList.toggle('single',!old || !!together);
    $('old').hidden = !old || !!together;
    $('overlay').disabled = !old;
    $('overlay').parentElement.classList.toggle('unavailable',!old);
    $('newLabel').textContent = together ? '0.700 + ' + summary.version : summary.version;
    if (old && !together) {
      draw('before',old,box);
      $('oldWidth').textContent = size(old);
    } else {
      $('before').replaceChildren();
    }
    draw('after',current,box,together ? old : null);
    $('width').textContent = size(current);
    if (together) $('width').prepend(el('span','0.700  ·  ' + size(old)));
  }

  async function variableFace(model, previous = false) {
    const key = previous ? 'legacy' : 'variable';
    const old = model.meta.previous;
    if (!model[key]) {
      const url = previous ? old.version + '/' + old.variableReference : '../fonts/variable/' + model.meta.file;
      model[key] = open(url, archive?.bytes).catch(e => {
        model[key] = null;
        throw e;
      });
    }
    const font = await model[key];
    if (font.count !== (previous ? old.glyphs : model.rows.length)) throw Error('Incompatible variable font.');
    return font;
  }

  function goToSample(i) {
    setAxes(summary.samples[i]);
    render();
    $('preset').focus({preventScroll:true});
    $('stage').scrollIntoView({block:'start'});
  }

  function markSample() {
    const current = presetIndex();
    for (const cell of document.querySelectorAll('#matrix [data-sample],.locationList [data-sample]')) {
      const shown = !cell.closest('#older') || $('match').checked;
      cell.setAttribute('aria-pressed', shown && Number(cell.dataset.sample) === current);
    }
  }

  function locationButton(panel, label, at, match = false) {
    if (!at || !summary.samples[+at]) return;
    const [w, d, g, o] = summary.samples[+at];
    const b = el('button');
    b.type = 'button';
    b.dataset.sample = at;
    b.append(el('span', label),
      el('span', [w, d + '%', g > 0 ? '+'+g : g, o + ' pt'].join('  /  ')));
    b.onclick = () => {
      if (match) $('match').checked = true;
      goToSample(+at);
    };
    panel.append(b);
  }

  function earlierLocations(previous) {
    const panel = $('olderLocations');
    panel.replaceChildren();
    if (previous?.observations) {
      const starts = members(previous.firstAt), counts = members(previous.occurrences);
      previous.observations.split(', ').forEach((reason,i) => {
        if (reason === 'constant ink area') return;
        const phrase = textFlags[reason] || reason;
        const title = phrase[0].toUpperCase() + phrase.slice(1);
        locationButton(panel,title + ' · ' + counts[i] + ' of ' + summary.samples.length,starts[i],true);
      });
    }
    $('older').hidden = !panel.childElementCount;
  }

  function extrema(row) {
    const panel = $('locations');
    panel.replaceChildren();
    if (row.type !== 'empty') {
      for (const [label, field] of [
        ['Smallest counter', 'minCounter'], ['Smallest island', 'minIsland'],
        ['Least ink', 'minInk'], ['Most ink', 'maxInk'],
        ['Smallest left bearing', 'minLSB'], ['Smallest right bearing', 'minRSB'],
      ]) {
        locationButton(panel,label + ' · ' + number(row[field]),row[field + 'At']);
      }
    }
    $('extremes').hidden = !panel.childElementCount;
  }

  // Keep the frame fixed across weights and sizes. Centre the advance
  // on the cell with the same baseline for a full row, even for accents.
  function masterGrid(row, font) {
    const all = summary.samples.slice(0, summary.masters).map((sample, i) => {
      const coords = Object.fromEntries(summary.axes.map((tag,j) => [tag,sample[j]]));
      const glyph = font.at(+row.gid, coords);
      return {i, glyph, sample, box:glyph.points.length ? bounds(glyph) : [0,-65,glyph.width,65]};
    });
    let bottom = Infinity, top = -Infinity, wide = 0;
    for (const {box:[l,b,r,t], glyph} of all) {
      const origin = glyph.width / 2;
      bottom = Math.min(bottom, b);
      top = Math.max(top, t);
      wide = Math.max(wide, Math.abs(l-origin)*2, Math.abs(r-origin)*2);
    }
    const size = Math.max(430, wide * 1.14, (top-bottom)*1.23);
    const y = -(top + bottom + size)/2;
    const values = axis => [...new Set(all.map(({sample}) => sample[axis]))].sort((a,b) => a-b);
    const result = document.createDocumentFragment();
    for (const o of values(3)) for (const d of values(1).reverse()) {
      const title = ({6:'Caption',14:'Text',72:'Display'})[o];
      const group = el('section'), heading = el('h4');
      heading.append(el('span',title + ' · ' + o + ' pt'),el('span',d + '% width'));
      const sheet = el('div');
      sheet.className = 'masterGroup';
      sheet.append(el('span','Grade'));
      for (const w of values(0)) sheet.append(el('span',w));
      for (const g of values(2)) {
        const grade = g > 0 ? '+'+g : String(g);
        sheet.append(el('span',grade));
        for (const w of values(0)) {
          const {i, glyph} = all.find(({sample:s}) => s[0]===w && s[1]===d && s[2]===g && s[3]===o);
          const btn = el('button');
          btn.type = 'button';
          btn.title = 'Weight ' + w + ', width ' + d + '%, grade ' + grade + ', ' + o + ' pt';
          btn.setAttribute('aria-label',btn.title);
          btn.dataset.sample = i;
          btn.onclick = () => goToSample(i);
          const x = (glyph.width-size)/2;
          const s = svg('svg', {viewBox:[x,y,size,size].join(' '),'aria-hidden':'true'});
          if (glyph.points.length) {
            s.append(svg('path', {d:path(glyph),transform:'scale(1,-1)'}));
          } else {
            const w = glyph.width;
            s.append(svg('path', {d:'M0 0 H'+w+' M0 -70 V70 M'+w+' -70 V70',
              fill:'none',stroke:'currentColor','vector-effect':'non-scaling-stroke'}));
          }
          btn.append(s);
          sheet.append(btn);
        }
      }
      group.append(heading,sheet);
      result.append(group);
    }
    return result;
  }

  let sheetID = 0;
  async function showMasters() {
    const model = face, row = result[index], request = ++sheetID;
    if (!$('masters').open || !row) return;
    $('matrixTitle').textContent = 'Anodyne ' + summary.version + ' · ' + model.style + ' · ' + row.glyph;
    const ref = row.references[0];
    const tags = [display(row.hand), row.Unicode || 'Unencoded', row.features, '#' + row.gid];
    $('matrixNote').replaceChildren(el('strong',tags.filter(Boolean).join('   ·   ')),
      el('p',ref.text),el('p','Note ' + ref.id + '   ·   ' + ref.source + '   ·   line ' + ref.line));
    $('matrix').replaceChildren();
    $('matrixStatus').textContent = 'Reading master outlines…';
    $('printMasters').disabled = true;
    try {
      const font = await variableFace(model);
      if (request !== sheetID) return;
      await font.prepare?.(+row.gid);
      if (request !== sheetID || result[index] !== row) return;
      $('matrix').append(masterGrid(row,font));
      $('matrixStatus').textContent = '';
      $('printMasters').disabled = false;
      markSample();
    } catch (e) {
      if (request === sheetID) $('matrixStatus').textContent = e.message + ' Reopen the sheet to retry.';
    }
  }

  async function render() {
    const row = result[index];
    if (!row) return;
    const request = ++paintID, model = face;
    const coords = locationValues();
    const variable = presetIndex() !== 0;
    const linked = Boolean(row.previous && $('match').checked);
    $('match').disabled = !row.previous;
    $('match').parentElement.classList.toggle('unavailable',!row.previous);
    syncURL();
    markSample();
    $('download').textContent = '';
    $('stage').setAttribute('aria-busy','false');
    const standard = model.style === 'Italic' ? 'Italic' : 'Regular';
    const location = variable ?
      [coords.wght, coords.wdth+'%',(coords.GRAD > 0 ? '+' : '')+coords.GRAD,coords.opsz+' pt'].join(' · ') :
      standard;
    $('instance').textContent = location;
    $('previousLabel').textContent = row.previous && !row.same ? row.previous.glyph :
      (linked ? location : standard);
    try {
      let font = model.current, reference = model.reference;
      if (variable) {
        $('stage').setAttribute('aria-busy','true');
        $('download').textContent = linked ? 'Reading both variable drawings…' : 'Reading the variable drawing…';
        [font, reference] = await Promise.all([
          variableFace(model), linked ? variableFace(model,true) : reference,
        ]);
        if (request !== paintID) return;
        await Promise.all([
          font.prepare?.(+row.gid), linked && reference.prepare?.(+row.previous.gid),
        ]);
      }
      if (request !== paintID) return;
      const old = row.previous ? reference.at(+row.previous.gid, linked ? coords : {}) : null;
      const current = font.at(+row.gid, coords);
      proof(current,old);
      $('stage').setAttribute('aria-busy','false');
      const info = old ? (linked ? 'Both drawings follow the sliders.' : 'The 0.700 drawing stays at ' + standard + '.') :
        'This drawing is new in ' + summary.version + '.';
      const total = model.meta.bytes + (linked ? model.meta.previous.variableBytes : 0);
      const hint = variable || archive ? 'Measurements below cover all ' + summary.samples.length + ' locations.' :
        'Moving a slider may download up to ' + Math.ceil(total/1048576) + ' MiB.';
      $('download').textContent = info + ' ' + hint;
    } catch (e) {
      if (request !== paintID) return;
      $('stage').setAttribute('aria-busy','false');
      $('after').replaceChildren(el('p','Drawing unavailable'));
      $('before').replaceChildren();
      $('width').textContent = $('oldWidth').textContent = '';
      $('download').textContent = e.message + ' Reset the axes to see the static font.';
      console.error(e);
    }
  }

  function measurements(r) {
    const previous = r.previous;
    const body = $('readings').tBodies[0];
    const range = (a,b) => a === b ? number(a) : number(a) + '–' + number(b);
    const count = key => row => range(...row[key].split('..'));
    const area = key => row => row[key] !== '' ?
      (key.startsWith('min') && row[key] === '0' ? '< 1' : number(row[key])) : '—';
    body.replaceChildren();
    for (const [title,value] of [
      ['Advance',row => range(row.minAdvance,row.maxAdvance)],
      ['Default ink',area('ink')],['Ink islands',count('islands')],['Counters',count('counters')],
      ['Smallest island',area('minIsland')],['Smallest counter',area('minCounter')],
      ['Grade shift',area('gradeDrift')],
    ]) {
      const tr = el('tr'), th = el('th',title);
      th.scope = 'row';
      tr.append(th,el('td',previous ? value(previous) : '—'),el('td',value(r)));
      body.append(tr);
    }
    const list = new Intl.ListFormat('en',{style:'long',type:'conjunction'});
    const flags = row => list.format(row.observations.split(', ').map(f => textFlags[f] || f));
    const messages = [];
    if (previous?.observations) messages.push('In 0.700, ' + flags(previous) + '.');
    if (r.observations === 'constant ink area') messages.push('This tile keeps a constant area to fill the cell.');
    else if (r.observations) messages.push('In ' + summary.version + ', ' + flags(r) + '.');
    else if (r.type === 'empty') messages.push('The spacing glyph stays empty at every setting.');
    else messages.push('The new drawing keeps its joins and counters at all ' + summary.samples.length + ' settings.');
    $('flags').textContent = messages.join(' ');
    $('small').textContent = 'Ink areas are in square units. Grade shift measures the largest advance change across grades.';
    if (['≝','⩐','⤫','⤬'].includes(r.character)) {
      $('small').textContent += ' At 11 pixels the fine strokes can merge on screen. Check the symbol at reading size.';
    }
  }

  // Load a single local file on demand. The original source is rendered
  // as text, so even markup-like examples in the notes remain literal.
  function sourceLink(file, line, label, glyph) {
    if (!/^(heros\/[\w-]+\.(py|md)|relations-review\.tsv)$/.test(file) ||
        !/^[1-9]\d*$/.test(line)) return el('span',label);
    const a = el('a',label);
    a.href = '../sources/' + file;
    a.title = 'Open ' + file + ' at line ' + line;
    a.setAttribute('aria-haspopup','dialog');
    a.onclick = e => {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      readSource(a.href,file,+line,glyph);
    };
    return a;
  }

  let sourceRequest = 0;
  async function readSource(url, file, line, glyph) {
    const id = ++sourceRequest;
    const dialog = $('sourceReader'), info = $('sourceInfo'), lines = $('sourceLines');
    $('sourcePath').textContent = 'sources/' + file + ' · ' + line;
    $('rawSource').href = url;
    info.textContent = 'Reading source…';
    info.classList.remove('changed');
    lines.replaceChildren();
    dialog.showModal();
    try {
      const data = (await (await fetchFile(url)).text()).replace(/\r\n?/g, '\n');
      const code = file.endsWith('.py');
      const rows = data.split('\n');
      const hash = summary.sourceFiles?.[file];
      let changed = line > rows.length;
      if (hash && window.crypto?.subtle) {
        const buffer = await crypto.subtle.digest('SHA-256',new TextEncoder().encode(data));
        const digest = Array.from(new Uint8Array(buffer), n => n.toString(16).padStart(2,'0')).join('');
        changed ||= digest !== hash;
      }
      if (id !== sourceRequest || !dialog.open) return;
      info.classList.toggle('changed',changed);
      info.textContent = changed ?
        'This file has changed since the review. The highlighted line may have moved.' :
        glyph + (code ? ' · Starting point for the default drawing. Other settings can use additional code.' :
                      ' · Design note in context.');
      lines.classList.toggle('wrapped',!code);
      const body = el('code');
      rows.forEach((value,i) => {
        const row = el(i+1 === line ? 'mark' : 'span',value || ' ');
        row.dataset.line = i+1;
        body.append(row);
      });
      lines.append(body);
      lines.scrollLeft = 0;
      const active = body.querySelector('mark');
      if (active) lines.scrollTop = active.getBoundingClientRect().top -
        lines.getBoundingClientRect().top + lines.scrollTop - .32 * lines.clientHeight;
    } catch (reason) {
      if (id === sourceRequest) info.textContent = 'Could not load this file. ' + reason.message;
    }
  }

  function inspect(name) {
    const row = face.byName.get(name);
    if (!row) return;
    clear();
    $('query').value = '#' + row.gid;
    apply(name);
    $('detail').scrollIntoView({block:'start'});
  }
  function detail() {
    const r = result[index];
    const hand = [display(r.hand), r.position, r.variant, ['','Script size','Second script size'][+r.level]];
    $('hand').textContent = hand.filter(Boolean).join('  ·  ');
    $('access').textContent = r.features || (r.uses ? 'Component' :
      r.gid === '0' ? 'Missing glyph' : filters.named(r) ? 'By name only' : '');
    $('name').textContent = r.glyph;
    $('alias').hidden = !r.sourceGlyph;
    $('sourceGlyph').textContent = r.sourceGlyph || '';
    $('name').classList.toggle('long',r.glyph.length > 23);
    $('codes').textContent = ['#' + r.gid,r.Unicode || 'Unencoded',r.type].join('  ·  ');
    $('related').hidden = !r.character || /^\s+$/.test(r.character);
    $('related').textContent = 'Related drawings';
    $('related').title = 'Find other forms of ' + r.character;
    const text = $('text');
    text.replaceChildren();
    if (r.variant.includes('mirrored')) {
      text.append(el('p','This is a reflection for right-to-left setting. The directions in the drawing notes refer to its original orientation.'));
    }
    for (const note of r.references) {
      const p = el('p'), title = el('span',note.focus);
      const link = sourceLink(note.source,note.line,'Line ' + note.line,r.glyph);
      link.className = 'noteLine';
      title.append(link);
      p.append(title,document.createTextNode(note.text));
      text.append(p);
    }
    $('parts').replaceChildren();
    if (r.parts) $('parts').append('Components at the default setting');
    const offsets = members(r.offsets);
    const native = r.hand === 'devanagari';
    for (const [j,part] of members(r.parts).entries()) {
      const [name,anchor] = part.split('/');
      const offset = offsets[j] ? ' (' + offsets[j].replace(',',', ') + ')' : '';
      const b = el('button',name + offset);
      b.type = 'button';
      b.title = anchor || (native ? 'Native component' : 'Base');
      b.onclick = () => inspect(name);
      $('parts').append(b);
    }
    if (r.uses) {
      const b = el('button', 'Used in ' + number(r.uses) + (r.uses > 1 ? ' drawings' : ' drawing'));
      b.type = 'button';
      b.className = 'uses';
      b.onclick = () => {
        clear();
        $('query').value = 'uses:' + r.glyph;
        apply(null);
        if (compact.matches) $('query').scrollIntoView({block:'start'});
      };
      $('parts').append(b);
    }
    const source = el('p','Drawing source · ');
    for (const [j,site] of members(r.sites).entries()) {
      const [module,line] = site.split(':');
      if (j) source.append(' + ');
      source.append(sourceLink('heros/' + module + '.py',line,module + '.py · ' + line,r.glyph));
    }
    if (!r.sites) source.append(r.source + '.py');
    source.className = 'hint source';
    $('parts').append(source);
    const safe = value => /^[a-zA-Z0-9._-]+$/.test(value);
    $('editing').hidden = ![r.glyph, r.hand, face.style].every(safe);
    if (!$('editing').hidden) {
      const command = 'make drawings STYLE=' + face.style + ' DRAWING_PROJECT=build/drawings/' + face.style + '-';
      $('exportGlyph').textContent = command + r.gid + ' DRAW="--glyphs ' + r.glyph + '"';
      $('exportHand').textContent = command + r.hand + ' DRAW="--hand ' + r.hand + ' --packed"';
      $('exportHandTitle').textContent = display(r.hand) + ' · all forms and sizes';
    }
    measurements(r);
    earlierLocations(r.previous);
    extrema(r);
    showMasters();
    render();
  }

  async function switchFace(style, request) {
    const id = ++requestID;
    const target = request || new URLSearchParams(location.hash.slice(1));
    const selected = target.get('glyph') || (face && result[index]?.glyph);
    const previous = Object.fromEntries(fields.map(key => [key, $(key).value]));
    $('status').hidden = false;
    $('status').textContent = 'Opening the ' + style + ' drawings…';
    $('proof').setAttribute('aria-busy','true');
    try {
      if (!loaded.has(style)) loaded.set(style,load(style));
      const data = await loaded.get(style);
      if (id !== requestID) return;
      face = data;
      $('group').replaceChildren(new Option('All drawings',''));
      const hands = Object.keys(data.meta.hands);
      const keys = [...new Set([...Object.keys(labels),...hands])];
      for (const key of keys.filter(k => hands.includes(k))) {
        $('group').add(new Option(display(key) + '  ·  ' + number(data.meta.hands[key]),key));
      }
      $('feature').replaceChildren(new Option('All features',''));
      for (const tag of face.features) $('feature').add(new Option(tag,tag));
      for (const key of fields) {
        const value = request ? target.get(key) || '' : previous[key];
        if ([...$(key).options].some(o => o.value === value)) $(key).value = value;
      }
      if (request) {
        followDefault = !target.has('glyph') && !fields.some(k => target.has(k)) && !target.has('q');
        if (followDefault) $('group').value = 'script';
        $('query').value = target.get('q') || '';
        const value = target.get('size');
        chooseSize(followDefault ? '0' : ['0','1','2'].includes(value) ? value : '');
        setAxes(summary.axes.map((tag,i) => {
          const value = target.get(tag);
          return value && Number.isFinite(+value) ? +value : summary.samples[0][i];
        }));
        for (const key of toggles) {
          $(key).checked = target.has(key) ? target.get(key)==='1' : $(key).defaultChecked;
        }
      }
      for (const key of Object.keys(summary.styles)) $(key).setAttribute('aria-pressed',key === style);
      $('sheet').href = style + '.tsv';
      $('status').hidden = true;
      $('proof').hidden = false;
      $('proof').setAttribute('aria-busy','false');
      apply(selected || 'u1D49C', true);
    } catch (e) {
      loaded.delete(style);
      $('proof').setAttribute('aria-busy','false');
      if (id === requestID) showError(e);
    }
  }

  function go() {
    const params = new URLSearchParams(location.hash.slice(1));
    switchFace(params.get('face') === 'Italic' ? 'Italic' : 'Roman', params);
  }
  function bind() {
    const current = () => result[index]?.glyph;
    for (const key of Object.keys(summary.styles)) $(key).onclick = () => switchFace(key);
    $('query').oninput = () => {
      if (followDefault || /^#|^u\+/i.test($('query').value)) clear(true);
      apply(null,true);
    };
    for (const key of fields) $(key).onchange = () => {
      if (key !== 'group' && followDefault) {
        $('group').value = '';
        chooseSize('');
      }
      followDefault = false;
      apply(current());
    };
    $('related').onclick = () => {
      const row = result[index];
      clear();
      $('query').value = row.character;
      apply(row.glyph);
      if (compact.matches) $('query').scrollIntoView({block:'start'});
    };
    $('all').onclick = () => { clear(); apply(current()); };
    for (const b of sizes) b.onclick = () => {
      const r = result[index];
      followDefault = false;
      chooseSize(b.dataset.size);
      const name = r?.glyph.replace(/\.ssty[12]$/,'');
      apply(level ? name + (+level ? '.ssty'+level : '') : r?.glyph);
    };
    $('prev').onclick = () => select(index-1);
    $('next').onclick = () => select(index+1);
    $('pageBack').onclick = () => select((page-1)*pageSize());
    $('pageNext').onclick = () => select((page+1)*pageSize());
    $('masters').ontoggle = showMasters;
    $('printMasters').onclick = () => window.print();
    $('reset').onclick = () => { setAxes(summary.samples[0]); render(); };
    $('preset').onchange = () => {
      const sample = summary.samples[+$('preset').value];
      if (sample) { setAxes(sample); render(); }
    };
    for (const key of summary.axes) $(key).oninput = () => { showAxes(); render(); };
    for (const key of toggles) $(key).onchange = () => render();
    let resetCopy;
    $('copy').onclick = async () => {
      try {
        await navigator.clipboard.writeText(location.href);
        $('copy').textContent = 'Copied';
      } catch {
        $('copy').textContent = 'Select address to copy';
        const field = $('link');
        field.hidden = false;
        field.value = location.href;
        field.focus();
        field.select();
        field.onblur = () => { field.hidden = true; };
      }
      clearTimeout(resetCopy);
      resetCopy = setTimeout(() => { $('copy').textContent = 'Copy link'; },2200);
    };
    $('theme').onclick = () => {
      const scheme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
      document.documentElement.dataset.theme = scheme;
      try { localStorage.setItem('anodyne-review-theme',scheme); } catch { /* Optional. */ }
    };
    compact.addEventListener('change',() => {
      if (face) { page = Math.floor(index/pageSize()); showGrid(); }
    });
    document.addEventListener('keydown', e => {
      if (!face || $('sourceReader').open || e.ctrlKey || e.metaKey || e.altKey ||
          e.target.matches('input,textarea,select,[contenteditable]')) return;
      if (e.key === '/') {
        e.preventDefault();
        $('query').focus();
        $('query').select();
      }
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
        e.preventDefault();
        select(index + (e.key === 'ArrowRight' ? 1 : -1));
      }
    });
    window.addEventListener('hashchange',go);
  }
  async function start() {
    try {
      document.documentElement.dataset.theme = localStorage.getItem('anodyne-review-theme') || 'light';
    } catch { /* Private browsing can disable local storage. */ }
    const [meta, articles] = await Promise.all([
      fetchFile('summary.json').then(r => r.json()), table('Notes.tsv'),
    ]);
    summary = meta;
    notes = new Map(articles.map(n => [n.id,{...n,key:(n.focus+' '+n.text).toLowerCase()}]));
    $('version').textContent = summary.version;
    $('currentVersion').textContent = summary.version;
    makePresets();
    bind();
    go();
  }
  start().catch(showError);
})();
