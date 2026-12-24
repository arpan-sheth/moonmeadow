import re,json,sys
t1=open('layers.py').read();t2=open('layers2.py').read()
def sw(a,b):
    global t1
    assert a in t1,a[:60]
    t1=t1.replace(a,b)
sw("ink([(450,400),(450,470),(448,560)],6);ink([(570,396),(582,470),(586,558)],6)","ink(q,6,closed=True)")
sw("ink(q[4:7],7);ink(q[7:]+[q[0]],7);","ink(q,6,closed=True);")
sw("ink([(560,358),(596,370),(640,390)","ink([(592,370),(640,390)")
sw("ink([(470,360),(430,374),(388,392)","ink([(434,374),(388,392)")
sw("ink([(470,360),(456,410),(470,470),(462,560),(456,650),(412,653),(384,628),(396,560)],8);ink([(548,356),(566,400),(566,470),(580,560),(586,652),(630,665),(668,636)],8)","ink(jl,7,closed=True);ink(jr,7,closed=True)")
t2=t2[t2.index("\nMODE='l';DARK="):]
reg="REG={};TREG={}\ndef layer(n,f,seed=5):REG[n]=f\n"
t1=t1.replace("def layer(","def _oldlayer(").replace("\nSK,SKs='#fee6d8'","\n"+reg+"SK,SKs='#fee6d8'",1)
t1=re.sub(r"json\.dump\(.*\n","",t1);t2=re.sub(r"json\.dump\(.*\n","",t2)
t2=t2.replace("def trio(","def _oldtrio(").replace("SKD='","def trio(n,f,dark,seed=5):TREG[n]=(f,dark)\nSKD='",1)
t2=t2.replace("    nk=[(470,320)","    global SEATNOW\n    SEATNOW=False\n    nk=[(470,320)",1)
t2=t2.replace("[_w(u","[_w(u")
exec(t1);exec(t2)
from PIL import Image
# ---- body shape + seated warps, in finished-drawing coordinates
YS=[405,460,550,660,800,900,1000,1180]
SHAPES={'slim':([.92,.88,.85,.86,.85,.9,.9,.97],.92),'avg':([1]*8,1),'curvy':([1.02,1.15,1.0,1.27,1.24,1.1,1.07,1.03],1.04),'plus':([1.18,1.34,1.46,1.42,1.35,1.21,1.15,1.06],1.16),'broad':([1.27,1.22,1.05,1.0,1.06,1.05,1.05,1.05],1.12)}
SHAPE='avg';SEAT=False;SEATNOW=False
st=lambda v:np.clip(v,0,1)**2*(3-2*np.clip(v,0,1))
def shape(x,y):
    ks,ka=SHAPES[SHAPE];c_=506-30*np.sin(np.pi*np.clip((y-380)/870,0,1));d=x-c_;ad=np.abs(d)
    k=np.interp(y,YS,ks);g=np.maximum(st((y-372)/33),st((ad-95)/40));k=np.where(y<405,1+(ks[0]-1)*g,k)
    up=np.minimum(ad,78)*k+np.maximum(ad-78,0)*(1+(ka-1)*np.where(y<405,g,1));lo=ad*k;b=st((y-690)/90)
    return c_+np.sign(d)*(up*(1-b)+lo*b),y
def seat(x,y):
    Y=np.interp(y,[0,640,900,2000],[0,640,765,1865]);s=1+.16*st((y-640)/200);return 500+(x-500)*s,Y
_wp=wp
def wp(p):
    p=np.array(p,float)
    if WARP is False:return p
    if WARP=='C':
        ks=SHAPES[SHAPE][0];K=max(1,(ks[3]+ks[4])/2);d=p[...,0]-512;ad=np.abs(d);return np.stack([512+np.sign(d)*(np.minimum(ad,100)*K+np.maximum(ad-100,0)),p[...,1]],-1)
    if WARP is True:p=_wp(p)
    x,y=shape(p[...,0],p[...,1])
    if SEATNOW and WARP is True:x,y=seat(x,y)
    return np.stack([x,y],-1)
# ---- flat inks
KEEP=False
CL=skia.BlendMode.kClear
def cres(k):
    b=k.getBounds();z=min(b.width(),b.height());d=min(13,z*.11);q=skia.Path(k);q.offset(-d,-d*.6)
    return skia.Op(k,q,skia.PathOp.kDifference_PathOp)
def wsh(p,base,sat,off=0,pale=0,gloss=(),a=1):
    k=pth(p)
    if MODE=='m':c.drawPath(k,P('#ffffff'));return
    if MODE=='l':c.drawPath(k,P('#ffffff',1,0,CL));return
    if MODE=='s':c.drawPath(k,P('#ffffff',1,0,CL))
    else:c.drawPath(k,P(base,1))
    q=cres(k)
    if q:c.drawPath(q,P(DARK,.17) if MODE=='s' else P(sat,.45))
def shd(k,p,h,a=.5,off=0):
    if KEEP and MODE=='s':
        c.save();c.clipPath(pth(k),True);c.drawPath(sh(p),P(DARK,a*.24));c.restore()
_w=wsh
def ink(p,w=6,h=DK,a=1,ghost=0,closed=False,j=1.0):
    if MODE in 'ms':return
    if MODE=='l':h='#ffffff'
    s=samp(p,16,closed);w=w*.74
    if closed:s=np.vstack([s,s[:10]])
    n=len(s);d=np.gradient(s,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-6;N=np.stack([-d[:,1],d[:,0]],1);t=np.linspace(0,1,n)
    kk=max(4,n//14);v=np.interp(t,np.linspace(0,1,kk),R.uniform(.72,1.12,kk))*np.clip(np.minimum(t/.1,(1-t)/.16),.2,1)
    if closed:v=np.maximum(v,.75)
    ww=w/2*v;c.drawPath(poly(np.vstack([s+N*ww[:,None],(s-N*ww[:,None])[::-1]])),P(h,1))
_i=ink
def tint(*a):pass
def curls(C,w=6,sp=1):
    s0=R.bit_generator.state;k=union(C);R.bit_generator.state=s0;R.uniform(0,1,16*len(C));wsh(k,0,0)
    if MODE=='l':
        c.drawPath(k,P('#ffffff',1,0,None,w*.62))
        if sp:
            for x,y,r in C:
                a0=R.uniform(0,6);n=R.uniform(4,6.4);ink([(x+math.cos(a0+t*n)*r*(.75-.55*t),y+math.sin(a0+t*n)*r*(.75-.55*t)) for t in np.linspace(0,1,9)],3.6)

# ---- studio engine: tight closed outlines, colored linework, cel shading with folds and light
OLD=False;LC=DK;SATN='#000000';SKIPS=[((-4,-118),(8,-142)),((0,-122),(8,-138)),((4,-134),(16,-156)),((0,-134),(-16,-152))]
wshO,shdO,inkO=wsh,shd,ink
def rgbh(h):h=h.lstrip('#');return np.array([int(h[i:i+2],16) for i in(0,2,4)],float)
def hx(v):return '#%02x%02x%02x'%tuple(int(max(0,min(255,q))) for q in v)
def linecol(sat):
    v=rgbh(sat)*.42+np.array([66,26,40])*.58;L=v@[.3,.59,.11];return hx(v*min(1,84/max(L,1)))
def dif(k,dx,dy):
    q=skia.Path(k);q.offset(dx,dy);return skia.Op(k,q,skia.PathOp.kDifference_PathOp)
def wsh(p,base,sat,off=0,pale=0,gloss=(),a=1):
    global LC,SATN
    if OLD:return wshO(p,base,sat,off,pale,gloss,a)
    k=pth(p)
    if MODE=='m':c.drawPath(k,P('#ffffff'));return
    if MODE=='l':c.drawPath(k,P('#ffffff',1,0,CL));return
    b=k.getBounds();z=min(b.width(),b.height());S_=MODE=='s';col_=DARK if S_ else sat
    if S_:c.drawPath(k,P('#ffffff',1,0,CL))
    else:c.drawPath(k,P(base,1));LC=linecol(sat);SATN=sat
    if z<9 or (not S_ and base==sat):return
    c.save();c.clipPath(k,True)
    pt=[(b.left(),b.top()),(b.left()+b.width()*.55,b.bottom())]
    def gr(cols,pos=None):
        q=skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear(pt,cols,pos));c.drawPath(k,q)
    def ca(h,a_):v=rgbh(h);return skia.Color(int(v[0]),int(v[1]),int(v[2]),int(a_*255))
    if S_:gr([ca('#ffffff',.10),ca('#ffffff',0),ca(DARK,.10)],[0,.4,1])
    else:gr([ca('#ffffff',.30),ca('#ffffff',.0),ca(sat,.30)],[0,.42,1])
    d=min(17,z*.15)
    for m,al in((1,.13 if S_ else .40),(.42,.12 if S_ else .34)):
        q=dif(k,-d*m,-d*.45*m)
        if q:c.drawPath(q,P(col_,al,.5))
    q=dif(k,min(3.4,z*.05),min(3.4,z*.05))
    if q:c.drawPath(q,P('#ffffff',.16 if S_ else .42,.8))
    for g_ in gloss or ():
        t=samp(g_);w=min(z*.045+2.2,9)
        c.drawPath(taper(t,w,.45,.55),P('#ffffff',.26 if S_ else .55,1.1))
    c.restore()
def shd(k,p,h,a=.5,off=0):
    if OLD:return shdO(k,p,h,a,off)
    if MODE not in 'sf' or not a or h=='#f3c9cf':return
    c.save();c.clipPath(pth(k),True);c.drawPath(sh(p),P(DARK if MODE=='s' else SATN,a*(.30 if MODE=='s' else .62),1.4));c.restore()
def ink(p,w=6,h=DK,a=1,ghost=0,closed=False,j=1.0):
    if OLD:return inkO(p,w,h,a,ghost,closed,j)
    if len(p)>1 and tuple(map(tuple,p[:2])) in SKIPS:return
    if MODE in 'ms':return
    if MODE=='l':h='#ffffff'
    elif h==DK:h=LC
    s=samp(p,22,closed)
    if closed:s=np.vstack([s,s[:12]])
    n=len(s);d=np.gradient(s,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-6;N=np.stack([-d[:,1],d[:,0]],1);t=np.linspace(0,1,n)
    main=w>=5
    if closed:w=w*.60;v=np.ones(n)
    elif main:w=w*.62;v=.78+.22*np.sin(np.pi*t);v*=np.clip(np.minimum(t/.03,(1-t)/.03),.62,1)
    else:w=w*.74;v=np.sin(np.pi*np.clip(t*.86+.10,0,1))**.75;v=np.maximum(v,.10)
    # weight sits on the underside, like a pen turned toward the light
    v=v*(1+.22*np.clip(N[:,1]*np.sign(d[:,0]+1e-6),-1,1)*np.abs(d[:,0]))
    ww=w/2*v;c.drawPath(poly(np.vstack([s+N*ww[:,None],(s-N*ww[:,None])[::-1]])),P(h,1 if main or w>2.6 or MODE!='l' else .8))
    if not closed and main:
        for q,i_ in((s[0],0),(s[-1],-1)):c.drawCircle(float(q[0]),float(q[1]),float(ww[i_]),P(h,1))
_w,_i=wsh,ink
def flow(k,A,B,n,dark=.16,w=3):
    """hair strands laid between two guide curves"""
    a,b=samp(A,20),samp(B,20);m=60;f=lambda s:np.stack([np.interp(np.linspace(0,1,m),np.linspace(0,1,len(s)),s[:,i]) for i in(0,1)],1);a,b=f(a),f(b);rr=np.random.default_rng(3)
    c.save();c.clipPath(pth(k),True)
    for i in range(n):
        u=(i+.5)/n;x=a*(1-u)+b*u;st_=int(rr.uniform(0,14));en=int(rr.uniform(42,60));q=x[st_:en]
        if MODE=='s':
            c.drawPath(taper(q,rr.uniform(5,13),.4,.6),P(DARK,dark*rr.uniform(.5,1.1),1))
            if i%3==1:c.drawPath(taper(q[3:-8]+np.array([-5,0]),rr.uniform(2.5,5),.5,.6),P('#ffffff',.24,1))
        if MODE=='l' and i%2==0:c.drawPath(taper(q,w*rr.uniform(.6,1),.4,.6),P('#ffffff',.62))
    c.restore()
def halo(k,pts,w=9):
    if MODE!='s':return
    s=samp(pts,20);n=len(s);t=np.linspace(0,1,n);rr=np.random.default_rng(4);up=s.copy();dn=s.copy();zz=np.abs(((t*7)%1)-.5)*2;e=np.sin(np.pi*t)**.6
    up[:,1]-=w*(.35+.65*zz)*e;dn[:,1]+=w*(.45+.75*(1-zz))*e;c.save();c.clipPath(pth(k),True);c.drawPath(poly(np.vstack([up,dn[::-1]])),P('#ffffff',.30,.9));c.restore()
def curls(C,w=6,sp=1):
    s0=R.bit_generator.state;k=union(C);R.bit_generator.state=s0;R.uniform(0,1,16*len(C));wsh(k,0,0)
    if MODE=='s':
        c.save();c.clipPath(k,True)
        for x,y,r in C:
            e=ell(x,y,r*.98,r*.98);q=dif(e,-r*.3,-r*.28)
            if q:c.drawPath(q,P(DARK,.13,1.2))
            c.drawPath(taper(np.array([(x+math.cos(a_)*r*.62,y+math.sin(a_)*r*.62) for a_ in np.linspace(3.5,5.0,10)]),r*.17,.5,.5),P('#ffffff',.34,.8))
        c.restore()
    if MODE=='l':
        c.drawPath(k,P('#ffffff',1,0,None,w*.58))
        if sp:
            for x,y,r in C:
                a0=R.uniform(0,6);n=R.uniform(4,6.4);ink([(x+math.cos(a0+t*n)*r*(.75-.55*t),y+math.sin(a0+t*n)*r*(.75-.55*t)) for t in np.linspace(0,1,9)],3.4)
def blot(*a):pass
def inside(a_,b_):return skia.Op(pth(a_),pth(b_),skia.PathOp.kIntersect_PathOp)
def finger(A,B,w0,w1):
    A,B=np.array(A,float),np.array(B,float);d=(B-A)/np.linalg.norm(B-A);n=np.array([-d[1],d[0]]);L=np.linalg.norm(B-A);o=[]
    for t in(0,.45,.8,1):o.append(A+d*L*t+n*(w0+(w1-w0)*t+(1.0 if t==.8 else 0)))
    th=math.atan2(n[1],n[0])
    for a_ in np.linspace(0,-math.pi,7)[1:-1]:o.append(B+w1*np.array([math.cos(th+a_),math.sin(th+a_)]))
    for t in(1,.8,.45,0):o.append(A+d*L*t-n*(w0+(w1-w0)*t+(1.0 if t==.8 else 0)))
    return poly(np.array(o))
def skin():
    w_=lambda q:tuple(map(float,wp(q)))
    Lg=[(464,590),(452,680),(430,756),(433,824),(424,884),(425,950),(436,1050),(478,1050),(486,960),(496,892),(490,828),(502,760),(518,690),(522,630)]
    Rg=[(522,630),(542,730),(562,800),(572,850),(580,900),(594,960),(614,1050),(664,1046),(668,960),(660,888),(642,830),(638,772),(612,696),(582,590)]
    for l in(Lg,Rg):wsh(l,0,0);ink(l,6)
    shd(Lg,[(486,600),(530,600),(530,1050),(476,1050),(482,900),(474,830),(488,760)],0,.7);shd(Rg,[(604,600),(700,600),(700,1050),(650,1050),(648,900),(626,830),(622,760)],0,.7)
    ink([(444,822),(458,832),(476,826)],3.4);ink([(446,838),(460,843)],2.6);ink([(592,836),(608,844),(626,834)],3.4);ink([(600,852),(612,855)],2.6)
    nk=[(470,320),(474,372),(440,392),(505,430),(575,388),(536,366),(536,320)];wsh(nk,0,0)
    shd(nk,[(465,325),(540,325),(538,356),(500,384),(474,362)],'',.95)
    ink([(474,336),(475,372),(446,389)],6);ink([(537,340),(538,368),(568,384)],6);ink([(488,399),(500,394)],2.6)
    a=[(448,466),(400,496),(350,520),(312,512),(292,454),(274,352),(304,350),(318,410),(334,458),(352,466),(394,434),(436,384),(460,392)]
    wsh(a,0,0);shd(a,[(292,440),(330,470),(360,486),(450,440),(460,500),(350,540),(290,520)],0,.55);ink(a[:6],6.5);ink(a[6:12],6);ink([(322,470),(334,476),(344,472)],3)
    b=[(590,376),(620,390),(648,450),(668,530),(674,600),(668,656),(642,654),(638,600),(626,540),(604,476),(588,430)]
    hd=[(643,640),(633,662),(631,684),(636,704),(646,716),(659,712),(668,694),(671,664),(666,640)];wsh(hd,0,0);ink([(641,650),(633,664),(631,684),(636,704),(646,716),(659,712),(668,694),(671,664),(668,652)],5);ink([(645,712),(644,690)],3);ink([(656,712),(656,690)],3);ink([(632,664),(640,676),(638,688)],3)
    wsh(b,0,0);shd(b,[(634,400),(700,400),(700,670),(656,670),(658,560),(640,470)],0,.55);ink(b[:6],6.5);ink(b[6:],5.5);ink([(640,548),(652,554)],2.6)
    fs=[((274,304),(258,250),10.4,7.6),((287,298),(280,232),10.4,7.8),((299,299),(304,240),10,7.6),((309,308),(326,262),9,6.8),((270,330),(238,298),10,7.4)]
    pm=sh([(262,350),(257,322),(263,300),(288,290),(314,300),(318,326),(306,354)]);H=pm
    for A_,B_,w0,w1 in fs:H=skia.Op(H,finger(w_(A_),w_(B_),w0,w1),skia.PathOp.kUnion_PathOp)
    wsh(H,0,0)
    if MODE=='l':c.drawPath(H,P('#ffffff',1,0,None,3.8))
    if MODE=='s':
        c.save();c.clipPath(H,True)
        for A_,B_,w0,w1 in fs[:4]:x,y=w_(B_);c.drawPath(ell(x,y+1,6,7),P('#e0504a',.20,2.5))
        x,y=w_((292,334));c.drawPath(ell(x,y,16,12),P('#e0504a',.12,5));c.restore()
    ink([(268,322),(284,316),(302,322)],2.6);ink([(272,342),(284,328),(286,312)],2.6);ink([(280,303),(280,295)],2.4);ink([(294,302),(293,294)],2.4);ink([(306,308),(307,300)],2.4)
TREG['skin']=(skin,SKD)
def trs(tb,ts):
    tr=[(450,540),(434,630),(412,760),(392,900),(384,1010),(396,1052),(450,1062),(512,1052),(520,960),(524,840),(534,730),(556,850),(576,960),(584,1050),(640,1054),(700,1032),(696,940),(672,800),(626,650),(582,540)]
    wsh(tr,tb,ts,gloss=[[(440,690),(420,820),(408,950)],[(566,790),(588,900),(604,1000)]])
    shd(tr,[(498,640),(536,690),(530,800),(520,1000),(512,1070),(484,1060),(502,860),(500,740)],'',.62);shd(tr,[(640,660),(660,700),(720,960),(716,1060),(672,1050),(668,900)],'',.62);shd(tr,[(440,560),(520,572),(600,556),(612,590),(520,600),(436,590)],'',.5)
    for q in([(400,1012),(450,990),(510,1006),(512,1024),(450,1010),(398,1030)],[(590,1010),(640,992),(696,984),(698,1004),(640,1012),(592,1030)],[(424,812),(462,826),(516,812),(500,838),(460,846),(424,832)],[(560,828),(606,836),(664,808),(660,832),(606,858),(566,850)]):shd(tr,q,'',.42)
    ink(tr,8.5,closed=True);ink([(534,730),(530,640),(526,560)],5)
    for l in([(414,806),(442,822),(482,814)],[(508,832),(480,846),(452,844)],[(660,806),(630,830),(600,830)],[(570,846),(596,854)],[(398,1006),(430,1022),(462,1012)],[(688,996),(660,1014),(630,1010)],[(470,880),(462,960),(468,1010)],[(622,880),(640,950),(638,990)],[(450,600),(462,640),(466,690)],[(590,600),(584,640)]):ink(l,3.6)
    pk=[(580,694),(622,686),(638,752),(596,764)];shd(tr,[(584,752),(640,740),(644,764),(594,776)],'',.6);ink(pk,3.6,closed=True);ink([(584,712),(626,704)],3)
def jeans():
    trs('#8fb0d6','#5a7da9')
    for p in([(384,1012),(450,1026),(518,1012),(516,1052),(450,1064),(390,1052)],[(578,1010),(640,1018),(702,996),(704,1034),(640,1056),(582,1050)]):wsh(p,'#c4d8ec','#8fb0d6');ink(p,5,closed=True)
    heart(432,850,15,'#f28aa6','#d9487a',3.5)
REG['trousers']=lambda:trs('#e3eae4','#9db4a9');REG['jeans']=jeans
def greaves():
    global WARP
    L=[(404,800),(458,790),(516,804),(514,880),(506,960),(506,1060),(512,1140),(510,1192),(380,1196),(350,1180),(364,1148),(400,1112),(398,1020),(390,920),(398,860)]
    Q=[(546,806),(600,788),(662,796),(676,870),(688,960),(692,1060),(702,1110),(740,1146),(758,1178),(746,1192),(612,1196),(606,1110),(594,1010),(572,920),(554,860)]
    for p,m in((L,0),(Q,1)):
        wsh(p,'#eef0ee','#a4aebb',gloss=[[(p[0][0]+16,1000),(p[0][0]+(20 if not m else 62),1100)]])
        o=lambda P_:[(q[0]+(150+(q[1]-860)*.15 if m else 0),q[1]) for q in P_]
        shd(p,o([(486,950),(530,950),(530,1200),(470,1200),(482,1080)]),'',.6);ink(p,7.5,closed=True)
        for pts,b_,s__ in(([(400,866),(454,838),(508,866),(502,918),(454,944),(404,920)],'#fdf9f7','#b5b4c6'),([(410,966),(454,938),(498,966),(492,1056),(454,1106),(414,1058)],'#f9f3f3','#bda6b8')):
            k=inside(o(pts),p);shd(p,[(x+7,y+9) for x,y in o(pts)],'',.55);wsh(k,b_,s__,gloss=[[tuple(q) for q in o([(418,pts[0][1]+8),(420,pts[0][1]+40)])]]);c.drawPath(k,P(LC,1,0,None,3.4))
        ink(o([(454,950),(456,1020),(454,1094)]),3);ink(o([(418,884),(454,868),(492,884)]),3)
        cf=[p[0],p[1],p[2],(p[2][0],p[2][1]+16),(p[1][0],p[1][1]+17),(p[0][0],p[0][1]+17)];cf=inside(cf,p);wsh(cf,'#f07a9b','#b9355f');c.drawPath(cf,P(LC,1,0,None,3))
        ink([(p[10][0]-4,1166) if not m else (612,1172),(440 if not m else 680,1179),(508 if not m else 748,1170)],4,linecol('#a4aebb'))
        fl(454 if not m else 610,896,14)
REG['greaves']=greaves
def straightF():
    T_();far=[(-72,-20),(-88,20),(-92,80),(-92,150),(-84,214),(-72,170),(-66,120),(-66,60),(-62,10)];near=[(66,-20),(94,20),(100,90),(103,170),(94,262),(80,206),(74,150),(72,90),(60,24)]
    for q in(far,near):wsh(q,0,0);ink(q[1:-1],6)
    ink([(84,20),(90,120),(92,230)],3);ink([(78,60),(82,140),(86,200)],2.6);ink([(-78,30),(-80,180)],3);cap();c.restore()
TREG['straightF']=(straightF,HD)
_wB,_sB,_cap=wavyB,straightB,cap
def cap():
    _cap();halo(CP,[(-84,-46),(-52,-70),(-8,-82),(40,-74),(88,-40)],10)
    for a_,b_ in(((-30,-104),(-58,-46)),((-14,-112),(-24,-34)),((14,-112),(26,-50)),((44,-100),(64,-34)),((66,-88),(84,-14))):ink([a_,((a_[0]+b_[0])/2-4,(a_[1]+b_[1])/2),b_],2.6)
def wavyB():
    _wB();hb=[(470,150),(560,138),(612,200),(628,300),(668,390),(742,470),(778,580),(752,690),(806,770),(872,784),(800,826),(716,790),(668,700),(640,560),(560,440),(470,430),(424,470),(400,520),(404,420),(420,300),(424,200)]
    flow(hb,[(560,300),(610,420),(650,540),(676,690),(730,790),(800,824)],[(618,250),(650,360),(730,460),(772,580),(750,690),(860,786)],11)
def straightB():
    _sB();q=[(440,150),(560,138),(606,200),(622,320),(640,460),(650,600),(654,690),(610,704),(570,690),(520,560),(450,560),(416,640),(392,632),(400,480),(414,300),(420,200)]
    flow(q,[(560,300),(570,450),(580,600),(584,700)],[(612,250),(634,430),(648,600),(650,700)],9);flow(q,[(400,300),(396,480),(394,640)],[(440,330),(434,500),(420,640)],5)
_bB=bobB
def bobB():
    _bB();T_();q=[(-70,-60),(0,-104),(80,-70),(104,0),(112,70),(116,128),(70,146),(0,132),(-70,138),(-104,118),(-96,50),(-92,-10)];flow(q,[(-90,-20),(-96,60),(-96,130)],[(100,-20),(110,60),(108,136)],16);c.restore()
for n_,f_ in(('wavyB',wavyB),('straightB',straightB),('bobB',bobB)):TREG[n_]=(f_,HD)
# ---- wheelchair (finished-drawing coordinates)
def ring(x,y,a,b,n=20):return [(x+math.cos(t)*a,y+math.sin(t)*b) for t in np.linspace(0,6.283,n+1)[:-1]]
WH=[(300,870),(740,870)]
def chair():
    global WARP
    WARP='C'
    for x,y in WH:
        k=skia.Op(sh(ring(x,y,92,214)),sh(ring(x,y,74,192)),skia.PathOp.kDifference_PathOp);c.drawPath(k,P('#6d6470'));c.drawPath(cres(k),P('#4b434f',.6))
        for t in np.linspace(0,6.283,13)[:-1]:ink([(x,y),(x+math.cos(t)*74,y+math.sin(t)*192)],2.4,'#a99fae')
        ink(ring(x,y,92,214),6,closed=True);ink(ring(x,y,74,192),4,closed=True);wsh(ring(x,y,11,22),'#d8d0dc','#8a7f92');ink(ring(x,y,11,22),4,closed=True)
    b=[(424,430),(508,420),(596,430),(606,560),(604,720),(508,730),(416,720),(414,560)];wsh(b,'#8f8495','#63586b');ink(b,6.5,closed=True);ink([(420,470),(508,462),(600,470)],3.5)
    s=[(370,706),(508,700),(650,706),(664,752),(652,800),(508,808),(366,800),(356,752)];wsh(s,'#8f8495','#63586b');ink(s,6.5,closed=True)
    for x in(432,600):
        wsh(ring(x,1082,16,34),'#6d6470','#4b434f');ink(ring(x,1082,16,34),5,closed=True);ink(ring(x,1082,6,14),3,closed=True)
    for q in([(372,1096),(500,1096),(504,1118),(366,1120)],[(556,1096),(690,1096),(698,1118),(552,1120)]):wsh(q,'#8f8495','#63586b');ink(q,5.5,closed=True)
def tube(p,w):
    s=samp(p,16);k=taper(s,w,.01,.02)
    wsh(k,0,0)
    if MODE=='l':c.drawPath(k,P('#ffffff',1,0,None,4))
def frame():
    global WARP
    WARP='C'
    for p in([(382,392),(408,400),(416,470),(410,640),(404,780)],[(636,392),(612,400),(604,470),(610,640),(616,780)]):tube(p,15)
    for p in([(404,780),(420,900),(436,1000),(440,1100)],[(616,780),(612,900),(606,1000),(606,1100)]):tube(p,15)
    tube([(396,792),(508,800),(624,792)],14)
    for x,y in WH:
        q=ring(x,y,80,199)
        if MODE=='m':c.drawPath(sh(q),P('#ffffff',1,0,None,8))
        if MODE=='l':c.drawPath(sh(q),P('#ffffff',1,0,None,12));c.drawPath(sh(q),P('#ffffff',1,0,CL,7))
def chairfl():
    global WARP
    WARP='C'
    for x,y in WH:
        for i,(a,b) in enumerate(((0,-120),(-34,-60),(34,-66),(0,66),(-34,96),(32,104))):fl(x+a,y+b,[24,18,17,22,18,17][i],*[('#f7a8b8','#e4688a'),('#fffaf5','#eab2a8'),('#d9c3ea','#9a78bd')][i%3],rot=i*31)
REG['chair']=chair;REG['chairfl']=chairfl;TREG['frame']=(frame,'#3a1a30')
for n in('body','backhair','head'):REG.pop(n,None)

N={};exec(open('mk.py').read().split("fn('backhair'")[0],N)
def nw(k,a,b):
    assert a in N[k],(k,a[:50]);N[k]=N[k].replace(a,b)
nw('sleeveR',"ink([(560,358),(596,370),(640,390)","ink([(592,370),(640,390)")
nw('sleeveL',"ink([(470,360),(430,374),(388,392)","ink([(434,374),(388,392)")
nw('jacket',"ink([(470,360),(456,410),(470,470),(462,560),(456,650),(412,653),(384,628),(396,560)],8);ink([(548,356),(566,400),(566,470),(580,560),(586,652),(630,665),(668,636)],8)","ink(jl,7,closed=True);ink(jr,7,closed=True)")
N['jacket']=re.sub(r"JC,JS='#\w+','#\w+'",'',N['jacket']);SR,SL,JK,TRS=N['sleeveR'],N['sleeveL'].replace("fl(300,420,19,'#fff3ee','#eab2a8')",""),N['jacket'],N['trous']
def add(n,body):
    exec(f"def {n}():\n    global WARP\n"+''.join('    '+l+'\n' for l in body.split('\n') if l.strip()),globals());REG[n]=globals()[n]
def sty(n,b,d):return f"JC,JS='{b}','{d}'\n"
QS="q=[(456,384),(480,400),(508,407),(536,400),(564,380),(582,470),(586,558),(520,574),(448,560),(450,470)]\n"
QL="q=[(456,384),(480,400),(508,407),(536,400),(564,380),(596,470),(606,596),(520,612),(430,598),(440,470)]\n"
FILL="wsh([(440,376),(470,390),(478,500),(448,520),(416,502),(402,462),(420,408)],JC,JC);ink([(416,503),(430,510),(448,520)],5)\nwsh([(556,382),(596,372),(622,420),(632,490),(622,520),(596,524),(566,490)],JC,JC);ink([(596,524),(622,520),(634,490)],5)\n"
COLL="ink([(456,384),(480,400),(508,407),(536,400),(564,380)],COLW,COLC)\nink([(456,378),(480,394),(508,401),(536,394),(564,374)],4)\nink([(458,392),(480,406),(508,414),(536,406),(566,388)],4)\n"
SHORT="""for s_ in([(450,378),(408,394),(366,442),(388,476),(420,474),(450,450)],[(568,372),(618,384),(656,440),(638,472),(606,472),(578,440)]):
    wsh(s_,JC,JS);ink(s_,6,closed=True)
"""
def clipl(k,L,w,h):
    c.save();c.clipPath(pth(k),True)
    for l in L:ink(l,w,h)
    c.restore()
def star(x,y,r1,b='#f7d774',s_='#cf9d3e',w=4):
    p=[(x+math.cos(a)*(r1 if i%2==0 else r1*.52),y+math.sin(a)*(r1 if i%2==0 else r1*.52)) for i,a in enumerate(np.linspace(-1.571,4.712,11)[:-1])]
    k=poly(wp(p));wsh(k,b,s_);c.drawPath(k,P(DK,1,0,None,w*.6))
def heart(x,y,r1,b='#f0668a',s_='#b9355f',w=4):
    p=[(x,y+r1),(x-r1*.95,y+r1*.05),(x-r1*.85,y-r1*.7),(x-r1*.3,y-r1*.75),(x,y-r1*.3),(x+r1*.3,y-r1*.75),(x+r1*.85,y-r1*.7),(x+r1*.95,y+r1*.05)];wsh(p,b,s_);ink(p,w,closed=True)
add('sweater',sty(0,'#fbe3b8','#d6ad7c')+QL+FILL+"wsh(q,JC,JS)\nfor i in range(5):ink([(470+i*22,424),(466+i*24,500),(460+i*28,590)],2.6,'#c99f68')\nink(q,6,closed=True);ink(q[6:9],6);ink([(432,580),(520,594),(604,578)],3.6)\n"+COLL.replace('COLW','10').replace('COLC',"'#eccf9c'")+SR+SL)
add('stripe',sty(0,'#fffdf8','#d9c4cf')+QS+"wsh(q,JC,JS)\nclipl(q,[[(430,y),(520,y+8),(610,y-2)] for y in range(424,580,26)],11,'#7fb0d8')\nink(q,6,closed=True)\n"+SHORT.replace("ink(s_,6,closed=True)","clipl(s_,[[(340,y),(520,y+6),(680,y)] for y in range(398,480,26)],11,'#7fb0d8');ink(s_,6,closed=True)")+COLL.replace('COLW','9').replace('COLC',"'#7fb0d8'"))
add('turtleneck',sty(0,'#8d6690','#5f3f66')+QS+FILL+"wsh(q,JC,JS)\nfor i in range(6):ink([(468+i*18,430),(466+i*20,560)],2.2,'#6f4c75')\nink(q,6,closed=True)\nk=[(462,350),(508,366),(552,346),(566,384),(508,408),(454,388)];wsh(k,JC,JS);ink(k,5,closed=True);ink([(458,370),(508,386),(560,366)],3)\n"+SR+SL)
add('hoodie',sty(0,'#cbb7ea','#9478c0')+QL+FILL+"wsh(q,JC,JS);ink(q,6,closed=True);ink(q[6:9],6);ink([(430,574),(520,590),(606,572)],4)\nk=[(470,520),(564,518),(580,574),(456,576)];wsh(k,'#bda6e2',JS);ink(k,4.5,closed=True)\nstar(518,466,20)\n"+SR+SL+"k=[(438,372),(470,392),(508,412),(546,392),(584,366),(598,392),(560,424),(508,442),(454,426),(424,396)];wsh(k,'#d8c8f2',JS);ink(k,5.5,closed=True)\nink([(490,430),(486,478)],5,'#fffaf5');ink([(530,430),(536,474)],5,'#fffaf5')")
add('cardigan',sty(0,'#f6e3c8','#cda679')+JK+SR+SL+"for y in(430,480,530,580):\n    c.drawPath(ell(*map(float,wp((576,y+20))),6,6),P('#c9845f'))\nfor x,y in((422,470),(420,560),(620,470),(628,560)):heart(x,y,10,'#f28aa6','#d9487a',3)")
add('denim',sty(0,'#9bbadb','#5f82ad')+JK+SR+SL+"for k in([(412,470),(446,470),(446,510),(428,520),(410,510)],[(592,470),(626,468),(630,508),(612,518),(594,510)]):wsh(k,'#86a9ce',JS);ink(k,4,closed=True)\nstar(300,430,17,'#fff3b8')")
add('cloak',"k=[(440,380),(580,372),(660,470),(720,640),(760,860),(740,980),(620,1010),(500,994),(380,1012),(290,970),(300,800),(360,560),(400,440)];wsh(k,'#6f6aa8','#46427c');ink(k,8,closed=True)\nfor l in([(420,470),(370,700),(360,960)],[(600,460),(660,700),(680,960)]):ink(l,4)\nfor x,y,r_ in((330,860,12),(350,720,9),(700,860,13),(680,700,9),(725,940,8),(400,960,9),(640,960,11)):star(x,y,r_)")
add('cloakf',"k=[(436,374),(472,394),(508,410),(546,394),(588,366),(604,392),(560,420),(508,436),(456,424),(420,398)];wsh(k,'#8a85c4','#46427c');ink(k,5.5,closed=True);star(508,424,16)")
add('shorts',"p=[(452,546),(518,556),(584,540),(612,610),(640,690),(590,706),(540,700),(520,660),(500,706),(450,712),(402,698),(434,610)];wsh(p,'#f4b183','#c97a4c');ink(p,7,closed=True);ink([(446,574),(518,584),(592,566)],4);ink([(520,586),(522,660)],4);ink([(406,682),(450,694),(502,688)],3);ink([(540,684),(590,690),(634,674)],3)")
add('tiered',"""for t,(y,w0,w1) in enumerate(((540,68,110),(630,104,140),(716,134,172))):
    x=516-t*3;e=y+104;p=[(x-w0,y),(x,y+8),(x+w0,y-4),(x+w1,e-10),(x+w1*.72,e+8),(x+w1*.4,e-6),(x,e+8),(x-w1*.4,e-6),(x-w1*.72,e+8),(x-w1,e-8)]
    P_=(p,t)
    LAY=globals().setdefault('LAY',[]);LAY.append(P_)
for p,t in LAY[::-1]:
    wsh(p,['#fbd0dc','#f7b6c9','#f39bb5'][t],'#d9688c');ink(p,6.5,closed=True)
    for i in(-2,-1,0,1,2):ink([(516+i*22,p[0][1]+14),(516+i*30,p[0][1]+60)],2.6)
LAY.clear()""")
add('pinafore',"""ink([(470,390),(474,446)],16,'#9db98a');ink([(548,386),(548,444)],16,'#9db98a');ink([(462,392),(466,446)],3.4);ink([(478,392),(482,444)],3.4);ink([(540,388),(540,442)],3.4);ink([(556,384),(556,440)],3.4)
b=[(462,444),(558,440),(576,548),(452,552)];wsh(b,'#9db98a','#6b8a5a');ink(b,6,closed=True)
p=[(450,546),(518,556),(584,540),(616,620),(664,740),(676,784),(600,800),(520,792),(440,806),(374,786),(396,730),(436,620)];wsh(p,'#9db98a','#6b8a5a');ink(p,7.5,closed=True);ink([(448,568),(518,580),(590,562)],4)
for l in([(474,590),(440,770)],[(520,594),(518,780)],[(566,586),(610,766)]):ink(l,3.6)
for x,y in((470,452),(550,448)):c.drawPath(ell(*map(float,wp((x,y))),7,7),P('#f7d774'))
k=[(488,480),(534,478),(538,520),(486,522)];wsh(k,'#b9cfa6','#6b8a5a');ink(k,4,closed=True);fl(511,480,13)""")
# ---- bottoms, cut with real corners
def cut(*segs):
    o=[]
    for s in segs:
        if len(s)==2:a,b=map(np.array,s);s=[tuple(a+(b-a)*t) for t in np.linspace(0,1,7)];q=wp(np.array(s,float))
        else:q=samp(s,16)
        o.append(q if not o else q[1:])
    return poly(np.vstack(o))
def edge(k,w=4.3):
    q=P(LC,1,0,None,w);q.setStrokeJoin(skia.Paint.kMiter_Join);q.setStrokeMiter(3);c.drawPath(k,q)
def cast(k,d=17):
    # the shadow a hem leaves on the legs
    q=skia.Path(k);q.offset(3,d);q=skia.Op(q,k,skia.PathOp.kDifference_PathOp);LEG=skia.Op(sh([(464,590),(452,680),(430,756),(433,824),(424,884),(425,950),(436,1050),(478,1050),(486,960),(496,892),(490,828),(502,760),(518,690),(522,630)]),sh([(522,630),(542,730),(562,800),(572,850),(580,900),(594,960),(614,1050),(664,1046),(668,960),(660,888),(642,830),(638,772),(612,696),(582,590)]),skia.PathOp.kUnion_PathOp)
    q=skia.Op(q,LEG,skia.PathOp.kIntersect_PathOp)
    if q:c.drawPath(q,P('#6b2f45',.30,.8))
def band(b,s,h=24,y=0):
    k=cut([(450,546+y),(518,554+y),(587,542+y)],[(587,542+y),(592,542+h+y)],[(592,542+h+y),(518,554+h+y),(447,546+h+y)],[(447,546+h+y),(450,546+y)]);wsh(k,b,s);edge(k);return k
def fold(l,w=3.4):ink(l,w)
def shorts():
    k=cut([(447,566),(438,612),(425,654),(411,696)],[(411,696),(458,707),(507,701)],[(507,701),(517,668),(523,640)],[(523,640),(530,668),(541,699)],[(541,699),(594,704),(642,687)],[(642,687),(624,632),(606,592),(592,562)],[(592,562),(518,576),(447,566)])
    cast(k);wsh(k,'#f4b183','#c97a4c');shd(k,[(447,560),(518,574),(592,558),(598,584),(518,594),(444,586)],'',.5);shd(k,[(496,630),(523,610),(534,650),(545,705),(526,705),(523,650),(512,705),(486,705)],'',.55);edge(k)
    for h in([(414,682),(458,692),(509,687)],[(538,685),(594,690),(637,674)]):ink(h,3)
    fold([(521,574),(524,606),(523,642)],3.8);fold([(530,576),(534,604),(526,622)],2.4);fold([(456,572),(452,596),(441,614)],3);fold([(584,570),(592,594),(606,608)],3)
    fold([(516,644),(498,650),(482,650)],3);fold([(530,646),(548,652),(564,650)],3);fold([(514,658),(500,668)],2.4);band('#f7bd93','#c97a4c');c.drawPath(ell(*map(float,wp((521,565))),4.6,4.6),P('#fff3dc'));c.drawPath(ell(*map(float,wp((521,565))),4.6,4.6),P(LC,1,0,None,2))
def skirt():
    n=8;T_=lambda t:(447+145*t,567+8*math.sin(math.pi*t));B=lambda t,d=0:(384+288*t,752+16*math.sin(math.pi*t)-14*t+d)
    hem=[]
    for i in range(n):hem+=[[B(i/n,-5),B((i+1)/n,7)],[B((i+1)/n,7),B((i+1)/n,-5)]]
    hem[-1]=[B(1,7),B(1,0)];L_=[T_(0),(436,610),(410,680),B(0,-5)];R_=[B(1,0),(640,672),(606,604),T_(1)]
    k=cut(L_,*hem,R_,[T_(1),T_(.5),T_(0)]);cast(k,18);wsh(k,'#ec6d93','#b03463')
    mid=lambda t:((T_(t)[0]*.45+B(t)[0]*.55)+(t-.5)*8,(T_(t)[1]*.5+B(t)[1]*.5))
    for i in range(1,n):
        t=i/n;shd(k,[T_(t),mid(t),B(t,8),B(t-.055,6),mid(t-.03),T_(t-.004)],'',.75)
    shd(k,[(447,560),(518,576),(592,560),(600,586),(518,598),(442,588)],'',.45)
    for i in range(n):
        a,b=B(i/n,-27),B((i+1)/n,-15);c.drawPath(taper(wp(np.array([a,((a[0]+b[0])/2,(a[1]+b[1])/2),b])),5,.98,.98),P('#fff6f4'))
    for i in range(1,n):ink([T_(i/n),mid(i/n),B(i/n,3)],4)
    edge(k);band('#f07f9f','#b03463')
def scallop(x0,x1,y,n,d=11,lift=0):
    o=[]
    for i in range(n):
        a,b=i/n,(i+1)/n;f=lambda t:(x0+(x1-x0)*t,y+10*math.sin(math.pi*t)+lift*t);p,q=f(a),f(b);m=((p[0]+q[0])/2,(p[1]+q[1])/2+d);o.append([p,((p[0]+m[0])/2-(q[0]-p[0])*.06,(p[1]+m[1])/2+d*.34),m,((q[0]+m[0])/2+(q[0]-p[0])*.06,(q[1]+m[1])/2+d*.34),q])
    return o
def tiered():
    D=[((447,592),562,(414,624),640,6),((424,614),632,(390,656),722,7),((402,644),712,(362,690),800,8)]
    ks=[]
    for (a,b),y,(e,f),z,n in D:ks.append(cut([(a,y),((a+e)/2-1,(y+z)/2),(e,z)],*scallop(e,f,z,n,11,-6),[(f,z-6),((b+f)/2+1,(y+z)/2),(b,y-4)],[(b,y-4),((a+b)/2,y+10),(a,y)]))
    cast(ks[2],18)
    for i in(2,1,0):
        (a,b),y,(e,f),z,n=D[i];k=ks[i];wsh(k,['#fbd0dc','#f7b6c9','#f39bb5'][i],'#d9688c')
        shd(k,[(a-20,y-6),((a+b)/2,y+4),(b+20,y-10),(b+26,y+22),((a+b)/2,y+34),(a-26,y+24)],'',.6);edge(k,4)
        for j in range(1,n):
            t=j/n;x=a+(b-a)*t;X=e+(f-e)*t;Y=z+10*math.sin(math.pi*t)-6*t;ink([(X,Y-2),(X*.8+x*.2,Y-22),(X*.62+x*.38,Y-40)],3)
        for j in range(n*2-1):
            t=(j+1)/(n*2);x=a+(b-a)*t;ink([(x,y+12+6*math.sin(math.pi*t)),(x+(t-.5)*8,y+26+(j%3)*5)],2.4)
    band('#fbd0dc','#d9688c',18)
def longskirt():
    k=cut([(447,566),(430,660),(404,820),(374,1000)],[(374,1000),(450,1016),(532,1020),(620,1012),(694,990)],[(694,990),(662,820),(622,660),(592,562)],[(592,562),(518,576),(447,566)])
    cast(k,14);wsh(k,'#a585c4','#6f4f96')
    for a in([(474,580),(462,760),(436,1012),(462,1018),(484,780),(486,580)],[(520,580),(526,780),(520,1022),(552,1020),(548,780),(530,580)],[(562,576),(588,760),(618,1014),(646,1008),(610,770),(574,574)]):shd(k,a,'',.62)
    shd(k,[(447,560),(518,574),(592,558),(600,588),(518,600),(442,592)],'',.45)
    ink([(379,972),(450,988),(532,992),(620,984),(688,963)],3)
    for l in([(470,582),(458,760),(434,968)],[(494,586),(490,720),(482,860)],[(520,586),(524,780),(518,988)],[(546,584),(560,730),(572,850)],[(566,580),(592,760),(622,980)],[(456,580),(444,660),(430,740)],[(582,576),(606,660),(624,740)]):fold(l,3.6)
    edge(k)
    for x,y in((412,940),(478,958),(556,960),(642,936)):fl(x,y,14)
    band('#b497d0','#6f4f96')
def pinafore():
    for s in([(466,386),(470,452)],[(550,382),(552,450)]):
        (x,y),(X,Y)=s;q=cut([(x-9,y),(X-9,Y)],[(X-9,Y),(X+9,Y)],[(X+9,Y),(x+9,y)],[(x+9,y),(x-9,y)]);wsh(q,'#a9c496','#6b8a5a');edge(q,3.2)
    b=cut([(462,440),(511,445),(560,437)],[(560,437),(570,490),(588,552)],[(588,552),(518,560),(449,554)],[(449,554),(458,496),(462,440)]);wsh(b,'#9db98a','#6b8a5a');edge(b);ink([(465,453),(511,458),(559,450)],2.6)
    k=cut([(447,566),(432,640),(404,730),(382,796)],[(382,796),(450,811),(524,814),(600,807),(668,786)],[(668,786),(644,710),(612,628),(592,562)],[(592,562),(518,576),(447,566)])
    cast(k,18);wsh(k,'#9db98a','#6b8a5a')
    for a in([(478,582),(462,700),(440,806),(464,811),(480,700),(488,582)],[(518,584),(522,700),(516,816),(544,814),(538,700),(528,584)],[(560,578),(584,690),(608,806),(632,800),(602,690),(570,576)]):shd(k,a,'',.62)
    shd(k,[(447,560),(518,574),(592,558),(600,586),(518,598),(442,590)],'',.5)
    for l in([(474,584),(460,690),(442,778)],[(518,588),(522,690),(516,784)],[(562,580),(584,680),(606,774)],[(494,586),(490,630)],[(542,584),(552,630)]):fold(l,3.6)
    ink([(388,776),(450,790),(524,793),(600,786),(662,766)],3);edge(k);band('#a9c496','#6b8a5a')
    for x,y in((470,452),(552,449)):
        e=ell(*map(float,wp((x,y))),6.5,6.5);c.drawPath(e,P('#f7d774'));c.drawPath(e,P(LC,1,0,None,2.2))
    p=cut([(484,478),(538,476)],[(538,476),(538,510),(511,526)],[(511,526),(484,512),(484,478)]);wsh(p,'#b9cfa6','#6b8a5a');edge(p,3);ink([(485,488),(537,486)],2.2);fl(511,472,12)
def trs(tb,ts,jean=0):
    L_=[(447,566),(428,650),(408,780),(396,900),(388,1052)];hl=[(388,1052),(448,1062),(510,1054)];hr=[(588,1056),(642,1060),(702,1038)]
    k=cut(L_,hl,[(510,1054),(516,900),(522,770),(526,680)],[(526,680),(548,800),(572,930),(588,1056)],hr,[(702,1038),(684,900),(654,760),(620,640),(592,562)],[(592,562),(518,576),(447,566)])
    cast(k,12);wsh(k,tb,ts,gloss=[[(436,680),(420,800),(410,920)],[(572,800),(592,900),(606,990)]])
    for a in([(518,690),(530,690),(522,780),(514,920),(511,1062),(484,1062),(494,900),(504,780)],[(630,660),(690,900),(706,1040),(676,1052),(662,900),(626,760)]):shd(k,a,'',.6)
    shd(k,[(447,560),(518,574),(592,558),(600,586),(518,598),(442,590)],'',.5)
    for a in([(410,808),(452,826),(516,806),(498,834),(452,842),(408,826)],[(552,824),(606,834),(668,806),(662,830),(606,854),(560,846)]):shd(k,a,'',.38)
    for l in([(521,576),(524,620),(526,684)],[(531,578),(536,618),(528,640)],[(520,694),(500,706),(478,708)],[(532,700),(554,712),(576,712)],[(518,712),(502,726)],[(538,722),(554,732)],[(412,812),(440,824),(468,820)],[(512,828),(488,840),(462,840)],[(662,808),(634,828),(606,830)],[(560,846),(584,852)],[(466,880),(458,960),(462,1016)],[(620,880),(640,950),(648,1012)],[(394,1010),(414,1022),(436,1020)],[(696,1000),(678,1014),(658,1016)]):fold(l,3.5)
    ink([(460,574),(455,602),(436,622)],3.6);ink([(580,570),(590,600),(610,614)],3.6)
    edge(k,4.6)
    if not jean:
        ink([(390,1036),(448,1046),(511,1038)],2.8);ink([(586,1040),(642,1044),(699,1022)],2.8)
        pk=cut([(586,694),(632,686)],[(632,686),(650,752)],[(650,752),(602,764)],[(602,764),(586,694)]);shd(k,[(590,756),(654,744),(658,766),(602,778)],'',.6);wsh(pk,tb,ts);edge(pk,3.2);fp=cut([(582,692),(634,683)],[(634,683),(639,704)],[(639,704),(588,714)],[(588,714),(582,692)]);wsh(fp,tb,ts);edge(fp,3)
    else:
        for q in(cut([(383,1012),(448,1024),(515,1014)],[(515,1014),(513,1058)],[(513,1058),(448,1068),(384,1056)],[(384,1056),(383,1012)]),cut([(580,1016),(642,1020),(701,996)],[(701,996),(708,1040)],[(708,1040),(642,1065),(586,1060)],[(586,1060),(580,1016)])):shd(k,[(380,1056),(520,1056),(520,1074),(380,1074)],'',0);wsh(q,'#c4d8ec','#8fb0d6');edge(q)
        st_=P('#f3dcae',.95,0,None,2.2);st_.setPathEffect(skia.DashPathEffect.Make([6,4.5],0))
        for l in([(466,574),(461,606),(439,628)],[(574,570),(584,606),(607,622)],[(538,580),(543,620),(534,644)]):c.drawPath(poly_open(samp(l,14)),st_)
        h_=cut([(412,868),(446,864)],[(446,864),(448,898)],[(448,898),(410,902)],[(410,902),(412,868)]);wsh(h_,'#f7c6d3','#d9688c');edge(h_,3);heart(429,883,11,'#f07f9f','#c9486f',2.6)
    B_=band(tb,ts,26)
    for x in(470,566):
        q=cut([(x-5,546),(x+5,546)],[(x+5,546),(x+5,580)],[(x+5,580),(x-5,580)],[(x-5,580),(x-5,546)]);wsh(q,tb,ts);edge(q,2.8)
    e=ell(*map(float,wp((522,566))),5,5);c.drawPath(e,P('#f3dcae' if jean else '#fffaf0'));c.drawPath(e,P(LC,1,0,None,2.2))
def poly_open(s):
    q=skia.Path();q.moveTo(float(s[0][0]),float(s[0][1]))
    for x,y in s[1:]:q.lineTo(float(x),float(y))
    return q
def under():
    u=cut([(450,400),(480,405),(536,405),(570,396)],[(570,396),(578,470),(587,548),(606,620),(616,672)],[(616,672),(580,680),(540,677)],[(540,677),(530,662),(523,642)],[(523,642),(516,662),(507,679)],[(507,679),(470,682),(436,674)],[(436,674),(440,620),(450,548),(449,470),(450,400)])
    cast(u,10);wsh(u,'#fff6f0','#e8c3b4');edge(u,3.4);ink([(441,662),(470,669),(511,666)],2.4);ink([(535,664),(580,667),(612,659)],2.4)
    for b,t in((([(418,1030),(450,1037),(484,1030)],[(484,1030),(490,1130),(486,1174)],[(486,1174),(440,1186),(398,1184)],[(398,1184),(388,1168),(402,1146),(420,1124),(418,1030)]),[(419,1048),(450,1055),(485,1048)]),(([(606,1032),(640,1037),(674,1026)],[(674,1026),(682,1116),(712,1156),(706,1178)],[(706,1178),(660,1185),(622,1180)],[(622,1180),(612,1130),(606,1032)]),[(607,1050),(640,1055),(675,1044)])):
        k=cut(*b);wsh(k,'#fffaf5','#e2c0b8');edge(k,3.4);ink(t,2.6)
REG.update(shorts=shorts,skirt=skirt,tiered=tiered,longskirt=longskirt,pinafore=pinafore,under=under,trousers=lambda:trs('#dfe8e0','#93ad9f'),jeans=lambda:trs('#8fb0d6','#5a7da9',1))
LO=[(408,1112),(492,1110),(500,1150),(504,1176),(378,1180),(350,1168),(362,1148),(396,1138)];RO=[(604,1108),(686,1106),(698,1134),(738,1148),(752,1168),(744,1176),(612,1180),(604,1150)]
SOL="for p in([(348,1166),(430,1172),(508,1166),(508,1192),(430,1198),(350,1190)],[(600,1168),(680,1172),(756,1164),(754,1190),(680,1198),(602,1192)]):wsh(p,SO,SS);ink(p,5,closed=True)\n"
add('sneakers',"SO,SS='#fffdf8','#d9c4cf'\nfor p,m in((LO,1),(RO,-1)):\n    wsh(p,'#f58fae','#cf4f7a');ink(p,6.5,closed=True)\n    x=p[0][0]+(20 if m>0 else 62)\n    for y in(1122,1136,1150):ink([(x-15,y+3),(x+12,y-3)],5,'#fffaf5');\n    star(x+(50 if m>0 else -48),1144,14,'#fffaf5','#d9c4cf',3.4)\n"+SOL)
add('maryjanes',"""SO,SS='#5f3f4c','#3a2430'
for p in([(384,1130),(414,1150),(480,1134),(500,1150),(504,1178),(380,1182),(350,1170),(358,1148)],[(612,1134),(660,1150),(704,1128),(738,1148),(752,1168),(744,1178),(612,1182),(604,1150)]):wsh(p,'#a8415f','#6f2039');ink(p,6.5,closed=True)
for a,b in(((398,1112),(496,1120)),((604,1118),(690,1110))):ink([a,((a[0]+b[0])/2,a[1]+12),b],15);ink([a,((a[0]+b[0])/2,a[1]+12),b],8,'#a8415f')
heart(420,1124,10,'#f7d774','#cf9d3e',3.4);heart(668,1122,10,'#f7d774','#cf9d3e',3.4)
for a in((412,488),(602,678)):
    p=[(a[0],1030),(a[1],1030)]+[(a[1]+4-i*(a[1]-a[0]+8)/6,1062 if i%2==0 else 1050) for i in range(7)];wsh(p,'#fffdf8','#e8c0c4');ink(p,4.5,closed=True)
"""+SOL)
add('ballet',"""for p in([(376,1146),(410,1164),(478,1150),(500,1140),(506,1182),(430,1192),(364,1190),(350,1172)],[(604,1140),(630,1152),(692,1162),(728,1144),(752,1172),(738,1190),(680,1192),(602,1184)]):wsh(p,'#f9b9c8','#dc7f95');ink(p,6.5,closed=True)
for x0,x1 in((416,492),(606,682)):
    for y in(1120,1070,1020,970):
        ink([(x0,y),((x0+x1)/2,y-22),(x1,y-46)],7,'#f28aa6');ink([(x1,y),((x0+x1)/2,y-22),(x0,y-46)],7,'#f28aa6')
    k=(x0+x1)/2
    for d in(-1,1):
        p=[(k,930),(k+d*20,912),(k+d*36,922),(k+d*32,944),(k+d*12,940)];wsh(p,'#f28aa6','#d9487a');ink(p,4,closed=True)""")
add('platforms',"""for p in([(400,980),(496,984),(500,1110),(508,1150),(504,1178),(380,1180),(352,1166),(364,1140),(402,1112)],[(592,984),(684,976),(690,1100),(732,1136),(750,1160),(742,1178),(616,1180),(604,1160),(602,1110)]):wsh(p,'#c4aeea','#8a6cc0');ink(p,7,closed=True)
for x in(448,646):
    for y in(1012,1046,1080):ink([(x-46,y),(x,y+8),(x+44,y-2)],10,'#fffaf5');ink([(x-46,y-5),(x,y+3),(x+44,y-7)],3);ink([(x-46,y+5),(x,y+13),(x+44,y+3)],3);heart(x,y+4,9,'#f28aa6','#d9487a',3)
for p in([(348,1168),(430,1174),(510,1168),(510,1216),(430,1222),(350,1214)],[(598,1170),(680,1174),(756,1166),(756,1212),(680,1222),(600,1216)]):wsh(p,'#fffaf5','#cdbce8');ink(p,6,closed=True);ink([(p[0][0]+4,1196),(p[1][0],1202),(p[2][0]-4,1194)],3)""")
add('cowgirl',"""for p,x in(([(398,940),(424,956),(448,930),(474,958),(500,944),(498,1060),(504,1150),(506,1180),(380,1184),(338,1176),(360,1150),(402,1116)],449),([(590,944),(616,958),(642,928),(666,954),(690,938),(690,1060),(698,1112),(742,1146),(768,1174),(740,1184),(616,1184),(604,1150),(600,1060)],642)):
    wsh(p,'#e8a57e','#b06a48');ink(p,7,closed=True)
    ink([(x-40,970),(x,960),(x+40,970)],3,'#fffaf5')
    heart(x,1020,18,'#f0668a','#b9355f',4);ink([(x,1046),(x-16,1066),(x,1086),(x+16,1066),(x,1046)],3,'#fffaf5')
for p in([(346,1178),(500,1182),(508,1180),(508,1200),(462,1202),(460,1192),(350,1190)],[(602,1180),(760,1178),(758,1190),(648,1192),(646,1202),(602,1200)]):wsh(p,'#7a4a3c','#4d2c25');ink(p,4.5,closed=True)""")
add('moonbag',"""ink([(585,372),(540,450),(480,540),(430,618)],11);ink([(585,372),(540,450),(480,540),(430,618)],5,'#f7d774')
p=[(400,600),(352,622),(326,672),(342,726),(392,752),(446,738),(462,716),(414,716),(384,684),(386,640)];wsh(p,'#f7d774','#cf9d3e');ink(p,6.5,closed=True);star(424,650,15,'#fffaf5','#d9c4cf',3.4);star(372,690,8,'#fffaf5','#d9c4cf',3)""")
def loc(n,body):add(n,"WARP=False;c.save();c.translate(506,252);c.rotate(7);c.scale(.99,.99)\n"+body+"\nc.restore()")
loc('beret',"p=[(-88,-44),(-92,-86),(-48,-130),(20,-146),(84,-124),(112,-78),(98,-46),(40,-64),(-28,-62)];wsh(p,'#d9607f','#9c2f52');ink(p,7.5,closed=True);ink([(10,-144),(16,-162)],8);ink([(-80,-54),(-28,-74),(40,-76),(94,-58)],3.6)")
loc('catears',"for p,q in(([(-84,-62),(-82,-146),(-34,-104)],[(-74,-80),(-74,-124),(-50,-102)]),([(36,-108),(88,-146),(88,-60)],[(54,-104),(78,-122),(78,-80)])):wsh(p,'#5f4650','#33232b');ink(p,6.5,closed=True);wsh(q,'#f5a3b5','#d9688c')\nink([(-92,-26),(-76,-80),(-6,-114),(70,-88),(98,-22)],15);ink([(-91,-28),(-76,-79),(-6,-113),(70,-87),(97,-24)],8,'#8d6a78')")
loc('starpins',"star(74,-40,22);star(92,-8,15,'#f9b9c8','#dc7f95');star(52,-66,14,'#c4aeea','#8a6cc0');star(-74,-38,13)")
loc('ribbons',"for x,y in((-80,-40),(88,-34)):\n    for d in(-1,1):\n        t=[(x,y+4),(x+d*8,y+44),(x+d*22,y+40),(x+d*8,y+2)];wsh(t,'#8fb8de','#5a86b3');ink(t,4.5,closed=True)\n        k=[(x,y),(x+d*22,y-22),(x+d*38,y-12),(x+d*34,y+14),(x+d*14,y+10)];wsh(k,'#8fb8de','#5a86b3');ink(k,5,closed=True)\n    k=ring(x,y,8,9,8);wsh(k,'#b9d4ec','#5a86b3');ink(k,4,closed=True)")
def lens(A,B,col_,sat,tn,ta):
    for k,o in((A,1),(B,1)):
        O=pth(k);z=O.getBounds();cx,cy=z.centerX(),z.centerY();f=min(z.width(),z.height());s0=(f-13)/f;m=skia.Matrix();m.setScale(s0,s0,cx,cy);I_=skia.Path(O);I_.transform(m)
        c.drawPath(I_,P(tn,ta));c.save();c.clipPath(I_,True);c.drawPath(sh([(cx-22,cy+20),(cx-8,cy-26),(cx+2,cy-26),(cx-12,cy+20)]),P('#ffffff',.4));c.restore()
        fr=skia.Op(O,I_,skia.PathOp.kDifference_PathOp);c.drawPath(fr,P(col_));c.drawPath(O,P(DK,1,0,None,2.6));c.drawPath(I_,P(DK,1,0,None,2))
GL="ink([(-27,14),(-20,9),(-12,13)],9);ink([(-27,14),(-20,9),(-12,13)],4.5,CC);ink([(44,10),(66,6),(84,2)],8);ink([(44,10),(66,6),(84,2)],4,CC)\n"
def sq(x,y,a,b):return sh([(x-a,y),(x-a,y-b*.8),(x-a*.8,y-b),(x,y-b),(x+a*.8,y-b),(x+a,y-b*.8),(x+a,y),(x+a,y+b*.7),(x+a*.7,y+b),(x,y+b),(x-a*.7,y+b),(x-a,y+b*.7)])
def cat_(x,y,a,b,d):return sh([(x-d*a,y),(x-d*a*.9,y-b*.7),(x,y-b*.9),(x+d*a*.8,y-b*1.15),(x+d*a*1.35,y-b*1.35),(x+d*a*1.05,y-b*.2),(x+d*a*.75,y+b*.7),(x,y+b),(x-d*a*.75,y+b*.7)])
def hrt(x,y,a,b):return sh([(x,y+b),(x-a*.95,y+b*.02),(x-a*.9,y-b*.75),(x-a*.35,y-b*.85),(x,y-b*.42),(x+a*.35,y-b*.85),(x+a*.9,y-b*.75),(x+a*.95,y+b*.02)])
def str_(x,y,a,b):return poly([(x+math.cos(t)*(a if i%2==0 else a*.62),y+math.sin(t)*(b if i%2==0 else b*.62)) for i,t in enumerate(np.linspace(-1.571,4.712,11)[:-1])])
for n,A,B,cc,ss,tn,ta in(('ground','sh(ring(17,20,34,32))','sh(ring(-47,20,24,30))','#c9845f','','#ffffff',.14),('gsquare','sq(17,20,35,27)','sq(-47,20,24,26)','#4b3a48','','#ffffff',.14),('gcat','cat_(17,19,33,28,1)','cat_(-47,19,22,27,-1)','#e8587f','','#ffffff',.14),('gheart','hrt(17,20,40,38)','hrt(-48,20,28,35)','#f28aa6','','#f0668a',.45),('gstar','str_(17,20,48,48)','str_(-50,20,32,44)','#f7d774','','#f9c46a',.42)):
    loc(n,f"CC='{cc}'\n"+GL+f"lens({A},{B},'{cc}','','{tn}',{ta})")

def hf(n,body):
    exec(f"def {n}():\n    T_()\n"+''.join('    '+l+'\n' for l in body.split('\n') if l.strip())+"    c.restore()\n",globals());TREG[n]=(globals()[n],HD)
def face():
    T_();e=[(70,4),(84,-2),(94,8),(92,26),(82,38),(70,32)];wsh(e,0,0);ink(e[:5]+[(72,34)],4.6);ink([(78,8),(86,12),(82,24)],2.8)
    wsh(FC,0,0);shd(FC,[(-90,-60),(80,-60),(84,6),(50,4),(20,-6),(-30,0),(-72,4)],'',.32,0);shd(FC,[(72,0),(96,20),(50,80),(0,100),(40,66),(62,36)],'',.42,0)
    ink([(-73,2),(-68,18),(-71,40),(-54,68),(-26,90),(-10,92),(16,84),(52,61),(66,42)],5.5);c.restore()
TREG['face']=(face,SKD)
hf('shortB',"q=[(20,-96),(80,-78),(104,-30),(104,14),(96,46),(78,66),(50,66),(30,20)];wsh(q,0,0);ink(q[1:7],6.5)")
hf('cropF',"q=[(-74,8),(-86,-30),(-74,-80),(-40,-112),(6,-124),(58,-110),(94,-66),(100,-16),(92,8),(82,-8),(74,-30),(60,-36),(46,-56),(32,-36),(16,-58),(0,-38),(-16,-58),(-32,-36),(-46,-54),(-62,-24)];wsh(q,0,0);ink(q[:9],7.5);ink(q[8:]+q[:1],5)\nfor l in([(4,-118),(-10,-92),(-14,-66)],[(24,-116),(28,-90),(20,-64)],[(48,-108),(58,-80),(50,-60)],[(-24,-114),(-46,-86),(-48,-60)]):ink(l,3.4)\nink([(0,-122),(8,-138),(22,-136)],4)")
hf('sideF',"q=[(-70,6),(-92,-26),(-92,-72),(-62,-116),(-10,-136),(46,-122),(88,-80),(100,-24),(94,8),(82,-4),(76,-34),(60,-58),(38,-66),(4,-56),(-30,-38),(-54,-16)];wsh(q,0,0);ink(q[:9],7.5);ink(q[8:]+q[:1],5.5)\nink([(44,-120),(46,-92),(40,-68)],5)\nfor l in([(38,-96),(-10,-104),(-62,-76),(-78,-36)],[(38,-82),(-6,-84),(-50,-58),(-68,-22)],[(56,-104),(74,-76),(84,-34)]):ink(l,3.4)")
hf('buzzF',"q=[(-72,2),(-80,-34),(-60,-78),(-10,-101),(42,-95),(80,-64),(94,-20),(90,14),(80,0),(74,-32),(44,-54),(0,-60),(-36,-52),(-60,-28)];wsh(q,0,0);ink(q[:8],6.5);ink(q[7:]+q[:1],4)\nfor i in range(54):\n    a=R.uniform(3.35,6.1);d=R.uniform(.72,1);x,y=6+math.cos(a)*84*d,2+math.sin(a)*98*d\n    if y<-58 or x>76:ink([(x,y),(x+3,y+5)],2.4)")
hf('fadeF',"q=[(-72,2),(-80,-34),(-60,-78),(-10,-98),(42,-94),(80,-64),(94,-20),(90,14),(80,0),(74,-34),(44,-56),(0,-62),(-36,-54),(-60,-28)];wsh(q,0,0);ink(q[:8],6);ink(q[7:]+q[:1],4)\nfor i in range(26):\n    x,y=R.uniform(78,90),R.uniform(-50,6);ink([(x,y),(x+2,y+5)],2.2)\ncurls([(-66,-66,20),(-46,-88,23),(-16,-104,25),(18,-108,26),(50,-96,25),(72,-72,21),(-30,-66,19),(2,-76,21),(34,-72,20),(58,-56,16)])")
hf('fluffF',"q=[(-70,14),(-98,-2),(-106,-38),(-98,-80),(-66,-112),(-30,-134),(14,-138),(58,-126),(94,-92),(112,-48),(106,-4),(92,22),(78,4),(64,-22),(54,2),(36,-24),(20,2),(2,-26),(-14,4),(-30,-20),(-44,6),(-56,-12)];wsh(q,0,0);ink(q[:12],7.5);ink(q[11:]+q[:1],5)\nfor l in([(0,-132),(-20,-96),(-26,-44)],[(10,-132),(20,-94),(12,-46)],[(30,-130),(56,-90),(50,-40)],[(-20,-130),(-58,-90),(-62,-36)],[(56,-120),(88,-76),(84,-24)]):ink(l,3.6)\nink([(4,-134),(16,-156),(36,-150)],5);ink([(0,-134),(-16,-152),(-30,-146)],4)")
hf('knotF',"k=ring(52,-128,30,27,10);wsh(k,0,0);ink(k,6,closed=True);ink([(34,-134),(50,-146),(68,-136)],3.4);ink([(32,-122),(52,-116),(72,-126)],3.4)\nq=[(-74,4),(-86,-34),(-64,-86),(-12,-112),(44,-106),(84,-70),(98,-20),(92,12),(80,-4),(68,-38),(38,-62),(-4,-68),(-40,-56),(-64,-26)];wsh(q,0,0);ink(q[:8],7.5);ink(q[7:]+q[:1],5)\nfor l in([(-70,-32),(-20,-84),(34,-106)],[(-34,-58),(4,-88),(40,-104)],[(38,-62),(44,-84),(50,-102)],[(80,-20),(76,-62),(60,-100)]):ink(l,3.4)")
hf('twistF',"q=[(-72,2),(-80,-34),(-60,-78),(-10,-100),(42,-95),(80,-64),(94,-20),(90,14),(80,0),(74,-32),(44,-54),(0,-60),(-36,-52),(-60,-28)];wsh(q,0,0);ink(q[7:]+q[:1],4);ink(q[5:8],6)\nfor x0,y0,x1,y1 in((62,-70,96,-88),(40,-84,66,-128),(12,-92,22,-142),(-16,-90,-22,-138),(-42,-76,-66,-118),(-62,-54,-100,-78),(76,-46,110,-52),(28,-66,44,-108),(-2,-68,0,-116),(-30,-62,-44,-100),(52,-52,82,-68),(-54,-38,-88,-46)):strand([(x0,y0),((x0+x1)/2+4,(y0+y1)/2),(x1,y1)],21,8)")
HATS=['beret','catears','starpins','ribbons'];GLS=['ground','gsquare','gcat','gheart','gstar']
W2=['stripe','turtleneck','hoodie','cardigan','denim','cloak','cloakf','jeans','shorts','tiered','pinafore','sneakers','maryjanes','ballet','platforms','cowgirl','moonbag']
SIT2=['jeans','shorts','tiered','pinafore','sneakers','maryjanes','ballet','platforms','cowgirl']

def npc(n,body):add(n,"WARP=False\n"+body)
def eye(x,y,a=14,b=18):
    c.drawPath(ell(x,y,a,b),P('#5f3930'));c.drawPath(ell(x-a*.3,y-b*.35,a*.36,b*.32),P('#ffffff'))
npc('coral',"""for d in(-1,1):
    for i in range(3):ink([(500+d*120,720+i*26),(500+d*(190+i*8),716+i*34),(500+d*(206+i*4),770+i*36)],15);ink([(500+d*120,720+i*26),(500+d*(190+i*8),716+i*34),(500+d*(206+i*4),770+i*36)],8,'#e8755f')
    ink([(500+d*130,690),(500+d*200,640),(500+d*206,580)],30);ink([(500+d*130,690),(500+d*200,640),(500+d*206,580)],20,'#f08c74')
    p=[(500+d*170,590),(500+d*150,520),(500+d*184,462),(500+d*214,470),(500+d*206,520),(500+d*236,476),(500+d*268,508),(500+d*258,570),(500+d*214,604)];wsh(p,'#f08c74','#b94a3a');ink(p,7.5,closed=True)
    ink([(500+d*46,610),(500+d*52,540)],20);ink([(500+d*46,610),(500+d*52,540)],12,'#f08c74')
p=[(350,700),(372,626),(440,590),(560,590),(628,626),(650,700),(620,800),(540,850),(460,850),(380,800)];wsh(p,'#f08c74','#b94a3a');ink(p,8,closed=True)
wsh([(400,760),(500,744),(600,760),(570,826),(500,840),(430,826)],'#fbd6c2','#e0a48e');ink([(410,772),(500,756),(590,772)],3.5,'#b94a3a')
for x in(448,552):
    k=ring(x,520,36,38);wsh(k,'#fffdf8','#d9c4cf');ink(k,6.5,closed=True);eye(x+3,524)
ink([(452,690),(478,712),(500,716),(522,712),(548,690)],6)
for x in(412,588):c.drawPath(ell(x,692,25,13),P('#e0503f',.55))
star(560,606,30,'#f7d774','#cf9d3e',5)
""")
npc('nib',"""b=[(320,900),(300,790),(262,750),(296,716),(256,660),(304,636),(282,570),(338,560),(338,494),(396,508),(420,446),(470,480),(512,430),(552,480),(606,452),(620,512),(680,506),(676,566),(728,584),(702,640),(746,672),(704,716),(738,760),(698,794),(684,900)]
k=poly(np.array(b,float));wsh(k,'#9a7566','#6b4a40');c.drawPath(k,P(DK,1,0,None,5.5))
for x,y in((340,650),(360,560),(430,520),(520,494),(610,530),(660,610),(664,700),(330,740)):ink([(x-8,y+16),(x,y-10),(x+10,y+14)],4,'#6b4a40')
f=[(378,640),(410,560),(500,536),(590,560),(622,640),(600,720),(540,768),(500,776),(460,768),(400,720)];wsh(f,'#fbe6cf','#dcb693');ink(f,7.5,closed=True)
for x in(386,614):
    e=ring(x,570,30,32);wsh(e,'#c79a86','#8f6253');ink(e,6,closed=True)
for x in(446,554):eye(x,640,13,17);ink(ring(x,640,38,36),5,closed=True)
ink([(484,636),(500,628),(516,636)],5);shp_=ring(500,690,19,14);wsh(shp_,'#5f3930','#3a2430');c.drawPath(ell(494,685,6,4),P('#ffffff'))
ink([(478,722),(490,732),(500,720),(510,732),(522,722)],5)
for x in(410,590):c.drawPath(ell(x,694,22,12),P('#f48a8f',.6))
j=[(360,900),(380,800),(450,768),(550,768),(620,800),(640,900)];wsh(j,'#7fa3a8','#4f7378');ink(j,7.5,closed=True)
for p,h in(([(404,810),(498,826),(498,900),(404,900)],'#e06b86'),([(502,826),(596,810),(596,900),(502,900)],'#e06b86')):wsh(poly(np.array(p,float)),h,'#a83a58');c.drawPath(poly(np.array(p,float)),P(DK,1,0,None,5))
star(550,862,20);star(450,862,20)
""")
npc('puff',"""b=[(360,850,70),(440,870,80),(560,870,80),(640,850,70),(400,770,70),(600,770,70),(500,790,90)]
k=union(b);wsh(k,'#fffdfb','#d9cdec');c.drawPath(k,P(DK,1,0,None,5.5))
for d in(-1,1):
    p=[(500+d*108,610),(500+d*180,586),(500+d*222,622),(500+d*186,658),(500+d*116,656)];wsh(p,'#c4b0e4','#8a72bd');ink(p,6.5,closed=True);wsh([(500+d*130,622),(500+d*180,606),(500+d*200,624),(500+d*176,642),(500+d*134,642)],'#f7b9cb','#e08aa6')
f=[(392,610),(414,540),(500,516),(586,540),(608,610),(590,700),(540,752),(460,752),(410,700)];wsh(f,'#d3c2ee','#8a72bd');ink(f,7.5,closed=True)
w=[(410,520,46),(456,478,52),(516,462,54),(574,488,50),(600,532,40),(500,520,50)];k=union(w);wsh(k,'#fffdfb','#d9cdec');c.drawPath(k,P(DK,1,0,None,5.5))
for x in(446,554):ink([(x-26,634),(x-12,648),(x+4,651),(x+22,640)],7);[ink([(x+a,648),(x+a*1.35,660)],4) for a in(-16,0,16)]
ink([(486,690),(500,698),(514,690)],5);ink([(478,714),(500,726),(522,714)],5)
for x in(420,580):c.drawPath(ell(x,680,25,14),P('#f48fb0',.65))
star(596,470,34);star(640,520,17,'#f9b9c8','#dc7f95',4)
""")
# ---- render + pack
SC_=1.2
def shot(f,mode,seed=5):
    global c,surf,R,WARP,MODE,SEATNOW,LC
    LC=DK
    MODE=mode;surf=skia.Surface(int(W*SC_),int(1420*SC_));c=surf.getCanvas();c.clear(0);c.scale(SC_,SC_);R=np.random.default_rng(seed);WARP=True;SEATNOW=SEAT
    f();return Image.fromarray(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType),'RGBA')
NPCS=('miso','bramble','pim','coral','nib','puff')
import cv2
def contour(ims,n):
    # one clean closed line around the whole piece, so no outline is left hanging open
    w=1.55*SC_
    src=ims['_m'] if '_m' in ims else ims['']
    A=np.asarray(src)[...,3];A=cv2.morphologyEx(A,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8));u=cv2.resize(A,None,fx=2,fy=2,interpolation=cv2.INTER_LINEAR);D=cv2.distanceTransform((u>127).astype(np.uint8),cv2.DIST_L2,5)/2
    ln=np.clip(w+.5-D,0,1);ln=cv2.resize(ln,(A.shape[1],A.shape[0]),interpolation=cv2.INTER_AREA)*(np.asarray(src)[...,3]/255.)
    if '_m' in ims:
        q=np.array(ims['_l']);o=np.maximum(q[...,3],(ln*255).astype(np.uint8));q[...,:3]=255;q[...,3]=o;ims['_l']=Image.fromarray(q,'RGBA')
    else:
        q=np.array(ims['']).astype(np.float32);l=rgbh(LC);q[...,:3]=q[...,:3]*(1-ln[...,None])+l*ln[...,None];ims['']=Image.fromarray(q.clip(0,255).astype(np.uint8),'RGBA')
    return ims
def render(n):
    global DARK,KEEP,OLD
    OLD=n in NPCS or n=='face'
    if n in REG:ims={'':shot(REG[n],'f')}
    else:
        f,DARK=TREG[n];KEEP=n in('skin','face');ims={'_'+k:shot(f,k) for k in 'msl'};KEEP=False
    if not OLD and n not in('skin','frame','chair','chairfl'):ims=contour(ims,n)
    OLD=False
    bs=[i.getbbox() for i in ims.values() if i.getbbox()];b=(min(x[0] for x in bs),min(x[1] for x in bs),max(x[2] for x in bs),max(x[3] for x in bs))
    pos=[round((b[0]/SC_-X0)/FW*100,2),round((b[1]/SC_-Y0)/FH*100,2),round((b[2]-b[0])/SC_/FW*100,2),round((b[3]-b[1])/SC_/FH*100,2)]
    return {k:(pos,i.crop(b)) for k,i in ims.items()}
def pack(name,items,wide=3000):
    o=sorted(items.items(),key=lambda q:-q[1][1].height);x=y=h=0;pl={}
    for n,(pos,im) in o:
        if x+im.width>wide:x=0;y+=h+3;h=0
        pl[n]=(x,y);x+=im.width+3;h=max(h,im.height)
    A=Image.new('RGBA',(wide,y+h));M={}
    for n,(pos,im) in o:A.paste(im,pl[n]);M[n]=pos+[*pl[n],im.width,im.height,name]
    A.save(f'../game/art3/{name}.webp',quality=88,alpha_quality=92,method=4);print(name,A.size,len(items));return M
import os,glob,shutil
for f in glob.glob('../game/art3/*'):os.remove(f)
META={}
core={}
for n in ['clip','crown']+HATS+GLS+['miso','bramble','pim','coral','nib','puff']+[n for n in TREG if n not in('skin','frame')]:
    for k,v in render(n).items():core[n+k]=v
META['core']=pack('core',core);SC_=1.2
SITS=['skin','under','skirt','trousers','longskirt','greaves','lakeboots']
for SHAPE in SHAPES:
    it={}
    for n in ['skin','under','blouse','sweater','jacket','skirt','trousers','longskirt','greaves','lakeboots','satchel','basket','chair','chairfl','frame']:
        for k,v in render(n).items():it[n+k]=v
    i2={}
    for n in W2:
        for k,v in render(n).items():i2[n+k]=v
    SEAT=True
    for n in SITS+SIT2:
        for k,v in render(n).items():(i2 if n in SIT2 else it)[n+'@'+k]=v
    SEAT=False;META[SHAPE]={**pack(SHAPE,it),**pack(SHAPE+'2',i2)}
SC_=.34;tb={}
for SHAPE in SHAPES:
    for n in['skin','under','blouse','skirt','greaves']:
        for k,v in render(n).items():tb[SHAPE+':'+n+k]=v
M=pack('bodies',tb,1400)
for SHAPE in SHAPES:META['t_'+SHAPE]={k.split(':')[1]:v for k,v in M.items() if k.startswith(SHAPE+':')}
json.dump(META,open('meta_flat.json','w'))
