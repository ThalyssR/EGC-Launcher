const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const source=fs.readFileSync('web/app.js','utf8');
let listeners=new Map(),shown=0,scans=0,permission='prompt',status='';
const nodes={micAllow:{},micLater:{},micConsent:{addEventListener(n,f){listeners.set(n,f)},removeEventListener(n){listeners.delete(n)},showModal(){shown++},close(){listeners.get('close')?.()}}};
const ctx=vm.createContext({$:id=>nodes[id],navigator:{permissions:{query:async()=>({state:permission})}},devices:async()=>{scans++},audioStatus:s=>status=s});
vm.runInContext(source.slice(source.indexOf('let micConsentPending='),source.indexOf("$('scanAudio').onclick=action(scanWithConsent)")),ctx);
(async()=>{
 let run=ctx.scanWithConsent();await new Promise(r=>setImmediate(r));assert.equal(shown,1);assert.equal(scans,0);nodes.micLater.onclick();await run;assert.equal(scans,0);assert.match(status,/não solicitado/);
 run=ctx.scanWithConsent();await new Promise(r=>setImmediate(r));nodes.micAllow.onclick();await run;assert.equal(scans,1);
 permission='granted';await ctx.scanWithConsent();assert.equal(shown,2);assert.equal(scans,2);
 assert.match(source,/if\(name==='settings'\)devices\(\)/);assert.match(source,/\$\('welcomeScan'\)\.onclick=action\(scanWithConsent\)/);assert.match(source,/if\(!voice.source&&!await requestMicConsent\(\)\)return/);
 console.log('PASS: consentimento, recusa sem captura, permissão existente e entrada manual');
})().catch(e=>{console.error(e);process.exitCode=1});
