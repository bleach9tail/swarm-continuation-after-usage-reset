// Hair. Every hairstyle is put together from pieces that are sculpted out of thick combed locks (makers/blend/hair.py writes them to hair.json).
// b: the back and sides, f: what frames the face, u: hair combed up to a tie, t: tails, buns and braids, c: curls
const HR = {
  short: 'b_messy f_messy', side: 'b_short f_side', spiky: 'b_short f_spiky', buzz: '', crop: 'b_short f_crop', fade: 'f_fade', mohawk: 'f_mohawk', sidecut: 'b_short f_cut', bald: '', scarf: '', tuft: 'f_tuft', curly: 'c_short', afro: 'c_afro', puffs: 'u_two t_puffs f_edge', locs: 'b_locs', curlylong: 'b_ring f_curtain',
  bob: 'b_bob f_full', blunt: 'b_blunt f_curtain', bangbob: 'b_blunt f_full', curlbob: 'b_bob f_side', invbob: 'b_inv f_curtain', invbang: 'b_inv f_full', sweepbob: 'b_flip f_side', sleekbob: 'b_sleek f_side', long: 'b_long f_long', wavy: 'b_wavy f_side', longbang: 'b_long f_full', halfup: 'b_wavy t_half f_wisps',
  ponytail: 'u_mid t_mid f_side', highpony: 'u_high t_high f_wisps', ponybang: 'u_high t_high f_full', sidepony: 'u_side t_side f_side', pigtails: 'u_two t_pigs f_curtain', pigbang: 'u_two t_pigs f_full', braids: 'u_two t_braids f_curtain', braid1: 'u_mid t_braid1 f_curtain', sidebraid: 'u_side t_sideb f_side', bubble: 'u_two t_bub f_wisps', crownbraid: 'u_mid t_crown f_wisps',
  bun: 'u_high t_bun f_wisps', bunbang: 'u_high t_bun f_full', updo: 'u_high t_updo f_side', spacebuns: 'u_space t_space f_wisps', spacebang: 'u_space t_space f_full'
};
for (const k in HR) HR[k] = HR[k].split(' ').filter(Boolean);
const SHAVED = new Set(['fade', 'mohawk']), UNDERHAT = { t_high: 't_low', u_high: 'u_low', t_mid: 't_low', u_mid: 'u_low', u_space: 'b_short', t_space: 0, t_bun: 't_lowbun', t_updo: 't_lowbun', t_half: 0, t_crown: 0, f_mohawk: 0, f_fade: 0, f_spiky: 'f_crop', f_quiff: 'f_side', t_puffs: 't_lowpuffs', c_afro: 'c_short' }; // what a hat does to it
const HJ = { d: null, async load() {
  const r = await fetch('hair.json'); if (!r.ok) throw Error('hair.json ' + r.status); const D = (await r.json()).parts;
  for (const k in D) { const p = D[k], s = atob(p.d), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); let o = 0; const n = p.n, take = (T, c) => { const a = new T(u.buffer, o, c); o += c * T.BYTES_PER_ELEMENT; return a; }; Object.assign(p, { P: take(Int16Array, n * 3), I: take(Uint16Array, p.i), N: take(Int8Array, n * 3), T: take(Int8Array, n * 3), S: take(Uint8Array, n), G: take(Uint8Array, n), K: take(Uint8Array, n), d: null }); }
  HJ.d = D;
} };
// Below the neck a body is reshaped after the hair is laid on it: this finds the height that ends up where we want it
function unfit(b) {
  const fit = shaper(b), v = V3(), a = b.a * fit.Z.head, top = fit.hair(V3(b.mid.x, b.mid.y, b.mid.z)), O = top.clone(), n = 64, L = [], lo = b.mid.y - 2.2 * b.sh; for (let i = 0; i <= n; i++) { const y = b.mid.y + (lo - b.mid.y) * i / n; fit.hair(v.set(b.mid.x + 1, y, b.mid.z)); const p = v.clone(); fit.hair(v.set(b.mid.x, y, b.mid.z)); L.push([v.y, y, p.x - v.x, v.x, v.z]); }
  return (x, y, z, o) => { const X = O.x + x * a, Y = O.y + y * a, Z = O.z + z * a; if (Y >= O.y) return o.set(b.mid.x + (X - O.x) / fit.Z.head, b.mid.y + (Y - O.y) / fit.Z.head, b.mid.z + (Z - O.z) / fit.Z.head); let i = 0; while (i < n - 1 && L[i + 1][0] > Y) i++; const p = L[i], q = L[i + 1], k = (Y - p[0]) / (q[0] - p[0]), s = lerp(p[2], q[2], k); return o.set(b.mid.x + (X - lerp(p[3], q[3], k)) / s, lerp(p[1], q[1], k), b.mid.z + (Z - lerp(p[4], q[4], k)) / s); };
}
const HROUND = [1, .93, .9, 2.24, 0, 0];
function hairP(b, L, press, T, name = L.hair) {
  const out = [], c = lin(L.hc), tip = L.hc2 && L.hc2 !== 'none' ? lin(L.hc2) : null, lum = c[0] * .3 + c[1] * .6 + c[2] * .1, to = unfit(b), v = V3(), a = b.a, m = b.mid, lo = b.O.neck.y + .01, seen = new Set();
  const hi = lum > .55 ? mixL(c, [1, .97, .86], .3) : lum < .05 ? c.map((x, i) => x * 1.3 + [.05, .042, .046][i]) : mixL(c, [1, .62, .38], .16 + .1 * lum).map(x => x + .03), low = c.map((x, i) => x * [.62, .5, .5][i]), tie = lin(L.tie || (L.c1 && L.c1 !== L.hc ? L.c1 : '#ff7fb5')), ties = [null, tie, mixL(tie, [1, 1, 1], .45)];
  for (let k of HR[name] || []) {
    if (press && k in UNDERHAT) k = UNDERHAT[k]; const h = k && HJ.d?.[k]; if (!h || seen.has(k)) continue; seen.add(k); const n = h.n, q = piece(n), tail = k[0] === 't'; q.hair = 1; q.D = new Float32Array(n * 4); q.off = tail;
    for (let i = 0; i < n; i++) {
      const j = i * 3, e = i * 4; let x = h.P[j] / 8000, y = h.P[j + 1] / 8000, z = h.P[j + 2] / 8000; const l = Math.hypot(x, y, z) || 1e-6, dx = x / l, dy = y / l, dz = z / l, R0 = headU(HROUND, dx, dy, dz), R1 = headU(b.hs, dx, dy, dz); let s = l < 1.6 ? R1 / R0 : 1;
      if (press && !tail) { const R = R1 * 1.05, w = sm3(-.05, .34, dy); if (l * s > R) s = lerp(s, R / l * (1 + (l * s / R - 1) * .05), w); }
      to(x * s, y * s, z * s, v);
      if (T) { const vv = vOf(b, v.y); if (vv < .74 && vv > .02) { const [, cz] = ring(b, vv, 0, T), X = v.x, Z = v.z - cz, d = Math.hypot(X, Z), R = ring(b, vv, Math.atan2(X, Z), T)[0] + (.012 + .03 * h.S[i] / 255) * b.sh, w = sm3(.74, .64, vv); if (d < R && d > 1e-4) { const g = 1 + (R / d - 1) * w; v.x = X * g; v.z = cz + Z * g; } } } // it lies on the clothes, never in them
      q.P[j] = v.x; q.P[j + 1] = v.y; q.P[j + 2] = v.z; q.N[j] = h.N[j] / 127; q.N[j + 1] = h.N[j + 1] / 127; q.N[j + 2] = h.N[j + 2] / 127; q.D[e] = h.T[j] / 127; q.D[e + 1] = h.T[j + 1] / 127; q.D[e + 2] = h.T[j + 2] / 127; q.D[e + 3] = 1;
      const S = h.S[i] / 170, K = ties[h.K[i]]; if (K) { const f = Math.min(1.1, .35 + S * .65); q.C.set([K[0] * f, K[1] * f, K[2] * f], j); } else { const base = tip ? mixL(c, tip, sm3(.45, .95, h.G[i] / 255)) : c, g = Math.max(0, Math.min(1, (S - .45) / .55)); for (let d = 0; d < 3; d++) { const dkk = tip ? base[d] * .55 : low[d]; let w = lerp(dkk, base[d], g); if (S > 1) w = lerp(w, tip ? Math.min(1, base[d] * 1.25 + .04) : hi[d], Math.min(1, (S - 1) * 2.2)); q.C[j + d] = w; } }
      q.A.set([v.x, v.y, v.z, K ? 3.1 : 29.1], e); const w = sm3(lo, lo - .16 * b.sh, v.y) * .92 * 255 | 0; q.S[e] = 9; q.S[e + 1] = 0; q.W[e] = 255 - w; q.W[e + 1] = w;
    }
    q.I = Array.from(h.I); out.push(q);
  } return out;
}
