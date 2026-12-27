'use strict';

const {steps, studies, versions, tags, capHeight} = JSON.parse(document.getElementById('data').textContent);
const menu = document.getElementById('menu');
const series = document.getElementById('series');
const viewer = document.getElementById('viewer').getAttribute('href');
const clone = id => document.getElementById(id).content.firstElementChild.cloneNode(true);
const count = (n, noun) => n + ' ' + noun + (n === 1 ? '' : 's');
const folio = n => String(n).padStart(2, '0');

function makeArticle(sample) {
  const article = clone('example');
  const label = sample.style + ' · ' + sample.char;
  article.querySelector('h3').textContent = label;
  article.querySelector('.observation').textContent = sample.caption;
  const link = article.querySelector('.view');
  link.textContent = 'Inspect ' + sample.name + ' ↗';
  link.setAttribute('aria-label', 'Inspect ' + sample.name + ' (' + sample.style + ') in the glyph viewer');

  const [x, y, width, height] = sample.box;
  const plates = versions.map(version => {
    const plate = clone('plate');
    plate.querySelector('b').textContent = version;
    const svg = plate.querySelector('svg');
    svg.setAttribute('viewBox', sample.box.join(' '));
    svg.setAttribute('aria-label', 'Anodyne ' + version + ' · ' + label);
    article.querySelector('.plates').append(plate);
    return plate;
  });
  const slider = article.querySelector('input');
  slider.max = steps;
  slider.setAttribute('aria-label', label + ' from default to ' + sample.stop);
  const left = article.querySelector('.left');
  const right = article.querySelector('.right');
  right.textContent = sample.stop;
  left.setAttribute('aria-label', 'Default for ' + label);
  right.setAttribute('aria-label', sample.stop + ' for ' + label);
  const values = article.querySelectorAll('dd');
  const labels = Array.from(article.querySelectorAll('dt'), term => term.textContent);

  function setFrame(step) {
    const [point, ...pair] = sample.frames[step];
    plates.forEach((plate, i) => {
      const [advance, parts, counters, path] = pair[i];
      plate.querySelector('.ink').setAttribute('d', path);
      const half = advance / 2;
      plate.querySelector('.guide path').setAttribute('d',
        `M${x} 0h${width}M${x} ${-capHeight}h${width}M${-half} ${y}v${height}M${half} ${y}v${height}`);
      plate.querySelector('.counts').textContent = count(parts, 'part') + ' · ' + count(counters, 'counter');
    });
    const [weight, widthPercent, grade, size] = point;
    const shown = [weight, widthPercent + '%', (grade > 0 ? '+' : '') + String(grade).replace('-', '−'), size + ' pt'];
    values.forEach((value, i) => {
      value.textContent = shown[i];
      value.classList.toggle('changed', sample.frames[0][0][i] !== point[i]);
    });
    slider.value = step;
    slider.setAttribute('aria-valuetext', labels.map((name, i) => name + ' ' + shown[i]).join(', '));
    left.classList.toggle('at', step === 0);
    right.classList.toggle('at', step === steps);
    const params = new URLSearchParams({face: sample.style, glyph: sample.name, overlay: 1});
    tags.forEach((tag, i) => params.set(tag, point[i]));
    link.href = viewer + '#' + params;
  }

  slider.addEventListener('input', () => setFrame(slider.valueAsNumber));
  left.addEventListener('click', () => setFrame(0));
  right.addEventListener('click', () => setFrame(steps));
  setFrame(steps);
  return article;
}

// A study can span multiple printed sheets. Keep slider positions when
// switching between studies and print exactly the positions on screen.
const links = new Map(Array.from(menu.querySelectorAll('a'), link => [link.id, link]));
studies.forEach((study, index) => {
  const sheet = clone('sheet');
  const heading = sheet.querySelector('h2');
  heading.id = 'title-' + index;
  sheet.setAttribute('aria-labelledby', heading.id);
  sheet.dataset.key = study.hand;
  heading.querySelector('.title').textContent = study.title +
    (study.hand === 'lowercase' ? ' · ' + study.samples[0].char : '');
  const footer = sheet.querySelector('.folio');
  footer.firstElementChild.textContent = 'Master studies  /  ' + folio(index + 1) + ' of ' + folio(studies.length);
  for (const sample of study.samples) footer.before(makeArticle(sample));
  series.append(sheet);
});

function changeStudy() {
  const hand = location.hash.slice(1);
  const current = links.has(hand) ? hand : studies[0].hand;
  for (const sheet of series.children) sheet.hidden = sheet.dataset.key !== current;
  for (const [key, link] of links) {
    if (key === current) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  }
  document.title = links.get(current).textContent + ' · Master studies · Anodyne';
}

const guides = document.getElementById('guides');
guides.addEventListener('change', () => document.body.classList.toggle('guides', guides.checked));
// A saved PDF can travel independently of this page and its local viewer.
// Keep the selected axes and link to the public glyph viewer in print.
function setViewers(base) {
  for (const link of series.querySelectorAll('a.view')) {
    link.href = base + link.hash;
  }
}
window.addEventListener('beforeprint', () => setViewers('https://japhba.github.io/anodyne/review/'));
window.addEventListener('afterprint', () => setViewers(viewer));
document.getElementById('print').addEventListener('click', () => window.print());
document.getElementById('back').addEventListener('click', () => {
  menu.querySelector('[aria-current]').focus({preventScroll: true});
  menu.scrollIntoView();
});
window.addEventListener('hashchange', changeStudy);
changeStudy();
