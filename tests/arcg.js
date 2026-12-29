// node arcg.js <game> [level] : plays a mini game twice by itself; checks the ghost, star time, the combo, the last card and the quick retry
const k = process.argv[2] || 'kart', lv = +process.argv[3] || 1;
(async () => { const g = await require('./h.js')(1280, 720), { p, errs } = g; await p.waitForSelector('#accounts button', { timeout: 55000 });
  const ev = s => p.evaluate(s => (0, eval)(`(async()=>{${s}})()`), s), shot = async n => { await ev('FX.render=window.REAL;ARK.g.frame(.001);ARK.g.frame(.001)'); await p.screenshot({ path: `${__dirname}/out/A-${k}-${n}.png` }); await ev('FX.render=()=>{}'); };
  await ev(`window.REAL=FX.render;W.hold=1;window.requestAnimationFrame=()=>0;draft={p:newPerson({age:9,name:"Ruby"}),theme:"sunny"};startGame(draft.p);closeSheet();FN.off=1;FX.render=()=>{};
    // a player that is not too clever: it steers to stars, jumps when it must, follows the fruit
    window.bot=(skill)=>{const G=ARK.g;G.keys={};if(G.st!=="play")return;if(G.k==="kart"){const e=Math.sin(G.t*1.3)*(1-skill);const l=G.me3.l;G.keys.r=l<e*3-.4?1:0;G.keys.l=l>e*3+.4?1:0;if(G.me3.it)G.key("a")}
      if(G.k==="hop"){G.bj??=0;const o=G.list.find(o=>!o.ok&&!o.bot&&o.d-ghd()<2.2&&o.d>ghd());const gp=G.gaps.find(([a])=>a-ghd()<.9&&a>ghd());if(gp)G.key("u");if(o&&Math.random()<skill+.3){o.bot=1;if(o.k==="hurdle")G.key("u");else if(o.k==="bar")G.key("d");else if(/block|ball/.test(o.k))G.key(o.l>0?"l":"r")}}
      if(/fruit|pop|dive|bugs/.test(G.k)&&Math.random()<.3){const X=Math.random()*innerWidth,Y=Math.random()*innerHeight*.8+80,P={x:X,y:Y,x0:X,y0:Y};G.down?.(P);G.move?.(P)}};window.ghd=()=>-ARK.g.men[0].z;
    window.run=(skill,to)=>{const G=ARK.g;let n=0;while(ARK.g===G&&n++<14000&&!to(G)){bot(skill);G.frame(1/40)}return n}`);
  const out = {}, st = `(G=>({st:G.st,t:+G.t.toFixed(1),score:G.score,goals:G.goals,combo:G.combo,star:G.starN,gap:G.q(".arcgap")?.textContent}))(ARK.g)`;
  await ev(`arcOpen("${k}",${lv});for(let i=0;i<200&&ARK.g.load.length;i++)ARK.g.frame(.02);ARK.g.start()`);
  out.a = await ev(`run(.5,G=>G.st==="play"&&G.t>12);return ${st}`); await shot('1');
  out.card1 = await ev(`run(.5,G=>G.st==="end"&&G.q(".arccard").innerHTML);return [${st},ARK.g.q(".arccard").innerText.replace(/\\n+/g," | "),Object.keys(arcS().gh||{}),ARK.g.res.run]`); await shot('2');
  out.again = await ev(`const a=performance.now();document.querySelector("#over [data-a=arcagain]").click();const n=run(0,G=>G.st==="play");return {steps:n,ms:Math.round(performance.now()-a),card:ARK.g.q(".arccard").innerHTML.length}`);
  out.b = await ev(`run(.9,G=>G.t>9||G.st==="end");return ${st}`); await shot('3');
  out.star = await ev(`ARK.g.starW=0;ARK.g.starN=0;ARK.g.starTime();run(.9,G=>G.starT<8.5||G.st==="end");return [ARK.g.starT,ARK.g.el.className]`); await shot('4');
  out.card2 = await ev(`run(.9,G=>G.st==="end"&&G.q(".arccard").innerHTML);return [${st},ARK.g.q(".arccard").innerText.replace(/\\n+/g," | "),ARK.g.res.run]`); await shot('5');
  out.save = await ev(`return JSON.stringify(arcS().gh||{}).length`);
  for (const n in out) console.log(k, n, JSON.stringify(out[n])); console.log(k, 'errors', JSON.stringify(errs)); await g.end();
})().catch(e => { console.log(k, 'FAIL', e.message); process.exit(1); });
