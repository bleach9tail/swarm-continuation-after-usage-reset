// Faces and hands. A head is smooth and round, with soft cheeks and a tiny nose. Everybody has a face of their own (faceOf). The eyes, brows and mouth are drawn on it
// by a formula, so they stay crisp from any distance and can blink, look around, talk and smile. Hands are soft mittens with a thumb.
const HEADS = { round: [1, .93, .9, 2.24, .13, .05], oval: [.945, .97, .9, 2.18, .17, .03], heart: [1, .94, .9, 2.2, .3, .035], apple: [1.03, .9, .9, 2.26, .04, .085], square: [1, .92, .9, 2.5, .05, .04] }; // width, height, depth, how full, how much narrower at the chin, how round the cheeks
// Everything that makes one face different from the next. What nobody picked comes from who the person is, so it never changes by itself.
const FACEX = {
  fs: ['Face shape', { round: 'Round', oval: 'Oval', heart: 'Heart', apple: 'Apple cheeks', square: 'Wide' }],
  feye: ['Eye shape', { round: 'Round', tall: 'Tall', almond: 'Almond', big: 'Big', cat: 'Cat', puppy: 'Puppy', tiny: 'Small', cozy: 'Cozy' }],
  fgap: ['Between the eyes', { near: 'Close', mid: 'In the middle', far: 'Wide apart' }],
  fbrow: ['Eyebrows', { soft: 'Soft', flat: 'Straight', arch: 'Round', bold: 'Bold', thin: 'Thin', up: 'Swoosh', short: 'Short', shy: 'Shy' }],
  fnose: ['Nose', { button: 'Button', smile: 'Little curve', side: 'Little hook', rosy: 'Rosy' }],
  fmsz: ['Mouth size', { small: 'Small', mid: 'Medium', wide: 'Wide', smirk: 'Crooked' }],
  fchk: ['Cheeks', { soft: 'Soft pink', low: 'Low and wide', lines: 'Blush lines', dolly: 'Dolly dots' }],
  ffrek: ['Freckles', { none: 'None', few: 'A few', lots: 'Lots', cheeks: 'On the cheeks' }],
  fmark: ['Beauty mark', { none: 'None', eye: 'By the eye', mouth: 'By the mouth', cheek: 'On the cheek' }]
}, FACEK = Object.keys(FACEX), FACEV = Object.fromEntries(FACEK.map(k => [k, Object.keys(FACEX[k][1])]));
const FLIKE = { feye: 'round tall almond big cat puppy cozy round almond puppy tall cat tiny cozy', fgap: 'near mid far mid', fbrow: 'soft flat arch bold thin up short shy', fnose: 'button smile side rosy button smile', fmsz: 'small mid wide smirk mid', fchk: 'soft low lines dolly soft', ffrek: 'none none few none cheeks none none lots none', fmark: 'none none none eye none none mouth none none cheek none' };
for (const k in FLIKE) FLIKE[k] = FLIKE[k].split(' '); FLIKE.fs = FACEV.fs;
const FMOOD = { shy: ['shy', 'soft', 'thin'], sporty: ['bold', 'up', 'flat'], dreamy: ['arch', 'soft', 'thin', 'shy'], silly: ['short', 'up', 'arch'], smart: ['flat', 'thin', 'bold', 'soft'] }; // a mood of its own shows in the eyebrows
const dice = (h, i) => { let x = Math.imul(h ^ Math.imul(i + 1, 0x9E3779B1), 0x85EBCA6B); x ^= x >>> 15; x = Math.imul(x, 0xC2B2AE35); return (x ^ x >>> 13) >>> 0; };
function faceOf(p, L) { const h = hash('face' + p.id); FACEK.forEach((k, i) => { if (FACEV[k].includes(L[k])) return; const l = k === 'fbrow' && FMOOD[p.pers] || FLIKE[k]; L[k] = l[dice(h, i) % l.length]; }); L.fsz = .93 + dice(h, 20) % 100 / 100 * .15; L.fear = .85 + dice(h, 21) % 100 / 100 * .3; return L; }
const EARY = -.12;
// how far out the head is in a direction (a unit arrow), in half-head-widths
function headU(s, x, y, z) {
  const n = s[3], ay = Math.abs(y), dn = y < 0 ? ay * ay * (3 - 2 * ay) : 0, ax = Math.abs(x), q = (ax / s[0] / (1 - s[4] * dn)) ** n + (ay / (y > 0 ? s[1] : s[1] * .96)) ** n + (Math.abs(z) / (z > 0 ? s[2] : s[2] * 1.06)) ** n;
  return q ** (-1 / n) * (1 + s[5] * Math.exp((ax * .66 - y * .45 + z * .6 - 1) * 8));
}
const headR = (b, x, y, z) => headU(b.hs, x, y, z) * b.a;
// the spot of the face at u (sideways) and v (up), both in half-head-widths
const faceAt = (s, u, v) => { let z = .85; for (let i = 0; i < 9; i++) { const l = Math.hypot(u, v, z), R = headU(s, u / l, v / l, z / l); z = Math.sqrt(Math.max(.0004, R * R - u * u - v * v)); } return z; };
// how big the eyes are and how high they sit, by age
const EYEA = [[0, 1.08, -.17], [3, 1.06, -.15], [9, 1, -.12], [14, .94, -.09], [20, .87, -.07], [40, .84, -.06], [80, .8, -.06]];
const eyeAt = a => { let i = 0; while (i < 5 && a > EYEA[i + 1][0]) i++; const k = Math.min(1, (a - EYEA[i][0]) / (EYEA[i + 1][0] - EYEA[i][0])); return [1, 2].map(j => lerp(EYEA[i][j], EYEA[i + 1][j], k)); };
const EYEX = .4, MOUTHY = -.36;
// gives a body its round head and mitten hands
function toonBody(b, fs) {
  const s = b.hs = HEADS[fs] || HEADS.round, a = b.a = .59 * b.hh, m = b.mid, P = b.P, on = b.toon = new Uint8Array(FK.nb), nt = [], v = V3(), [es, ey] = b.eye = eyeAt(b.age);
  for (let i = 0; i < FK.nb; i++) if (FK.part[i] === 5) { const j = i * 3; v.set(P[j] - m.x, P[j + 1] - m.y, P[j + 2] - m.z); const l = v.length() || 1e-6; v.divideScalar(l); const R = headR(b, v.x, v.y, v.z); if (l < R * lerp(1.1, 1.45, sm3(.2, .5, v.z)) || v.y > -.5 || P[j + 1] > b.O.neck.y + .1 * a && Math.hypot(P[j], P[j + 2] - b.O.neck.z) > .52 * a) { P[j] = m.x + v.x * R; P[j + 1] = m.y + v.y * R; P[j + 2] = m.z + v.z * R; on[i] = 1; nt.push([i, headN(s, v.x, v.y, v.z)]); } }
  for (const q of ['l', 'r']) b.hand ||= {}, b.hand[q] = mitten(b, q, on, nt);
  b.fixN = N => { for (const [i, n] of nt) { N[i * 3] = n[0]; N[i * 3 + 1] = n[1]; N[i * 3 + 2] = n[2]; } return N; };
  const ez = faceAt(s, EYEX, ey) * a - b.er, ly = ey + MOUTHY; for (const [n, x] of [['eyl', -1], ['eyr', 1]]) b.O[n].set(m.x + x * EYEX * a, m.y + ey * a, m.z + ez);
  P.set([m.x, m.y + ly * a, m.z + faceAt(s, 0, ly) * a], FK.lipi * 3); b.lipY = m.y + (ly + .03) * a; b.H = m.y + headR(b, 0, 1, 0); b.lobe.set(m.x + 1.04 * s[0] * a, m.y + (EARY - .2) * a, m.z - .02 * a);
}
// which way the skin faces on the head
const headN = (s, x, y, z) => { const e = .02, p = (x, y, z) => { const l = Math.hypot(x, y, z), R = headU(s, x / l, y / l, z / l) / l; return [x * R, y * R, z * R]; }, t = Math.abs(y) < .9 ? [z, 0, -x] : [0, -z, y], l = Math.hypot(...t), tx = t[0] / l * e, ty = t[1] / l * e, tz = t[2] / l * e, ux = y * tz - z * ty, uy = z * tx - x * tz, uz = x * ty - y * tx, A = p(x + tx, y + ty, z + tz), B = p(x - tx, y - ty, z - tz), C = p(x + ux, y + uy, z + uz), D = p(x - ux, y - uy, z - uz), a = A.map((v, i) => v - B[i]), b = C.map((v, i) => v - D[i]), n = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], k = (n[0] * x + n[1] * y + n[2] * z < 0 ? -1 : 1) / (Math.hypot(...n) || 1); return n.map(v => v * k); };
// a soft round hand with a thumb, laid over the sculpted one
function mitten(b, S, on, nt) {
  const O = b.O, P = b.P, w = O['h' + S], d = w.clone().sub(O['f' + S]).normalize(), part = S === 'l' ? 1 : 2, L = [], v = V3(); for (let i = 0; i < FK.nb; i++) if (FK.part[i] === part && FK.T[i] > 1) L.push(i);
  const e1 = V3(0, 1, 0).cross(d).normalize(), e2 = d.clone().cross(e1); let xx = 0, xy = 0, yy = 0; for (const i of L) { v.set(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]).sub(w); const p = v.dot(e1), q = v.dot(e2); xx += p * p; xy += p * q; yy += q * q; }
  const t = .5 * Math.atan2(2 * xy, xx - yy), W = e1.clone().multiplyScalar(Math.cos(t)).addScaledVector(e2, Math.sin(t)).normalize(); let sk = 0; for (const i of L) if (FK.T[i] < 1.16) { const p = v.set(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]).sub(w).dot(W); sk += p * p * p; } if (sk < 0) W.negate(); const N = d.clone().cross(W), k = b.sh * lerp(1.2, 1, sm3(4, 20, b.age)), c = w.clone().addScaledVector(d, .046 * k), th = V3(.42, .9, .1).normalize();
  const R = (x, y, z) => { const r = ((Math.abs(x) / (x < 0 ? .052 : .064)) ** 2.2 + (Math.abs(y) / .046) ** 2.2 + (Math.abs(z) / .034) ** 2.2) ** (-1 / 2.2); return r * (1 + .62 * Math.exp((x * th.x + y * th.y + z * th.z - 1) * 15)) * k; };
  const put = (x, y, z, o) => { const l = Math.hypot(x, y, z), r = R(x / l, y / l, z / l) / l; return o.set(0, 0, 0).addScaledVector(d, x * r).addScaledVector(W, y * r).addScaledVector(N, z * r); }, A = V3(), B = V3(), C = V3(), D = V3();
  for (const i of L) { const j = i * 3; v.set(P[j], P[j + 1], P[j + 2]).sub(c); let x = v.dot(d), y = v.dot(W), z = v.dot(N); const l = Math.hypot(x, y, z) || 1e-6; x /= l; y /= l; z /= l; put(x, y, z, A); const u = sm3(1, 1.03, FK.T[i]); P[j] = lerp(P[j], c.x + A.x, u); P[j + 1] = lerp(P[j + 1], c.y + A.y, u); P[j + 2] = lerp(P[j + 2], c.z + A.z, u); if (u < .6) continue;
    const e = .03, tx = Math.abs(x) < .9 ? 0 : -y, ty = Math.abs(x) < .9 ? -z : x, tz = Math.abs(x) < .9 ? y : 0, tl = Math.hypot(tx, ty, tz) || 1, a1 = tx / tl * e, a2 = ty / tl * e, a3 = tz / tl * e, b1 = y * a3 - z * a2, b2 = z * a1 - x * a3, b3 = x * a2 - y * a1; put(x + a1, y + a2, z + a3, B).sub(put(x - a1, y - a2, z - a3, C)); put(x + b1, y + b2, z + b3, D).sub(put(x - b1, y - b2, z - b3, C)); const n = B.cross(D).normalize(); if (n.dot(A) < 0) n.negate(); nt.push([i, [n.x, n.y, n.z]]); }
  return c;
}
// the drawn head as a piece of a person: one smooth ball that knows where the face is, and two small ears
const rgb24 = c => Math.round(Math.min(1, c[0]) * 255) + Math.round(Math.min(1, c[1]) * 255) * 256 + Math.round(Math.min(1, c[2]) * 255) * 65536;
const EYEN = ['dot', 'bright', 'happy', 'sleepy', 'sparkle'], MOUTHN = ['smile', 'grin', 'small', 'cat', 'open'];
function headP(b, L, look) {
  const M = 46, W = 60, w1 = W + 1, s = b.hs, a = b.a, m = b.mid, n = w1 * (M + 1), q = piece(n), S = lin(L.skin), hc = lin(dk(L.hc, .12)), cap = look.cap, dark = skinAt(L) > 4, girl = b.girl || L.lash; q.fA = new Float32Array(n * 4); q.D = new Float32Array(n * 4); q.grid = [n, w1, M];
  const F = [lin(L.ec), lin(dk(L.hair === 'scarf' || L.hair === 'bald' ? '#5a3a26' : L.hc, .22)), L.lipc && L.lipc !== 'none' ? lin(L.lipc) : null, lin(L.shadow && L.shadow !== 'none' ? L.shadow : mix(L.skin, dark ? '#2a1010' : '#a85a50', .3))], fa = [rgb24(F[0]), rgb24(F[1]), F[2] ? rgb24(F[2]) : -1, rgb24(F[3])], [es, ey] = b.eye, old = sm3(52, 72, b.age), bits = Math.max(0, EYEN.indexOf(L.eye)) + 8 * Math.max(0, MOUTHN.indexOf(L.mouth)) + 64 * (girl ? 1 : 0) + 128 * Math.round(old * 3) + 512 * FACEV.feye.indexOf(L.feye) + 4096 * FACEV.fbrow.indexOf(L.fbrow), more = FACEV.fnose.indexOf(L.fnose) + 4 * FACEV.ffrek.indexOf(L.ffrek) + 16 * FACEV.fmark.indexOf(L.fmark) + 64 * FACEV.fchk.indexOf(L.fchk) + 256 * FACEV.fmsz.indexOf(L.fmsz) + 1024 * FACEV.fgap.indexOf(L.fgap), nz = { button: .062, smile: .044, side: .056, rosy: .072 }[L.fnose] || .058;
  for (let r = 0; r <= M; r++) { const th = r / M * PI, sy = Math.max(1e-4, Math.sin(th)), y = Math.cos(th); for (let c = 0; c <= W; c++) { const t = c / W, az = PI * 2 * t - .5 * Math.sin(PI * 2 * t), x = Math.sin(az) * sy, z = Math.cos(az) * sy, i = r * w1 + c, k = headU(s, x, y, z), dn = Math.hypot(x, y - ey + .2, z - .95), nose = z > 0 ? nz * Math.exp(-dn * dn / .0085) : 0; let X = x * k, Y = y * k, Z = z * (k + nose), C = S; const N = headN(s, x, y, z); if (nose > .002) { const g = nose / .0085 * 2; N[0] += x * g * .8; N[1] += (y - ey + .2) * g * .8; const l = Math.hypot(...N); for (let e = 0; e < 3; e++) N[e] /= l; }
    if (cap) { let w; if (look.over) { w = look.over(x, y, z); const d = 1 - .07 * sm3(.5, 1, w); X *= d; Y *= d; Z *= d; w = sm3(.45, .95, w); } else { const p = Math.abs(Math.atan2(x, z)) / PI, line = p < .5 ? lerp(.62, .2, sm3(.14, .5, p)) : lerp(.2, -.6, sm3(.5, .82, p)); w = sm3(line - .05, line + .05, Y); } if (w) C = mixL(C, hc, w * cap); }
    q.P.set([m.x + X * a, m.y + Y * a, m.z + Z * a], i * 3); q.N.set(N, i * 3); q.C.set(C, i * 3); q.A.set([X, z > 0 ? Y : 2, 0, 10.04], i * 4); q.D.set([bits, es * L.fsz, ey, -more], i * 4); q.fA.set(fa, i * 4); q.S[i * 4] = 9; q.W[i * 4] = 255; if (r && c) q.I.push(i - w1 - 1, i - 1, i, i - w1 - 1, i, i - w1); } }
  return q;
}
function earP(b, L) {
  const M = 9, W = 14, w1 = W + 1, n = w1 * (M + 1) * 2, q = piece(n), a = b.a, m = b.mid, elf = L.ears === 'elf', S = lin(L.skin), inn = lin(mix(L.skin, '#e0484a', skinAt(L) > 4 ? .2 : .26)), sx = b.hs[0], ek = L.fear || 1; let v = 0; q.fine = new Uint8Array(n).fill(1);
  for (const s of [-1, 1]) { const v0 = v; for (let r = 0; r <= M; r++) for (let c = 0; c <= W; c++, v++) { const th = r / M * PI, az = c / W * PI * 2, x = Math.sin(th) * Math.sin(az), y = Math.cos(th), z = Math.sin(th) * Math.cos(az), up = elf ? Math.max(0, y) ** 1.6 : 0, dish = x > 0 ? sm3(.72, .3, Math.hypot(y, z * 1.05)) : 0; q.P.set([m.x + s * (sx * .985 + x * .085 * (1 - dish * .75) + (y > 0 ? .03 : -.02) * Math.abs(y) + up * .3) * a, m.y + (EARY + y * .2 * ek + up * .24) * a, m.z + (-.05 + z * .125 * ek * (1 - up * .75) - up * .14) * a], v * 3); const l = Math.hypot(x / .085, y / .2, z / .125); q.N.set([s * x / .085 / l, y / .2 / l, z / .125 / l], v * 3); q.C.set(mixL(S, inn, dish * .8), v * 3); q.A.set([0, 0, 0, 9.04], v * 4); q.S[v * 4] = 9; q.W[v * 4] = 255; if (r && c) { const i = v; s > 0 ? q.I.push(i - w1 - 1, i - 1, i, i - w1 - 1, i, i - w1) : q.I.push(i - w1 - 1, i, i - 1, i - w1 - 1, i - w1, i); } } }
  return q;
}
// a head scarf: smooth cloth all around, open for the face, with a soft rolled edge
function scarfP(b, L) {
  const M = 22, W = 48, w1 = W + 1, n = w1 * (M + 1), q = piece(n), c1 = lin(L.hc), c2 = lin(dk(L.hc, .1)), a = b.a, m = b.mid, s = b.hs, C = V3(0, -.06, 1).normalize(), U = V3(0, 1, 0).addScaledVector(C, -C.y).normalize(), R = V3(1, 0, 0), v = V3(), e = V3(); q.grid = [n, w1, M];
  const at = (r, c, o) => { const g = c / W * PI * 2, k = Math.max(0, r - 3) / (M - 3), f0 = .87 + .05 * Math.cos(g), f = r < 3 ? f0 + [-.02, -.05, -.015][r] : f0 + (PI - f0) * k, out = r < 3 ? [.985, 1.035, 1.075][r] : 1.085 + .03 * Math.sin(k * PI); v.copy(C).multiplyScalar(Math.cos(f)).addScaledVector(U, Math.sin(f) * Math.cos(g)).addScaledVector(R, Math.sin(f) * Math.sin(g)); const l = headU(s, v.x, v.y, v.z) * out * (1 + .025 * Math.sin(k * 26 + Math.cos(g) * 2) * k * (1 - k) * 2); return o.copy(v).multiplyScalar(l * a).add(m); };
  for (let r = 0; r <= M; r++) for (let c = 0; c <= W; c++) { const i = r * w1 + c; at(r, c, e); q.P.set([e.x, e.y, e.z], i * 3); q.C.set(r < 3 ? c2 : c1, i * 3); q.A.set([c / W * 1.2 * b.sh, r / M * .8 * b.sh, 0, 3.2], i * 4); q.S[i * 4] = 9; q.W[i * 4] = 255; if (r && c) q.I.push(i - w1 - 1, i, i - 1, i - w1 - 1, i - w1, i); }
  const N = normals(q.P, q.I, n); for (let r = 0; r <= M; r++) for (let d = 0; d < 3; d++) { const x = (r * w1) * 3 + d, y = (r * w1 + W) * 3 + d; N[x] = N[y] = (N[x] + N[y]) / 2; } q.N.set(N); return q;
}
// ---------- the drawing itself. p: where on the face, W: how wide one dot of the screen is there ----------
const FACEGL = `// eyes: width, height, tilt, how open on top. brows: arch, thickness, tilt, length
const vec4 ESH[8]=vec4[8](vec4(1.,1.,0.,1.),vec4(.86,1.12,0.,1.),vec4(1.17,.86,.12,.84),vec4(1.12,1.1,0.,1.),vec4(1.1,.93,.25,.9),vec4(1.06,.98,-.2,.95),vec4(.84,.84,0.,1.),vec4(1.1,1.,.03,.58));
const vec4 BSH[8]=vec4[8](vec4(.04,1.,-.012,1.),vec4(.01,1.2,.0,1.05),vec4(.07,.9,-.01,1.),vec4(.032,1.7,.006,1.08),vec4(.05,.62,-.012,1.05),vec4(.042,1.05,.022,1.05),vec4(.02,1.55,-.004,.62),vec4(.032,.95,-.05,.95));
const vec2 FRK[8]=vec2[8](vec2(.29,.0),vec2(.385,-.045),vec2(.46,.015),vec2(.55,-.05),vec2(.11,.02),vec2(.62,.02),vec2(.33,-.1),vec2(.5,-.115));
flat varying vec4 fA_;varying vec4 vM;varying float vM2;
vec3 un3(float v){float b=floor(v/65536.),g=floor((v-b*65536.)/256.);return vec3(v-b*65536.-g*256.,g,b)/255.;}
float fe(float d,float w){return clamp(.5-d/w,0.,1.);}
float seg(vec2 p,vec2 a,vec2 b){vec2 q=p-a,d=b-a;return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.));}
// how far a point is above a bowl or a hill: y=h*sqrt(1-x*x), r: its size
float bow(vec2 n,float h,vec2 r){float s=h<0.?-1.:1.,H=max(abs(h),.05),y=n.y*s,ax=abs(n.x),d;if(y>0.){float f=length(vec2(n.x,y/H));d=(f-1.)*f/max(length(vec2(n.x/r.x,y/(H*H*r.y))),1e-4);if(f<1.)d=max(d,-min(r.x,H*r.y));}else d=(ax<1.?-1.:1.)*length(vec2((ax-1.)*r.x,y*r.y));return ax>1.?abs(d):d*s;}
void face(inout vec3 c,vec2 p,float W){if(p.y>.7||abs(p.x)>.98)return;int B=int(vD.x+.5),M=int(.5-vD.w),et=B&7,mt=(B>>3)&7,gl=(B>>6)&1,nt=M&3,fr=(M>>2)&3,mk=(M>>4)&3,ck=(M>>6)&3,ms=(M>>8)&3;float old=float((B>>7)&3)/3.,EX=.4+.028*float(((M>>10)&3)-1);vec4 SH=ESH[(B>>9)&7],BR=BSH[(B>>12)&7];float es=vD.y,ey=vD.z;vec3 sk=c,ec=un3(fA_.x),bc=un3(fA_.y),lid=un3(fA_.w);float lum=dot(sk,vec3(.3,.6,.1)),dk=smoothstep(.45,.2,lum);
float bl=clamp(vM.x,0.,1.),op=clamp(vM.y,0.,1.),sm=vM.z;vec2 q=vec2(abs(p.x),p.y);vec3 ink=mix(vec3(.02,.01,.02),bc*.12,.3);bc*=mix(.42,1.,dk);
// rosy cheeks and nose
vec3 ro=mix(sk*vec3(1.04,.7,.7)+vec3(.05,.0,.02),sk*vec3(1.3,.8,.78)+vec3(.05,.0,.012),dk);{vec2 cq=q-vec2(EX+.2,ey-.25);float b0=ck==0?.75*smoothstep(1.,.1,length(cq/vec2(.23,.16))):ck==1?.72*smoothstep(1.,.15,length((cq+vec2(.02,.04))/vec2(.3,.115))):ck==2?.5*smoothstep(1.,.1,length(cq/vec2(.22,.14))):.85*smoothstep(1.,.55,length(cq/vec2(.135,.115)));c=mix(c,ro,b0);
if(ck==2){vec2 u=vec2(cq.x-cq.y*.45,cq.y);float d=9.;for(int i=-1;i<2;i++)d=min(d,length(vec2(u.x-float(i)*.055,max(abs(u.y)-.028,0.)))-.0085);c=mix(c,mix(sk*vec3(.86,.4,.4),vec3(.75,.16,.18),.35),.75*fe(d,W));}}
// freckles and a beauty mark
if(fr>0){vec2 f0=vec2(q.x,p.y-ey+.245);float s1=p.x<0.?-1.:1.,d=9.;for(int i=0;i<8;i++){if(fr==1&&i>4)break;if(fr==3&&i>5)break;vec2 f=FRK[i];if(fr==3)f.x+=.1;f+=vec2(.014,-.011)*s1*float((i&1)*2-1);d=min(d,length(f0-f)-.0105-.0035*float(i%3));if(fr==2)d=min(d,length(f0-f.yx*vec2(-1.6,.5)-vec2(.42,-.09))-.0095);}c=mix(c,sk*mix(vec3(.66,.42,.34),vec3(.42,.34,.32),dk),.72*fe(d,W));}
if(mk>0){vec2 m=mk==1?vec2(-EX-.12,ey-.27):mk==2?vec2(.2,ey-.275):vec2(EX+.16,ey-.3);c=mix(c,sk*vec3(.2,.13,.12),.95*fe(length(p-m)-.0165,W));}
float ns=length((p-vec2(0.,ey-.21))/vec2(.085,.065));c=mix(c,ro,(nt==3?.85:.3)*smoothstep(1.25,.2,ns));if(nt==1||nt==2){vec2 u=p-vec2(0.,ey-(nt==1?.205:.2));float d=nt==1?abs(length(u/vec2(.052,.04))-1.)*.042+step(-.008,u.y)*9.:abs(length((u-vec2(.004,.012))/vec2(.042,.055))-1.)*.045+step(u.x*.8+.012,u.y)*9.;c=mix(c,mix(sk*vec3(.62,.36,.34),sk*vec3(.4,.3,.3),dk),.8*fe(d-.0095,W));}c+=(sk*.2+.05)*smoothstep(.4,.0,length((p-vec2(.0,ey-.175))/vec2(.07,.05)));
// eyes
vec2 r=vec2(.17,.228)*SH.xy*es*(et==0?.74:1.),e=vec2(q.x-EX,p.y-ey);{float a=SH.z,C=cos(a),S=sin(a);e=vec2(C*e.x+S*e.y,C*e.y-S*e.x);}float sx=p.x<0.?-1.:1.;vec2 n=e/r;
float ch=clamp((sm-1.05)*1.1,0.,.3)+(et==2?.24:0.),hT=mix(SH.w,-.62,bl),hB=mix(-1.,.55,ch);hB=mix(hB,-.62,bl);
float dT=bow(n,hT,r),dB=-bow(n,hB,r),in_=fe(max(dT,dB),W)*step(abs(n.x),1.);
c=mix(c,lid,.5*fe(bow(n*vec2(.93,.86),1.,r),W*3.)*step(-.1,n.y+bl)*(fA_.w>0.?1.:0.)*max(bl,.55)*(1.-in_));
if(in_>0.){vec2 g=vec2(vM.w*sx,-vM2)*.32;vec2 h=vec2(p.x-sx*EX,p.y-ey)/r,k=(n-g)/vec2(.8/max(SH.x,1.)*(et==2?.94:1.),.9/max(SH.y,.9)*.95);float f=length(k),ir=smoothstep(1.02,.96,f);vec3 w=vec3(.96,.955,.95)*mix(1.,.72,smoothstep(.2,1.,n.y));vec3 i=mix(ec*2.1+vec3(.07,.05,.04),ec*.5,smoothstep(-.8,.6,k.y));i+=(ec*.8+.12)*smoothstep(.62,.0,length((k-vec2(0.,-.55))/vec2(.85,.55)))*.6;i=mix(i,ec*.08,smoothstep(.72,.9,f));i=mix(i,vec3(.006,.003,.008),1.-smoothstep(.47,.55,length((k-vec2(0.,.06))*vec2(1.05,.92))));
if(et==0){i=mix(vec3(.05,.03,.04),ec*.5,.35*smoothstep(.2,-1.,k.y));ir=1.;}w=mix(w,i,ir);
float hl=smoothstep(1.06,.92,length((h-vec2(-.26,.36-.75*(1.-SH.w)))/vec2(.3,.27)))+.85*smoothstep(1.1,.85,length((h-vec2(.3,-.4))/vec2(.15,.14)));if(et==4){hl+=.9*smoothstep(1.1,.85,length((h-vec2(.36,.28))/vec2(.12,.12)))+.7*smoothstep(1.1,.8,length((h-vec2(-.34,-.34))/vec2(.09,.09)));vec2 u=abs(h-vec2(.02,-.5));hl+=.6*smoothstep(.1,.02,u.x*u.y*18.+max(u.x,u.y)*.35);}
w=mix(w,vec3(1.),clamp(hl,0.,1.)*.96);c=mix(c,w,in_);gRo=mix(.55,.16,in_);gEm=vec3(1.)*clamp(hl,0.,1.)*in_*.28;}
// the lash line, lashes and the soft line under the eye
float lw=(.028+.017*smoothstep(-1.,1.,n.x))*mix(.8,1.,es)*(gl==1?1.15:.9);float L=abs(dT)-lw*(abs(n.x)>1.?.7:1.);if(gl==1){for(int i=0;i<3;i++){float a=.22+float(i)*.36,b=a*.8+.12;vec2 A=vec2(cos(a)*r.x,sin(a)*r.y*hT),D=vec2(cos(b),sin(b)*mix(1.,-.8,bl))*(.075-.012*float(i))*es;L=min(L,seg(e,A,A+D)-.0085*es-.004*clamp(1.-dot(e-A,D)/dot(D,D),0.,1.));}}
c=mix(c,ink,fe(L,W));if(SH.w<.97)c=mix(c,sk*vec3(.62,.44,.42),.6*fe(abs(dT-.05*es)-.006,W)*step(abs(n.x),.86)*(1.-bl));c=mix(c,ink,.6*fe(abs(dB)-.008,W)*step(abs(n.x),.96)*(1.-bl));
// brows
float bx=(q.x-EX-.01)/(.135*BR.w*mix(1.,.9,es)),by=ey+.228*es*mix(1.,SH.y,.6)+.1+.03*op+.012*sm-.03*old,yb=by+BR.x*(1.-bx*bx)+BR.z*bx,th=(gl==1?.02:.026)*BR.y*(1.-.3*bx*bx);float db=abs(bx)<1.?abs(p.y-yb)/sqrt(1.+pow(.08*bx/.13+.09,2.))-th:length(vec2((abs(bx)-1.)*.13,p.y-by-BR.z*sign(bx)))-th*.7;c=mix(c,bc,.92*fe(db,W));
// mouth
float my=ey+${MOUTHY},w=((mt==2?.082:mt==1?.145:.125)+.024*sm)*(ms==0?.82:ms==2?1.25:1.),k=(mt==2?.046:.056)*sm*(1.-.35*op),H=op*(mt==2?.11:.17),mx=(p.x-(ms==3?.022:0.))/w;vec3 ln=mix(mix(sk*vec3(.42,.2,.22),vec3(.4,.1,.12),.45),mix(vec3(.13,.025,.03),vec3(.3,.055,.07),smoothstep(.085,.03,lum)),dk);float lt=mix(.02,.021,dk);if(fA_.z>=0.){ln=un3(fA_.z);lt=.021;}
float yU=my+k*(mx*mx-.5)+(ms==3?.024*mx:0.),sl=2.*k*mx/w;if(mt==3){float a=(abs(p.x)-w*.5)/(w*.5);yU=my+.012-.05*sqrt(max(0.,1.-a*a));sl=1.2*a;}
float dU=abs(mx)<1.?abs(p.y-yU)/sqrt(1.+sl*sl):length(vec2((abs(mx)-1.)*w,p.y-my-k*.5-(ms==3?.024*sign(mx):0.)));
if(H>.012&&abs(mx)<1.05){float s=sqrt(max(0.,1.-mx*mx)),yL=yU-H*s,dL=max(p.y-yU,yL-p.y);float g=(yL-p.y)/sqrt(1.+pow(H*mx/max(s,.2)/w,2.));float ins=fe(max(p.y-yU,g),W)*step(abs(mx),1.);vec3 m=vec3(.36,.06,.09);m=mix(m,vec3(.93,.45,.47),fe((length((p-vec2(0.,my-k*.5-H*1.02))/vec2(w*.72,H*.52))-1.)*H*.5,W));if(mt!=2)m=mix(m,vec3(.97,.96,.94),fe(yU-p.y-(mt==1?.45:.24)*H,W));c=mix(c,m,ins);if(abs(mx)<1.)dU=min(dU,abs(g)+.002);}
c=mix(c,ln,fe(dU-lt,W));c=mix(c,sk*.8,.3*fe(length((p-vec2(0.,my-k*.5-H-.075))/vec2(.055,.012))*.012-.012,W*2.)*(1.-op));
// kind lines on grandparents
if(old>.1){float o=min(seg(e,vec2(r.x+.05,.03),vec2(r.x+.115,.06)),seg(e,vec2(r.x+.05,-.02),vec2(r.x+.115,-.03)));o=min(o,abs(length((q-vec2(.1,my+.03))/vec2(.15,.17))-1.)*.15+step(q.x,.17)+step(p.y,my-.03)+step(my+.13,p.y));o=min(o,bow(vec2(n.x,(e.y+r.y*.3)/r.y),-1.,r)*step(abs(n.x),.8)+step(.8,abs(n.x))+max(0.,-1.));c=mix(c,sk*vec3(.72,.58,.55),old*.5*fe(abs(o)-.005,W*1.5));}
}
`;
