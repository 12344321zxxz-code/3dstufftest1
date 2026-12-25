export default async (p,shot,open)=>{ await open('noui=1&lantern=0&q=480'); const o=(process.env.ORDER).split(' '); await p.evaluate(a=>GAME.teleport(a),o[0]);
 for(const a of o.slice(1)){ const r=await p.evaluate(async a=>{ await GAME.routeTo('a2').catch?.(()=>0); return 0; },a).catch(()=>0); }
}
