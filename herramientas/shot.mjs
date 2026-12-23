// node tools/shot.mjs path out.png [w] [h] [waitExpr] [timeoutMs]
import {chromium} from 'playwright-core'; import {serve} from './server.mjs';
const [,,p,out,w='1280',h='720',expr='window.__ready===true',to='120000']=process.argv;
const s=await serve(process.cwd());
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--disable-dev-shm-usage']});
const pg=await b.newPage({viewport:{width:+w,height:+h}});
pg.on('console',m=>{const t=m.text();if(!/GPU stall|swiftshader/i.test(t))console.log('['+m.type()+']',t.slice(0,600));});pg.on('pageerror',e=>console.log('[pageerror]',e.message,(e.stack||'').slice(0,500)));
const t0=Date.now();await pg.goto(`http://127.0.0.1:${s.port}/${p}`);
try{await pg.waitForFunction(expr,null,{timeout:+to});}catch(e){console.log('timeout waiting');}
await pg.screenshot({path:out,type:out.endsWith('.jpg')?'jpeg':'png'});console.log('shot',out,Date.now()-t0,'ms');await b.close();s.close();
