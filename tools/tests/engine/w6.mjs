export default async (p,shot,open)=>{ await open('noui=1&lantern=1&q=480'); const R={
 bridgeN:[[13.77,-8.9],[[13.77,-10.1],[14.1,-11.4],[14.2,-12.15],[14.1,-13],[13.77,-14.2],[13.77,-15.2],[14.0,-17.0],[14.6,-19]]],
 bridgeS:[[13.77,-15.3],[[13.77,-14.2],[14.1,-13],[14.2,-12.15],[14.1,-11.4],[13.77,-10.1],[13.77,-9]]],
 den:[[38.4,.3],[[37,.26],[34,.26],[31.6,.26],[29.5,.1]]], denback:[[29.6,.1],[[31.6,.26],[34,.26],[37,.26],[39,.4]]]};
 for(const [n,[s,path]] of Object.entries(R)){ await p.evaluate(s=>GAME.teleport([s[0],.05,s[1]],0,0),s); console.log(n,JSON.stringify(await p.evaluate(path=>{const ok=GAME.walkTo(path);return {ok,pos:GAME.state.pos,...GAME.lastWalk}},path))); } }
