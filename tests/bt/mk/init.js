// runs before the game: a fixed random sequence and a clock the tester moves by itself
(() => {
  const RS = window.__seed || 1; let a = RS * 2654435761 >>> 0; const rng = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  window.__reseed = s => { a = s * 2654435761 >>> 0; Math.random = rng; };
  const ST = window.setTimeout.bind(window), CT = window.clearTimeout.bind(window), SI = window.setInterval.bind(window); window.__ST = ST;
  let virt = false, now = 0, id = 1e6; const q = new Map(); window.__virtOn = () => { virt = true; };
  window.setTimeout = (f, ms = 0, ...r) => { if (!virt) return ST(f, ms, ...r); q.set(++id, { t: now + (+ms || 0), f: () => typeof f === 'function' ? f(...r) : 0 }); return id; };
  window.clearTimeout = i => { if (q.has(i)) q.delete(i); else CT(i); };
  window.setInterval = (f, ms, ...r) => { if (!virt) return SI(f, ms, ...r); q.set(++id, { t: now + ms, ev: ms, f: () => f(...r) }); return id; }; const CI = window.clearInterval.bind(window); window.clearInterval = i => { if (q.has(i)) q.delete(i); else CI(i); };
  window.__tick = ms => { now += ms; const due = [...q].filter(([, v]) => v.t <= now).sort((x, y) => x[1].t - y[1].t); for (const [i, v] of due) { if (!q.has(i)) continue; if (v.ev) v.t = now + v.ev; else q.delete(i); v.f(); } }; window.__timers = () => q.size;
  window.__errs = []; addEventListener('error', e => __errs.push('ERR ' + e.message + ' ' + (e.error?.stack || '').split('\n').slice(1, 5).map(s => s.trim().replace(/http:\/\/localhost:\d+\//, '')).join(' < '))); addEventListener('unhandledrejection', e => __errs.push('REJ ' + (e.reason?.message || e.reason) + ' ' + (e.reason?.stack || '').split('\n').slice(1, 4).join(' < ').replace(/http:\/\/localhost:\d+\//g, '')));
  const ce = console.error.bind(console); console.error = (...x) => { __errs.push('CON ' + x.map(e => e?.stack ? e.message + ' ' + e.stack.split('\n').slice(1, 6).map(s => s.trim().replace(/http:\/\/localhost:\d+\//, '')).join(' < ') : String(e)).join(' ').slice(0, 900)); ce(...x); };
})();
