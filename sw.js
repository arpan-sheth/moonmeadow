// Keeps a copy of the game on the device so it opens with no internet.
// Online, every file still comes fresh from the website. The copy is only used when that fails.
const C='moonmeadow-1',FONT='https://fonts.googleapis.com/css2?family=Cherry+Bomb+One&family=Fredoka:wght@400;500;600&family=Pixelify+Sans:wght@500&display=swap';
const FILES=["./", "manifest.webmanifest", "icon.png", "icon-big.png", "icon-512.png", "vendor/trystero.js", "art6/avg.webp", "art6/avg2.webp", "art6/bodies.webp", "art6/broad.webp", "art6/broad2.webp", "art6/closet.webp", "art6/core.webp", "art6/curvy.webp", "art6/curvy2.webp", "art6/plus.webp", "art6/plus2.webp", "art6/slim.webp", "art6/slim2.webp", "fort/bg_day.webp", "fort/bg_fairy.webp", "fort/pet_bunny.webp", "fort/pet_bunny_m.webp", "fort/pet_cat.webp", "fort/pet_cat_m.webp", "fort/pet_dog.webp", "fort/pet_dog_m.webp", "fort/pet_dragon.webp", "fort/pet_dragon_m.webp", "fort/pet_duck.webp", "fort/pet_duck_m.webp", "fort/pet_fox.webp", "fort/pet_fox_m.webp", "fort/pet_frog.webp", "fort/pet_frog_m.webp", "fort/pet_hamster.webp", "fort/pet_hamster_m.webp", "fort/pet_turtle.webp", "fort/pet_turtle_m.webp"];
const abs=f=>new URL(f,self.registration.scope).href;
async function save(){const c=await caches.open(C);let ok=true;for(const f of FILES){try{const r=await fetch(abs(f),{cache:'no-cache'});if(!r.ok)throw 0;await c.put(abs(f),r)}catch(e){if(!await c.match(abs(f)))ok=false}}
try{const r=await fetch(FONT);if(r.ok){const t=await r.clone().text();await c.put(FONT,r);for(const b of t.split('@font-face'))if(/U\+0000-00FF/i.test(b)){const u=(b.match(/url\((https:[^)]+)\)/)||[])[1];if(u&&!await c.match(u)){const q=await fetch(u);if(q.ok)await c.put(u,q)}}}}catch(e){}
return ok}
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k.startsWith('moonmeadow-')&&k!==C)await caches.delete(k);await self.clients.claim()})()));
self.addEventListener('message',e=>{if(e.data==='save')e.waitUntil(save().then(ok=>e.source&&e.source.postMessage({t:'saved',ok})))});
self.addEventListener('fetch',e=>{const q=e.request,u=new URL(q.url);if(q.method!=='GET')return;const font=/^fonts\.(googleapis|gstatic)\.com$/.test(u.hostname),mine=q.url.startsWith(self.registration.scope);if(!font&&!mine)return;
e.respondWith((async()=>{const c=await caches.open(C),key=font?q.url:q.mode==='navigate'?abs('./'):u.origin+u.pathname,had=await c.match(key);if(font&&had)return had;
try{const net=fetch(q);net.catch(()=>{});const r=had?await Promise.race([net,new Promise((_,no)=>setTimeout(()=>no(1),6000))]):await net;if(r.ok&&mine&&FILES.some(f=>abs(f)===key))e.waitUntil(c.put(key,r.clone()).catch(()=>{}));return r}catch(x){if(had)return had;throw x}})())});
