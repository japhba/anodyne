/* A held arrow key or a moving slider may select hundreds of drawings in
   seconds. Keep the preview immediate and coalesce address bar edits before
   WebKit's limit of 100 history updates in ten seconds. */
'use strict';
const AnodyneBookmark = (() => {
  let pending = '', timer;
  // Allow a burst of 50 changes, replenishing four writes per second.
  let writes = 50, last = performance.now();

  function flush() {
    clearTimeout(timer);
    if (!pending || pending === location.hash) {
      pending = '';
      return;
    }
    const now = performance.now();
    writes = Math.min(50, writes + (now - last) / 250);
    last = now;
    if (writes < 1) {
      timer = setTimeout(flush, Math.ceil((1 - writes) * 250));
      return;
    }
    history.replaceState(null, '', pending);
    writes--;
    pending = '';
  }
  // Following a new link supersedes any queued selection.
  window.addEventListener('hashchange', () => {
    clearTimeout(timer);
    pending = '';
  });
  return {
    set(params) {
      pending = '#' + params;
      flush();
    },
    href() {
      return pending ? new URL(pending, location.href).href : location.href;
    }
  };
})();
