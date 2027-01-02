// The little sounds: coins, doors, steps, water, buttons. They are all in audio/fx.mp3; sfxmap.js says where each one starts.
const SFXV = .5; let SFXB = null, sfxGo = 0; const sfxAt = {};
const sfxLoad = () => { if (sfxGo || !ac) return; sfxGo = 1; get('fx').then(b => { SFXB = b; }).catch(() => { setTimeout(() => { sfxGo = 0; }, 20000); }); };
// n: which one, r: higher or lower, v: louder or softer, gap: never twice within this many seconds
function sfx(n, r = 1, v = 1, gap = .04) {
  if (quiet || !awake || !ac) return false; if (!SFXB) { sfxLoad(); return false; } const m = SFXM[n], t = ac.currentTime; if (!m || t - (sfxAt[n] ?? -9) < gap) return false; sfxAt[n] = t;
  try { const s = ac.createBufferSource(), g = ac.createGain(); s.buffer = SFXB; s.playbackRate.value = r; g.gain.value = v * SFXV; s.connect(g).connect(master); s.start(t, m[0] + lead(SFXB, SFXLEN, 44100), m[1] + .03); } catch { } return true;
}
// a sound with a simple beep to fall back on while the file is still loading
const sfxOr = (n, f, r, v) => { if (!sfx(n, r, v)) f(); };
// money in and money out, whoever changes it
{ let was = null, who = null; W.coinSnd = () => { if (who !== S) { who = S; was = S.coins; return; } if (S.coins > was) sfx('coin', 1, 1, .12); else if (S.coins < was) sfx('pay', 1, 1, .12); was = S.coins; }; }
// doors; shops have a little bell
{ const e0 = W.enter, l0 = W.leave; W.enter = b => { sfx('door'); if (b && isShop(b)) setTimeout(() => sfx('bell', 1, .8), 260); return e0(b); }; W.leave = () => { if (W.mode === 'in') sfx('door', .94); return l0(); }; }
document.addEventListener('click', e => { const el = e.target.closest?.('button, [data-a]'); if (el && !el.disabled) sfx('tap', 1, .9, .06); }, true);
// what is under her feet
const sfxGround = a => { if (W.mode === 'in') return 'wood'; const i = W.near; if (!i) return 'grass'; const x = a.x - i.x, z = a.z - i.z; if (a.y > hLocal(x, z) + .5) return 'wood'; if (!i.own && !i.d.far) { const q = unBend(x, z, i); if (Math.abs(x) < 82 && STREETS.some(s => Math.abs(q - s) < 4.4) || Math.abs(z) < 62 && AVES.some(s => Math.abs(x - s) < 4)) return 'stone'; } if (U.sn.value > .35) return 'snow'; return dE(x, z) > .84 || i.d.far === 'hawaii' ? 'sand' : 'grass'; };
{ let last = 0, air = 0, wet = 0, sw = 0; W.ticks.push(dt => {
  const a = W.pl; if (!SFXB) { if (awake) sfxLoad(); return; } if (!S || !a?.ch || W.over || W.fun?.on || W.drive || a.fly || W.ride || a.ice || a.seat) { air = 0; return; } const out = W.mode === 'out';
  if (out && a.swim) { if (!wet) { sfx('splash'); splashAt(a.x, a.y + .9, a.z, 22, .9); } wet = 1; if (a.speed > .8 && (sw += dt) > .62) { sw = 0; sfx('swim', .9 + Math.random() * .25); } return; } if (wet && !a.swim) { wet = 0; sfx('swim', 1.1); }
  if (out && a.jump) { air = 1; return; } if (air) { air = 0; sfx('land'); return; }
  const n = Math.floor((a.ch.ph || 0) * 2); if (n !== last) { last = n; if (a.speed > .8 && !a.pose) sfx(sfxGround(a) + (n & 1), .92 + Math.random() * .16, .6 + Math.min(.5, a.speed * .07), .12); }
}); }
// presents and treasure
{ const o = openBox; openBox = n => { const q = FN.l[n]; if (q && !q.open) sfx('chest'); return o(n); }; }
