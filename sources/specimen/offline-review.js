/* Self-contained edition. Read the original files in independently compressed
   blocks. Outline offsets and lengths are identical to the web edition. */
'use strict';
window.AnodyneArchive = (() => {
  const {block, files} = JSON.parse(document.getElementById('fileIndex').textContent);
  const resolve = path => new URL(path, location.href).href;
  const index = new Map(Object.entries(files).map(([name, data]) => [resolve(name), data]));
  const cache = new Map();

  async function unpack(id) {
    const encoded = document.getElementById('block' + id).textContent;
    const raw = atob(encoded), data = new Uint8Array(raw.length);
    for (let i = 0; i < raw.length; i++) data[i] = raw.charCodeAt(i);
    const stream = new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'));
    return new Uint8Array(await new Response(stream).arrayBuffer());
  }

  function part(id) {
    let task = cache.get(id);
    if (task) cache.delete(id);
    else task = unpack(id);
    cache.set(id, task);
    if (cache.size > 12) cache.delete(cache.keys().next().value);
    return task;
  }

  async function bytes(path, start = 0, end = Infinity) {
    const info = index.get(resolve(path));
    if (!info) throw Error('Missing local file ' + path);
    end = Math.min(end, info.length);
    const out = new Uint8Array(end - start);
    for (let at = start; at < end;) {
      const i = Math.floor(at / block), offset = at - i * block;
      const decoded = await part(info.first + i);
      const n = Math.min(end - at, decoded.length - offset);
      if (n <= 0) throw Error('Incomplete file ' + path);
      out.set(decoded.subarray(offset, offset + n), at - start);
      at += n;
    }
    return {buffer:out.buffer, offset:start};
  }

  const file = async path => (await bytes(path)).buffer;

  // Preserve the downloads as plain TSV, source files, JSON and PDF.
  document.addEventListener('click', async event => {
    const link = event.target.closest('a[href]');
    if (!link || event.defaultPrevented || !index.has(link.href)) return;
    event.preventDefault();
    const path = link.href;
    const name = decodeURIComponent(new URL(path).pathname.split('/').pop());
    const type = name.endsWith('.pdf') ? 'application/pdf' : 'application/octet-stream';
    const a = document.createElement('a');
    a.download = name;
    a.href = URL.createObjectURL(new Blob([await file(path)], {type}));
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 30000);
  });

  return {file, bytes};
})();
