/**
 * Generic artboard layout check.
 * Returns an array of issue strings. An empty array means pass.
 *
 * Browser / Playwright (after this file is injected):
 *   const issues = checkArtboardLayout();
 *   const issues = checkArtboardLayout({ artboardId: "artboard", width: 1280, height: 769 });
 *
 * Checks:
 * - the artboard matches the expected width and height
 * - elements stay inside the artboard
 * - elements are not clipped by an overflow-hidden ancestor
 * - elements do not overflow their own box
 *
 * Skips (from the original checker):
 * - [data-allow-clip] and descendants
 * - .dots
 * - display:none
 * - position:absolute.deco
 * - zero-size boxes
 * - svg (and descendants) and [data-pins] skip own-box overflow tests
 *
 * Element labels are tag + class only. No text content, prices, or filenames.
 */
function checkArtboardLayout(options) {
  const opts = options || {};
  const artboardId = opts.artboardId || "artboard";
  const expectedWidth = opts.width == null ? 1280 : opts.width;
  const expectedHeight = opts.height == null ? 769 : opts.height;

  const ab = document.getElementById(artboardId);
  if (!ab) return ["artboard not found"];
  const A = ab.getBoundingClientRect();
  const issues = [];
  const tag = el => el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).join('.') : '')
                    ;
  if (Math.round(A.width) !== expectedWidth || Math.round(A.height) !== expectedHeight) issues.push('artboard size ' + A.width + 'x' + A.height);
  for (const el of ab.querySelectorAll('*')) {
    if (el.closest('[data-allow-clip]') || el.closest('.dots')) continue;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.position === 'absolute' && el.classList.contains('deco')) continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    if (r.left < A.left - 0.5 || r.top < A.top - 0.5 || r.right > A.right + 0.5 || r.bottom > A.bottom + 0.5)
      issues.push('outside artboard: ' + tag(el) + ` [${r.left.toFixed(1)},${r.top.toFixed(1)},${r.right.toFixed(1)},${r.bottom.toFixed(1)}]`);
    // clipped by the nearest ancestor that hides overflow
    for (let a = el.parentElement; a && a !== ab.parentElement; a = a.parentElement) {
      const ac = getComputedStyle(a);
      if (ac.overflowX !== 'visible' || ac.overflowY !== 'visible') {
        const q = a.getBoundingClientRect();
        if (r.left < q.left - 0.5 || r.top < q.top - 0.5 || r.right > q.right + 0.5 || r.bottom > q.bottom + 0.5)
          issues.push('clipped by ancestor ' + a.className + ': ' + tag(el));
        break;
      }
    }
    if (el.tagName === 'svg' || el.closest('svg') || el.hasAttribute('data-pins')) continue;
    if (el.clientWidth > 0 && el.scrollWidth > el.clientWidth + 1)
      issues.push(`h-overflow ${el.scrollWidth}>${el.clientWidth}: ` + tag(el));
    if (el.clientHeight > 0 && el.scrollHeight > el.clientHeight + 1)
      issues.push(`v-overflow ${el.scrollHeight}>${el.clientHeight}: ` + tag(el));
  }
  return issues;
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { checkArtboardLayout };
}
