const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const source=fs.readFileSync('web/app.js','utf8');
const makeSelect=()=>({options:[],value:'',dataset:{},replaceChildren(){this.options=[]},append(o){this.options.push(o)}});
const nodes={inputDevice:makeSelect(),outputDevice:makeSelect(),audioStatus:{},scanAudio:{}};
let permission=false,stops=0,denied=false,saved=0,items=[{kind:'audioinput',deviceId:'default',label:'Default - Headset'},{kind:'audioinput',deviceId:'mic1',label:'Headset mic'},{kind:'audiooutput',deviceId:'out1',label:'Headset output'}];
const voice={prefs:{},peers:new Map(),async configure(k,v){this.prefs[k]=v}};
const media={async enumerateDevices(){return permission?items:[{kind:'audioinput',deviceId:'',label:''}]},async getUserMedia(){if(denied)throw Object.assign(new Error(),{name:'NotAllowedError'});permission=true;return {getTracks:()=>[{stop(){stops++}}]}}};
const ctx=vm.createContext({$:id=>nodes[id],voice,navigator:{mediaDevices:media},document:{createElement:()=>({dataset:{}})},HTMLMediaElement:class{setSinkId(){}},saveAudio:async()=>saved++,setTimeout,console});
vm.runInContext(source.slice(source.indexOf('let audioScan='),source.indexOf("$('scanAudio').onclick=")),ctx);
(async()=>{
 await ctx.devices({requestPermission:true});assert.equal(stops,1);assert.equal(nodes.inputDevice.options[1].textContent,'Headset mic');assert.equal(nodes.outputDevice.options[1].textContent,'Headset output');assert.equal(nodes.inputDevice.options.length,2);assert.equal(voice.input,undefined);console.log('PASS: permissão, nomes, saída e encerramento da captura temporária');
 voice.prefs.inputDevice='mic1';voice.prefs.inputLabel='Headset mic';items=items.map(d=>d.deviceId==='mic1'?{...d,deviceId:'mic2'}:d);await ctx.devices();assert.equal(voice.prefs.inputDevice,'mic2');assert.equal(saved,1);console.log('PASS: recuperação de dispositivo salvo pelo nome');
 items=items.filter(d=>d.deviceId!=='mic2');await ctx.devices();assert.equal(nodes.inputDevice.options.at(-1).textContent,'Dispositivo salvo (indisponível)');console.log('PASS: dispositivo desconectado identificado');
 permission=false;denied=true;await ctx.devices({requestPermission:true,force:true});assert.match(nodes.audioStatus.textContent,/negado/);assert.equal(stops,1);console.log('PASS: permissão negada com aviso');
 const ram=source.slice(source.indexOf('async function ramDialog'),source.indexOf('function miniButton'));assert(!/\bconfirm\s*\(/.test(ram));assert.match(ram,/checkValidity/);assert.match(ram,/api\('settings'/);assert(!/\b(?:alert|confirm|prompt)\s*\(/.test(source));console.log('PASS: RAM sem diálogo nativo');
})().catch(e=>{console.error(e);process.exitCode=1});
