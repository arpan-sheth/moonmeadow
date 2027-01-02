// The drawn look of the whole world: smooth shapes, plum ink lines, soft shade on the right.
// A picture made here is sharp on any screen, but still counts as its small size everywhere in the game.
window.Ink=(()=>{
const O='#5b4159',K=6,PI=Math.PI,{sin,cos,min,max,abs,hypot,sqrt}=Math;
const hex=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16)),mix=(a,b,k)=>{a=hex(a);b=hex(b);return'#'+a.map((v,i)=>Math.round(v+(b[i]-v)*k).toString(16).padStart(2,'0')).join('')};
const dk=(c,k=.28)=>mix(c,'#7a4a86',k),lt=(c,k=.4)=>mix(c,'#fffaf0',k);
const size=(c,w,h)=>{c.rw=c.width;c.rh=c.height;Object.defineProperty(c,'width',{value:w,configurable:true});Object.defineProperty(c,'height',{value:h,configurable:true});return c};
// pictures keep their small size when the game draws them
const C2=CanvasRenderingContext2D.prototype,dI=C2.drawImage;
// a small picture frame gets sharp the first time a sharp picture goes in it
const grow=x=>{const c=x.canvas,w=c.width,h=c.height;if(!c.getContext||c.rw||c.lo||w>130||h>130||!w)return;const t=x.getTransform(),o=raw(w,h);dI.call(o.getContext('2d'),c,0,0);const keep=[x.globalAlpha,x.fillStyle,x.globalCompositeOperation];c.width=w*4;c.height=h*4;x.setTransform(4,0,0,4,0,0);x.imageSmoothingEnabled=false;dI.call(x,o,0,0);x.transform(t.a,t.b,t.c,t.d,t.e,t.f);[x.globalAlpha,x.fillStyle,x.globalCompositeOperation]=keep;size(c,w,h)};
C2.drawImage=function(s,...a){if(!s||!s.rw)return dI.call(this,s,...a);grow(this);const q=s.rw/s.width,sm=this.imageSmoothingEnabled;this.imageSmoothingEnabled=true;this.imageSmoothingQuality='medium';if(a.length===2)dI.call(this,s,a[0],a[1],s.width,s.height);else if(a.length===4)dI.call(this,s,...a);else dI.call(this,s,a[0]*q,a[1]*q,a[2]*q,a[3]*q,a[4],a[5],a[6],a[7]);this.imageSmoothingEnabled=sm};
const raw=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;c.lo=1;return c};
// a small picture again, for places that read single dots
const FL=[new WeakMap(),new WeakMap()],flat=(s,k=1)=>{if(!s.rw)return s;const F=FL[k>1?1:0];let c=F.get(s);if(!c){c=raw(s.width*k,s.height*k);c.getContext('2d').drawImage(s,0,0,s.width*k,s.height*k);F.set(s,c)}return c};
function art(w,h,f,k=K){const c=raw(Math.round(w*k),Math.round(h*k)),g=c.getContext('2d');g.scale(k,k);g.lineCap=g.lineJoin='round';f(g);return size(c,w,h)}
// turns a little dot picture into smooth shapes with an ink line around it, in place
function smooth(c,line=O,lw=.85){if(c.rw)return c;const w=c.width,h=c.height,g=c.getContext('2d');if(!w||!h)return c;const d=new Uint32Array(g.getImageData(0,0,w,h).data.buffer.slice(0)),S=8,R=4,W=w*S,H=h*S,im=new ImageData(W,H),o=new Uint32Array(im.data.buffer),ws=[];
for(let s=0;s<S;s++){const u=(s+.5)/S-.5;ws.push([-1,0,1].map(k=>Math.exp(-((k-u)**2)/.56)))}
const cs=new Uint32Array(9),vs=new Float32Array(9);for(let y=0;y<h;y++)for(let x=0;x<w;x++){let same=1;const c0=d[y*w+x],N=[];for(let j=-1;j<2;j++)for(let i=-1;i<2;i++){const X=x+i,Y=y+j,v=X<0||Y<0||X>=w||Y>=h?0:d[Y*w+X];const q=v>>>24<20?0:v;N.push(q);if(q!==(c0>>>24<20?0:c0))same=0}
if(same){if(N[4])for(let b=0;b<S;b++)o.fill(N[4],(y*S+b)*W+x*S,(y*S+b)*W+x*S+S);continue}
for(let b=0;b<S;b++)for(let a=0;a<S;a++){let n=0;for(let j=0,t=0;j<3;j++)for(let i=0;i<3;i++,t++){const v=N[t],e=ws[a][i]*ws[b][j];let q=0;while(q<n&&cs[q]!==v)q++;if(q===n){cs[n]=v;vs[n]=0;n++}vs[q]+=e}let m=0;for(let q=1;q<n;q++)if(vs[q]>vs[m])m=q;o[(y*S+b)*W+x*S+a]=cs[m]}}
const big=raw(W,H);big.getContext('2d').putImageData(im,0,0);const F=raw(w*R,h*R),f=F.getContext('2d');f.imageSmoothingEnabled=true;dI.call(f,big,0,0,w*R,h*R);
const M=raw(w*R,h*R),m=M.getContext('2d');dI.call(m,F,0,0);m.globalCompositeOperation='source-in';m.fillStyle=line;m.fillRect(0,0,w*R,h*R);
c.width=w*R;c.height=h*R;for(let i=0;i<16;i++)dI.call(g,M,cos(i/8*PI)*lw*R,sin(i/8*PI)*lw*R);dI.call(g,F,0,0);g.setTransform(R,0,0,R,0,0);return size(c,w,h)}
const flip=c=>{const k=c.rw/c.width,m=raw(c.rw,c.rh),q=m.getContext('2d');q.translate(c.rw,0);q.scale(-1,1);dI.call(q,c,0,0);q.setTransform(k,0,0,k,0,0);return size(m,c.width,c.height)};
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
const tree=C=>pic(44,54,()=>{trunk(22,31,20);puff([[12,26,9.5],[32,26,9.5],[22,30,8.5],[14,17,8],[30,17,8],[22,13,11]],C,{curl:[[13,24,.5,5],[30,22,.3,5],[21,16,.6,6],[23,31,.4,4]]})});
const bush=C=>pic(20,16,()=>puff([[6,9.5,4.6],[14,9.5,4.6],[10,7,5.4]],C,{curl:[[7,8,.4,2.5],[13,9,.4,2.5]]}));
const pine=(C,f)=>pic(40,58,()=>{trunk(20,44,11,6);for(const [y,w,h] of[[32,16,17],[21,13,16],[9,9.5,16]])poly([[20,y-5],[20+w*.5,y+h*.35,20+w,y+h-2],[20+w*.75,y+h+1.5,20+w*.5,y+h-.8],[20+w*.25,y+h+2,20,y+h],[20-w*.25,y+h+2,20-w*.5,y+h-.8],[20-w*.75,y+h+1.5,20-w,y+h-2],[20-w*.5,y+h*.35,20,y-5]],C[1],{in:()=>{g.fillStyle=C[0];g.globalAlpha=.7;g.fillRect(23,0,20,60);g.globalAlpha=1;if(C[4]){g.fillStyle=C[4];g.beginPath();g.ellipse(18,y-1,w*.62,h*.34,0,0,7);g.fill()}}});f&&f()});
// ---- your house
const house=()=>pic(104,96,()=>{box(72,8,10,22,'#b07f94',1);box(70.5,5.5,13,4.5,'#8a5a78',1.4);poly([[17,46],[17,91],[87,91],[87,46]],'#fbeeda',{in:()=>{g.fillStyle='#ecd3c4';g.globalAlpha=.8;g.fillRect(73,44,20,50);g.globalAlpha=1;g.fillStyle='#d9b3a8';g.fillRect(10,87.4,90,5);for(const [x,y] of[[24,56],[40,82],[66,57],[22,83],[80,82]])line([[x,y],[x+5,y]],'#ecd3c4',1)}});
poly([[25,18],[79,18],[86,32,97,50.5],[52,55,7,50.5],[18,32,25,18]],'#ee9aae',{in:()=>{for(let r=0;r<7;r++)for(let i=-1;i<15;i++){const x=6+i*7+(r%2)*3.5,y=17+r*5.3;g.beginPath();g.arc(x+3.5,y,3.9,0,PI);g.fillStyle=['#f6b3c1','#ee9aae','#e98aa2'][(i*2+r*5+9)%3];g.fill();g.strokeStyle='#c0587a';g.lineWidth=.6;g.stroke()}g.fillStyle='#a2497a';g.globalAlpha=.22;g.beginPath();g.moveTo(70,16);g.lineTo(100,16);g.lineTo(100,56);g.lineTo(82,56);g.closePath();g.fill();g.globalAlpha=1}});
box(42.5,61,19,30.5,'#8e6474',[9,9,1,1]);box(45,64,14,27.5,'#b98a98',[7,7,0,0]);box(47.5,67,9,8,'#fbe0a2',[4.5,4.5,1,1],{l:.7});dot(56,80,1.2,'#f5d98f');
for(const x of[20.5,68.5]){box(x,60,15,14.5,'#fbdc8f',[5,5,1,1]);line([[x+7.5,60],[x+7.5,74]],'#c79a7a',1.1);line([[x,67.5],[x+15,67.5]],'#c79a7a',1.1);line([[x+2.6,71],[x+5,63.5]],'#fff6d8',1.1);box(x-1.5,74.5,18,4.2,'#8e6474',1);for(let i=0;i<5;i++)ball(x+.8+i*3.4,73.4,1.9,i%2?'#fffaf5':'#f59ab3',{l:.55,s:0})}line([[52,55],[52,58]],O,.6)});
const fence=(h,v)=>pic(18,20,()=>{const a='#fffaf5';if(h){box(.3,8,17.4,2.4,a,.6,{l:.7});box(.3,13,17.4,2.4,'#f0dfd2',.6,{l:.7})}if(v&&!h)box(7.8,0,2.6,19,'#f0dfd2',.6,{l:.7});for(const x of h?[2.6,7.6,12.6]:[7])poly([[x,18],[x,6.4],[x+1.7,4],[x+3.4,6.4],[x+3.4,18]],a,{l:.75,in:()=>{g.fillStyle='#e8d3c4';g.fillRect(x+2.2,0,2,20)}})});
const flower=(k,a,b)=>pic(12,14,()=>{line([[6,8],[6.4,11,5.6,13.4]],O,1.9);line([[6,8],[6.4,11,5.6,13.2]],'#6f9f72',1);ball(8.2,11,1.9,'#7aa886',{ry:1,a:-.5,l:.5,s:0});if(k==='rose'){ball(6,5,3.9,a);line([[4,4.4],[6,2.6,7.8,4.2],[7.4,6.6,5.4,6]],'#c9567a',.7)}else if(k==='bell'){poly([[2.6,7.6],[2.8,1.4,6,1.2],[9.2,1.4,9.4,7.6],[8,6.8],[7,8],[6,6.8],[5,8],[4,6.8]],a,{at:[6,5,4.4]});dot(6,7.2,.8,b)}else{for(let i=0;i<5;i++){const t=-PI/2+i*PI*.4;ball(6+cos(t)*2.6,5+sin(t)*2.6,1.9,a,{l:.6,s:0})}for(let i=0;i<5;i++){const t=-PI/2+i*PI*.4;dot(6+cos(t)*2.3,5+sin(t)*2.3,1.5,a)}ball(6,5,1.35,b,{l:.5,s:0})}});
const cat=(fl,w)=>{const c=pic(16,14,()=>{const a='#fff4e6',b='#f0b78e';poly([[3.2,9],[.4,8,1,3],[1.5,1.2,2.9,2.4],[3,5.6,4.6,7]],b,{l:.75,s:0});for(const x of w?[5,10]:[4,10.4])box(x-1,10,2.1,3.3,a,.9,{l:.7,s:0});ball(6.8,8.8,4.1,a,{ry:2.9,l:.75});g.fillStyle=b;g.beginPath();g.ellipse(6.4,7,1.9,1.1,0,0,7);g.fill();poly([[8.6,4.2],[8.7,.8],[10.6,2.6]],b,{l:.7,s:0});poly([[12.2,2.6],[14,.8],[14.2,4.2]],b,{l:.7,s:0});ball(11.4,5.6,3.4,a,{ry:3,l:.75});dot(10.6,5.4,.55,O);dot(13,5.4,.55,O);dot(11.9,6.5,.35,'#e8788a')});return fl?flip(c):c};
// ---- the ground: rounded paths, water with a soft edge, grass that is drawn and not dotted
function ground(w,h,f,k=2){const c=raw(w*k,h*k),q=c.getContext('2d');q.scale(k,k);q.lineCap=q.lineJoin='round';const was=g;g=q;f(q);g=was;return size(c,w,h)}
// many round dabs joined into one shape
const dabs=(L,r,c,a=1)=>{g.globalAlpha=a;g.fillStyle=c;g.beginPath();for(const [x,y,s] of L){const R=r+(s||0);g.moveTo(x+R,y);g.arc(x,y,R,0,7)}g.fill();g.globalAlpha=1};
return{O,K,PI,mix,dk,lt,size,raw,flat,art,smooth,flip,pic,sh,ball,box,line,poly,star,heart,dot,face,puff,trunk,tree,bush,pine,house,fence,flower,cat,ground,dabs,G:()=>g}
})();
