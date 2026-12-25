// usage: node shot.mjs script.mjs   (script default-exports async(page,shot,open)=>{})   env W,H,REAL
import { chromium } from 'playwright-core'; import { spawn } from 'child_process'; import path from 'path'; import fs from 'fs';
const port=8100+(process.pid%800), sv=spawn('node',[new URL('./serve.mjs',import.meta.url).pathname,port],{stdio:'inherit'}); const W=+process.env.W||854,H=+process.env.H||480;
const exe=['/opt/pw-browsers/chromium-1243/chrome-linux64/chrome','/opt/pw-browsers/chromium-1243/chrome-linux/chrome','/usr/bin/google-chrome'].find(f=>fs.existsSync(f));
const b=await chromium.launch({executablePath:exe,headless:true,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-background-networking','--disable-sync','--disable-component-update','--autoplay-policy=no-user-gesture-required']});
const errs=[]; try{ const p=await b.newPage({viewport:{width:W,height:H}}); p.setDefaultTimeout(240000); p.on('console',m=>{ const t=m.type(); if(t==='error'||t==='warning') errs.push(t+': '+m.text().slice(0,900)); else if(process.env.LOG) console.log(m.text()); }); p.on('pageerror',e=>errs.push('PAGEERROR '+e.stack?.slice(0,900)));
 const url=q=>`http://localhost:${port}/index.html?${process.env.LIVE?'':'test=1&'}${''}${q}`; const shot=async n=>{ const d=await p.evaluate(()=>document.getElementById('view').toDataURL('image/png')); fs.writeFileSync(`/tmp/${n}.png`,Buffer.from(d.split(',')[1],'base64')); }; shot.page=async n=>p.screenshot({path:`/tmp/${n}.png`,timeout:120000});
 const open=async q=>{ const t=Date.now(); await p.goto(url(q)); await p.evaluate(()=>GAME.ready.then(()=>1)); console.log('ready in',Date.now()-t,'ms'); };
 await (await import(path.resolve(process.argv[2]))).default(p,shot,open);
}catch(e){ console.log('FAILED',e.message.slice(0,1500)); } finally{ await b.close(); sv.kill(); } const u=[...new Set(errs)]; console.log(u.length?u.slice(0,25).join('\n'):'no console errors');
