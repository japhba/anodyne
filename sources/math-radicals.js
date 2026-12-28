/* Keep native MathML in charge of sizing, assembly, index placement and text.
 * Blink's MathMLPainter places the rule as if its top were its centre.
 * The glyph is painted separately, leaving a step of half a rule. */

import rules from '../assets/radical-rules.json';

// RadicalRuleThickness, in font units, at the wght avar stops 100…900.
// The cap varies with grade and weight even where the browser uses the
// default MATH constants for the rule. Neither width nor opsz changes it.
function radicalRule({wght, grad}) {
  const pos = wght / 100 - 1;
  const i = Math.min(7, Math.floor(pos));
  const at = row => row[i] + (row[i + 1] - row[i]) * (pos - i);
  const limit = grad < 0 ? -100 : 150;
  const normal = at(rules[0]);
  return (normal + grad / limit * (at(rules[limit]) - normal)) / 1000;
}

// Test layout once, before changing any of the user's MathML. For a
// short root in Anodyne Regular, Blink reserves .866em but positions
// the base after the .679em sign. Other engines end the boxes together.
let repair;
function needsRepair(ns) {
  if (repair !== undefined) return repair;
  const font = '40px "Anodyne Sample"';
  if (!document.fonts?.check(font, '√')) return false;
  const math = document.createElementNS(ns, 'math');
  const root = document.createElementNS(ns, 'msqrt');
  const base = document.createElementNS(ns, 'mspace');
  math.style.cssText = 'visibility:hidden;position:absolute;font:' + font;
  base.setAttribute('width', '1em');
  base.setAttribute('height', '.5em');
  root.append(base);
  math.append(root);
  document.body.append(math);
  const end = root.getBoundingClientRect().right - base.getBoundingClientRect().right;
  math.remove();
  repair = Math.abs(end / 40 - .187) < .02;
  return repair;
}

function radicand(root) {
  // Give the inferred row of msqrt an actual box. Keep the second
  // argument of mroot outside it, even for nested or compound degrees.
  const first = root.firstElementChild;
  if (first?.hasAttribute('data-radicand')) return first;
  const indexed = root.localName === 'mroot';
  if (!first || (indexed && root.childElementCount !== 2)) return null;
  const contents = indexed ? [first] : Array.from(root.childNodes);
  const row = document.createElementNS(root.namespaceURI, 'mrow');
  row.setAttribute('data-radicand', '');
  root.insertBefore(row, first);
  row.append(...contents);
  return row;
}

export function fitRadicals(panel, axes) {
  const roots = Array.from(panel.querySelectorAll('msqrt, mroot'));
  if (!roots.length || !CSS.supports('clip-path', 'polygon(0 0, 100% 0, 0 100%)')) return;
  if (!needsRepair(roots[0].namespaceURI)) return;
  const thickness = radicalRule(axes);
  const ratio = window.devicePixelRatio || 1;
  const compactGap = .089;
  // The inside edge lies .018em before the advance on fixed signs and
  // .135em on the assembly. At minimum width these distances are about
  // 74% as large. The cap itself extends well past the advance.
  const scale = 1 - .007 * (100 - axes.wdth);
  const rows = roots.map(radicand).filter(Boolean);
  // Lay out native radicals without out-of-flow children first. Otherwise
  // Blink can lose the entire surd when a font loads or the face changes.
  const rules = rows.map(row => {
    // Reserve room for the rule above the contents. A compact root's
    // gap can be less than the rule itself, especially in a superscript.
    // Allow at least 3px, including the native gap, for clipping and ink.
    row.style.paddingTop = 'calc(' + thickness + 'em + max(.9px, 3px - ' + compactGap + 'em))';
    const rule = row.lastElementChild;
    if (!rule?.hasAttribute('data-root-rule')) return null;
    rule.remove();
    return rule;
  });
  // Batch reads before writes, particularly while dragging an axis slider.
  const geometry = rows.map(row => {
    const root = row.parentElement;
    const style = getComputedStyle(root);
    const em = parseFloat(style.fontSize);
    const sign = root.getBoundingClientRect();
    const base = row.getBoundingClientRect();
    const excess = base.right - sign.right;
    // A tall assembly has the opposite offset to a fixed-size sign.
    if (!em || !base.width || style.direction !== 'ltr' || Math.abs(excess) < .025 * em) return null;
    const tall = excess > 0;
    const gap = (style.mathStyle === 'compact' ? compactGap : .190) * em;
    // Snap the two edges to device pixels. Blink rounds a stack of parts
    // and a single glyph differently, by up to one CSS pixel.
    const height = Math.max(1, Math.round(thickness * em * ratio)) / ratio;
    const top = Math.round((base.top - gap + (tall ? .9 : .55)) * ratio) / ratio - sign.top;
    const overlap = (tall ? excess : 0) + (tall ? .135 : .018) * scale * em;
    const left = base.left - sign.left;
    return {top, left, height, overlap, y: base.top - sign.top};
  });
  rows.forEach((row, i) => {
    const root = row.parentElement;
    const g = geometry[i];
    root.toggleAttribute('data-root-join', !!g);
    if (!g) {
      row.style.removeProperty('padding-top');
      return;
    }
    let rule = rules[i];
    if (!rule) {
      rule = document.createElementNS(row.namespaceURI, 'mspace');
      rule.setAttribute('data-root-rule', '');
      rule.setAttribute('aria-hidden', 'true');
    }
    row.append(rule);
    // Trim only the protruding ink above and below the bar. Keep the
    // index, the rising stroke and all of the base outside these cuts.
    const bottom = g.top + g.height;
    const inner = g.left - g.overlap;
    root.style.setProperty('--cap', (inner - g.height - 1) + 'px');
    root.style.setProperty('--inner', inner + 'px');
    root.style.setProperty('--bar-top', g.top + 'px');
    root.style.setProperty('--bar-bottom', bottom + 'px');
    root.style.setProperty('--clear', (bottom + 1.5) + 'px');
    // Overpaint by one pixel on both sides. The same clip shapes the
    // cap and the border even if the border rounds to whole CSS pixels.
    rule.style.top = (g.top - g.y - 1) + 'px';
    rule.style.left = (-g.overlap - .5) + 'px';
    rule.style.borderTopWidth = (g.height + 2) + 'px';
  });
}
