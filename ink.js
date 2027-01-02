// Draws the holiday things and turns them into dot pictures, so they match the rest of the world.
window.Ink=(()=>{
const O='#5b4159',K=6,PI=Math.PI,{sin,cos,min,max,abs,hypot,sqrt}=Math;
const hex=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16)),mix=(a,b,k)=>{a=hex(a);b=hex(b);return'#'+a.map((v,i)=>Math.round(v+(b[i]-v)*k).toString(16).padStart(2,'0')).join('')};
const dk=(c,k=.28)=>mix(c,'#7a4a86',k),lt=(c,k=.4)=>mix(c,'#fffaf0',k);
const raw=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
// draws big, then keeps the strongest color of every little square, so it comes out as clean dots with one dot of ink around it
const INK_=[91,65,89];
function dots(w,h,f){w=Math.ceil(w);h=Math.ceil(h);const k=8,b=raw(w*k,h*k),q=b.getContext('2d',{willReadFrequently:true});q.scale(k,k);q.lineCap=q.lineJoin='round';f(q);const d=q.getImageData(0,0,w*k,h*k).data,c=raw(w,h),g=c.getContext('2d'),im=g.createImageData(w,h),o=im.data,isInk=new Uint8Array(w*h);
for(let y=0;y<h;y++)for(let x=0;x<w;x++){const m=new Map();let on=0;for(let j=0;j<k;j++)for(let i=0;i<k;i++){const p=((y*k+j)*w*k+x*k+i)*4;if(d[p+3]<128)continue;on++;const ink=Math.abs(d[p]-91)+Math.abs(d[p+1]-65)+Math.abs(d[p+2]-89)<40,key=ink?-1:(d[p]>>4)<<8|(d[p+1]>>4)<<4|d[p+2]>>4;let e=m.get(key);if(!e)m.set(key,e=[0,0,0,0]);e[0]++;e[1]+=d[p];e[2]+=d[p+1];e[3]+=d[p+2]}if(on<k*k*.45)continue;let B=null,bs=0,bk=0;for(const [key,e] of m){const v=e[0]*(key===-1?1.35:1);if(v>bs){bs=v;B=e;bk=key}}const p=(y*w+x)*4;if(bk===-1){[o[p],o[p+1],o[p+2]]=INK_;isInk[y*w+x]=1}else{o[p]=B[1]/B[0];o[p+1]=B[2]/B[0];o[p+2]=B[3]/B[0]}o[p+3]=255}
const A=(x,y)=>x>=0&&y>=0&&x<w&&y<h&&o[(y*w+x)*4+3]&&!isInk[y*w+x],add=[];for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(!o[(y*w+x)*4+3]&&(A(x+1,y)||A(x-1,y)||A(x,y+1)||A(x,y-1)))add.push((y*w+x)*4);for(const p of add){[o[p],o[p+1],o[p+2]]=INK_;o[p+3]=255}g.putImageData(im,0,0);return c}
const art=(w,h,f)=>dots(w,h,f);
// ---- drawing helpers: P starts a shape, then f(color) fills it, shades it and inks it
let g;
const sh=(f,c,o={})=>{g.beginPath();f(g);g.fillStyle=c;g.fill();if(o.s!==0||o.in){g.save();g.clip();const [x,y,r]=o.at||[0,0,0];if(r&&o.s!==0){g.fillStyle=o.sc||dk(c,.3);g.globalAlpha=o.s||.55;g.beginPath();g.rect(-99,-99,300,300);g.ellipse(x-r*.3,y-r*.3,r*1.05,r*1.02,0,0,7);g.fill('evenodd')}g.globalAlpha=1;if(o.in)o.in(g);g.restore();g.beginPath();f(g)}if(o.l!==0){g.strokeStyle=o.lc||O;g.lineWidth=o.l||.9;g.stroke()}};
const ball=(x,y,r,c,o={})=>sh(k=>k.ellipse(x,y,r,o.ry||r,o.a||0,0,7),c,{at:[x,y,r],...o});
const box=(x,y,w,h,c,r=1,o={})=>sh(k=>k.roundRect(x,y,w,h,r),c,{in:k=>{k.fillStyle=dk(c,.3);k.globalAlpha=.5;k.fillRect(x+w*.72,y,w*.3,h);k.globalAlpha=1;o.in2&&o.in2(k)},...o});
const line=(p,c=O,w=.9)=>{g.beginPath();p.forEach((q,i)=>i?q.length>2?g.quadraticCurveTo(...q):g.lineTo(...q):g.moveTo(...q));g.strokeStyle=c;g.lineWidth=w;g.stroke()};
const poly=(p,c,o={})=>sh(k=>{p.forEach((q,i)=>i?q.length>4?k.bezierCurveTo(...q):q.length>2?k.quadraticCurveTo(...q):k.lineTo(...q):k.moveTo(...q));if(o.open!==1)k.closePath()},c,o);
const star=(x,y,r,c,o={})=>sh(k=>{for(let i=0;i<10;i++){const a=-PI/2+i*PI/5+(o.a||0),R=i%2?r*.5:r;k[i?'lineTo':'moveTo'](x+cos(a)*R,y+sin(a)*R)}k.closePath()},c,{s:0,...o});
const heart=(x,y,r,c,o={})=>sh(k=>{k.moveTo(x,y+r);k.bezierCurveTo(x-r*1.7,y-r*.1,x-r*.9,y-r*1.25,x,y-r*.35);k.bezierCurveTo(x+r*.9,y-r*1.25,x+r*1.7,y-r*.1,x,y+r)},c,{at:[x,y,r*1.1],...o});
const dot=(x,y,r,c)=>{g.beginPath();g.ellipse(x,y,r,r,0,0,7);g.fillStyle=c;g.fill()};
const face=(x,y,k=1,c=O)=>{dot(x-2*k,y,.62*k,c);dot(x+2*k,y,.62*k,c);line([[x-.9*k,y+1.1*k],[x,y+2*k,x+.9*k,y+1.1*k]],c,.5*k);g.globalAlpha=.6;dot(x-3.4*k,y+1.2*k,.8*k,'#f58a92');dot(x+3.4*k,y+1.2*k,.8*k,'#f58a92');g.globalAlpha=1};
const pic=(w,h,f,k)=>art(w,h,q=>{const was=g;g=q;f(q);g=was},k);
// leafy tops: bumps all round with a few curls inside
function puff(L,C,o={}){const all=k=>{for(const [x,y,r] of L){k.moveTo(x+r,y);k.arc(x,y,r,0,7)}};g.beginPath();all(g);g.strokeStyle=O;g.lineWidth=1.8;g.stroke();g.fillStyle=C[1];g.fill();g.save();g.beginPath();all(g);g.clip();g.fillStyle=C[0];g.globalAlpha=.75;const bx=L.reduce((a,l)=>[min(a[0],l[0]-l[2]),min(a[1],l[1]-l[2]),max(a[2],l[0]+l[2]),max(a[3],l[1]+l[2])],[99,99,-99,-99]),w=bx[2]-bx[0],h=bx[3]-bx[1];g.beginPath();g.rect(-9,-9,200,200);g.ellipse(bx[0]+w*.4,bx[1]+h*.36,w*.55,h*.56,0,0,7);g.fill('evenodd');g.globalAlpha=1;for(const [x,y,r] of L){g.fillStyle=C[2];g.globalAlpha=.9;g.beginPath();g.ellipse(x-r*.28,y-r*.36,r*.5,r*.36,-.4,0,7);g.fill()}g.globalAlpha=.9;g.fillStyle=C[3];const t=L[L.length-1];g.beginPath();g.ellipse(t[0]-t[2]*.36,t[1]-t[2]*.46,t[2]*.26,t[2]*.16,-.5,0,7);g.fill();g.globalAlpha=1;g.restore();
for(const [x,y,a,r] of o.curl||[]){g.beginPath();g.arc(x,y,r||4,a,a+1.5);g.strokeStyle=mix(C[0],O,.55);g.lineWidth=.7;g.stroke()}}
const trunk=(x,y,h,w=6)=>poly([[x-w*.36,y],[x-w*.34,y+h*.7,x-w*.9,y+h],[x+w*.9,y+h],[x+w*.34,y+h*.7,x+w*.36,y]],'#a97f6b',{in:()=>{g.fillStyle='#8a5f63';g.globalAlpha=.7;g.fillRect(x+.6,y,w,h);g.globalAlpha=1;line([[x-.8,y+h*.35],[x-1,y+h*.75]],'#8a5f63',.6)}});
const pine=(C,f)=>pic(40,58,()=>{trunk(20,44,11,6);for(const [y,w,h] of[[32,16,17],[21,13,16],[9,9.5,16]])poly([[20,y-5],[20+w*.5,y+h*.35,20+w,y+h-2],[20+w*.75,y+h+1.5,20+w*.5,y+h-.8],[20+w*.25,y+h+2,20,y+h],[20-w*.25,y+h+2,20-w*.5,y+h-.8],[20-w*.75,y+h+1.5,20-w,y+h-2],[20-w*.5,y+h*.35,20,y-5]],C[1],{in:()=>{g.fillStyle=C[0];g.globalAlpha=.7;g.fillRect(23,0,20,60);g.globalAlpha=1;if(C[4]){g.fillStyle=C[4];g.beginPath();g.ellipse(18,y-1,w*.62,h*.34,0,0,7);g.fill()}}});f&&f()});
return{O,PI,mix,dk,lt,pic,sh,ball,box,line,poly,star,heart,dot,face,puff,trunk,pine,G:()=>g}
})();
