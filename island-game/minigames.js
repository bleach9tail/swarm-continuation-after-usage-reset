// The frame around the small lesson games: a time ring, a score with three stars, combos and sparkles. finish(score) is called once; the score becomes coins.
// The big games (fruit, balloons, mail, memory, numbers and many more) live in arcade.js.
const calm = matchMedia('(prefers-reduced-motion: reduce)');
let stopGame = () => {};
const GAMES = {
  fruit: ['Fruit catch', 'Run with the basket and catch the fruit. Let the boots fall!', 'apple'],
  memory: ['Family memory', 'Turn over two cards. Find all the pairs.', 'cake'],
  mail: ['Letter post', 'Every letter has to find its owner.', 'milk'],
  pop: ['Balloon pop', 'Pop the balloons high above the clouds.', 'icecream'],
  sums: ['Number race', 'Answer as many sums as you can.', 'pizza']
};
function playGame(k, el, finish, S0 = 1) {
  stopGame();
  let score = 0, over = false, raf = 0, timer = 0, left = 30, row = 0, had = 0, px = innerWidth / 2, py = innerHeight / 2;
  const off = [], on = (t, e, f) => { t.addEventListener(e, f); off.push(() => t.removeEventListener(e, f)); }, goal = LESSONS[k]?.[2] || [5, 12, 20];
  const stop = stopGame = () => { over = true; cancelAnimationFrame(raf); clearInterval(timer); off.forEach(f => f()); stopGame = () => {}; };
  const end = () => { if (over) return; stop(); finish(Math.max(0, score)); };
  el.innerHTML = `<div class="gamebox"><header class="ghead"><span>${GAMES[k][0]}</span><div class="arcbar"><b id="gs">0</b><i><u></u>${goal.map(g => arcStar.replace('<svg', `<svg style="left:${g / goal[2] * 100}%"`)).join('')}</i></div>${UNTIMED[k] ? '' : '<div class="arctime"><b>30</b></div>'}<button class="btn white" data-a="quitGame">Stop</button></header></div>`;
  const root = el.firstChild, q = s => root.querySelector(s), show = () => { q('#gs').textContent = score; q('.arcbar u').style.width = Math.min(100, score / goal[2] * 100) + '%'; const n = goal.filter(g => score >= g).length; q('.arcbar').querySelectorAll('svg').forEach((s, i) => s.classList.toggle('on', i < n)); if (n > had) { had = n; tune(784, 1046); } };
  const clock = () => { const t = q('.arctime'); if (!t) return; t.firstChild.textContent = left; t.style.setProperty('--p', left / 30); t.classList.toggle('low', left < 6); };
  // points fly up from her finger, with little stars; three good ones in a row make a combo
  const fly = (t, bad) => { const f = document.createElement('div'); f.className = 'gfly' + (bad ? ' bad' : ''); f.style.left = px + 'px'; f.style.top = py + 'px'; f.innerHTML = `<b>${t}</b>` + (bad || calm.matches ? '' : Array.from({ length: 7 }, (_, i) => `<i style="--a:${i * 51}deg;--c:${['#ffd23f', '#ff7fb5', '#19b5c9', '#8a5be0'][i % 4]}">${arcStar}</i>`).join('')); root.append(f); setTimeout(() => f.remove(), 800); };
  const change = n => { const was = score; score = Math.max(0, n); if (score > was) { row++; fly(row > 2 ? `Combo ${row}!` : '+' + (score - was)); } else if (n < was) { row = 0; fly('Oops', 1); } show(); };
  on(root, 'pointerdown', e => { px = e.clientX; py = e.clientY; }); clock(); show();
  if (!UNTIMED[k]) timer = setInterval(() => { if (document.hidden || sheet) return; left--; clock(); if (left < 6 && left > 0) beep(720, .08, 0, 'sine', .06); if (left <= 0) end(); }, 1000); // the clock waits when she looks away
  const svg = (vb, s) => { root.insertAdjacentHTML('beforeend', `<svg viewBox="${vb}">${s}</svg>`); return root.lastChild; };
  const at = (g, e) => { const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(g.getScreenCTM().inverse()); return p; };
  const loop = f => { let t = performance.now(); const go = n => { if (over) return; f(Math.min(.05, (n - t) / 1000)); t = n; if (!over) raf = requestAnimationFrame(go); }; raf = requestAnimationFrame(go); };
  if (XGAMES[k]) { const f = XGAMES[k]({ root, svg, at, on, loop, end, S0, add: n => change(score + n), set: n => change(n) }); if (typeof f === 'function') off.push(f); return; }
  // sums: count, add and take away; a little harder after every few good answers
  root.insertAdjacentHTML('beforeend', '<div class="done gsum"><h2 id="q"></h2><p class="gdots"></p><div class="row" id="an"></div></div>'); let cur = null;
  const ask = () => { const old = cur?.q; do cur = arcSum(clamp(S0 + (score >> 2), 1, 12)); while (cur.q === old); q('#q').innerHTML = cur.q; q('.gdots').innerHTML = ''; q('#an').innerHTML = cur.o.map(n => `<button class="btn" data-n="${n}">${n}</button>`).join(''); }; ask();
  on(root, 'click', e => { const b = e.target.closest('[data-n]'); if (!b || b.disabled) return; if (+b.dataset.n === cur.a) { beep(660); change(score + 1); ask(); } else { beep(170); row = 0; b.disabled = true; fly('Almost!', 1); if (cur.d) q('.gdots').innerHTML = '<i></i>'.repeat(cur.d[0]) + '<em></em>' + '<i class="b"></i>'.repeat(cur.d[1]); } });
}
