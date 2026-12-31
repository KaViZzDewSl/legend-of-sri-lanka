// The road between two phones that cannot reach each other directly. One Room per fight, on the Cloudflare machine nearest to whoever opened it.
// It only passes parcels on: what is inside is encrypted by the phones and nothing is kept.
export class Room {
  constructor(ctx) { this.ctx = ctx; }
  async fetch(q) {
    if (q.headers.get('upgrade') !== 'websocket') return new Response('websocket only', { status: 426 });
    const as = new URL(q.url).searchParams.get('as') || ''; if (!/^(h|[0-9a-f]{16})$/.test(as) || this.ctx.getWebSockets().length > 11) return new Response('no', { status: 403 });
    const p = new WebSocketPair(); this.ctx.acceptWebSocket(p[1], [as]); return new Response(null, { status: 101, webSocket: p[0] });
  }
  // a parcel: how long the name is, the name (h = host, a = every guest, or one guest), then the sealed part
  webSocketMessage(ws, m) {
    if (typeof m === 'string') { if (m === 'p') ws.send('p'); return; }
    if (m.byteLength > 200000 || m.byteLength < 14) return; const b = new Uint8Array(m), n = b[0], to = new TextDecoder().decode(b.subarray(1, 1 + n)), x = m.slice(1 + n), me = this.ctx.getTags(ws)[0];
    for (const w of to === 'a' ? this.ctx.getWebSockets() : this.ctx.getWebSockets(to)) if (w !== ws && !(to === 'a' && (me !== 'h' || this.ctx.getTags(w)[0] === 'h'))) try { w.send(x); } catch { }
  }
  webSocketClose(ws) { try { ws.close(); } catch { } }
  webSocketError(ws) { try { ws.close(); } catch { } }
}
export default { fetch: () => new Response('ok') };
