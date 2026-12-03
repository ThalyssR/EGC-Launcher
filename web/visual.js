const icons={
 home:'<path d="m3 10 9-7 9 7v10H15v-6H9v6H3z"/>',
 users:'<circle cx="9" cy="8" r="3"/><path d="M3 20v-2a6 6 0 0 1 12 0v2m1-15a3 3 0 0 1 0 6m2 3a6 6 0 0 1 3 5"/>',
 user:'<circle cx="12" cy="7" r="3.5"/><path d="M5 21v-2a7 7 0 0 1 14 0v2"/>',
 cube:'<path d="m12 2 9 5v10l-9 5-9-5V7zM3 7l9 5 9-5m-9 5v10"/>',
 grid:'<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
 bell:'<path d="M5 17h14l-2-3V9a5 5 0 0 0-10 0v5zm5 3h4"/>',
 settings:'<path d="m9 3 1-1h4l1 3 3 1 2 1 1 4-2 2-1 3v3l-4 2-2-2-3-1-3 1-3-3 1-3 1-3-1-2 3-3z"/><circle cx="12" cy="12" r="3"/>',
 sliders:'<path d="M4 6h7m4 0h5M4 12h2m4 0h10M4 18h10m4 0h2"/><circle cx="13" cy="6" r="2"/><circle cx="8" cy="12" r="2"/><circle cx="16" cy="18" r="2"/>',
 play:'<path d="m6 3 14 9-14 9z" fill="currentColor" stroke="none"/>',
 server:'<rect x="3" y="3" width="18" height="7" rx="2"/><rect x="3" y="14" width="18" height="7" rx="2"/><path d="M7 6.5h.1M7 17.5h.1"/>',
 book:'<path d="M5 3h12l2 2v16H5zM8 7h7M8 11h8M8 15h5"/>',
 mic:'<rect x="9" y="2" width="6" height="13" rx="3"/><path d="M5 10v2a7 7 0 0 0 14 0v-2m-7 9v3m-4 0h8"/>',
 discord:'<path fill="currentColor" stroke="none" d="M19.7 5.2a18 18 0 0 0-4.5-1.4l-.6 1.1a16 16 0 0 0-5.2 0l-.6-1.1a18 18 0 0 0-4.5 1.4A20 20 0 0 0 1 17.8a18 18 0 0 0 5.6 2.8l1.2-1.8-1.7-.8.4-.3a14 14 0 0 0 11 0l.4.3-1.7.8 1.2 1.8a18 18 0 0 0 5.6-2.8 20 20 0 0 0-3.3-12.6ZM8.1 15.3c-1.1 0-1.9-1-1.9-2.3s.8-2.3 1.9-2.3 1.9 1 1.9 2.3-.8 2.3-1.9 2.3Zm7.8 0c-1.1 0-1.9-1-1.9-2.3s.8-2.3 1.9-2.3 1.9 1 1.9 2.3-.8 2.3-1.9 2.3Z"/>'};
Object.assign(icons,{
 copy:'<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h3"/>',
 addUser:'<circle cx="9" cy="7" r="3"/><path d="M3 21v-3a6 6 0 0 1 12 0v3m4-13v8m-4-4h8"/>',
 micOff:'<path d="M9 9v3a3 3 0 0 0 5 2M9 5a3 3 0 0 1 6 0v5M5 10v2a7 7 0 0 0 12 5m2-7v2M12 19v3m-4 0h8M3 3l18 18"/>',
 headphones:'<path d="M3 14v-2a9 9 0 0 1 18 0v2M3 13h3a2 2 0 0 1 2 2v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2zm18 0h-3a2 2 0 0 0-2 2v4a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2z"/>',
 headphonesOff:'<path d="M3 14v-2a9 9 0 0 1 2-6m4-3a9 9 0 0 1 12 9v2M3 13h3a2 2 0 0 1 2 2v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2zm18 0h-3M3 3l18 18"/>',
 hangup:'<path d="M3 15v-4a15 15 0 0 1 18 0v4h-5v-3a10 10 0 0 0-8 0v3z"/>',
 screen:'<rect x="3" y="3" width="18" height="13" rx="2"/><path d="M12 16v5m-5 0h10"/>',
 link:'<path d="m10 13 4-4m-6 6-2 2a3 3 0 0 1-4-4l4-4a3 3 0 0 1 4 0m4 0 2-2a3 3 0 0 1 4 4l-4 4a3 3 0 0 1-4 0"/>',
 panel:'<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M15 3v18m-7-13 3 4-3 4"/>',
 crown:'<path d="m3 6 5 4 4-6 4 6 5-4-2 12H5z"/>',
 volume:'<path d="M3 9h4l5-4v14l-5-4H3zm13 0a5 5 0 0 1 0 6m3-9a9 9 0 0 1 0 12"/>'
});
function icon(key){return '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'+(icons[key]||'')+'</svg>'}
document.querySelectorAll('[data-icon]').forEach(el=>{el.classList.add('icon');el.innerHTML=icon(el.dataset.icon)});
const defaultSkin=document.createElement('canvas');defaultSkin.width=defaultSkin.height=64;
const paint=defaultSkin.getContext('2d');
for(let y=0;y<64;y++)for(let x=0;x<64;x++){const base=y<16?94:y<20?79:x<16?49:x<40?88:72;const n=base+(x*19+y*13+x*y)%14;paint.fillStyle='rgb('+[n,n+2,n+1].join(',')+')';paint.fillRect(x,y,1,1)}
paint.fillStyle='#303633';paint.fillRect(8,8,8,2);paint.fillRect(8,10,1,2);paint.fillRect(15,10,1,2);paint.fillStyle='#d5d8d0';paint.fillRect(9,12,2,1);paint.fillRect(13,12,2,1);paint.fillStyle='#393e3a';paint.fillRect(10,12,1,1);paint.fillRect(13,12,1,1);paint.fillRect(11,14,2,1);
const skinCache=new Map();
function texture(name,url){const src=url||'https://skinsystem.ely.by/skins/'+encodeURIComponent(name)+'.png';if(!skinCache.has(src))skinCache.set(src,new Promise(resolve=>{const img=new Image();img.onload=()=>resolve(img.width>=64?img:defaultSkin);img.onerror=()=>resolve(defaultSkin);img.src=src}));return skinCache.get(src)}
function drawPlayer(canvas,img){const c=canvas.getContext('2d');c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,canvas.width,canvas.height);c.imageSmoothingEnabled=false;
 const scale=img.width/64;
 function face(u,v,w,h,pos,dx,dy,shade){c.save();c.setTransform(dx[0]/w,dx[1]/w,dy[0]/h,dy[1]/h,pos[0],pos[1]);c.drawImage(img,u*scale,v*scale,w*scale,h*scale,0,0,w,h);if(shade){c.fillStyle='rgba(0,0,0,'+shade+')';c.fillRect(0,0,w,h)}c.restore()}
 const project=(x,y,z)=>[87+x*4.7+z*2.5,39+y*4.75+x*.8-z*1.5];
 function block(x,y,z,w,h,d,u,v){face(u+d,v+d,w,h,project(x,y,z),[w*4.7,w*.8],[0,h*4.75],0);face(u+d+w,v+d,d,h,project(x+w,y,z),[d*2.5,-d*1.5],[0,h*4.75],.23);face(u+d,v,w,d,project(x,y,z+d),[w*4.7,w*.8],[-d*2.5,d*1.5],.04)}
 const modern=img.height===img.width&&img!==defaultSkin;
 block(-4,20,0,4,12,4,0,16);block(0,20,0,4,12,4,modern?16:0,modern?48:16);
 block(-8,8,0,4,12,4,40,16);block(-4,8,0,8,12,4,16,16);block(4,8,0,4,12,4,modern?32:40,modern?48:16);block(-4,0,-2,8,8,8,0,0)}
function faceCanvas(canvas,img){const c=canvas.getContext('2d');c.imageSmoothingEnabled=false;const s=img.width/64;c.clearRect(0,0,32,32);c.drawImage(img,8*s,8*s,8*s,8*s,0,0,32,32);if(img!==defaultSkin)c.drawImage(img,40*s,8*s,8*s,8*s,0,0,32,32)}

