// The swings in the park: two real swings that move. You can push yourself up to the sky, and children on the island use them too.
const SWL = 2.6, swingB = c => b => { [-.35, .35].forEach(q => { b.cyl(q, -SWL, 0, .025, .025, SWL, '#fff', 5); b.ball(q, 0, 0, .05, '#e3e8f2'); }); b.box(0, -SWL - .1, 0, .9, .13, .45, c, .05); };
T3.swingg = swingB('#4cc46a'); T3.swingy = swingB('#ffd23f');
const parkSwings = g => { g.sw = ['swingg', 'swingy'].map((k, n) => { const s = mk(nat(k)); s.position.set(n ? 4.1 : 2.3, 3.5, -2); s.w = 0; s.a = null; g.add(s); return s; }); return g; };
// puts somebody on a swing that hangs at this angle
function onSwing(a, s, g, i) { const t = s.w; s.rotation.x = -t; a.x = i.x + g.position.x + s.position.x; a.lift = .3; a.y = g.position.y + s.position.y - Math.cos(t) * SWL - .33; a.z = i.z + g.position.z + s.position.z + Math.sin(t) * SWL; a.face = 0; a.faceTo = null; a.speed = 0; a.vy = 0; a.tip = -t; s.lx = a.x; s.lz = a.z; }
function offSwing(s, moved) { const a = s.a; s.a = null; onSw.delete(s); if (!a) return; a.seat = 0; a.tip = 0; if (moved) return; a.pose = ''; a.lift = 0; a.busy = false; a.wait = 1; a.z = s.lz - Math.sin(s.w) * SWL + 2.1; a.y = W.height(a.x, a.z); }
function sitSwing(a, s) { a.path = a.arrive = a.task = null; a.pose = 'sit'; a.seat = 1; a.busy = true; a.greet = 0; a.sk = 0; a.inside = 0; a.p.pos = null; a.put(OUT); s.a = a; s.lx = null; s.left = 14 + Math.random() * 14; s.t = 0; onSw.add(s); }
const onSw = new Set(); // swings with somebody on them
const freeSwing = k => W.near?.meshes['b' + W.near.d.plots[k]?.id]?.sw?.find(s => !s.a);
W.ticks.push((dt, h) => {
  if (W.mode !== 'out') { if (onSw.size) for (const s of onSw) offSwing(s, true); return; } if (!W.near || W.near.d.far) return; const i = W.near;
  for (let k = 0; k < NP; k++) { const b = i.d.plots[k]; if (b?.t !== 'park') continue; const g = i.meshes['b' + b.id]; if (!g?.sw) continue; for (const s of g.sw) {
    if (s.me) continue; const a = s.a; s.t = (s.t || 0) + dt; const to = a ? .62 : .05 * U.wind.value; s.am = lerp(s.am || 0, to, Math.min(1, dt * .8)); s.w = Math.sin(s.t * 2.05 + s.position.x) * s.am; s.rotation.x = -s.w; if (!a) continue;
    const moved = a.where !== OUT || s.lx != null && (Math.abs(a.x - s.lx) > .02 || Math.abs(a.z - s.lz) > .02); if (moved || a.follow || a.pose !== 'sit') { offSwing(s, moved); continue; }
    if ((s.left -= dt) < 0 && Math.abs(s.w) < .1 && !a.hold) { offSwing(s); continue; } onSwing(a, s, g, i); if (Math.random() < dt * .05) a.say(pick(['laugh', 'wow']));
  } }
});
// a ride of your own: tap Push while you swing forward to go higher
function swingRide(id) {
  if (W.fun?.on) return; const i = W.isl.find(q => q.d.plots.some(b => b?.id === id)), g = i?.meshes['b' + id]; if (!g?.sw) return; outNow(); g.sw.forEach(s => offSwing(s)); const m = W.pl, [s, s2] = [g.sw[1], g.sw[0]], pal = crewAg(S.follow)[1] || myFam(1).map(p => W.npc.get(p.id)).find(Boolean), cam0 = [W.dist, W.pitch, W.yaw];
  sitSwing(m, s); s.me = 1; if (pal) { sitSwing(pal, s2); s2.me = 1; } let v = .9, top = 0, step = 0; s.w = -.25; s2.w = .1; const G = 5.2, HI = [.5, .75, 1], WORD = ['Higher!', 'So high!', 'You touched the sky!'], mid = V3(i.x + g.position.x + 3.2, g.position.y + .55, i.z + g.position.z - 1.6), F = W.fun = { on: 1, k: 'swing', t: 0, lab: 'Push!', at: mid }; chip(); W.dist = 8.5; W.pitch = .1; W.yaw = .75; W.snap = true; draw(); toast('Tap Push while you swing forward. Walk away to hop off.');
  F.hop = () => { if (F.t < .3 || F.no > F.t) return; F.no = F.t + .45; const good = v > .2 && s.w > -.75; v += good ? .62 : .12; F.leg = .5; sweep(300 + top * 260, 620 + top * 420, .22, .06); if (good) for (let n = 0; n < 5; n++) puff(m.x, m.y + .2, m.z, { c: pick(REWC), s: .6, l: .8, v: 1.6, vy: 1.2 }); };
  F.quit = F.stop = () => { if (W.fun !== F) return; W.fun = null; for (const q of [s, s2]) { q.me = 0; if (q.a) offSwing(q); q.am = .25; } [W.dist, W.pitch, W.yaw] = cam0; W.snap = true; me().joy = clamp(me().joy + 15, 0, 100); if (pal) bump(me(), pal.p, 4); chip(); save(); draw(); if (step > 2 && S.done.swing !== S.day) { S.done.swing = S.day; S.coins += 20; coins(); save(); toast('You touched the sky! You got 20 coins.'); } };
  F.me = (q, dt) => {
    F.t += dt; const J = W.joy; if (F.t > 1 && (J && Math.hypot(J.x, J.y) > .45 || W.keys.u || W.keys.d || W.keys.l || W.keys.r) || F.t > 75) return F.stop(); if (s.a !== q) return F.stop();
    const o = v; v -= Math.sin(s.w) * G * dt; v *= 1 - dt * (Math.abs(s.w) > 1 ? 1.2 : .1); if (Math.abs(s.w) < .3 && Math.abs(v) < .75) v += Math.sign(v || 1) * dt * .5; s.w = clamp(s.w + v * dt, -1.25, 1.25); onSwing(q, s, g, i); q.pose = 'sit'; if (o > 0 && v <= 0) { top = s.w; while (step < 3 && top > HI[step]) { toast(WORD[step]); tune(...[[523, 659], [659, 784, 988], [784, 988, 1175, 1568]][step]); q.say(pick(['wow', 'laugh', 'fly']), null, 1); for (let n = 0; n < 12 + step * 12; n++) puff(q.x, q.y + 1.4, q.z, { c: pick(REWC), s: .9, l: 1.4, v: 3, vy: 2.4, g: 4 }); step++; } if (step === 3 && top > .95 && Math.random() < .4) burst(q.x, q.y + 1.6, q.z, 8, { v: 3 }); }
    if (pal && s2.a === pal) { s2.w = Math.sin(F.t * 2.05 + 1) * Math.min(.75, .2 + F.t * .05); onSwing(pal, s2, g, i); if (Math.random() < dt * .04) pal.say(pick(['laugh', 'wow'])); }
  };
  (pal || m).say('laugh', null, 1);
}
