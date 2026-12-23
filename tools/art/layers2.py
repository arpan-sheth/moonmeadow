import re
src=open('paint.py').read()
exec(src[:src.index('# ---------- ground')].replace('W,H=1360,1000','W,H=1300,1300').replace('S=1.5','S=1.3').replace('default_rng(7)','default_rng(11)'))
DK='#5f3930'
WARP=True
def wp(p):
    p=np.array(p,float)
    if not WARP:return p
    x,y=p[...,0].copy(),p[...,1].copy()
    u=np.clip((y-380)/720,0,1);X=x-34*np.sin(np.pi*u)
    Y=np.where(y<600,y,np.where(y<1040,600+(y-600)*1.13,y+57))
    Y=Y+(x-506)*.10*np.exp(-((y-400)/90)**2)-(x-506)*.09*np.exp(-((y-620)/90)**2)
    return np.stack([X,Y],-1)
_s0=samp
def samp(p,n=14,closed=False):return _s0(wp(p),n,closed)
def ink(p,w=6,h=DK,a=.9,ghost=.8,closed=False,j=1.0):
    s=samp(p,16,closed);w=w*.74
    if closed:s=np.vstack([s,s[:14]])
    n=len(s);s=s+wob(n,j*1.1);d=np.gradient(s,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-6;N=np.stack([-d[:,1],d[:,0]],1);t=np.linspace(0,1,n)
    k=max(4,n//9);lo=.18 if ghost else .6;v=np.interp(t,np.linspace(0,1,k),R.uniform(lo,1.35,k))*np.clip(np.minimum(t/.15,(1-t)/.28),.08,1);v*=R.uniform(.88,1.12,n);ww=w/2*v
    c.drawPath(poly(np.vstack([s+N*ww[:,None],(s-N*ww[:,None])[::-1]])),P(h,a))
    for g in range(2 if ghost and n>40 else 0):
        if R.uniform()<ghost:
            u=int(n*R.uniform(0,.45));e=int(n*R.uniform(.6,1));q=s[u:e]+wob(e-u,2.4)+R.normal(0,2.2,2);c.drawPath(taper(q,max(1.3,w*.3),.3,.6),P(h,a*R.uniform(.35,.65)))
def wsh(p,base,sat,off=(6,-5),pale=.75,gloss=(),a=.92):
    k=sh(p) if not isinstance(p,skia.Path) else p;c.save();c.translate(*off);c.drawPath(k,P(base,a));c.save();c.clipPath(k,True);b=k.getBounds();w,h=b.width(),b.height();z=min(w,h)
    for i in range(5):
        x,y=R.uniform(b.left(),b.right()),R.uniform(b.top(),b.bottom());t=np.linspace(0,6.283,9)[:-1];r=z*R.uniform(.25,.6)
        q=sh(np.stack([x+np.cos(t)*r*R.uniform(.5,1.2,8),y+np.sin(t)*r*1.5*R.uniform(.5,1.2,8)],1));c.drawPath(q,P('#ffffff' if i<3 else sat,pale*.55 if i<3 else .15,1.2))
    c.drawPath(k,P(sat,.34,6,None,9));c.drawPath(k,P(sat,.38,.8,None,2))
    for g in gloss:c.drawPath(taper(samp(g),z*.07+3,.4,.6),P('#ffffff',.85,.7))
    c.restore();c.restore()
def shd(clipk,p,h,a=.5,off=(5,-4)):
    c.save();c.translate(*off);c.clipPath(sh(clipk),True);c.drawPath(sh(p),P(h,a,.9));c.restore()
def blot(x,y,r=5):c.drawPath(sh([(x+math.cos(t)*r*R.uniform(.6,1.3),y+math.sin(t)*r*R.uniform(.5,1.1)) for t in np.linspace(0,6.283,8)[:-1]]),P(DK,.92))
def fl(x,y,r,h='#f7a8b8',s='#e4688a',rot=0):
    global WARP
    x,y=map(float,wp((x,y)));o=WARP;WARP=False
    c.save();c.translate(x,y);c.rotate(rot)
    for i in range(5):
        c.save();c.rotate(i*72+R.uniform(-6,6));p=[(0,0),(-r*.45,-r*.55),(-r*.2,-r),(r*.1,-r*.88),(r*.35,-r*.95),(r*.42,-r*.45)];wsh(p,h,s,(1.5,-1.5));ink(p[1:],max(2,r*.12),ghost=.3,j=.5);c.restore()
    c.drawPath(ell(0,0,r*.2,r*.2),P('#f4cf6e'));ink([(-r*.18,0),(0,r*.2),(r*.18,0)],2,ghost=0,j=.2);c.restore();WARP=o
def leaf(x,y,l,rot):
    global WARP
    x,y=map(float,wp((x,y)));o=WARP;WARP=False
    c.save();c.translate(x,y);c.rotate(rot);p=[(0,0),(l*.3,-l*.2),(l*.75,-l*.16),(l,0),(l*.6,l*.17),(l*.25,l*.13)];wsh(p,'#c3cc9a','#7f8f5a',(2,-2));ink(p,3,closed=True,ghost=.2,j=.5);ink([(0,0),(l*.8,0)],1.8,ghost=0);c.restore();WARP=o

import json
from PIL import Image
META=json.load(open('../game/art/meta.json'))
X0,Y0,FW,FH=190,40,760,1290
def layer(name,fn,seed=5):
    global c,surf,R,WARP
    surf=skia.Surface(int(W*S),int(1420*S));c=surf.getCanvas();c.clear(0);c.scale(S,S);R=np.random.default_rng(seed);WARP=True
    fn();im=Image.fromarray(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType),'RGBA')
    b=im.getbbox();im=im.crop(b);im.save(f'../game/art/{name}.webp',quality=86,method=4)
    META[name]=[round((b[0]/S-X0)/FW*100,2),round((b[1]/S-Y0)/FH*100,2),round((b[2]-b[0])/S/FW*100,2),round((b[3]-b[1])/S/FH*100,2)]
SK,SKs='#fee6d8','#f3a995';HR,HS,PK='#dcb3cc','#a66d96','#f9b3c4'

MODE='l';DARK='#7a2a2e'
_w,_i,_s,_c=wsh,ink,shd,c
def pth(p):return sh(p) if not isinstance(p,skia.Path) else p
def wsh(p,base,sat,off=(2,-2),pale=.3,gloss=(),a=1):
    k=pth(p)
    if MODE=='m':
        c.save();c.translate(*off);c.drawPath(k,P('#ffffff'));c.restore();return
    if MODE=='s':
        c.save();c.translate(*off);c.clipPath(k,True);b=k.getBounds();z=min(b.width(),b.height())
        # hide shading of whatever is underneath, so shapes overlap cleanly
        q=skia.Paint(AntiAlias=True,BlendMode=skia.BlendMode.kClear);c.drawPath(k,q)
        for i in range(4):
            x,y=R.uniform(b.left(),b.right()),R.uniform(b.top(),b.bottom());t=np.linspace(0,6.283,9)[:-1];r=z*R.uniform(.25,.6)
            q=sh2(np.stack([x+np.cos(t)*r*R.uniform(.5,1.2,8),y+np.sin(t)*r*1.5*R.uniform(.5,1.2,8)],1));c.drawPath(q,P('#ffffff' if i<3 else DARK,pale*.42 if i<3 else .09,1.2))
        c.drawPath(k,P(DARK,.2,6,None,10));c.drawPath(k,P(DARK,.22,.8,None,2))
        for g in gloss:c.drawPath(taper(samp(g),z*.07+3,.4,.6),P('#ffffff',.5,.8))
        c.restore();return
    c.save();c.clipPath(k,True);c.drawPath(k,skia.Paint(AntiAlias=True,BlendMode=skia.BlendMode.kClear));c.restore()
def sh2(p):return poly(_s0(p,14,True))
def shd(k,p,h,a=.5,off=(2,-2)):
    if MODE!='s':return
    c.save();c.translate(*off);c.clipPath(pth(k),True);c.drawPath(sh(p),P(DARK,a*.42,.9));c.restore()
def ink(p,w=6,h=DK,a=.9,ghost=.8,closed=False,j=1.0):
    if MODE=='l':_i(p,w,'#ffffff',a,ghost,closed,j)
def tint(p,h,a,blur=0):
    if MODE=='s':c.drawPath(p,P(h,a,blur))
def trio(name,fn_,dark,seed=5):
    global MODE,DARK,c,surf,R,WARP
    DARK=dark;ims={}
    for MODE in 'msl':
        surf=skia.Surface(int(W*S),int(1420*S));c=surf.getCanvas();c.clear(0);c.scale(S,S);R=np.random.default_rng(seed);WARP=True
        fn_();ims[MODE]=Image.fromarray(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType),'RGBA')
    bs=[i.getbbox() for i in ims.values() if i.getbbox()];b=(min(x[0] for x in bs),min(x[1] for x in bs),max(x[2] for x in bs),max(x[3] for x in bs))
    for k,i in ims.items():i.crop(b).save(f'../game/art/{name}_{k}.webp',quality=84,alpha_quality=88,method=4)
    META[name]=[round((b[0]/S-X0)/FW*100,2),round((b[1]/S-Y0)/FH*100,2),round((b[2]-b[0])/S/FW*100,2),round((b[3]-b[1])/S/FH*100,2)]
SKD='#a83c2c';HD='#2c1230'
def skin():
    for l in([(446,590),(430,720),(422,820),(418,900),(420,1050),(480,1050),(494,900),(508,800),(520,700),(522,630)],[(522,630),(540,740),(564,840),(588,930),(606,1050),(672,1046),(664,920),(650,820),(626,700),(598,590)]):wsh(l,SK,SKs,(2,-2),.3);ink(l,6)
    nk=[(470,320),(474,372),(440,392),(505,430),(575,388),(536,366),(536,320)];wsh(nk,SK,SKs)
    shd(nk,[(465,325),(540,325),(538,356),(500,384),(474,362)],'',.95)
    ink([(474,336),(475,372),(450,388)],6);ink([(537,350),(538,368),(566,382)],5);ink([(488,398),(500,392)],2.5)
    a=[(448,466),(400,498),(344,524),(308,510),(290,450),(270,352),(304,350),(320,410),(338,460),(352,464),(392,432),(436,384),(460,392)]
    wsh(a,SK,SKs,(2,-2),.3);ink(a[:6],6.5);ink(a[6:12],6)
    b=[(590,376),(620,390),(650,450),(672,530),(678,600),(670,656),(640,654),(636,600),(624,540),(602,476),(588,430)]
    hd=[(642,640),(628,664),(632,692),(650,700),(668,690),(676,660),(668,640)];wsh(hd,SK,SKs);ink([(636,650),(628,668),(633,692),(650,700),(668,690),(676,662)],5);ink([(646,698),(646,678)],3);ink([(658,697),(660,678)],3)
    wsh(b,SK,SKs,(2,-2),.3);ink(b[:6],6.5);ink(b[6:],5.5)
    fs=[tuple(tuple(map(float,wp(q))) for q in k) for k in [((272,300),(256,244)),((285,294),(279,230)),((298,296),(303,236)),((309,306),(328,258)),((268,324),(238,300))]]
    pm=sh([(262,350),(258,318),(266,296),(290,288),(314,300),(316,326),(306,352)]);cl=skia.BlendMode.kClear
    if MODE=='l':
        for A_,B_ in fs:c.drawLine(*A_,*B_,P('#ffffff',.95,0,None,22))
        c.drawPath(pm,P('#ffffff',.95,0,None,5))
        for A_,B_ in fs:
            q=P('#ffffff',1,0,cl,17);c.drawLine(*A_,*B_,q)
        c.drawPath(pm,P('#ffffff',1,0,cl))
        ink([(270,322),(286,316),(302,322)],2.4,ghost=0);ink([(274,340),(292,330)],2,ghost=0)
    else:
        for A_,B_ in fs:c.drawLine(*A_,*B_,P('#ffffff',1,0,None if MODE=='m' else cl,18))
        c.drawPath(pm,P('#ffffff',1,0,None if MODE=='m' else cl))
        if MODE=='s':
            for A_,B_ in fs[:4]:c.drawLine(B_[0],B_[1],B_[0]+.1,B_[1]+4,P('#e0504a',.28,2,None,11))
trio('skin',skin,SKD)
def under():
    u=[(450,400),(480,404),(536,404),(570,396),(580,480),(588,560),(612,660),(622,700),(540,706),(522,668),(506,706),(434,706),(440,640),(450,556),(448,470)]
    _w(u,'#fff6f0','#e8c3b4',(2,-2),a=1);_i(u,5,closed=True)
    for b in([(418,1030),(482,1030),(490,1130),(484,1176),(400,1186),(388,1168),(420,1130)],[(606,1030),(672,1026),(680,1120),(712,1160),(704,1180),(622,1182),(610,1130)]):_w(b,'#fffaf5','#e2c0b8',(2,-2),a=1);_i(b,5,closed=True)
sh_=sh
layer('under',under)
def T_():
    global WARP
    WARP=False;c.save();c.translate(506,252);c.rotate(7);c.scale(.99,.99)
FC=[(-70,-40),(-74,0),(-68,18),(-71,40),(-54,68),(-26,90),(-10,92),(16,84),(50,62),(72,34),(80,0),(70,-60),(0,-90)]
def face():
    T_();wsh(FC,SK,SKs,(2,-2),.2);shd(FC,[(-90,-60),(80,-60),(84,6),(50,4),(20,-6),(-30,0),(-72,4)],'',.32,(0,0));shd(FC,[(72,0),(96,20),(50,80),(0,100),(40,66),(62,36)],'',.42,(0,0))
    ink([(-73,2),(-68,18),(-71,40),(-54,68),(-26,90),(-10,92),(16,84),(52,61)],5.5,j=.4);c.restore()
trio('face',face,SKD)
CP=[(-80,14),(-92,-36),(-66,-92),(-6,-120),(58,-104),(94,-52),(94,14),(84,30),(74,0),(62,-26),(56,-4),(46,8),(38,-16),(24,-40),(14,-14),(0,2),(-6,-20),(-14,-42),(-26,-16),(-40,-2),(-46,-22),(-54,-32),(-64,-8)]
def cap():
    wsh(CP,0,0,gloss=[[(-68,-62),(-46,-74),(-24,-74)],[(8,-78),(34,-74),(60,-54)]]);shd(CP,[(94,-60),(60,-40),(70,30),(110,40)],0,.6);shd(CP,[(-10,-118),(6,-90),(4,-50),(-12,-46),(-22,-90)],0,.5)
    ink([(-80,14),(-92,-36),(-66,-92),(-6,-120),(58,-104),(94,-52),(96,14)],8);ink([(84,30),(74,0),(62,-26),(56,-4),(46,8),(38,-16),(24,-40)],5.5,j=.5);ink([(24,-40),(14,-14),(0,2),(-6,-20),(-14,-42)],5.5,j=.5);ink([(-14,-42),(-26,-16),(-40,-2),(-46,-22),(-54,-32),(-64,-8),(-78,16)],5.5,j=.5)
    ink([(-8,-114),(4,-84),(6,-52)],4);ink([(6,-112),(38,-86),(52,-48)],3.5);ink([(-20,-108),(-44,-80),(-50,-48)],3.5);ink([(-4,-118),(8,-142),(30,-140)],4)
def wavyB():
    hb=[(470,150),(560,138),(612,200),(628,300),(668,390),(742,470),(778,580),(752,690),(806,770),(872,784),(800,826),(716,790),(668,700),(640,560),(560,440),(470,430),(424,470),(400,520),(404,420),(420,300),(424,200)]
    wsh(hb,0,0,gloss=[[(632,330),(690,430),(742,540)]]);shd(hb,[(560,330),(640,420),(700,540),(690,660),(620,640),(520,420)],0,.6)
    ink([(610,200),(628,300),(668,390),(742,470),(778,580),(752,690),(806,770),(872,784)],8);ink([(872,784),(800,826),(716,790),(668,700),(650,620)],6)
    for l in([(640,370),(700,480),(728,590),(712,690),(770,790)],[(655,440),(690,540),(692,640)],[(420,300),(404,420),(400,520),(424,470)],[(752,690),(730,650),(738,600)]):ink(l,4)
def wavyF():
    T_();far=[(-72,-20),(-90,20),(-94,70),(-84,112),(-100,160),(-74,140),(-64,96),(-70,50),(-62,10)];near=[(66,-20),(96,20),(104,80),(88,132),(112,190),(96,236),(140,262),(84,262),(66,206),(72,140),(74,80),(60,24)]
    for q in(far,near):wsh(q,0,0);ink(q[:-3],6.5);ink(q[-5:],5)
    ink([(84,20),(90,80),(78,140),(90,200)],3);ink([(-80,30),(-82,80),(-78,110)],3);cap();c.restore()
trio('wavyB',wavyB,HD);trio('wavyF',wavyF,HD)
def straightB():
    q=[(440,150),(560,138),(606,200),(622,320),(640,460),(650,600),(654,690),(610,704),(570,690),(520,560),(450,560),(416,640),(392,632),(400,480),(414,300),(420,200)]
    wsh(q,0,0,gloss=[[(620,360),(632,480),(640,600)]]);shd(q,[(540,330),(600,420),(612,700),(560,700),(500,420)],0,.6);ink(q[2:9],8);ink([(414,300),(400,480),(392,632),(416,640),(430,560)],7)
    for l in([(604,360),(622,520),(630,690)],[(590,420),(604,560),(608,696)],[(414,420),(406,540),(404,626)]):ink(l,3.5)
def straightF():
    T_();far=[(-72,-20),(-88,20),(-92,80),(-92,150),(-90,206),(-70,200),(-66,130),(-66,60),(-62,10)];near=[(66,-20),(94,20),(100,90),(102,170),(104,250),(78,252),(74,170),(72,90),(60,24)]
    for q in(far,near):wsh(q,0,0);ink(q[1:-2],6);ink(q[-4:],4)
    ink([(84,20),(90,120),(92,240)],3);ink([(-78,30),(-80,190)],3);cap();c.restore()
trio('straightB',straightB,HD);trio('straightF',straightF,HD)
def bobB():
    T_();q=[(-70,-60),(0,-104),(80,-70),(104,0),(112,70),(116,128),(70,146),(0,132),(-70,138),(-104,118),(-96,50),(-92,-10)];wsh(q,0,0);shd(q,[(-60,80),(80,70),(90,160),(-80,160)],0,.8);ink(q[2:7],7.5);ink(q[8:12],7);ink([(94,40),(100,110)],3.5);c.restore()
def bobF():
    T_();far=[(-72,-20),(-92,20),(-98,70),(-106,116),(-78,120),(-64,80),(-68,40),(-62,10)];near=[(66,-20),(96,20),(106,70),(118,122),(84,134),(66,100),(72,60),(60,24)]
    for q in(far,near):wsh(q,0,0);ink(q[1:-1],6)
    ink([(86,24),(94,80),(98,124)],3);cap();c.restore()
trio('bobB',bobB,HD);trio('bobF',bobF,HD)
def union(C):
    k=skia.Path()
    for x,y,r in C:k=skia.Op(k,sh_([(x+math.cos(t)*r*R.uniform(.9,1.12),y+math.sin(t)*r*R.uniform(.9,1.12)) for t in np.linspace(0,6.283,9)[:-1]]),skia.PathOp.kUnion_PathOp)
    return k
def curls(C,w=6,sp=1):
    st=R.bit_generator.state;k=union(C);R.bit_generator.state=st;R.uniform(0,1,16*len(C))
    wsh(k,0,0)
    if MODE=='s':
        for x,y,r in C:
            c.save();c.clipPath(k,True);c.drawPath(ell(x+r*.2,y+r*.3,r*.9,r*.8),P(DARK,.10,r*.2));c.drawPath(ell(x-r*.3,y-r*.4,r*.32,r*.17),P('#ffffff',.34,2));c.restore()
    if MODE=='l':
        c.drawPath(k,P('#ffffff',.9,0,None,w*.62))
        c.save();c.translate(1.6,-1);c.drawPath(k,P('#ffffff',.35,0,None,1.4));c.restore()
        if sp:
            for x,y,r in C:
                a0=R.uniform(0,6);n=R.uniform(4,6.4);ink([(x+math.cos(a0+t*n)*r*(.75-.55*t),y+math.sin(a0+t*n)*r*(.75-.55*t)) for t in np.linspace(0,1,9)],3.6,ghost=0,j=.4)
def curlyB():
    T_();C=[]
    for i,(y,l,rr) in enumerate([(-40,-88,96),(10,-102,112),(60,-108,124),(112,-108,136),(164,-100,142),(214,-82,138),(260,0,128)]):
        for x in np.arange(l,rr+1,38):C.append((x+R.uniform(-6,6),y+R.uniform(-8,8),R.uniform(25,33)))
    curls(C);c.restore()
def curlyF():
    T_();C=[(-78,-44,27),(-56,-78,29),(-22,-102,31),(18,-106,32),(56,-88,31),(84,-54,30),(94,-14,27),(-34,-66,25),(4,-72,27),(42,-60,26),(66,-28,20),(-60,-42,21),(-26,-44,16),(12,-46,17),(-88,-4,22),(-92,38,21),(-96,80,20),(98,30,24),(102,78,25),(106,126,24),(100,172,21)]
    curls(C);c.restore()
trio('curlyB',curlyB,HD);trio('curlyF',curlyF,HD)
def coilyB():
    T_();C=[(4+math.cos(t)*118,-26+math.sin(t)*112,34) for t in np.linspace(0,6.283,17)[:-1]]+[(x,y,48) for x in(-60,0,64) for y in(-90,-30,40)]
    curls(C,7,0);
    for i in range(70):
        t=R.uniform(0,6.283);r=R.uniform(78,132);x,y=4+math.cos(t)*r,-26+math.sin(t)*r*.95;ink([(x+math.cos(a)*6,y+math.sin(a)*6) for a in np.linspace(t,t+4,6)],2.6,ghost=0,j=.2)
    c.restore()
def coilyF():
    T_();C=[(-76,-24,17),(-66,-50,20),(-44,-66,21),(-16,-74,22),(14,-76,22),(42,-68,22),(64,-50,21),(78,-24,19),(84,4,15),(-40,-90,26),(0,-100,28),(40,-94,27)]
    curls(C,5,0)
    for x,y,r in C:
        for k in range(3):
            a0=R.uniform(0,6);X,Y=x+R.uniform(-r,r)*.55,y+R.uniform(-r,r)*.5;ink([(X+math.cos(a)*5,Y+math.sin(a)*5) for a in np.linspace(a0,a0+4.2,6)],2.4,ghost=0,j=.2)
    c.restore()
trio('coilyB',coilyB,HD);trio('coilyF',coilyF,HD)
def strand(p,w,seg=0,bead=0):
    s=samp(p,18);k=taper(s,w,.06,.35)
    wsh(k,0,0,(0,0))
    if MODE=='l':c.drawPath(k,P('#ffffff',.9,0,None,3.4))
    d=np.gradient(s,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-6
    for i in range(6,len(s)-6,seg or 8):
        x,y=s[i];n=np.array([-d[i][1],d[i][0]])*w*.42;t=d[i]*w*.32
        if seg:ink([tuple(s[i]-n-t),tuple(s[i]+t),tuple(s[i]+n-t)],4,ghost=0,j=.2)
        else:ink([tuple(s[i]-n*.9),tuple(s[i]+n*.7+t*.5)],2.6,ghost=0,j=.2)
def locsB():
    T_();q=[(-80,-30),(-40,-96),(30,-104),(90,-40),(100,60),(-90,60)];wsh(q,0,0)
    for i in range(11):
        u=i/10;x=-92+u*200;strand([(x*.7,-60),(x,20),(x*1.08+R.uniform(-6,6),110),(x*1.12+R.uniform(-10,10),220+R.uniform(-24,26))],21)
    c.restore()
def locsF():
    T_();q=[(-80,6),(-90,-38),(-64,-92),(-6,-118),(58,-104),(94,-52),(92,8),(70,-34),(36,-58),(-4,-66),(-40,-54),(-66,-26)];wsh(q,0,0,gloss=[[(-60,-66),(-30,-88)]]);ink(q[:7],7.5);ink(q[6:]+q[:1],5)
    for a,b in(((-60,-84),(-72,-34)),((-34,-104),(-42,-56)),((-4,-116),(-6,-68)),((30,-110),(36,-60)),((62,-96),(68,-38))):ink([a,((a[0]+b[0])/2-3,(a[1]+b[1])/2),b],4)
    for p in([(-74,-14),(-90,40),(-94,100),(-92,166)],[(-66,-24),(-78,26),(-80,70),(-78,120)],[(78,-22),(94,40),(100,110),(98,196)],[(86,-14),(108,40),(118,120),(122,184)]):strand(p,19)
    c.restore()
trio('locsB',locsB,HD);trio('locsF',locsF,HD)
def braidsB():
    T_();q=[(-78,-40),(-30,-100),(40,-100),(92,-40),(98,50),(60,100),(-70,90),(-86,20)];wsh(q,0,0);shd(q,[(-90,20),(100,20),(90,120),(-90,120)],0,.8);ink([(92,-40),(98,50),(60,100)],6);c.restore()
def braidsF():
    T_();q=[(-80,10),(-92,-36),(-66,-92),(-6,-120),(58,-104),(94,-52),(96,16),(78,0),(58,-40),(24,-66),(-8,-84),(-34,-60),(-60,-26)];wsh(q,0,0,gloss=[[(-68,-58),(-40,-84)],[(24,-88),(60,-70)]]);ink(q[:7],7.5);ink(q[6:]+q[:1],5)
    ink([(-8,-118),(-9,-84)],4);
    for l in([(-18,-108),(-52,-76),(-70,-30)],[(-28,-104),(-64,-70),(-82,-24)],[(6,-110),(48,-82),(74,-26)],[(20,-110),(66,-78),(88,-24)]):ink(l,3)
    strand([(-82,10),(-98,60),(-96,130),(-104,206),(-98,276)],34,15);strand([(88,14),(108,70),(108,150),(116,230),(110,310)],37,15)
    for x,y in((-99,262),(111,294)):
        k=ell(x,y,13,7)
        if MODE=='l':c.drawPath(k,P('#ffffff',.9,0,None,4))
    c.restore()
trio('braidsB',braidsB,HD);trio('braidsF',braidsF,HD)
# hijabs
OP=[(-68,-16),(-57,-50),(-12,-64),(38,-56),(66,-26),(71,12),(62,50),(38,74),(-4,95),(-32,93),(-56,69),(-73,40),(-69,18)]
def hijab(outer,extra):
    k=skia.Op(sh_(outer),sh_(OP),skia.PathOp.kDifference_PathOp);wsh(k,0,0,(0,0),.35,gloss=[[(-72,-62),(-48,-88),(-18,-100)],[(40,-90),(70,-64),(82,-34)]])
    shd(k,[(60,-70),(110,-40),(112,60),(70,110),(66,30)],0,.6,(0,0));ink(OP,5,closed=True,j=.4)
    ink([(-62,-46),(-14,-76),(40,-68),(74,-32)],3.4);return k
OUT=[(-88,30),(-94,-24),(-82,-78),(-42,-116),(10,-124),(64,-106),(97,-54),(101,8),(94,64),(74,104),(24,126),(-28,122),(-66,98)]
def none():c.drawPath(ell(500,300,1,1),P('#ffffff',.01))
def wrapF():
    T_();n=[(-66,84),(0,100),(78,78),(96,112),(110,150),(74,182),(10,196),(-52,184),(-88,154),(-82,118)];wsh(n,0,0);shd(n,[(20,100),(110,90),(120,170),(40,200)],0,.6);ink(n[2:]+n[:1],7)
    for l in([(-74,112),(-10,132),(78,106)],[(-84,142),(-14,164),(92,128)],[(-60,172),(6,184),(80,160)]):ink(l,4)
    hijab(OUT,0);ink(OUT[:9],7.5);ink([(74,20),(82,64),(60,100),(6,116)],4);ink([(88,-20),(94,40),(76,92)],3.4);ink([(-80,40),(-72,80),(-40,108)],3.4)
    if MODE=='s':c.drawPath(ell(82,56,5,5),P('#fff2c0',.95))
    c.restore()
def drapeB():
    q=[(560,220),(622,260),(660,360),(706,460),(740,580),(748,690),(712,716),(668,700),(640,560),(600,440),(560,380)];wsh(q,0,0,gloss=[[(664,400),(704,500),(722,600)]]);shd(q,[(590,400),(650,470),(690,700),(640,700)],0,.6);ink(q[1:9],8);ink([(640,360),(690,500),(712,700)],4);ink([(622,400),(664,540),(684,690)],3.4)
    ink([(664,684),(708,700),(744,676)],3)
def drapeF():
    T_();n=[(-70,60),(0,92),(84,60),(112,110),(134,180),(120,250),(70,292),(4,304),(-58,284),(-104,234),(-104,170),(-86,110)];wsh(n,0,0,gloss=[[(-82,150),(-84,210),(-62,256)]]);shd(n,[(40,100),(120,90),(150,240),(70,300),(60,200)],0,.6);ink(n[2:]+n[:1],7.5)
    for l in([(-76,104),(-20,150),(84,96)],[(-92,150),(-20,206),(108,140)],[(-98,206),(-10,258),(124,190)],[(90,84),(60,180),(-30,250),(-70,272)]):ink(l,4)
    ink([(-94,244),(-52,272),(4,290),(68,278),(116,240)],2.6)
    hijab(OUT,0);ink(OUT[:9],7.5);ink([(80,0),(88,60),(66,106),(10,122)],4);ink([(-80,30),(-74,80),(-44,110)],3.4);c.restore()
def turbanF():
    T_();n=[(-62,82),(0,98),(70,74),(74,110),(70,140),(8,154),(-46,142),(-60,112)];wsh(n,0,0);ink(n[2:]+n[:1],6);ink([(-56,112),(4,128),(72,104)],3.4)
    for x,y,r in((84,-104,34),(58,-128,26)):
        k=sh_([(x+math.cos(t)*r*1.15,y+math.sin(t)*r) for t in np.linspace(0,6.283,9)[:-1]]);wsh(k,0,0,(0,0),.3,gloss=[[(x-18,y-10),(x-4,y-20)]])
        if MODE=='l':c.drawPath(k,P('#ffffff',.9,0,None,4.6))
        ink([(x-r*.7,y+r*.3),(x,y-r*.2),(x+r*.8,y+r*.1)],3.6);ink([(x-r*.4,y+r*.7),(x+r*.2,y+r*.2),(x+r*.9,y+r*.4)],3)
    o=[(-86,30),(-98,-24),(-88,-84),(-46,-126),(12,-136),(70,-116),(102,-60),(102,6),(90,56),(66,94),(20,112),(-30,110),(-64,86)]
    hijab(o,0);ink(o[:9],7.5)
    for l in([(-92,-30),(-20,-88),(84,-98)],[(-94,-58),(-28,-108),(76,-112)],[(94,-10),(30,-74),(-60,-106)],[(100,-36),(48,-92),(-34,-124)]):ink(l,4)
    c.restore()
trio('wrapF',wrapF,'#3a1a30');trio('drapeB',drapeB,'#3a1a30');trio('drapeF',drapeF,'#3a1a30');trio('turbanF',turbanF,'#3a1a30')
json.dump(META,open('../game/art/meta.json','w'))
