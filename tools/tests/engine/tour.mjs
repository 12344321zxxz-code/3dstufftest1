export default async (p,shot,open)=>{ await open('go=a1&noui=1&lantern=0');
const r=async(n,f,a)=>{ const t=Date.now(); let v; try{ v=await p.evaluate(f,a);}catch(e){v='ERR '+e.message.slice(0,600);} console.log(n,JSON.stringify(v),Date.now()-t+'ms'); return v; };
await r('reach',()=>GAME.reach());
const ds=await p.evaluate(()=>GAME.game.world.doors.map(d=>[d.id,d.areas]));
for(const [id,a] of ds){ if(a.length<2)continue; for(const [s,t] of [[a[0],a[1]],[a[1],a[0]]]) await r(id+' '+s+'>'+t,async([s,t,id])=>{ GAME.teleport(s); const q=await GAME.routeTo(t,{run:1}); return q.ok?'ok '+GAME.state.doors[id]+' k'+q.kicks:q; },[s,t,id]); }
};
