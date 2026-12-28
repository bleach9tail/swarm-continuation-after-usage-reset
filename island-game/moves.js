// Movements made by hand by an animator, from the free Mesh2Motion collection (CC0). makers/moves/clips.py turns them into moves.json.
// Every frame: the middle of the body (sway, height, forward), both ankles (x, y, z, toes turned, heel up) in leg lengths, then how hips, back, head, arms and elbows are turned.
const MV = { ok: false, c: {}, d: null, w: 34 }, mvA = new Float32Array(34), mvB = new Float32Array(34), mvQ = new THREE.Quaternion(), mvI = new THREE.Quaternion(), MVJ = ['hip', 'chest', 'head', 'al', 'ar', 'fl', 'fr'];
MV.load = async () => { const r = await fetch('moves.json'); if (!r.ok) throw Error('moves.json ' + r.status); const j = await r.json(), s = atob(j.data), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); MV.d = new Int16Array(u.buffer); MV.c = j.clips; MV.ok = true; };
// how everybody walks and runs
const MVW = { cheerful: ['walk-happy', 'run-female'], shy: ['walk-female', 'run-female'], silly: ['walk-happy', 'run-female'], smart: ['walk-formal', 'run-female'], sporty: ['walk', 'run-female'], dreamy: ['walk-relaxed', 'run-female'] };
const mvWay = p => p.age < 4 ? ['walk-happy', 'run-female'] : p.age > 64 ? ['walk-relaxed', 'run-female'] : MVW[p.pers] || MVW.cheerful;
function mvGet(n, u, o) { // u: 0..1 through a walk or a loop, or through a move that plays once
  const c = MV.c[n], d = MV.d, once = c.k === 'o', f = once ? clampN(u, 0, 1) * (c.n - 1) : (u - Math.floor(u)) * c.n, i = Math.min(c.n - 1, f | 0), j = once ? Math.min(c.n - 1, i + 1) : (i + 1) % c.n, k = f - i, a = (c.at + i) * 34, b = (c.at + j) * 34;
  for (let q = 0; q < 34; q++) o[q] = (d[a + q] + (d[b + q] - d[a + q]) * k) / 8000; return o;
}
// turns one joint toward the movement. w: how much of it, keep: how strong the movement itself is
const mvTurn = (ch, n, o, w, keep = 1) => { const i = 13 + MVJ.indexOf(n) * 3, x = o[i], y = o[i + 1], z = o[i + 2]; mvQ.set(x, y, z, Math.sqrt(Math.max(0, 1 - x * x - y * y - z * z))); if (keep < 1) mvQ.slerp(mvI.identity(), 1 - keep); ch.goal[n].slerp(mvQ, w); };
// l and r are the feet of this moment; sc: how long the steps are
function mvFeet(ch, o, l, r, w, sc) { const L = ch.rig.L, X = ch.rig.hipX; [[l, 3, -1], [r, 8, 1]].forEach(([f, i, s]) => { const t = [lerp(s * X * .8, (o[i] - o[0]) * L, .5), Math.max(0, o[i + 1]) * L, (o[i + 2] - o[2]) * L * sc, o[i + 3], o[i + 4]]; if (o[i + 1] > 1e-3 || t[4] > 0) t[1] = Math.max(t[1], ch.rig.foot * .5 * Math.sin(Math.max(0, t[4]))); for (let k = 0; k < 5; k++) f[k] = lerp(f[k], t[k], w); }); }
function mvArms(ch, o, w, out = .1) { if (ch.arms) return; for (const n of ['al', 'ar', 'fl', 'fr']) mvTurn(ch, n, o, w); for (const [n, s] of [['al', -1], ['ar', 1]]) { const up = mA.copy(DOWN).applyQuaternion(ch.goal[n]).y; mQ.setFromEuler(mEu.set(0, 0, s * -up * (up < 0 ? out : .6) * w)); ch.goal[n].premultiply(mQ); } }
// dancing
const mvPose = (ch, P, t) => P === 'dance' ? { clip: ['dance-simple', 'dance-charleston', 'dance-arm-pump'][Math.floor(t / 9 + ch.ph0) % 3], ct: t } : null;
const MVE = [['charl', 'Kick dance', 4.5, 'dance-charleston'], ['pumpd', 'Party dance', 3.92, 'dance-arm-pump'], ['hooray', 'Hooray!', 1.83, 'victory'], ['fistup', 'We did it!', 2.46, 'victory-fist-pump'], ['airgt', 'Air guitar', 3.96, 'guitar-playing'], ['singy', 'Sing', 3.96, 'singing'], ['flip', 'Backflip', 2.5, 'backflip'], ['moonw', 'Moonwalk', 3.84, 'moonwalk'], ['yesy', 'Yes!', 2.46, 'yes'], ['nono', 'No, no!', 3.71, 'reject'], ['huh', 'Huh?', 2.83, 'confused']];
