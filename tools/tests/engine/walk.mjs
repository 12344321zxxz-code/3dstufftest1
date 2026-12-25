export default async (p,shot,open)=>{ await open('noui=1&lantern=0&q=480');
 const ev=(f,a)=>p.evaluate(f,a);
 console.log('spawn',JSON.stringify(await ev(()=>({p:GAME.state.pos,a:GAME.state.area}))));
 const sh=await ev(()=>{const w=GAME.world||null; return w&&w.shaft;}); console.log('shaft',JSON.stringify(sh));
 console.log('forest->hole',JSON.stringify(await ev(()=>{ const P=GAME.state.pos; const ok=GAME.walkTo([[-39.5,31],[-41.2,28.4],[-41.97,26.4]]); GAME.input({},3); return {ok,last:GAME.lastWalk,pos:GAME.state.pos,area:GAME.state.area}; })));
 await ev(()=>GAME.teleport('a1',0,0)); console.log('reach',JSON.stringify(await ev(()=>GAME.reach?.('a1'))));
 const order=(process.env.ORDER||'a2 a3 a4 a5 a6 a7 a8 a9 a33 a21 a22 c23 a23 a24 a25 a25b a26 a27 a28 c29 a29 a27 a28 c30 c31 a31 a32 a22 c20 a16 a17 a20 a18 a19 c15 a15 a10 a11 a12 a13 a14 a22 c38 a38 a36 a37 a55 a56 a54 a59 a60 a57 a58 a53 a51 a52 c51 a34 a40 a39 a41 a42 a43 a44 a45 c48 a48 a47 a46').split(' ');
 let bad=[]; for(const a of order){ const r=await ev(async a=>{ const t=performance.now(); const r=await GAME.routeTo(a); return {ok:r.ok,why:r.why,len:r.len,at:r.at_wp,area:GAME.state.area,pos:GAME.state.pos,ms:Math.round(performance.now()-t)}; },a); if(!r.ok){ bad.push(a); console.log('FAIL',a,JSON.stringify(r)); await ev(a=>GAME.teleport(a),a); } else console.log('ok',a,r.area,r.ms+'ms'); }
 console.log('BAD',bad.join(' ')||'none'); }
