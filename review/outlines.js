/* Direct outline reader for Anodyne. It reads glyph IDs, including unencoded
   letters and parts, without asking a browser to shape substitute characters.
   Both packaged static faces use the same glyph order as the variable TTFs.
   A private copy of the encoded glyph is used for every interpolation. */
'use strict';

const AnodyneOutlines = (() => {
  class Stream {
    constructor(buffer, at = 0) {
      this.view = new DataView(buffer);
      this.at = at;
    }
    u8() { return this.view.getUint8(this.at++); }
    i8() { return this.view.getInt8(this.at++); }
    u16() { this.at += 2; return this.view.getUint16(this.at - 2); }
    i16() { this.at += 2; return this.view.getInt16(this.at - 2); }
    u32() { this.at += 4; return this.view.getUint32(this.at - 4); }
    word() { this.at += 4; return this.view.getInt32(this.at - 4) / 65536; }
    fixed() { return this.i16() / 16384; }
    vector(n) { return Array.from({length: n}, () => this.fixed()); }
    tag() { return String.fromCharCode(this.u8(), this.u8(), this.u8(), this.u8()); }
  }

  function directory(buffer) {
    const s = new Stream(buffer);
    if (s.u32() !== 0x10000) throw Error('Expected an Anodyne TrueType file.');
    const count = s.u16(), tables = {};
    s.at += 6;
    for (let i = 0; i < count; i++) {
      const tag = s.tag();
      s.at += 4;
      tables[tag] = {start: s.u32(), length: s.u32()};
    }
    return tables;
  }

  // Read a contiguous sequence of TrueType flags or coordinates.
  function simple(s, count) {
    const ends = Array.from({length: count}, () => s.u16());
    const total = ends[ends.length - 1] + 1;
    const instructions = s.u16();
    s.at += instructions;
    const points = [], flags = [];
    while (flags.length < total) {
      const f = s.u8(), run = (f & 8) ? s.u8() + 1 : 1;
      for (let i = 0; i < run; i++) {
        flags.push(f);
        points.push([0, 0, f & 1]);
      }
    }
    for (let axis = 0; axis < 2; axis++) {
      const short = 2 << axis, same = 16 << axis;
      let value = 0;
      for (let i = 0; i < total; i++) {
        const f = flags[i];
        if (f & short) value += (f & same ? 1 : -1) * s.u8();
        else if (!(f & same)) value += s.i16();
        points[i][axis] = value;
      }
    }
    return {points, ends, components: []};
  }

  function composite(s) {
    const points = [], components = [];
    let flags;
    do {
      flags = s.u16();
      const gid = s.u16();
      if (!(flags & 2)) throw Error('Expected a positioned component.');
      const [x, y] = flags & 1 ? [s.i16(), s.i16()] : [s.i8(), s.i8()];
      points.push([x, y, 0]);
      let matrix;
      if (flags & 8) {
        const scale = s.fixed();
        matrix = [scale, 0, 0, scale];
      } else if (flags & 64) matrix = [s.fixed(), 0, 0, s.fixed()];
      else if (flags & 128) matrix = s.vector(4);
      components.push({gid, matrix});
    } while (flags & 32);
    return {points, ends: [], components};
  }

  function pointNumbers(s) {
    let count = s.u8();
    if (!count) return null;
    if (count & 128) count = (count & 127) * 256 + s.u8();
    const numbers = [];
    let n = 0;
    while (numbers.length < count) {
      const control = s.u8();
      for (let i = 0; i <= (control & 127); i++) {
        n += control & 128 ? s.u16() : s.u8();
        numbers.push(n);
      }
    }
    return numbers;
  }

  function differences(s, count) {
    const result = new Float64Array(count);
    let at = 0;
    while (at < count) {
      const control = s.u8(), end = at + (control & 63) + 1;
      if (control & 128) at = end;
      else while (at < end) result[at++] = control & 64 ? s.i16() : s.i8();
    }
    return result;
  }

  // Infer omitted point deltas between explicit neighbours, coordinate by
  // coordinate and with wraparound. Phantom and component deltas stay zero
  // unless explicitly present in the tuple.
  function infer(points, ends, specified, changes, axis) {
    if (!specified) return changes;
    const full = new Float64Array(points.length + 4);
    for (let i = 0; i < specified.length; i++) full[specified[i]] = changes[i];
    let begin = 0, from = 0;
    for (const end of ends) {
      let to = from;
      while (to < specified.length && specified[to] <= end) to++;
      for (let i = from; i < to; i++) {
        const left = specified[i], right = specified[i + 1 === to ? from : i + 1];
        const max = right <= left ? right + end + 1 - begin : right;
        if (max === left + 1) continue;
        let a = points[left][axis], b = points[right][axis];
        let da = full[left], db = full[right];
        if (a > b) { [a, b] = [b, a]; [da, db] = [db, da]; }
        for (let j = left + 1; j < max; j++) {
          const index = j > end ? j - end - 1 + begin : j;
          const x = points[index][axis];
          full[index] = a === b ? (da === db ? da : 0)
            : x <= a ? da : x >= b ? db : da + (x - a) * (db - da) / (b - a);
        }
      }
      from = to;
      begin = end + 1;
    }
    return full;
  }

  function tuples(buffer, offset, axes, shared, base) {
    const head = new Stream(buffer, offset);
    const flags = head.u16(), count = flags & 0x0fff;
    const body = new Stream(buffer, offset + head.u16());
    const common = flags & 0x8000 ? pointNumbers(body) : null;
    const rows = [];
    for (let i = 0; i < count; i++) {
      const end = body.at + head.u16(), index = head.u16();
      const peak = index & 0x8000 ? head.vector(axes) : shared[index & 0x0fff];
      const start = index & 0x4000 ? head.vector(axes) : peak.map(p => Math.min(p, 0));
      const stop = index & 0x4000 ? head.vector(axes) : peak.map(p => Math.max(p, 0));
      const ids = index & 0x2000 ? pointNumbers(body) : common;
      const n = ids ? ids.length : base.points.length + 4;
      const deltas = [0, 1].map(axis =>
        infer(base.points, base.ends, ids, differences(body, n), axis));
      if (body.at !== end) throw Error('Unexpected glyph variation data.');
      rows.push({peak, start, stop, deltas});
    }
    return rows;
  }

  function scale(loc, {peak, start, stop}) {
    let factor = 1;
    for (let i = 0; i < peak.length; i++) {
      if (!peak[i] || loc[i] === peak[i]) continue;
      if (loc[i] <= start[i] || loc[i] >= stop[i]) return 0;
      if (loc[i] < peak[i]) factor *= (loc[i] - start[i]) / (peak[i] - start[i]);
      else factor *= (stop[i] - loc[i]) / (stop[i] - peak[i]);
    }
    return factor;
  }

  function normalized(axes, user) {
    // HarfBuzz stores normalized intermediate values with 16 fraction
    // bits, then rounds the mapped coordinates to the 2.14 gvar grid.
    const q16 = x => Math.round(Math.fround(x) * 65536) / 65536;
    const q = x => Math.round(x * 16384) / 16384;
    return axes.map(({tag, low, normal, high, map}) => {
      const value = Math.max(low, Math.min(high, Math.fround(user[tag] ?? normal)));
      if (value === normal) return 0;
      const x = q16((value - normal) / (value > normal ? high - normal : normal - low));
      if (!map) return q(x);
      for (let i = 1; i < map.length; i++) {
        const [end, b] = map[i];
        if (x > end) continue;
        const [start, a] = map[i - 1];
        return q(q16(a + Math.fround((x - start) * (b - a) / (end - start))));
      }
      return 1;
    });
  }

  class Face {
    constructor(buffer, tables = directory(buffer)) {
      this.buffer = buffer;
      this.tables = tables;
      this.bases = new Map();
      this.variations = new Map();
      this.axes = [];
      const read = (tag, offset) => new Stream(buffer, tables[tag].start + offset);
      this.count = read('maxp', 4).u16();
      this.units = read('head', 18).u16();
      if (this.units !== 1000) throw Error('Unexpected units per em.');
      const long = read('head', 50).i16() === 1;
      const metrics = read('hhea', 34).u16();
      const h = read('hmtx', 0), l = read('loca', 0);
      this.widths = new Uint16Array(this.count);
      this.bearings = new Int16Array(this.count);
      this.offsets = new Uint32Array(this.count + 1);
      for (let i = 0; i <= this.count; i++) {
        this.offsets[i] = tables.glyf.start + (long ? l.u32() : 2 * l.u16());
        if (i < this.count) {
          this.widths[i] = i < metrics ? h.u16() : this.widths[i - 1];
          this.bearings[i] = h.i16();
        }
      }
      if (tables.gvar && buffer.byteLength >= tables.gvar.start + tables.gvar.length) {
        this.axisData(buffer, 0);
      }
    }

    axisData(buffer, base) {
      const read = (tag, offset) => new Stream(buffer, this.tables[tag].start + offset - base);
      const f = read('fvar', 4);
      const data = f.u16();
      f.at += 2;
      const axisCount = f.u16(), size = f.u16();
      const a = read('avar', 8);
      for (let i = 0; i < axisCount; i++) {
        const axis = read('fvar', data + i * size);
        const tag = axis.tag(), low = axis.word(), normal = axis.word(), high = axis.word();
        const map = Array.from({length: a.u16()}, () => a.vector(2));
        this.axes.push({tag, low, normal, high, map});
      }
      const g = read('gvar', 4);
      if (g.u16() !== axisCount) throw Error('Unexpected number of axes.');
      const count = g.u16(), shared = read('gvar', g.u32());
      this.peaks = Array.from({length: count}, () => shared.vector(axisCount));
      if (g.u16() !== this.count) throw Error('Unexpected glyph count.');
      const long = g.u16() & 1;
      const start = this.tables.gvar.start + g.u32();
      this.locations = new Uint32Array(this.count + 1);
      for (let i = 0; i <= this.count; i++) {
        this.locations[i] = start + (long ? g.u32() : 2 * g.u16());
      }
    }

    raw(gid) {
      if (!(gid >= 0 && gid < this.count)) throw Error('Unknown glyph ID.');
      if (this.bases.has(gid)) return this.bases.get(gid);
      const s = new Stream(this.buffer, this.offsets[gid]);
      const count = s.at === this.offsets[gid + 1] ? 0 : s.i16();
      // The left phantom point need not be at x=0. Four glyphs in the
      // previous Roman have a sidebearing smaller than their stored xMin.
      const origin = count ? s.i16() - this.bearings[gid] : 0;
      s.at += 6;
      const base = count > 0 ? simple(s, count) : count < 0 ? composite(s)
        : {points: [], ends: [], components: []};
      base.origin = origin;
      this.bases.set(gid, base);
      return base;
    }

    getTuples(gid, base) {
      if (!this.locations || this.locations[gid] === this.locations[gid + 1]) return [];
      if (this.variations.has(gid)) return this.variations.get(gid);
      return this.decode(gid, base, this.buffer, this.locations[gid]);
    }

    decode(gid, base, buffer, start) {
      const data = tuples(buffer, start, this.axes.length, this.peaks, base);
      if (this.variations.size >= 128) this.variations.delete(this.variations.keys().next().value);
      this.variations.set(gid, data);
      return data;
    }

    at(gid, user = {}) {
      return this.expand(gid, normalized(this.axes, user), 0);
    }

    expand(gid, loc, depth) {
      if (depth > 8) throw Error('Unexpected component nesting.');
      const base = this.raw(gid), n = base.points.length;
      let points = base.points.map(p => p.slice());
      let width = this.widths[gid], origin = depth ? 0 : base.origin;
      if (loc.some(Boolean)) {
        for (const tv of this.getTuples(gid, base)) {
          const k = scale(loc, tv);
          if (!k) continue;
          const [dx, dy] = tv.deltas;
          for (let j = 0; j < n; j++) {
            points[j][0] += k * dx[j];
            points[j][1] += k * dy[j];
          }
          origin += k * dx[n];
          width += k * (dx[n + 1] - dx[n]);
        }
      }
      // The advance is unsigned. Some legacy deltas cross zero in the
      // narrowest settings, where a shaping engine clamps the result.
      width = Math.max(0, width);
      if (origin) for (const p of points) p[0] -= origin;
      if (!base.components.length) return {width, points, ends: base.ends};
      const parts = points, ends = [];
      points = [];
      base.components.forEach(({gid: child, matrix}, i) => {
        const sub = this.expand(child, loc, depth + 1);
        const [x, y] = parts[i], [a, b, c, d] = matrix || [1, 0, 0, 1];
        for (const end of sub.ends) ends.push(points.length + end);
        for (const [u, v, on] of sub.points) points.push([a*u+c*v+x, b*u+d*v+y, on]);
      });
      return {points, ends, width};
    }
  }

  // A range-capable server can send the outlines, axis records and only
  // the variation data for the letter being inspected. A local file server
  // returning 200 delivers the complete variable font in the first request.
  async function bytes(url, start, end) {
    const response = await fetch(url, {headers: {Range: 'bytes=' + start + '-' + (end - 1)}});
    if (!response.ok) throw Error('Cannot read ' + url + ' (' + response.status + ').');
    return {buffer: await response.arrayBuffer(), offset: response.status === 206 ? start : 0};
  }

  async function open(url, read = bytes) {
    let {buffer} = await read(url, 0, 2 * 1024 * 1024);
    const tables = directory(buffer);
    const needed = ['head', 'maxp', 'hhea', 'hmtx', 'loca', 'glyf'];
    const last = Math.max(...needed.map(tag => tables[tag].start + tables[tag].length));
    if (last > buffer.byteLength) buffer = (await read(url, 0, last)).buffer;
    const face = new Face(buffer, tables);
    if (!tables.gvar || face.axes.length) return face;
    const start = Math.min(tables.avar.start, tables.fvar.start, tables.gvar.start);
    const end = Math.max(tables.avar.start + tables.avar.length,
      tables.fvar.start + tables.fvar.length, tables.gvar.start + 4 * (face.count + 1) + 16384);
    const header = await read(url, start, end);
    if (header.offset === 0) return new Face(header.buffer, tables);
    face.axisData(header.buffer, header.offset);
    const pending = new Map();
    async function prepare(gid) {
      if (pending.has(gid)) return pending.get(gid);
      const base = face.raw(gid);
      const task = Promise.all([
        ...base.components.map(({gid: child}) => prepare(child)),
        (async () => {
          const a = face.locations[gid], b = face.locations[gid + 1];
          if (a === b || face.variations.has(gid)) return;
          const part = await read(url, a, b);
          face.decode(gid, base, part.buffer, a - part.offset);
        })(),
      ]).finally(() => pending.delete(gid));
      pending.set(gid, task);
      return task;
    }
    face.prepare = prepare;
    return face;
  }

  function path({points, ends}) {
    const value = n => String(Math.round(n * 1000) / 1000);
    const coord = p => value(p[0]) + ' ' + value(p[1]);
    const mid = (a, b) => [(a[0]+b[0])/2, (a[1]+b[1])/2];
    let begin = 0, result = '';
    for (const end of ends) {
      const first = points[begin], last = points[end];
      const start = first[2] ? first : last[2] ? last : mid(last, first);
      result += 'M' + coord(start);
      for (let i = begin + Number(!!first[2]); i <= end; i++) {
        const p = points[i];
        if (p[2]) {
          result += 'L' + coord(p);
        } else {
          const next = i < end ? points[i + 1] : start;
          if (i === end || next[2]) {
            result += 'Q' + coord(p) + ' ' + coord(next);
            i++;
          } else result += 'Q' + coord(p) + ' ' + coord(mid(p, next));
        }
      }
      result += 'Z';
      begin = end + 1;
    }
    return result;
  }

  // Include interior quadratic extrema, not the off-curve control polygon.
  function bounds({points, ends}) {
    const box = [Infinity, Infinity, -Infinity, -Infinity];
    const add = (value, axis) => {
      box[axis] = Math.min(box[axis], value);
      box[axis + 2] = Math.max(box[axis + 2], value);
    };
    let first = 0;
    for (const last of ends) {
      for (let i = first; i <= last; i++) {
        const p = points[i];
        if (p[2]) { add(p[0], 0); add(p[1], 1); continue; }
        const prev = points[i === first ? last : i - 1];
        const next = points[i === last ? first : i + 1];
        for (const axis of [0, 1]) {
          const b = p[axis];
          const a = prev[2] ? prev[axis] : (prev[axis] + b) / 2;
          const c = next[2] ? next[axis] : (next[axis] + b) / 2;
          add(a, axis); add(c, axis);
          const t = (a - b) / (a - 2*b + c);
          if (t > 0 && t < 1) add((1-t)*(1-t)*a + 2*t*(1-t)*b + t*t*c, axis);
        }
      }
      first = last + 1;
    }
    return points.length ? box : [0, 0, 0, 0];
  }

  return {Face, open, path, bounds};
})();

if (typeof module !== 'undefined') module.exports = AnodyneOutlines;
