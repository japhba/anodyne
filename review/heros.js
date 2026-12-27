/* One sheet per style. Keep native design coordinates for both faces. */
'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const embedded = $('sheets');
  const cache = new Map(embedded ? Object.entries(JSON.parse(embedded.textContent)) : []);
  const viewer = $('inspect').getAttribute('href');
  const pageSize = 60;
  const groups = ['Latin', 'Accented Latin', 'Other Latin', 'Greek', 'Figures',
    'Small caps', 'Marks', 'Punctuation and spaces', 'Signs'];
  const styles = ['regular', 'italic', 'bold', 'bold-italic',
    'condensed-regular', 'condensed-italic', 'condensed-bold', 'condensed-bold-italic'];
  const variants = {
    smcp: 'Small cap', c2sc: 'Small cap', pnum: 'Proportional',
    'onum pnum': 'Oldstyle proportional', 'onum tnum': 'Oldstyle tabular', zero: 'Slashed zero'
  };
  let sheet, current, page = 0, results = [], revision = 0, frame;
  const code = row => 'U+' + row.code.toString(16).toUpperCase().padStart(4, '0');
  const label = row => code(row) + (row.feature ? ' · ' + variants[row.feature] : '');
  const inkRatio = row => row.h.area ? row.a.area / row.h.area : 1;
  const advanceChange = row => Math.abs(row.a.advance - row.h.advance);
  const overlap = row => {
    const total = row.a.area + row.h.area - row.shared;
    return total ? row.shared / total : 1;
  };
  const style = () => {
    const value = name => document.querySelector('input[name="' + name + '"]:checked').value;
    return styles[(value('width') === '100' ? 0 : 4) + (value('weight') === '400' ? 0 : 2)
      + (value('style') === 'Roman' ? 0 : 1)];
  };
  function element(tag, attributes = {}) {
    const n = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const [k,v] of Object.entries(attributes)) n.setAttribute(k, v);
    return n;
  }

  function box({a, h}) {
    const x0 = Math.min(0, a.box[0], h.box[0]);
    const x1 = Math.max(a.advance, h.advance, a.box[2], h.box[2]);
    const y0 = Math.min(a.box[1], h.box[1]);
    const y1 = Math.max(a.box[3], h.box[3]);
    const w = Math.max(50, x1 - x0), height = Math.max(75, y1 - y0);
    const pad = 0.11 * Math.max(w, height);
    return {x0, x1, y0, y1, view: [x0 - pad, -y1 - pad, w + pad * 2, height + pad * 2].join(' ')};
  }

  function diagram(row, face, suffix) {
    const {a,h} = row;
    const {view,x0,x1,y0,y1} = box(row);
    const svg = element('svg', {viewBox: view, 'aria-hidden': 'true', focusable: 'false'});
    const g = element('g', {transform: 'scale(1 -1)'});
    const shape = (item, fill) => element('path', {d: item.path, fill});
    if (face !== 'tile') {
      g.append(element('path', {class:'baseline', d:'M' + (x0-20) + ' 0H' + (x1+20)}));
      const edges = new Set([0, ...((face === 'overlap') ? [a.advance,h.advance] : [row[face].advance])]);
      for (const x of edges) {
        g.append(element('path', {class:'edge', d:'M' + x + ' ' + (y0-16) + 'V' + (y1+16)}));
      }
    }
    if (face === 'a' || face === 'h') {
      const ink = shape(row[face], 'var(--ink)');
      ink.classList.add('contour');
      g.append(ink);
    } else {
      const id = 'mask-' + suffix;
      const clip = element('clipPath', {id});
      clip.append(shape(h, 'black'));
      const overlap = shape(a, 'var(--ink)');
      overlap.setAttribute('clip-path', 'url(#' + id + ')');
      g.append(clip, shape(h, 'var(--orange)'), shape(a, 'var(--blue)'), overlap);
    }
    if (face !== 'tile') g.append(element('path', {class:'cut'}));
    svg.append(g);
    return svg;
  }

  // Test filled paths, not their control polygons. Probe at one-unit intervals
  // and bisect each transition, including the edges of overlapping contours.
  function sections(outline, axis, level, lo, hi) {
    const point = new DOMPoint();
    const filled = n => {
      point.x = axis === 'x' ? n : level;
      point.y = axis === 'x' ? level : n;
      return outline.isPointInFill(point);
    };
    const lengths = [];
    let start, inside = false;
    for (let n = Math.floor(lo) - 1; n <= Math.ceil(hi) + 1; ++n) {
      if (filled(n) === inside) continue;
      let a = n - 1, b = n;
      for (let j = 0; j < 8; ++j) {
        const mid = (a+b)/2;
        if (filled(mid) === inside) a = mid;
        else b = mid;
      }
      const edge = (a+b)/2;
      if (inside) lengths.push(Math.round(edge-start));
      else start = edge;
      inside = !inside;
    }
    return lengths.length ? lengths.join(' + ') + ' units' : 'No ink';
  }

  const strokes = {
    join: ['Bowl join', 'Each pink line runs from the outer notch to the nearest point of the counter.'],
    floor: ['Lower curve', 'The pink lines cross the base of the bowl, parallel to each font’s stems.'],
    head: ['Upper curve', 'The pink lines cross the top of the bowl, parallel to each font’s stems.'],
    bar: ['Crossbar', 'The pink lines cross the bar of e halfway along the advance.'],
    shoulder: ['Shoulder', 'The pink lines cross the arch of n just to the right of centre.'],
    turn: ['Right turn', 'The pink lines show where the arch of n turns into the right stem.']
  };

  function strokeOptions(row, requested) {
    const dir = $('direction');
    const before = dir.value;
    const available = Object.keys(row.a.strokes || {});
    const group = $('strokes');
    group.hidden = !available.length;
    group.replaceChildren(...available.map(key => new Option(strokes[key][0], key)));
    const value = requested ?? before;
    // Keep a named measurement when changing style. When jumping between
    // a, e and n, select the new letter’s main stroke if necessary.
    dir.value = ['off', 'x', 'y', ...available].includes(value) ? value :
      (!requested && available.length ? available[0] : 'off');
  }

  function measure() {
    const dir = $('direction').value;
    const off = dir === 'off';
    const named = current.a.strokes?.[dir];
    $('ruler').hidden = off || Boolean(named);
    $('stroke-note').hidden = !named;
    for (const cut of document.querySelectorAll('.cut')) {
      cut.classList.toggle('stroke', Boolean(named));
    }
    if (named) {
      $('stroke-note').textContent = strokes[dir][1];
      $('overlap').querySelector('.cut').setAttribute('d', '');
      for (const key of ['a','h']) {
        const {start, end, thickness} = current[key].strokes[dir];
        $(key).querySelector('.cut').setAttribute('d', 'M' + start.join(' ') + 'L' + end.join(' '));
        $(key).querySelector('.reading').textContent =
          strokes[dir][0] + ' · ' + thickness.toFixed(1) + ' units';
      }
      return;
    }
    const {x0,x1,y0,y1} = box(current);
    const horizontal = dir === 'x';
    const [low, high, from, to] = horizontal ? [y0,y1,x0,x1] : [x0,x1,y0,y1];
    const value = low + (high-low) * $('position').valueAsNumber / 1000;
    $('level').textContent = (horizontal ? 'y' : 'x') + ' = ' + Math.round(value);
    $('position').setAttribute('aria-valuetext', $('level').textContent);
    const line = horizontal ? 'M'+(from-12)+' '+value+'H'+(to+12) : 'M'+value+' '+(from-12)+'V'+(to+12);
    document.querySelectorAll('.cut').forEach(path => path.setAttribute('d', off ? '' : line));
    for (const key of ['a','h']) {
      const item = current[key];
      $(key).querySelector('.reading').textContent = off ?
        'Advance ' + item.advance + ' · Ink ' + item.area.toLocaleString('en-US') + ' units²' :
        sections($(key).querySelector('.contour'), dir, value, from, to);
    }
  }

  function shareSelection() {
    const params = new URLSearchParams({cut:style(), glyph:current.a.name});
    const dir = $('direction').value;
    if (current.a.strokes?.[dir]) {
      params.set('measure', dir);
    } else if (dir !== 'off') {
      params.set('measure', dir === 'x' ? 'horizontal' : 'vertical');
      params.set('at', $('position').value);
    }
    history.replaceState(null, '', '#' + params);
  }

  function focusDrawing(row, requested) {
    current = row;
    strokeOptions(row, requested);
    const char = String.fromCodePoint(row.code);
    $('selected').textContent = (/\s/.test(char) || char === '\u00ad' ? '' :
      (/\p{M}/u.test(char) ? '◌' : '') + char + ' · ') + label(row);
    $('selected').title = row.label;
    $('mark-note').hidden = !/\p{M}/u.test(char);
    $('aversion').textContent = sheet.anodyne.version;
    $('hversion').textContent = sheet.heros.version;
    const change = Math.round((inkRatio(row) - 1) * 1000) / 10;
    const comparison = row.h.area ? ' · Ink ' + (change > 0 ? '+' : '') + change +
      '% · Overlap ' + (100 * overlap(row)).toFixed(1) + '%' : '';
    $('axes').textContent = 'Weight ' + sheet.weight + ' · Width ' + sheet.width + '% · Grade ' +
      sheet.grade + ' · ' + sheet.opticalSize + ' pt' + comparison;
    $('inspect').href = viewer + '#' + new URLSearchParams({
      face: sheet.style, glyph: row.a.name, wght: sheet.weight, wdth: sheet.width,
      GRAD: sheet.grade, opsz: sheet.opticalSize
    });
    for (const key of ['a','overlap','h']) {
      $(key).querySelector('.drawing').replaceChildren(diagram(row, key, key));
    }
    for (const tile of $('tiles').children) {
      tile.setAttribute('aria-pressed', String(tile.dataset.name === row.a.name));
    }
    shareSelection();
    measure();
    updateSteps();
  }

  function updateSteps() {
    const index = results.indexOf(current);
    $('back').disabled = !results.length || index === 0;
    $('forward').disabled = !results.length || index === results.length - 1;
    for (const button of document.querySelectorAll('[data-letter]')) {
      button.setAttribute('aria-pressed', String(current.a.name === button.dataset.letter));
    }
  }

  function goTo(row) {
    if (!row) return;
    const nextPage = Math.floor(results.indexOf(row) / pageSize);
    if (nextPage !== page) {
      page = nextPage;
      drawPage();
    }
    focusDrawing(row);
  }

  function step(delta) {
    const index = results.indexOf(current);
    const start = delta > 0 ? 0 : results.length - 1;
    goTo(results[index < 0 ? start : index + delta]);
  }

  function drawPage() {
    const start = page * pageSize;
    const shown = results.slice(start, start + pageSize);
    $('prev').disabled = page === 0;
    $('next').disabled = start + pageSize >= results.length;
    $('results').textContent = shown.length ?
      (start+1) + '–' + (start+shown.length) + ' of ' + results.length + ' · ' + sheet.title :
      'No match. Try a letter or a Unicode code point.';
    const content = document.createDocumentFragment();
    shown.forEach((row,i) => {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'tile';
      button.dataset.name = row.a.name;
      button.title = row.label + ' · ' + label(row);
      button.setAttribute('aria-label', button.title);
      button.setAttribute('aria-pressed', String(row === current));
      const caption = document.createElement('span');
      caption.textContent = row.feature ? row.a.name : code(row);
      button.append(diagram(row,'tile',i),caption);
      button.addEventListener('click', () => {
        focusDrawing(row);
        $('selected').focus({preventScroll:true});
        $('detail').scrollIntoView();
      });
      content.append(button);
    });
    $('tiles').replaceChildren(content);
    updateSteps();
  }

  function filter(keep = false) {
    const text = $('query').value;
    const q = text.trim().toLowerCase();
    const group = $('group').value;
    results = sheet.items.filter(row => {
      if (group && row.group !== group) return false;
      if ([...text].length === 1) return text.codePointAt(0) === row.code;
      if (/^u\+[0-9a-f]{4,6}$/.test(q)) return parseInt(q.slice(2),16) === row.code;
      return [row.a.name, row.h.name, code(row), row.label, row.feature, variants[row.feature] || '']
        .some(value => value.toLowerCase().includes(q));
    });
    const sort = $('sort').value;
    if (sort === 'natural') results.sort((a,b) => groups.indexOf(a.group)-groups.indexOf(b.group));
    if (sort === 'loss') results.sort((a,b) => inkRatio(a)-inkRatio(b));
    if (sort === 'gain') results.sort((a,b) => inkRatio(b)-inkRatio(a));
    if (sort === 'width') results.sort((a,b) => advanceChange(b)-advanceChange(a));
    if (sort === 'overlap') results.sort((a,b) => overlap(a)-overlap(b));
    page = keep ? Math.min(page, Math.max(0, Math.ceil(results.length / pageSize)-1)) : 0;
    drawPage();
  }

  async function load(name, requested) {
    const cut = style();
    const id = ++revision;
    $('proof').setAttribute('aria-busy', 'true');
    $('status').textContent = cache.has(cut) ? '' : 'Loading the drawings…';
    try {
      if (!cache.has(cut)) {
        const response = await fetch('heros/' + cut + '.json');
        if (!response.ok) throw new Error('Missing proof for ' + cut);
        cache.set(cut, await response.json());
      }
      if (id !== revision) return;
      sheet = cache.get(cut);
      const row = sheet.items.find(r => r.a.name === name) || sheet.items.find(r => r.a.name === 'a');
      $('proof').hidden = false;
      $('status').textContent = '';
      focusDrawing(row, requested);
      filter(true);
    } catch (error) {
      if (id !== revision) return;
      $('proof').hidden = true;
      $('status').textContent = 'Could not load this proof. Open it on the website or serve this folder over HTTP.';
      console.error(error);
    } finally {
      if (id === revision) $('proof').setAttribute('aria-busy', 'false');
    }
  }

  function fromLink() {
    const params = new URLSearchParams(location.hash.slice(1));
    const i = Math.max(0,styles.indexOf(params.get('cut')));
    ['style','weight','width'].forEach((name, bit) => {
      document.querySelectorAll('input[name="'+name+'"]')[(i >> bit) & 1].checked = true;
    });
    const dir = params.get('measure');
    const requested = dir === 'horizontal' ? 'x' : dir === 'vertical' ? 'y' : dir || 'off';
    $('position').value = params.get('at') || '500';
    load(params.get('glyph') || 'a', requested);
  }
  for (const name of groups) $('group').add(new Option(name,name));
  for (const input of document.querySelectorAll('input[type="radio"]')) {
    input.addEventListener('change', () => load(current.a.name));
  }
  for (const key of ['query','group','sort']) $(key).addEventListener('input', () => filter());
  $('direction').addEventListener('change', () => { measure(); shareSelection(); });
  $('position').addEventListener('change', shareSelection);
  $('position').addEventListener('input', () => {
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(measure);
  });
  $('back').addEventListener('click', () => step(-1));
  $('forward').addEventListener('click', () => step(1));
  for (const button of document.querySelectorAll('[data-letter]')) {
    button.addEventListener('click', () => {
      const row = sheet.items.find(item => item.a.name === button.dataset.letter);
      if (!results.includes(row)) {
        $('query').value = $('group').value = '';
        filter();
      }
      goTo(row);
    });
  }
  document.addEventListener('keydown', event => {
    if (event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey ||
        event.target.closest('input,select,textarea,[contenteditable]') || $('proof').hidden ||
        $('proof').getAttribute('aria-busy') === 'true' || $('detail').getBoundingClientRect().bottom < 0) return;
    if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
    event.preventDefault();
    step(event.key === 'ArrowLeft' ? -1 : 1);
  });
  $('prev').addEventListener('click', () => { --page; drawPage(); });
  $('next').addEventListener('click', () => { ++page; drawPage(); });
  $('reset').addEventListener('click', () => {
    $('query').value = $('group').value = '';
    $('sort').value = 'natural';
    filter();
  });
  window.addEventListener('hashchange', fromLink);
  fromLink();
})();
