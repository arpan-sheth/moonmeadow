import skia, numpy as np, math
R=np.random.default_rng(7); W,H=1360,1000
S=1.5; surf=skia.Surface(int(W*S),int(H*S)); c=surf.getCanvas(); c.scale(S,S)
def col(h,a=1):
    h=h.lstrip('#'); return skia.Color(int(h[:2],16),int(h[2:4],16),int(h[4:],16),int(255*a))
def P(h,a=1,b=0,mode=None,stroke=0):
    p=skia.Paint(AntiAlias=True,Color=col(h,a))
    if b:p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,b))
    if mode:p.setBlendMode(mode)
    if stroke:p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(stroke);p.setStrokeCap(skia.Paint.kRound_Cap)
    return p
M=skia.BlendMode.kMultiply; SC=skia.BlendMode.kScreen
def samp(p,n=14,closed=False):
    p=np.array(p,float)
    q=np.vstack([p[-1],p,p[0],p[1]]) if closed else np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]])
    o=[]
    for i in range(1,len(q)-2):
        t=np.linspace(0,1,n,endpoint=False)[:,None];a,b,d,e=q[i-1:i+3]
        o.append(.5*(2*b+(d-a)*t+(2*a-5*b+4*d-e)*t*t+(3*b-a-3*d+e)*t**3))
    if not closed:o.append(p[-1:])
    return np.vstack(o)
def poly(a):
    k=skia.Path();k.moveTo(*map(float,a[0]))
    for x in a[1:]:k.lineTo(float(x[0]),float(x[1]))
    k.close();return k
def sh(p):return poly(samp(p,14,True))
def ell(x,y,a,b):return skia.Path().addOval(skia.Rect.MakeXYWH(x-a,y-b,2*a,2*b))
def taper(s,w,head=.15,pw=.8):
    n=len(s);d=np.gradient(s,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-6
    N=np.stack([-d[:,1],d[:,0]],1);t=np.linspace(0,1,n)
    ww=w/2*np.minimum(1,t/head+.12)*np.minimum(1,((1-t)/(1-head))**pw+.03)
    return poly(np.vstack([s+N*ww[:,None],(s-N*ww[:,None])[::-1]]))
def wob(n,a):
    k=max(3,n//14);return np.stack([np.interp(np.linspace(0,1,n),np.linspace(0,1,k),R.normal(0,a,k)) for _ in 'xy'],1)
INK='#8a5058'
def sk(p,w=2.4,h=INK,a=.6,n=2,j=1.3,closed=False):
    s=samp(p,16,closed)
    if closed:s=np.vstack([s,s[:12]])
    for i in range(n):
        m=len(s);u=int(m*R.uniform(0,.1)) if i else 0;v=m-int(m*R.uniform(0,.12)) if i else m
        q=s[u:v]+wob(v-u,j if i else j*.5)
        c.drawPath(taper(q,w*(1 if i==0 else .6),.3,.6),P(h,a*(1 if i==0 else .6)))
def jelly(k,base,dark,light='#ffffff',rim=16,a=.95,gloss=()):
    b=k.getBounds();c.drawPath(k,P(base,a));c.save();c.clipPath(k,True)
    g=skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([(b.left(),b.top()),(b.right(),b.bottom())],[col(light,.45),col(base,0),col(dark,.5)]));c.drawPath(k,g)
    c.drawPath(k,P(dark,.5,rim*.45,None,rim))
    c.drawPath(k,P(light,.5,1.6,None,3.5))
    for x,y,w,h,r in gloss:
        c.save();c.translate(x,y);c.rotate(r);c.drawPath(ell(0,0,w,h),P('#ffffff',.75,max(1,h*.28)));c.restore()
    c.restore()
def clip(k,items):
    c.save();c.clipPath(k,True)
    for q,p in items:c.drawPath(q,p)
    c.restore()
def mix(a,b,t):
    a=[int(a[i:i+2],16) for i in(1,3,5)];b=[int(b[i:i+2],16) for i in(1,3,5)]
    return '#'+''.join('%02x'%int(max(0,min(255,x+(y-x)*t))) for x,y in zip(a,b))
def wash(x,y,r,h,a):
    for i in range(4):
        t=np.linspace(0,2*np.pi,11)[:-1];q=np.stack([x+np.cos(t)*r*R.uniform(.75,1.15,10),y+np.sin(t)*r*.8*R.uniform(.75,1.15,10)],1)
        k=sh(q);c.drawPath(k,P(h,a*.4,r*.1));c.drawPath(k,P(h,a*.35,1.5,None,2))
def flower(x,y,r,h,d,rot=0):
    c.save();c.translate(x,y);c.rotate(rot)
    for i in range(5):
        c.save();c.rotate(i*72);k=sh([(0,0),(-r*.42,-r*.5),(-r*.3,-r*.98),(0,-r*.88),(r*.32,-r),(r*.42,-r*.5)])
        jelly(k,h,d,rim=r*.25,gloss=[(-r*.12,-r*.68,r*.1,r*.2,15)]);sk([(-r*.05,-r*.1),(-r*.42,-r*.5),(-r*.3,-r*.98),(0,-r*.88),(r*.32,-r),(r*.42,-r*.5),(r*.05,-r*.1)],max(1,r*.05),a=.55,j=r*.015);c.restore()
    c.drawPath(ell(0,0,r*.17,r*.17),P('#f6d27a',1));c.drawPath(ell(-r*.05,-r*.05,r*.06,r*.06),P('#ffffff',.9));c.restore()
def lerpg(G,u):
    G=[samp(g,12) for g in G];x=u*(len(G)-1);i=min(int(x),len(G)-2);return G[i]+(G[i+1]-G[i])*(x-i)
def hair(s,w,top,bot,a=.9,hl=True):
    k=taper(s,w,.25,.7);y0,y1=170,760
    g=skia.GradientShader.MakeLinear([(0,y0),(0,y1)],[col(top,a),col(mix(top,bot,.35),a),col(bot,a)],[0,.5,1]);c.drawPath(k,skia.Paint(AntiAlias=True,Shader=g))
def bundle(G,n,w,lo,hi):
    us=np.sort(R.uniform(0,1,n));R.shuffle(us)
    for u in us:
        t=R.uniform();s=lerpg(G,u)+wob(len(samp(G[0],12)),2.2);m=int(len(s)*R.uniform(.82,1));hair(s[:m],w*R.uniform(.5,1.2),mix(lo[0],hi[0],t),mix(lo[1],hi[1],t))
# ---------- ground
c.clear(col('#fff9f4'))
wash(400,360,330,'#f9cfd2',.28);wash(180,250,170,'#fbe2c6',.4);wash(640,300,150,'#dcd6ee',.45);wash(130,640,190,'#cfe0cc',.5);wash(660,720,190,'#cfe2df',.5)
for i in range(16):
    x=R.uniform(30,780);y=R.uniform(40,600);c.save();c.translate(x,y);c.rotate(R.uniform(0,180));c.drawPath(ell(0,0,9,5),P('#f3a9b5',.45,.8));c.restore()
c.drawPath(ell(400,330,238,250),P('#ffffff',.35,22));sk([(400+240*math.cos(t),335+248*math.sin(t)) for t in np.linspace(2.5,6.9,14)],2,'#cf98a0',.45,3,3)
# ---------- back hair
Lb=[(400,170),(300,200),(262,330),(262,480),(230,620),(206,780)],[(400,175),(330,240),(310,380),(320,520),(300,680),(300,800)]
def mir(G,dx=0):return [[(800-x+dx,y) for x,y in g] for g in G]
back=sh([(400,166),(300,190),(258,320),(262,480),(236,610),(222,730),(320,760),(400,640),(480,760),(578,730),(564,610),(538,480),(542,320),(500,190)])
c.drawPath(back,P('#7d5670',.85,4))
for G in(Lb,mir(Lb)):bundle(G,60,24,('#5d3c56','#d98299'),('#93687f','#f3adba'))
# ---------- neck
neck=sh([(352,440),(356,520),(338,580),(280,620),(400,680),(520,620),(462,580),(444,520),(448,440)])
c.drawPath(neck,P('#fbdccb'));clip(neck,[(sh([(330,430),(352,500),(400,536),(450,500),(470,430)]),P('#d9897f',.55,9)),(ell(345,560,14,70),P('#e5a090',.5,9)),(ell(462,560,12,70),P('#e5a090',.45,9)),(ell(400,565,22,22),P('#ffffff',.3,9))])
# ---------- top
top=sh([(340,560),(400,582),(460,560),(480,640),(505,800),(510,1010),(290,1010),(295,800),(320,640)])
jelly(top,'#8c6c91','#573c62','#d9bddc',26,1,[(372,680,7,46,6)])
for x in range(306,500,13):sk([(400+(x-400)*.62,592),(400+(x-400)*.85,720),(x,1000)],1.4,'#4f3557',.3,1)
col_=sh([(345,548),(400,570),(455,548),(462,590),(400,615),(338,590)]);jelly(col_,'#9a7a9f','#5d4168','#e6cfe8',9,1,[(368,578,16,4,14)])
sk([(345,548),(400,570),(455,548)],2.4);sk([(338,590),(400,615),(462,590)],2)
# ---------- jelly jacket
for m in(0,1):
    c.save()
    if m:c.translate(800,0);c.scale(-1,1)
    j=sh([(338,572),(290,592),(212,626),(166,690),(142,820),(128,1010),(322,1010),(330,860),(316,720),(322,640)])
    jelly(j,'#f3a7b6','#cf6480','#fff1f1',40,.88,[(212,668,42,8,-32),(180,760,7,52,9),(306,790,5,60,-3)])
    clip(j,[(sh([(226,760),(214,860),(218,1010),(196,1010),(200,860)]),P('#b9516f',.45,7)),(sh([(290,640),(262,720),(280,760),(300,700)]),P('#c65c7a',.35,9)),(ell(262,940,34,60),P('#ffd9cf',.7,20))])
    lap=sh([(340,566),(300,590),(280,620),(300,690),(328,760),(332,680),(340,610)]);jelly(lap,'#fbc9cf','#dc7f95','#ffffff',12,.95,[(304,625,4,22,-12)])
    sk([(338,572),(290,592),(212,626),(166,690),(142,820),(128,1000)],3.2,n=3,j=2);sk([(300,590),(280,620),(300,690),(328,760),(332,680),(340,610)],2.2);sk([(328,760),(330,860),(322,1000)],2.6)
    sk([(226,740),(212,850),(214,1000)],2.4);sk([(166,730),(186,722),(200,730)],1.5);sk([(160,760),(182,748)],1.4);sk([(240,650),(228,680),(230,700)],1.4)
    c.restore()
for x,y,r,q in[(232,862,24,10),(262,898,17,40)]:flower(x,y,r,'#fff4ea','#eeb3a8',q)
# ---------- head
c.save();c.translate(400,480);c.rotate(-3.5);c.translate(-400,-480)
face=sh([(293,320),(298,385),(317,430),(350,465),(384,485),(400,488),(416,485),(450,465),(483,430),(502,385),(507,320),(490,240),(400,205),(310,240)])
c.drawPath(face,P('#ffe6d9'))
clip(face,[(face,P('#e79a8c',.42,12,None,24)),(ell(400,235,120,38),P('#c97f80',.45,16)),(ell(318,412,34,24),P('#f58d92',.42,13)),(ell(482,412,34,24),P('#f58d92',.42,13)),
 (ell(347,350,40,22),P('#e7a294',.33,9)),(ell(453,350,40,22),P('#e7a294',.33,9)),(sh([(410,350),(420,395),(424,425),(412,430),(408,395)]),P('#dd9384',.42,5)),
 (ell(400,434,17,5),P('#cf7a70',.5,4)),(ell(400,474,20,5),P('#e39c8e',.5,5)),(ell(398,378,5,34),P('#ffffff',.6,5)),(ell(400,479,12,4),P('#ffffff',.4,3)),(ell(330,398,14,6),P('#ffffff',.5,5)),(ell(470,398,14,6),P('#ffffff',.5,5))])
# nose
c.drawPath(ell(400,417,13,10),P('#f7a79f',.45,5));c.drawPath(ell(398,412,4.5,3.5),P('#ffffff',.95,1.4))
for s in(-1,1):
    sk([(400+s*18,416),(400+s*20,424),(400+s*14,429)],1.8,'#b8665f',.6,2,.5);sk([(400+s*13,427),(400+s*8,424.5),(400+s*4,427.5)],2.8,'#9a4a4c',.75,1,.2)
# mouth
ul=sh([(372,449),(388,442),(396,440),(400,442),(404,440),(412,442),(429,447),(412,450),(400,451),(388,450)]);ll=sh([(376,450),(400,452),(425,448),(414,460),(400,464),(387,461)])
c.drawPath(ul,P('#d5707c',.8,.8));c.drawPath(ll,P('#ee929a',.85,1));c.drawPath(ell(400,457,10,2.2),P('#ffffff',.75,1))
sk([(370,448),(386,450),(400,451),(414,450),(431,445)],2.4,'#8c3f4c',.8,2,.4)
# eyes
for m in(0,1):
    c.save()
    if m:c.translate(800,0);c.scale(-1,1)
    up=[(380,373),(370,352),(350,340),(328,345),(311,364)];lo=[(311,364),(326,380),(348,385),(368,380),(380,373)]
    e=poly(np.vstack([samp(up),samp(lo)]));c.drawPath(e,P('#fffaf5'));c.save();c.clipPath(e,True)
    ix=350 if not m else 346;iy=363
    I=ell(ix,iy,20.5,22.5);c.drawPath(I,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([(0,iy-22),(0,iy+22)],[col('#3f5f58'),col('#6f9c86'),col('#cfe6b8')])))
    for q in range(34):
        t=q/34*6.283;r1,r2=9,R.uniform(14,20);c.drawLine(ix+math.cos(t)*r1,iy+math.sin(t)*r1,ix+math.cos(t)*r2,iy+math.sin(t)*r2,P('#eef7d4' if math.sin(t)>0 else '#2f4a48',.35,.4,None,1.1))
    c.drawPath(I,P('#33484a',.8,1,None,2.6));c.drawPath(ell(ix,iy,8,9),P('#2c2430',1,.8))
    c.drawPath(sh([(308,334),(345,328),(384,342),(384,364),(350,350),(312,366)]),P('#7a4a5a',.5,4))
    s=-1 if not m else 1
    c.drawPath(ell(ix+s*8,iy-8,6,6.5),P('#ffffff',.97,.5));c.drawPath(ell(ix-s*8,iy+10,3.2,3),P('#ffffff',.85,.6));c.drawPath(ell(378,373,4,4),P('#f0a09c',.7,1));c.restore()
    S1=samp(up);k=taper(S1[::-1],9,.35,.7);c.drawPath(k,P('#50303f',.92,.5))
    for x,y,dx,dy in[(312,363,-11,-6),(316,357,-11,-10),(322,350,-9,-12),(331,344,-6,-12),(342,340,-3,-11)]:c.drawPath(taper(samp([(x,y),(x+dx*.6,y+dy*.35),(x+dx,y+dy)]),3.4,.1),P('#50303f',.8))
    for x,y in[(324,380),(334,383.5),(344,385)]:c.drawPath(taper(samp([(x,y),(x-1.5,y+3),(x-3.5,y+5)]),1.6,.1),P('#7a4a50',.55))
    sk([(318,372),(328,381),(348,386),(368,381)],1.5,'#a8605f',.55,1,.3);sk([(376,350),(355,331),(332,333),(313,348)],1.8,'#a8605f',.6,2,.6)
    for q in range(26):
        t=q/25;b=samp([(377,325),(350,311),(326,311),(302,325)],10);i=int(t*(len(b)-3));x,y=b[i];c.drawPath(taper(samp([(x+2,y+4-t*2),(x-4,y),(x-10,y-1+t*3)]),2.6,.2),P('#7d5670',.6))
    c.restore()
for q in range(16):
    x=R.choice([R.uniform(312,340),R.uniform(460,488),R.uniform(385,415)]);c.drawPath(ell(x,R.uniform(398,418),1.1,1),P('#c9705f',.35,.4))
sk([(296,350),(299,388),(318,432),(350,466),(385,486),(400,489),(416,486),(450,466),(482,432),(501,388),(504,350)],2.6,n=3,j=1)
# front hair
F=[[(410,176),(392,205),(374,240),(356,272),(340,296),(326,308)],[(408,174),(362,200),(328,250),(306,310),(296,370),(294,420)],[(404,170),(326,186),(278,270),(272,380),(278,500),(250,620)],[(400,168),(312,184),(256,300),(258,440),(236,590),(212,740)]]
for G in(F,mir(F,18)):bundle(G,70,17,('#5f3f58','#dd8aa0'),('#a37a90','#f8bcc5'))
for G in(F,mir(F,18)):
    for u in R.uniform(0,1,26):
        s=lerpg(G,u)+wob(61,2);c.drawPath(taper(s,1.8,.3,.6),P(R.choice(['#472b41','#74485f']),.45))
    for u in R.uniform(.25,1,24):
        s=lerpg(G,u)+wob(61,1.5);i=int(R.uniform(13,19));c.drawPath(taper(s[i:i+11],R.uniform(3,7),.5,.6),P('#ffe3ea',.5,1.2))
for i in range(14):
    s=-1 if i%2 else 1;x=400+s*R.uniform(5,110);y=172+abs(x-400)*.2;sk([(x,y),(x+s*R.uniform(5,25),y-R.uniform(4,16)),(x+s*R.uniform(25,60),y+R.uniform(0,30))],1.2,'#74485f',.5,1)
lf=sh([(520,300),(556,290),(584,312),(552,322)]);jelly(lf,'#b9cf9c','#7c9a69',rim=8,gloss=[(552,300,12,2.5,5)]);sk([(520,300),(556,290),(584,312),(552,322),(524,306)],1.6,'#66804f')
flower(522,318,42,'#fff1ec','#f1a3a8',12)
c.restore()
# ---------- Miso
c.save();c.translate(612,838)
tail=samp([(70,150),(120,110),(112,40),(134,10)]);c.drawPath(taper(tail,36,.3,.35),P('#fff3e6'))
bd=sh([(-62,180),(-70,90),(-40,40),(40,40),(72,90),(66,180)]);c.drawPath(bd,P('#fff3e6'));clip(bd,[(bd,P('#e0a58c',.45,10,None,22)),(ell(40,120,30,60),P('#eeb48f',.7,12))])
hd=sh([(-80,0),(-76,-46),(-68,-98),(-30,-64),(0,-68),(30,-64),(68,-98),(76,-46),(80,0),(54,46),(0,62),(-54,46)])
c.drawPath(hd,P('#fff6ec'));clip(hd,[(sh([(8,-120),(90,-120),(90,-10),(52,-14),(26,-40)]),P('#eeb48f',.85,6)),(hd,P('#dc9b86',.42,8,None,18)),(sh([(-64,-86),(-66,-48),(-42,-58)]),P('#f3a9a8',.8,3)),(sh([(64,-86),(66,-48),(42,-58)]),P('#e88f8f',.8,3)),(ell(-50,22,16,9),P('#f7a3a3',.45,6)),(ell(50,22,16,9),P('#f7a3a3',.45,6))])
for i in range(150):
    t=R.uniform(0,6.283);r=R.uniform(.8,1);x,y=math.cos(t)*76*r,math.sin(t)*54*r-2;c.drawPath(taper(samp([(x,y),(x*1.05,y*1.07+2),(x*1.1,y*1.12+4)]),2,.2),P(R.choice(['#ffffff','#d59a80','#fff6ec']),.5))
for x in(-32,32):
    e=ell(x,2,18,16);c.drawPath(e,P('#f0cf76'));clip(e,[(e,P('#a87a3a',.6,3,None,7)),(ell(x,4,5.5,14),P('#2f2530',1,.6)),(sh([(x-22,-20),(x+22,-20),(x+22,-3),(x-22,-3)]),P('#fff1e2',1)),(ell(x-6,3,3.2,3.2),P('#ffffff',.95))]);sk([(x-20,-1),(x-6,-4),(x+8,-4),(x+20,-1)],3.6,'#5c3a42',.9,1,.3)
    sk([(x-17,6),(x,19),(x+17,6)],1.4,a=.5,n=1)
c.drawPath(sh([(-8,18),(8,18),(0,27)]),P('#e58a92',.95,.6));sk([(0,27),(0,34)],1.6,n=1);sk([(-16,38),(-7,39),(0,34),(7,39),(16,38)],2,a=.8,n=1)
for s in(-1,1):
    for y in(24,32):sk([(s*40,y),(s*75,y-3),(s*104,y+2)],1.2,a=.5,n=1)
sk([(-80,4),(-76,-46),(-68,-98),(-30,-64),(0,-68),(30,-64),(68,-98),(76,-46),(80,4)],2.6);sk([(-80,4),(-54,46),(-10,60)],2.2);sk([(80,4),(54,46),(10,60)],2.2);sk([(-62,170),(-68,95),(-46,52)],2.4);sk([(64,170),(70,95),(46,52)],2.4);sk([(88,140),(134,108),(128,40),(140,10)],2)
c.restore()
# ---------- panel
F_=skia.Typeface.MakeFromFile('hand.ttf')
def tx(s,x,y,z,h='#7a444e',cen=False):
    f=skia.Font(F_,z)
    if cen:x-=f.measureText(s)/2
    c.drawString(s,x,y,f,P(h))
def rr(x,y,w,h,r):return skia.Path().addRoundRect(skia.Rect.MakeXYWH(x,y,w,h),r,r)
def box(x,y,w,h,r,lw=2,ink=INK,a=.6,n=2):sk([(x+r,y),(x+w/2,y-1),(x+w-r,y),(x+w,y+r),(x+w+1,y+h/2),(x+w,y+h-r),(x+w-r,y+h),(x+w/2,y+h+1),(x+r,y+h),(x,y+h-r),(x-1,y+h/2),(x,y+r)],lw,ink,a,n,closed=True)
c.drawPath(rr(850,52,462,900,34),P('#c77f8c',.28,16));p=rr(844,44,470,900,34);c.drawPath(p,P('#fff3f1',.94));clip(p,[(p,P('#f3b3bd',.55,12,None,26)),(ell(1080,64,190,8),P('#ffffff',.9,5))]);box(844,44,470,900,34,lw=2.6,n=3,a=.55)
tx('Dress up',880,106,46);flower(1268,92,22,'#fbc4cb','#e0859a',20)
xs=878
for i,t in enumerate(['Everything','Hair','Clothes','Shoes','Extras']):
    w=skia.Font(F_,22).measureText(t)+26;k=rr(xs,128,w,42,21)
    if i==0:jelly(k,'#ef9db0','#cf6480',rim=12,gloss=[(xs+w/2,137,w*.34,3,0)])
    else:c.drawPath(k,P('#ffffff',.65))
    tx(t,xs+w/2,157,22,'#5e2436' if i==0 else '#8a5058',True);xs+=w+6
def it(p,b,d,gl=(),lines=()):
    k=sh(p);jelly(k,b,d,rim=11,gloss=gl);sk(p,1.9,closed=True,n=2,j=.8)
    for l in lines:sk(l,1.4,a=.5,n=1,j=.5)
def g0():
    it([(-18,-44),(-46,-32),(-60,28),(-42,34),(-36,46),(36,46),(42,34),(60,28),(46,-32),(18,-44),(0,-36)],'#f3a7b6','#cf6480',[(-42,-6,3,16,12),(-20,-26,10,2.500,-20)],[[(0,-34),(1,45)],[(-34,-8),(-36,42)],[(34,-8),(36,42)]])
def g1():
    it([(-16,-42),(-44,-30),(-60,26),(-44,34),(-34,8),(-34,44),(34,44),(34,8),(44,34),(60,26),(44,-30),(16,-42),(0,-36)],'#fbe9cf','#d9b083',[(-40,-6,3,14,14)],[[(x,-26),(x-3,0),(x+2,40)] for x in(-22,-8,8,22)])
def g2():
    it([(-20,-50),(-14,-30),(-20,-6),(-46,46),(0,54),(46,46),(20,-6),(14,-30),(20,-50),(8,-38),(-8,-38)],'#cfc6ea','#8f82bd',[(-22,22,3,16,20)],[[(-20,-6),(0,-2),(20,-6)],[(-8,0),(-18,46)],[(8,0),(16,46)]])
def g3():
    it([(-28,-50),(28,-50),(34,0),(38,50),(10,52),(1,-14),(-9,52),(-38,50),(-34,0)],'#b9cbad','#728b6c',[(-24,0,3,24,4)],[[(-28,-40),(28,-40)],[(20,-34),(26,-18)]])
def g4():
    it([(-20,-46),(20,-46),(34,0),(52,44),(20,52),(-20,52),(-52,44),(-34,0)],'#9a7a9f','#573c62',[(-28,10,3,20,16)],[[(-10,-38),(-20,50)],[(8,-38),(16,50)],[(-20,-36),(20,-36)]])
def g5():
    for x in(-30,26):
        c.save();c.translate(x,0);it([(-16,-42),(14,-42),(14,8),(30,22),(30,40),(-18,40),(-17,0)],'#a88a94','#5f4350',[(-6,-14,3,18,0),(18,24,7,2.500,20)],[[(-16,-32),(14,-32)],[(-2,-10),(12,-8)],[(-2,2),(13,4)],[(-18,32),(30,32)]]);c.restore()
def g6():flower(0,4,44,'#fff1ec','#f1a3a8',8)
def g7():
    sk([(-36,-8),(-20,-50),(20,-50),(36,-8)],5,'#9b6a55',.8);it([(-42,-14),(42,-14),(46,40),(0,48),(-46,40)],'#d6a88a','#96664e',[(-26,8,3,14,4)],[[(-42,-12),(-20,14),(0,18),(20,14),(42,-12)]]);c.drawPath(ell(0,18,5,5),P('#f6d27a'))
def g8():
    for s in(-1,1):it([(0,0),(s*22,-24),(s*48,-22),(s*50,18),(s*24,18)],'#f6c3a4','#d18062',[(s*32,-12,8,2.500,0)],[[(0,0),(s*30,-2)]])
    it([(-9,-10),(9,-10),(10,10),(-10,10)],'#f6c3a4','#d18062');it([(-6,10),(-22,48),(-8,44),(0,14)],'#f6c3a4','#d18062');it([(6,10),(22,48),(8,44),(0,14)],'#f6c3a4','#d18062')
for i,(g,n) in enumerate([(g0,'Rose jacket'),(g1,'Oat sweater'),(g2,'Lilac dress'),(g3,'Sage trousers'),(g4,'Plum skirt'),(g5,'Lake boots'),(g6,'Flower clip'),(g7,'Satchel'),(g8,'Peach ribbon')]):
    x=878+i%3*136;y=190+i//3*182;on=i in(0,6);k=rr(x,y,128,170,20);c.drawPath(k,P('#ffffff' if not on else '#ffdfe3',.8));clip(k,[(k,P('#f3b3bd',.5,6,None,12))]);box(x,y,128,170,20,lw=2.8 if on else 1.7,ink='#cf5f7c' if on else INK,a=.8 if on else .4)
    c.save();c.translate(x+64,y+72);c.drawPath(ell(0,56,38,5),P('#c77f8c',.3,5));g();c.restore();tx(n,x+64,y+156,20,cen=True)
    if on:
        q=rr(x+66,y-9,58,25,12);jelly(q,'#d9607f','#a93f5f',rim=5);tx('Wearing',x+95,y+10,16,'#ffffff',True)
tx('Color',880,780,25)
for i,(b,d) in enumerate([('#f3a7b6','#cf6480'),('#f6c3a4','#d18062'),('#f7e3a8','#d1a94f'),('#b9cbad','#728b6c'),('#b5d3d6','#6a9aa3'),('#cfc6ea','#8f82bd'),('#8c6c91','#573c62')]):
    x=958+i*52;jelly(ell(x,772,19,19),b,d,rim=9,gloss=[(x-6,763,6,3,-25)])
    if i==0:sk([(x+26*math.cos(t),772+26*math.sin(t)) for t in np.linspace(0,6.3,12)],2.4,'#cf5f7c',.9)
for x,w,t,b,d,h in[(878,150,'Shuffle','#fff8f5','#eeb9bd','#8a5058'),(1040,238,'Keep this outfit','#ee93a8','#c9557a','#5e1f34')]:
    k=rr(x,828,w,66,33);jelly(k,b,d,rim=16,gloss=[(x+w/2,841,w*.36,4,0)]);box(x,828,w,66,33,lw=2,a=.5);tx(t,x+w/2,870,28,h,True)
# paper grain + save
im=surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
import cv2
rgb=im[:,:,:3].copy();h,w=rgb.shape[:2];n=cv2.GaussianBlur(R.normal(0,1,(h,w)).astype('float32'),(0,0),1.1)*9;n+=cv2.resize(R.normal(0,1,(h//40,w//40)).astype('float32'),(w,h),interpolation=cv2.INTER_CUBIC)*1.6
rgb=np.clip(rgb.astype('float32')+n[:,:,None],0,255).astype('uint8')
from PIL import Image;Image.fromarray(rgb).save('dress_up_concept.png')
