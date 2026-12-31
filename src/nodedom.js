// Dev only: just enough of a page for the fighters to be built in node, without drawing anything.
import fs from 'fs';
const any = () => new Proxy(function () { }, { get: (t, k) => k === Symbol.toPrimitive ? () => 0 : k === 'then' ? undefined : any(), apply: () => any(), set: () => true }), el = () => ({ width: 1, height: 1, style: {}, getContext: () => any(), addEventListener() { }, removeEventListener() { }, setAttribute() { } });
globalThis.document = { createElement: el, createElementNS: el, body: el(), documentElement: { lang: "en" }, head: el(), querySelector: () => null }; globalThis.window ||= globalThis; globalThis.self ||= globalThis; globalThis.Image = class { };
globalThis.fetch = async u => { const b = fs.readFileSync('dist/' + u); return { ok: true, arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) }; };
