// node layers.mjs <copy of the opening film with film.patch applied> <output folder>
// Renders the sets of the opening film as transparent layers, each from a camera of this page (layers.json).
import { createRequire } from 'node:module'; import fs from 'node:fs'
import path from 'node:path'
const FILM=path.resolve(process.argv[2]), OUT=path.resolve(process.argv[3])
const JOBS=JSON.parse(fs.readFileSync(new URL('./layers.json',import.meta.url)))
process.chdir(FILM)
const req=createRequire(FILM+'/x.js')
const { createServer } = await import(req.resolve('vite').replace('index.cjs','dist/node/index.js'))
const { chromium } = req('/Users/burakemreerdemci/.npm/_npx/e41f203b7505f1fb/node_modules/playwright-core')
const EXE='/Users/burakemreerdemci/Library/Caches/ms-playwright/chromium-1228/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing'
const srv=await createServer({root:process.cwd(),logLevel:'error',server:{port:4241,host:'127.0.0.1',hmr:false,fs:{strict:false}}}); await srv.listen()
const b=await chromium.launch({executablePath:EXE,args:['--use-angle=metal','--enable-gpu']})
try{
const p=await (await b.newContext({viewport:{width:1000,height:700}})).newPage()
p.on('pageerror',e=>console.log('ERR',e.message))
await p.goto('http://127.0.0.1:4241/?t=2&hold=1'); await p.waitForFunction(()=>window.__film?.ready,null,{timeout:40000})
await p.evaluate(()=>window.__film.load())
for(const j of JOBS){ if(j.names){console.log(j.q,(await p.evaluate(q=>window.__film.names(q),j.q)).join(' '));continue}
 await p.evaluate(j=>{window.__lap=j.lap??0;if(j.vt!==undefined)window.__vt=j.vt;window.__film.layer(j)},{...j}); if(!j.fast)await p.waitForTimeout(700); const u=await p.evaluate(j=>window.__film.layer(structuredClone(j)),j); fs.writeFileSync(path.join(OUT,j.out),Buffer.from(u.split(',')[1],'base64')); console.log(j.out)}
const e=await p.evaluate(()=>window.__film.errors); if(e.length)console.log(e)
}finally{await b.close();await srv.close()}
