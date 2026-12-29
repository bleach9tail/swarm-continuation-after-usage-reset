// node isles.js [part] : the bounce flowers, the Cloud Shoes and the three places at sea; "race" tests the shortcut and the powers instead
const part = process.argv[2] || 'sea';
(async () => { const g = await require('./h.js')(1280, 720), { p, errs } = g; await p.waitForSelector('#accounts button', { timeout: 55000 });
  const ev = s => p.evaluate(s => (0, eval)(`(async()=>{${s}})()`), s), L = async (n, s) => console.log(n, JSON.stringify(await ev(s))), shot = async n => { await ev('FX.render=REAL;for(let i=0;i<3;i++)(ARK.g||W).frame(.02);'); await p.screenshot({ path: `${__dirname}/out/I-${n}.png` }); await ev('FX.render=()=>{}'); };
  await ev('window.REAL=FX.render;W.hold=1;window.requestAnimationFrame=()=>0;draft={p:newPerson({age:9,name:"Ruby"}),theme:"sunny"};startGame(draft.p);closeSheet();FN.off=1;S.time=10;FX.render=()=>{};window.sim=(n,f)=>{let i=0;while(i++<n&&!f?.())W.frame(.04);return i};sim(5)');
  if (part === 'sea') {
    await ev('const q=HOPS[1];W.pl.x=W.near.x+q.fx;W.pl.z=W.near.z+q.fz-3;W.yaw=Math.PI;W.pitch=.12;W.dist=11;W.snap=true;sim(20)'); await shot('beach');
    await L('hint', 'sim(3);return W.act'); await L('sheet', 'hopGo(1);return [sheet?.k,hopStars(),document.querySelector("#sheetB").innerText.slice(0,150)]'); await shot('sheet');
    await L('shoes', 'closeSheet();arcS().st.hop={1:3,2:3};arcS().st.kart={1:3};hopGo(1);sim(3);return [S.hop,hopStars()]');
    await L('jump', 'let m=0;closeSheet();W.jump();sim(60,()=>{if(W.pl.vy<0&&!W.pl.hop2)W.jump();m=Math.max(m,W.pl.y);return !W.pl.jump});return m.toFixed(1)');
    await L('swim', 'const q=HOPS[1];const o=[W.pl.x,W.pl.z];W.pl.x=W.near.x+q.x;W.pl.z=W.near.z+q.z;W.pl.y=0;sim(20);const r=[W.pl.y.toFixed(1),!!W.pl.swim];W.pl.x=o[0];W.pl.z=o[1];W.pl.y=3;sim(20);return r');
    for (const n of [0, 1, 2]) { await L('fly ' + n, `closeSheet();S.follow=here().filter(p=>p.id!==S.me&&p.age>2).slice(0,1).map(p=>p.id);W.people();const c0=S.coins;const q=HOPS[${n}];W.pl.x=W.near.x+q.fx;W.pl.z=W.near.z+q.fz-2;W.pl.y=2;sim(10);hopFly(${n});const k=sim(200,()=>!W.fun);sim(40);const a=W.pl;const f=W.npc.get(S.follow[0]);return [k,a.y.toFixed(1),q.h,!!a.swim,S.coins-c0,S.hop.seen,f&&[f.y.toFixed(1),(f.x-a.x).toFixed(1)]]`); await ev(`closeSheet();document.querySelector("#over").hidden=true;W.yaw=${[.5, Math.PI + .2, -.5][n]};W.pitch=.28;W.dist=17;W.snap=true;sim(6)`); await shot('place' + n);
      await L('back ' + n, `sim(2);const h=W.act;W.keys={u:1};sim(30);W.keys={};const w=W.pl.y.toFixed(1);hopFly(${n},1);sim(200,()=>!W.fun);sim(10);return [h,w,W.pl.y.toFixed(1),!!W.pl.swim]`); }
    await ev('const q=HOPS[1];W.pl.x=W.near.x+q.fx-12;W.pl.z=W.near.z+q.fz-21;W.yaw=Math.PI;W.pitch=.2;W.dist=14;W.snap=true;sim(20)'); await shot('all');
    await L('luck', 'let n=0,m=0,s=0;for(let i=0;i<400;i++){const c=S.luck||0;prize(0);s++;if(!S.luck){n++;m=Math.max(m,s);s=0}}return [n,"longest wait",m]');
  } else {
    await ev('arcS().lv.kart=3;arcS().lv.hop=3;arcOpen("kart",2);for(let i=0;i<200&&ARK.g.load.length;i++)ARK.g.frame(.02)'); await L('powers', 'const l=[...document.querySelectorAll(".arcperk button")];l[2].click();return [ARK.g.perk,l.map(b=>b.innerText.replace(/\\n+/g,": "))]'); await shot('powers');
    await L('shortcut', 'const G=ARK.g;G.start();let i=0;while(G.st!=="play"&&i++<200)G.frame(.03);const M=G.me3;let done=0,s0=0,hit=0,n=0;for(i=0;i<1200&&!M.fly;i++){M.l=(i/300|0)%2?-4:4;G.frame(.03)}if(!M.fly)return "never";s0=M.s;const t0=G.t;while(M.fly&&n++<200){G.frame(.02);if(n===26)break}window.mid=1;return [i,"start",s0|0]'); await shot('short');
    await L('after', 'const G=ARK.g,M=G.me3;let n=0;while(M.fly&&n++<300)G.frame(.02);return [M.s|0,M.l.toFixed(1),G.score,arcS().sec,M.y.toFixed(1)]');
  }
  console.log(part, 'errors', JSON.stringify(errs)); await g.end();
})().catch(e => { console.log(part, 'FAIL', e.message.slice(0, 500)); process.exit(1); });
