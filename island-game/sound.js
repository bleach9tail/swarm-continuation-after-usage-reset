// Music, voices and sound effects. Nothing plays until the first tap, as browsers require.
// master carries the little effects through a filter that takes the sharp edge off; music and voices go through clean.
let ac, quiet = false, master, clean, outG, musicG, voiceG, musicOn = true;
function audio() {
  if (ac) return ac; try { ac = new (window.AudioContext || webkitAudioContext)(); outG = ac.createDynamicsCompressor(); outG.threshold.value = -8; outG.knee.value = 6; outG.ratio.value = 10; outG.attack.value = .004; outG.release.value = .18; outG.connect(ac.destination); master = ac.createGain(); /* everything meets in outG, which keeps loud moments from crackling */ const so = ac.createBiquadFilter(); so.type = 'highshelf'; so.frequency.value = 4200; so.gain.value = -6; master.connect(so).connect(outG); clean = ac.createGain(); clean.connect(outG); musicG = ac.createGain(); musicG.gain.value = MUSIC; musicG.connect(clean); voiceG = ac.createGain(); voiceG.gain.value = VOL[vxMode]; { // voices: less hiss, more warmth, and no line that suddenly jumps out
    const hi = ac.createBiquadFilter(), lo = ac.createBiquadFilter(), ev = ac.createDynamicsCompressor(); hi.type = 'highshelf'; hi.frequency.value = 3600; hi.gain.value = -5; lo.type = 'lowshelf'; lo.frequency.value = 240; lo.gain.value = 2.5; ev.threshold.value = -26; ev.knee.value = 18; ev.ratio.value = 3; ev.attack.value = .008; ev.release.value = .2; voiceG.connect(hi).connect(lo).connect(ev).connect(clean); }
  setQuiet(quiet); } catch { ac = null; } return ac;
}
const MUSIC = .56, VOL = [0, .34, .68]; // how loud: music, then voices off, quiet and normal
let vxMode = 2; try { const m = localStorage.getItem('sfi_voice'); if (m === '0' || m === '1') vxMode = +m; } catch { }
let awake = false; const wake = () => { if (!audio()) return; if (ac.state !== 'running') ac.resume().catch(() => { }); if (!awake) { awake = true; if (SPK.id) SPK.open(); const s = song; song = null; music(s || 'day'); } };
for (const e of ['pointerdown', 'keydown']) addEventListener(e, wake, true);
document.addEventListener('visibilitychange', () => { if (ac) document.hidden ? ac.suspend().catch(() => { }) : ac.resume().catch(() => { }); });
const setQuiet = q => { quiet = q; if (master) { master.gain.value = q ? 0 : 1.7; clean.gain.value = q ? 0 : 1; } };
// The sound looks after itself: it wakes up again when the computer put it to sleep, or when a TV or headphones are plugged in or out.
const SPK = { id: '', t: 0, still: 0, async use(id) { this.id = id; try { localStorage.setItem('sfi_spk', id); } catch { } return this.open(); }, async open() { if (!ac?.setSinkId) return false; try { await ac.setSinkId({ type: 'none' }); await ac.setSinkId(this.id); await ac.resume(); return true; } catch { if (!this.id) return false; this.id = ''; try { await ac.setSinkId(''); await ac.resume(); } catch { } return false; } }, async list() { try { return (await navigator.mediaDevices.enumerateDevices()).filter(d => d.kind === 'audiooutput' && d.label && d.deviceId !== 'communications'); } catch { return []; } } }; try { SPK.id = localStorage.getItem('sfi_spk') || ''; } catch { }
setInterval(() => { if (!awake || !ac || document.hidden) return; if (ac.state !== 'running') { ac.resume().catch(() => { }); return; } const s = ac.currentTime; if (s === SPK.t) { if (++SPK.still > 1) { SPK.still = 0; SPK.open(); } } else SPK.still = 0; SPK.t = s; if (!playingSong && song && !SPK.w) { const n = song; SPK.w = 1; setTimeout(() => { SPK.w = 0; if (song === n && !playingSong) { song = null; songs.delete(n); music(n); } }, 6000); } }, 2000);
try { navigator.mediaDevices.addEventListener('devicechange', () => { clearTimeout(SPK.dc); SPK.dc = setTimeout(() => awake && SPK.open(), 900); }); } catch { }
const soundTest = () => { wake(); if (quiet) setQuiet(false); [523, 659, 784, 1047, 784, 1047].forEach((f, i) => { beep(f, .5, i * .22, 'sine', .3); beep(f * 2, .3, i * .22, 'triangle', .08); }); };
function beep(f = 500, d = .09, t = 0, type = 'triangle', v = .09) {
  if (quiet || !awake || !ac) return; try { const o = ac.createOscillator(), g = ac.createGain(), s = ac.currentTime + t; o.type = type; o.frequency.setValueAtTime(f, s); g.gain.setValueAtTime(.0001, s); g.gain.linearRampToValueAtTime(v, s + .012); g.gain.exponentialRampToValueAtTime(.001, s + d); o.connect(g).connect(master); o.start(s); o.stop(s + d + .02); } catch { }
}
const tune = (...n) => n.forEach((f, i) => { beep(f, .34, i * .1, 'sine', .11); beep(f * 2, .22, i * .1, 'triangle', .03); });
const sweep = (a, b, d = .2, v = .08) => { if (quiet || !awake || !ac) return; const o = ac.createOscillator(), g = ac.createGain(), s = ac.currentTime; o.frequency.setValueAtTime(a, s); o.frequency.exponentialRampToValueAtTime(b, s + d); g.gain.setValueAtTime(.0001, s); g.gain.linearRampToValueAtTime(v, s + Math.min(.02, d / 4)); g.gain.exponentialRampToValueAtTime(.001, s + d); o.connect(g).connect(master); o.start(s); o.stop(s + d + .02); };
// a soft, far-away firework
function boom() { if (quiet || !awake || !ac) return; try { const n = ac.sampleRate * .9 | 0, b = ac.createBuffer(1, n, ac.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.exp(-i / n * 7); const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = b; f.type = 'lowpass'; f.frequency.value = 260 + Math.random() * 240; g.gain.value = .1; s.connect(f).connect(g).connect(master); s.start(); } catch { } }
const get = async (f, rate) => { const r = await fetch('audio/' + f + '.mp3'); if (!r.ok) throw 0; const b = await r.arrayBuffer(); if (rate) try { return await new OfflineAudioContext(1, 1, rate).decodeAudioData(b.slice(0)); } catch { } return ac.decodeAudioData(b); };
// each tune: its length in seconds, and how much to turn it up or down so that they all sound equally loud
const TUNES = { autumn: [78.37, 1.05], day: [71.11, .91], home: [80, 1.36], night: [51.89, 1], party: [62.95, 1.2], shop: [60.95, 1.05], spooky: [68.57, .81], spring: [66.21, .7], xmas: [94.43, .97] };
// Some browsers leave a short silence in front of an MP3. This gives its length, so that loops have no gap and lines start on time.
const lead = (b, sec, rate) => sec && b.duration - sec > .02 ? Math.min(b.duration - sec, 1105 / rate) : 0;
let song = null, playingSong = null; const songs = new Map();
async function music(n) {
  if (n === song) return; song = n; if (!awake || !ac) return; const old = playingSong; playingSong = null;
  if (old) { old.g.gain.setTargetAtTime(0, ac.currentTime, .5); setTimeout(() => { try { old.s.stop(); } catch { } }, 2500); } if (!n) return;
  try { if (!songs.has(n)) songs.set(n, get('m-' + n)); const buf = await songs.get(n); if (songs.size > 2) for (const k of songs.keys()) if (k !== n) { songs.delete(k); break; } if (song !== n || playingSong) return; const s = ac.createBufferSource(), g = ac.createGain(); const [sec, lv] = TUNES[n] || [0, 1], z = lead(buf, sec, 44100); s.buffer = buf; s.loop = true; if (z) { s.loopStart = z; s.loopEnd = z + sec; } g.gain.value = 0; g.gain.setTargetAtTime(musicOn ? lv : 0, ac.currentTime, .8); s.connect(g).connect(musicG); s.start(0, z); playingSong = { s, g, lv }; } catch { songs.delete(n); }
}
const setMusic = on => { musicOn = on; if (playingSong) playingSong.g.gain.setTargetAtTime(on ? playingSong.lv : 0, ac.currentTime, .2); };
// ---------- voices ----------
const hash = s => { let h = 7; for (const c of String(s)) h = (h * 31 + c.charCodeAt(0)) >>> 0; return h; };
const isHigh = p => p.vo ? p.vo === 'high' : p.call === 'mom' ? true : p.call === 'dad' ? false : hash(p.id) % 2 === 0;
const voiceOf = p => { if (p.fk) return p.fk; const a = p.age, h = isHigh(p); return a < 3 ? 'baby' : a < 13 ? (h ? 'girl' : 'boy') : a < 20 ? (h ? 'teeng' : 'teenb') : a < 60 ? (h ? 'woman' : 'man') : h ? 'gran' : 'gramp'; };
const voices = new Map();
function loadVoice(k) { let b = voices.get(k); voices.delete(k); voices.set(k, b ||= get(k, 24000).catch(() => { voices.delete(k); return null; })); if (voices.size > 5) voices.delete(voices.keys().next().value); return b; }
// every line one kind of voice can say, by what it is about: [start, seconds, words, file, about]. Later files win when two have the same name.
const vxBooks = {}; const vxBook = k => vxBooks[k] ||= (() => { const o = {}; for (const [f, T, L] of [['v-', SPOKEN, LINES], ['s-', SSPOKEN], ['h-', HSPOKEN, HLINES], ['x-', XSPOKEN], ['y-', YSPOKEN]]) for (const g in T[k] || {}) o[g] = T[k][g].map((r, i) => [r[0], r[1], r[2] || L[g][i], f + k, g]); return o; })();
const vxAlt = { gone: 'bye', thanks: 'gift', silly: 'laugh', hug: 'laugh', yes: 'laugh', wfood: 'sad', wish: 'wow', dance: 'laugh', morning: 'hi', follow: 'wow', stay: 'bye', shophi: 'shop', shopgive: 'shop', shopyum: 'shop', shopbye: 'shop', fine: 'cheerful', joke: 'laugh', gift: 'wow' };
let vxHeard = new Map(), vxN = 0; // when each sentence was last heard, counted in sentences
// the sentence nobody has heard for the longest time, with a little luck in it
const vxPick = L => { const s = L.map(r => [vxHeard.get(r[2]) ?? -Math.random() * 99, r]).sort((a, b) => a[0] - b[0]); return s[Math.random() * Math.ceil(s.length / 3) | 0]?.[1]; };
function vxRow(k, g, idx, asked, id) {
  const B = vxBook(k), has = n => B[n]?.length; if (g === 'shop' && !has('shop')) { const A = n => B[n] || [], w = vxShop.get(id), late = !w || vxNow() - w[0] > 60; vxShop.set(id, [vxNow(), late ? 1 : w[1] + 1]); if (has('shophi')) return idx != null ? (L => L[idx % L.length])([...A('shophi'), ...A('shopgive'), ...A('shopyum'), ...A('shopbye')]) : vxPick(late ? B.shophi : [...A('shopgive'), ...A('shopyum'), ...(w[1] > 1 ? A('shopbye') : [])]); }
  if (g === 'cheerful' && idx === 0 && has('fine')) { g = 'fine'; idx = null; } if (g === 'sleepy' && idx === 0 && B.sleepy?.length > 3) return vxPick(B.sleepy.filter((_, i) => i !== 1));
  if (!has(g)) { g = has(vxAlt[g]) ? vxAlt[g] : HLINES[g] && has('wow') ? 'wow' : has('chat') ? 'chat' : Object.keys(B)[0]; idx = null; } if (idx != null) return B[g][Math.min(idx, B[g].length - 1)];
  if (g === 'laugh' && has('gig') && Math.random() < .6) return vxPick(B.gig); if (g === 'silly' && asked && has('joke') && Math.random() < .6) return vxPick(B.joke); return vxPick(B[g]);
}
// ---------- who may talk, and when ----------
// Only one voice at a time. Lines the player asked for always play. Everything else waits for a quiet moment: people who
// talk by themselves are rare, close by and in view, and the rest of the time their words only show in the bubble.
const vxNow = () => performance.now() / 1000, vxShop = new Map(), vxWho = new Map(), vxBub = new Map();
let vxEnd = 0, vxCur = null, vxNext = 0, vxAsk = -99, vxBubT = 0; const vxGap = () => 75 + Math.random() * 60;
const vxMenu = shop => { try { return !!sheet && !shop || !$('#over').hidden || !!W.cards; } catch { return false; } };
const vxV = new THREE.Vector3(), vxSeen = a => { vxV.set(a.x, a.y + 1, a.z).project(cam); return Math.abs(vxV.x) < .95 && Math.abs(vxV.y) < .98 && vxV.z < 1; };
// what is going on around someone, so that small talk fits the moment
function vxTopic(a, k) {
  const B = vxBook(k), O = [], add = (g, w) => B[g] && O.push([g, w]), inn = W.mode === 'in', t = W.S.time, home = inn && BUILD[H.b?.t]?.home; add('my', 5); add('chat', 2); add(a.p.pers, 3); add(YR.hol?.k, 2); add(YR.s, 1);
  if (home) add('home', 3); if (inn && SHOP[H.b?.t]) add('instore', 3); if (t > 17.5 && t < 20.5) add('eve', 3); if (night()) add('nite', 3); if (t < 9) add('morning', 2);
  if (!inn) { const w = typeof WZ === 'undefined' ? {} : WZ, wet = U.rain.value > .3; if (wet) add('rain', 4); if (w.wind > .4) add('wind', 4); if (w.snow > .3 || U.sr.value.z > .5) add('snow', 3); if (w.heat > .4) add('heat', 4); if (w.fog > .4) add('fog', 4); if (w.storm > .4) add('storm', 5); if (!wet && !(w.storm > .2) && t > 9 && t < 17) add('sunny', 2); if (a.isl && a.z - a.isl.z > 52) add('sea', 5); }
  let n = O.reduce((s, o) => s + o[1], 0) * Math.random(); for (const [g, w] of O) if ((n -= w) < 0) return g; return 'chat';
}
// Says one line and gives back its words and length. ask: the player tapped for it. Without vol it is small talk.
function say(p, group, vol = 1, idx, force = true) { return vxSay(p, W.npc.get(p.id), group, idx, force ? group.startsWith?.('shop') ? 1 : 2 : 0, vol); }
function vxSay(p, a, g, idx, want, vol = 1) { // want: 0 small talk, 1 part of an event, 2 the player asked
  const k = voiceOf(p), now = vxNow(), me = !!a && a === W.pl, d = a?.where && W.pl && !me ? near2(a, W.pl) + Math.abs(a.level - W.pl.level) * 5 : 0, far = want === 2 ? Math.min(d, 3) : W.mode === 'in' ? d * .7 : d, last = vxWho.get(p.id) ?? -999, away = a && a.where !== (W.mode === 'in' ? IN : OUT); let loud = false;
  if (me && want === 2) want = 1; if (want === 2) loud = true; else if (want === 1) loud = !away && now > vxEnd + 2.5 && now > last + (me ? 14 : 9) && d < 20 && (me || !vxMenu(g.startsWith('shop')));
  else { loud = now > vxNext && now > vxEnd + 8 && now > vxAsk + 8 && now > last + 180 && d < 9 && !vxMenu() && !me && !!a && vxSeen(a); if (!a || away || !loud && (d > 13 || now < (vxBub.get(p.id) || 0) || now < vxBubT)) return null; if (['chat', p.pers].includes(g) && idx == null) g = vxTopic(a, k); }
  let r = vxRow(k, g, idx, want === 2, p.id); if (!r) return null; const B = vxBook(k); if (want === 0 && loud && (Math.random() < .35 || vxN - (vxHeard.get(r[2]) ?? -99) < 40) && (B.gig || B.hm)) r = vxPick(['laugh', 'dance', 'cheerful', 'silly'].includes(g) && B.gig ? B.gig : [...(B.gig || []), ...(B.hm || [])]);
  vxHeard.set(r[2], ++vxN); const out = { text: r[2], len: r[1] }; vxBub.set(p.id, now + 25); vxBubT = now + 6; if (!loud) { out.quiet = 1; return out; }
  if (want === 2) vxAsk = now + r[1]; vxNext = now + r[1] + vxGap(); vxWho.set(p.id, now + r[1]); if (vxMode && !quiet && awake && ac) vxPlay(p, { file: r[3], at: r[0], len: r[1], text: r[2] }, vol * [.6, .8, 1][want] * Math.max(.12, 1 - far / 22) ** 1.5, far); return out;
}
// Plays it: never two at once, soft at both ends, and quieter and rounder from further away.
function vxPlay(p, q, vol, d) {
  const want = performance.now(), now = vxNow(), rest = vxEnd - now, wait = rest <= 0 ? 0 : rest < .7 ? rest + .1 : .14; if (rest >= .7) vxHush(); const my = vxCur = { id: p.id }; vxEnd = now + wait + q.len;
  loadVoice(q.file).then(b => { if (!b || vxCur !== my || !vxMode || performance.now() - want > 1600) { if (vxCur === my) { vxCur = null; vxEnd = Math.min(vxEnd, vxNow()); } return; } const late = (performance.now() - want) / 1000, t = ac.currentTime + Math.max(.01, wait - late), s = ac.createBufferSource(), f = ac.createBiquadFilter(), v = ac.createGain(), rate = (.98 + hash(p.id) % 100 / 100 * .04) * (.99 + Math.random() * .02), len = q.len / rate;
    s.buffer = b; s.playbackRate.value = rate; f.type = 'lowpass'; f.frequency.value = Math.max(2600, 9500 - d * 420); f.Q.value = .5; v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(vol, t + .02); v.gain.setValueAtTime(vol, t + len - .03); v.gain.linearRampToValueAtTime(0, t + len + .02); s.connect(f).connect(v).connect(voiceG); s.start(t, q.at + lead(b, VXLEN[q.file], 24000), q.len + .06); my.s = s; my.v = v; vxEnd = vxNow() + t - ac.currentTime + len;
    const m = musicG.gain; m.cancelScheduledValues(ac.currentTime); m.setTargetAtTime(MUSIC * .62, t, .12); m.setTargetAtTime(MUSIC, t + len, .5); });
}
// lets the voice that is talking now fade away
function vxHush() { const c = vxCur; vxCur = null; vxEnd = vxNow(); if (!c?.s) return; try { const t = ac.currentTime, g = c.v.gain; g.cancelScheduledValues(t); g.setTargetAtTime(0, t, .035); c.s.stop(t + .2); musicG.gain.cancelScheduledValues(t); musicG.gain.setTargetAtTime(MUSIC, t + .2, .5); } catch { } }
// the voices button in the settings: off, quiet or normal, kept for the next visit
const VXN = ['Off', 'Quiet', 'Normal']; function setVoices(m, p) { vxMode = clamp(+m | 0, 0, 2); try { localStorage.setItem('sfi_voice', vxMode); } catch { } if (voiceG) voiceG.gain.setTargetAtTime(VOL[vxMode], ac.currentTime, .05); if (!vxMode) return vxHush(); if (p) vxSay(p, null, 'hi', null, 2); }
const voiceRow = () => `<h3>Voices</h3><div class="row">${VXN.map((n, i) => `<button class="btn ${vxMode === i ? '' : 'white'}" aria-pressed="${vxMode === i}" data-a="voices" data-v="${i}">${n}</button>`).join('')}</div>`;
