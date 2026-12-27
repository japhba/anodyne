/* Emit a little-endian float32 matrix to compare against the HarfBuzz proof.
   Input is the ordered list of user locations as JSON on stdin. */
'use strict';
const fs = require('node:fs');
const { Face, bounds, path } = require('../review/outlines.js');

const data = fs.readFileSync(process.argv[2]);
const face = new Face(data.buffer.slice(data.byteOffset, data.byteOffset + data.byteLength));
const samples = JSON.parse(fs.readFileSync(0, 'utf8'));
const row = Buffer.alloc(samples.length * 5 * 4);
for (let gid = 0; gid < face.count; gid++) {
  for (let k = 0; k < samples.length; k++) {
    const glyph = face.at(gid, samples[k]);
    if (k === 0 && /NaN|Infinity|undefined/.test(path(glyph))) throw Error('Invalid path for ' + gid);
    const values = [glyph.width, ...bounds(glyph)];
    for (let j = 0; j < values.length; j++) row.writeFloatLE(values[j], 4 * (5*k + j));
  }
  fs.writeSync(1, row);
}
