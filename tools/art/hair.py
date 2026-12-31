"""Draws every hairstyle lock by lock. Coordinates are doll coordinates before the head is scaled in index.html.
Run: python3 hair.py  (writes art6/hair.webp and the HAIRART table in index.html)
One picture holds everything: alpha = where there is hair, red = shadow, green = shine, blue = lines. A second one holds how much tip color each spot takes."""
import re,os,json,math,random,sys,numpy as np,cv2
from playwright.sync_api import sync_playwright
here=os.path.dirname(os.path.abspath(__file__));root=os.path.join(here,'../..')
def spl(p,n=9):
    q=[p[0]]+list(p)+[p[-1]];o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=[np.array(v,float) for v in q[i-1:i+3]]
        for k in range(n):
            t=k/n;o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o.append(np.array(p[-1],float));return np.array(o)
D=lambda P:'M'+'L'.join('%.1f %.1f'%(x,y) for x,y in P)
class Hair:
    def __init__(s):s.a=[];s.t=[];s.n=0
    def fill(s,d,tip=0,grad=None,op=1):
        s.a.append(f'<path d="{d}" fill="#000" opacity="{op}"/>')
        if grad:
            s.n+=1;(x0,y0),(x1,y1),t0,t1=grad;k=f'g{s.n}'
            s.t.append(f'<linearGradient id="{k}" gradientUnits="userSpaceOnUse" x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}"><stop offset="{t0:.2f}" stop-color="#000"/><stop offset="{(t0+t1)/2:.2f}" stop-color="#8c8c8c"/><stop offset="{t1:.2f}" stop-color="#fff"/></linearGradient><path d="{d}" fill="url(#{k})" stroke="url(#{k})" stroke-width="2"/>')
        else:v=round(tip*255);s.t.append(f'<path d="{d}" fill="rgb({v},{v},{v})" stroke="rgb({v},{v},{v})" stroke-width="2"/>')
    def clip(s,d,parts):
        s.n+=1;s.a.append(f'<clipPath id="c{s.n}"><path d="{d}"/></clipPath><g clip-path="url(#c{s.n})">'+''.join(parts)+'</g>')
    def ink(s,d,w=3.4,a=1):s.a.append(f'<path d="{d}" fill="none" stroke="#00f" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{a}"/>')
    def lo(s,d,a=.6,b='b4',w=0):return f'<path d="{d}" fill="{"none" if w else "#f00"}" '+(f'stroke="#f00" stroke-width="{w}" stroke-linecap="round" ' if w else '')+f'opacity="{a}" filter="url(#{b})"/>'
    def hi(s,d,w,a=.8,b='b1'):return f'<path d="{d}" fill="none" stroke="#0f0" stroke-width="{w}" stroke-linecap="round" opacity="{a}" filter="url(#{b})"/>'
    def mass(s,d,tip=0,shade=(),shine=(),line=1,grad=None,w=3.6):
        s.fill(d,tip,grad);s.clip(d,[s.lo(q) for q in shade]+[s.hi(q,6,.5) for q in shine]);line and s.ink(d,w)
    def strand(s,p,shine=(.25,.5),a=.45,w=1.7,hw=5):
        q=spl(p);s.ink(D(q),w,a);n=len(q)
        if shine:h=q[int(n*shine[0]):int(n*shine[1])+1]+np.array([-4,-1]);len(h)>1 and s.a.append(s.hi(D(h),hw,.62))
    # one lock: thick near the middle, a soft point at the end
    def lock(s,p,w,t0=.5,shine=.8,inner=1,root=.8,blunt=0,ink=3.2,open_=.1,dark=0,t1=.88,sharp=0):
        q=spl(p,12);n=len(q);T=np.gradient(q,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-6;N=np.stack([-T[:,1],T[:,0]],1);u=np.linspace(0,1,n)
        k=(root+(1-root)*np.sin(np.clip(u/.45,0,1)*math.pi/2))*np.where(u<.45,1,np.clip(1-(np.clip(u-.45,0,1)/.55)**(1.25 if sharp else 2.1 if not blunt else 3.2),0,1)**(.95 if sharp else .8 if not blunt else .62))
        off=N*(k*w/2)[:,None];A=q+off;B=q-off;poly=D(np.vstack([A,B[::-1]]))+'Z'
        s.fill(poly,0,(q[0],q[-1],t0,t1))
        # shadow sits on the side away from the light (the right)
        R,Lf=(A,B) if A[n//2][0]>B[n//2][0] else (B,A);mid=q+(R-q)*.25
        parts=[s.lo(D(np.vstack([R+(R-q)*.3,mid[::-1]]))+'Z',.55,'b2')]
        if dark:parts.append(s.lo(poly,dark,'b4'))
        i=max(2,int(n*.22));parts.append(s.lo(D(q[:i]),.4,'b4',w))
        if shine:
            a,b=int(n*.24),int(n*.52);m=q+(Lf-q)*.38;parts.append(s.hi(D(m[a:b]),max(2.4,w*.2),shine));m2=q+(Lf-q)*.05;parts.append(s.hi(D(m2[int(n*.3):int(n*.42)]),max(1.6,w*.1),shine*.8))
        s.clip(poly,parts);j=int(n*open_)
        s.ink(D(np.vstack([A[j:],B[j:][::-1]])),ink)
        for v in range(inner):f=(v+1)/(inner+1)*2-1;m=q+off*f*.7;s.ink(D(m[int(n*.3):int(n*.82)]),1.5,.42)
    def curl(s,x,y,r,flip=1,tip=0,sq=.92,ink=3,sw=1):
        th=np.linspace(0,2*math.pi,40);P=np.stack([x+np.cos(th)*r*(1+.05*np.sin(3*th+x)),y+np.sin(th)*r*sq*(1+.05*np.cos(2*th+y))],1);d=D(P)+'Z';s.fill(d,tip)
        arc=lambda rr,a,b,cx=0,cy=0:D([(x+cx+math.cos(v)*rr*flip,y+cy+math.sin(v)*rr*sq) for v in np.linspace(a,b,16)])
        s.clip(d,[s.lo(d+f'M{x-r*.95:.1f} {y-r*.25:.1f}a{r*.92:.1f} {r*.86:.1f} 0 1 0 {r*1.7:.1f} 0a{r*.92:.1f} {r*.86:.1f} 0 1 0 {-r*1.7:.1f} 0Z',0),s.lo(arc(r*.9,.1,2.2) if flip>0 else arc(r*.9,.9,3.1),.6,'b2',r*.4),s.hi(D([(x+math.cos(v)*r*.62,y+math.sin(v)*r*.6*sq) for v in np.linspace(3.5,4.75,10)]),r*.2,.85)])
        s.ink(d,ink)
        if sw:s.ink(D([(x+flip*math.cos(v)*r*(.62-.085*(v-1)),y+math.sin(v)*r*sq*(.62-.085*(v-1))) for v in np.linspace(-.6,5.4,30)]),2.2,.8)
    # springy ringlet: overlapping loops that get smaller
    def ringlet(s,p,r,n,t0=.6,flip=1):
        q=spl(p,20)
        for i in range(n,-1,-1) if 0 else range(n+1):
            u=i/n;x,y=q[min(len(q)-1,int(u*(len(q)-1)))];rr=r*(1-.38*u);s.curl(x+(6 if i%2 else -6)*flip,y,rr*1.04,1 if i%2 else -1,min(1,max(0,(u-t0)/(.95-t0))),.72,2.7)
    def cloud(s,P,grad,sh,seed,n,box,lit,op=.55):
        random.seed(seed);c=[D([(x+math.cos(t)*r,y+math.sin(t)*r*.96) for t in np.linspace(0,6.2832,30)])+'Z' for x,y,r in P]
        for d in c:s.ink(d,7)
        for d in c:s.a.append(f'<path d="{d}" fill="#000"/>')
        s.t.append(grad+''.join(f'<path d="{d}" fill="url(#{re.search("id=.(.*?). ",grad)[1]})" stroke="url(#{re.search("id=.(.*?). ",grad)[1]})" stroke-width="7"/>' for d in c));s.clip(''.join(c),[s.lo(q,op,'b8') for q in sh])
        k=0
        while k<n:
            x,y=random.uniform(box[0],box[2]),random.uniform(box[1],box[3])
            if not any(math.hypot(x-a,y-b)<r-8 for a,b,r in P):continue
            k+=1;r=random.uniform(5,8.5);b=random.random()*6;a=lambda u,v:D([(x+math.cos(t+b)*r*(1-.09*(t-u)),y+math.sin(t+b)*r*(1-.09*(t-u))) for t in np.linspace(u,v,12)]);s.ink(a(0,5),2,.5)
            if lit(x,y) and k%2:s.a.append(s.hi(a(.6,2.6),2.4,.75))
    # rope for locs and twists
    def rope(s,p,w,t0=.6,shine=.7,step=9,dark=0):
        q=spl(p,14);n=len(q);T=np.gradient(q,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-6;N=np.stack([-T[:,1],T[:,0]],1);u=np.linspace(0,1,n);L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))])
        k=w/2*(.86+.14*np.abs(np.sin(L/step*math.pi)))*np.clip((1-u)*L[-1]/(w*.55),0,1)**.5;A=q+N*k[:,None];B=q-N*k[:,None];d=D(np.vstack([A,B[::-1]]))+'Z';s.fill(d,0,(q[0],q[-1],t0,max(.86,t0+.18)))
        R,Lf=(A,B) if A[n//2][0]>B[n//2][0] else (B,A);parts=[s.lo(D(np.vstack([R+(R-q)*.4,(q+(R-q)*.2)[::-1]]))+'Z',.6,'b2')]+([s.lo(d,dark)] if dark else [])
        a,b=int(n*.15),int(n*.6);parts.append(s.hi(D((q+(Lf-q)*.4)[a:b]),w*.18,shine));s.clip(d,parts);j=int(n*.06);s.ink(D(np.vstack([A[j:],B[j:][::-1]])),2.9)
        for v in np.arange(step*.8,L[-1]-w*.4,step):i=int(np.searchsorted(L,v));i2=min(n-1,int(np.searchsorted(L,v+step*.55)));s.ink(D([A[i]*.92+q[i]*.08,(A[i]+B[i2])/2+T[i]*2,B[i2]*.92+q[i2]*.08]),1.6,.55)
    # three strand braid
    def braid(s,p,w,n,t0=.62):
        q=spl(p,20);m=len(q);T=np.gradient(q,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-6;N=np.stack([-T[:,1],T[:,0]],1)
        for i in range(n):
            u=i/n;j=int(u*(m-1));c=q[j];h=np.linalg.norm(q[-1]-q[0])/n*2.15;ww=w*(1-.3*u);g=1 if i%2 else -1;nn=N[j]*g;t=T[j];tip=min(1,max(0,(u-t0)/(1-t0)*1.2))
            c=c+nn*ww*.03;P=spl([c+nn*ww*.1-t*h*.35,c+nn*ww*.5-t*h*.3,c+nn*ww*.56+t*h*.12,c+nn*ww*.1+t*h*.5,c-nn*ww*.26+t*h*.62,c-nn*ww*.2+t*h*.2,c+nn*ww*.1-t*h*.35],8);d=D(P)+'Z';s.fill(d,tip)
            s.clip(d,[s.lo(D([c-nn*ww*.3+t*h*.5,c+nn*ww*.35+t*h*.35]),.6,'b2',ww*.22),s.hi(D([c+nn*ww*.38-t*h*.16,c+nn*ww*.2+t*h*.14]),ww*.13,.8)]);s.ink(d,2.8);s.ink(D(spl([c+nn*ww*.34-t*h*.2,c+nn*ww*.16+t*h*.2,c-nn*ww*.12+t*h*.46])),1.4,.45)
    def tie(s,x,y,w,a=0):s.a.append(f'<g transform="rotate({a} {x} {y})"><rect x="{x-w/2}" y="{y-5}" width="{w}" height="10" rx="5" fill="#f00" stroke="#00f" stroke-width="2.6"/></g>');s.t.append(f'<g transform="rotate({a} {x} {y})"><rect x="{x-w/2}" y="{y-5}" width="{w}" height="10" rx="5" fill="#000"/></g>')
    def bun(s,x,y,r,a=0,tip=0):
        th=np.linspace(0,2*math.pi,50);d=D([(x+math.cos(t)*r*1.06,y+math.sin(t)*r*.96) for t in th])+'Z';s.fill(d,tip)
        s.clip(d,[s.lo(D([(x+math.cos(t)*r*.92,y+math.sin(t)*r*.86) for t in np.linspace(-.3,2.3,20)]),.6,'b4',r*.5),s.hi(D([(x+math.cos(t)*r*.68,y+math.sin(t)*r*.62) for t in np.linspace(3.5,4.9,12)]),r*.17,.85)]);s.ink(d,3.3)
        for k,(b,e) in enumerate(((.4,4.8),(1.8,5.6),(3.4,7.2))):s.ink(D([(x+math.cos(t+a)*r*(.95-.17*k-.1*(t-b)),y+math.sin(t+a)*r*(.87-.16*k-.1*(t-b))) for t in np.linspace(b,e,26)]),1.8,.55)
H={}
def part(f):h=Hair();f(h);H[f.__name__]=h;return f
CAP='M238 216 C222 168 236 99 322 95 C408 93 426 160 417 226 L400 234 C402 190 382 164 346 154 C318 146 296 146 280 154 C258 164 246 186 238 216 Z'
def crown(h,cap=CAP,part_=(302,97),s=1):
    h.mass(cap,0,['M330 90 C400 92 420 160 420 240 L396 240 C402 190 390 130 330 90 Z'])
SW=lambda h,L:[h.strand(p,*r) for p,*r in L]
def cparts(h):SW(h,[([(306,108),(280,122),(260,150),(250,186)],),([(306,103),(270,115),(248,150),(242,190)],),([(310,100),(354,108),(388,140),(402,192)],),([(312,102),(366,112),(398,152),(406,204)],),([(308,106),(340,120),(372,150),(392,196)],)])
# ---- soft side-swept bangs, used by several styles
def swept(h,t=.6):
    h.lock([(318,108),(350,132),(384,172),(400,230),(398,286)],30,t);h.lock([(312,106),(280,122),(250,160),(236,216),(234,268)],27,t)
    h.lock([(316,108),(342,136),(370,172),(390,226)],30,t+.1);h.lock([(312,106),(314,136),(334,170),(362,208)],31,t+.1)
    h.lock([(310,106),(276,124),(252,160),(244,218)],28,t+.1);h.lock([(312,104),(290,130),(272,164),(262,206)],30,t+.1);h.lock([(314,104),(302,134),(294,166),(290,203)],27,t+.1);h.lock([(314,104),(312,138),(316,170),(328,204)],25,t+.1)
def blunt(h,t=.62):
    for a,b,w in((398,238,28),(240,230,26),(378,213,33),(257,209,31),(354,206,34),(276,205,33),(331,204,34),(302,205,35),(317,201,20)):h.lock([(316+(a-316)*.2,104),(316+(a-316)*.66,130),(a,168),(a-3,b)],w,.74,blunt=1,inner=1)
@part
def wavyB(h):
    h.mass('M250 130 C222 180 216 260 210 340 C204 420 210 500 214 580 C260 610 380 610 420 580 C428 480 432 400 428 330 C424 260 424 180 396 126 Z',0,['M180 300 L460 300 L460 620 L180 620 Z'],line=0,grad=((0,380),(0,600),.2,.9))
    for x,d,y,w in((210,-9,586,42),(426,10,600,44),(236,8,632,46),(400,-9,646,46),(268,-9,660,46),(368,9,668,46),(302,7,676,46),(336,-7,680,46)):h.lock([(316+(x-316)*.5,160),(316+(x-316)*.92,240),(x+d*.6,310),(x-d*.7,390),(x+d,470),(x-d*.6,y-60),(x+d*.7,y)],w,.62,.6,2,dark=.12)
@part
def wavyF(h):
    crown(h);cparts(h)
    h.lock([(368,118),(406,170),(410,240),(420,300),(404,360),(416,420),(398,470)],36,.66,inner=2);h.lock([(288,124),(238,172),(232,240),(218,300),(232,356),(214,412),(226,452)],32,.66,inner=2)
    h.lock([(380,150),(396,210),(392,270),(402,330),(386,390)],22,.66);swept(h,.62)
@part
def straightB(h):
    h.mass('M250 126 C216 180 212 300 206 420 L200 640 L436 640 L430 420 C426 300 424 180 396 126 Z',0,['M190 300 L450 300 L450 660 L190 660 Z'],line=0,grad=((0,380),(0,660),.3,.9))
    for x,y in((214,640),(422,646),(236,664),(400,668),(262,676),(374,680),(290,684),(346,686),(318,690)):h.lock([(316+(x-316)*.6,140),(x,260),(x-1,420),(x-2,560),(x+(x-318)*.04,y)],37,.66,.5,2,blunt=1,dark=.1)
@part
def straightF(h):
    crown(h);cparts(h);h.lock([(372,118),(404,180),(408,280),(408,390),(400,478)],34,.7,inner=2,blunt=1);h.lock([(286,126),(236,182),(228,280),(226,380),(232,462)],30,.7,inner=2,blunt=1);h.lock([(384,150),(394,220),(392,300),(388,372)],18,.7);blunt(h)
@part
def bobB(h):
    h.mass('M250 126 C206 190 204 270 206 322 C250 352 390 354 430 322 C434 260 430 180 396 126 Z',0,['M190 220 L450 220 L450 360 L190 360 Z'],grad=((0,230),(0,350),.2,.85))
    for x in(238,398,276,360,318):h.lock([(x,200),(x+(x-318)*.12,260),(x+(x-318)*.1,310),(x-(x-318)*.05,344)],46,.5,0,2,blunt=1,dark=.25)
@part
def bobF(h):
    crown(h);cparts(h);h.lock([(366,114),(412,170),(424,240),(422,296),(392,334)],40,.62,inner=3,blunt=1);h.lock([(290,124),(230,170),(212,240),(214,292),(244,322)],36,.62,inner=2,blunt=1);h.lock([(384,150),(402,210),(404,262),(388,306)],22,.62,blunt=1);swept(h,.66)
random.seed(4)
def ring(h,L,r,tip):
    for x,y in L:h.curl(x,y,r+random.uniform(-2,3),random.choice((1,-1)),tip(x,y))
@part
def curlyB(h):
    h.mass('M240 130 C190 200 190 320 196 420 C240 470 400 474 438 420 C448 320 440 200 400 130 Z',0,['M180 200 L460 200 L460 480 L180 480 Z'],line=0,grad=((0,300),(0,470),.2,.9))
    for x,y,n,f in((206,474,17,1),(430,480,17,-1),(320,530,19,1),(272,524,19,1),(366,526,19,-1),(236,508,18,-1),(402,512,18,1)):h.ringlet([(316+(x-316)*.8,190),(x+(x-316)*.08,300),(x,400),(x+(x-316)*.05,y)],27,n,.62,f)
@part
def curlyF(h):
    h.mass('M238 214 C206 160 236 86 322 82 C412 82 436 160 420 222 L396 220 C392 176 362 158 318 156 C280 156 254 180 238 214 Z',line=0)
    for x,y,n,f in((420,408,15,1),(216,394,14,-1),(404,350,11,-1)):h.ringlet([(316+(x-316)*.84,170),(x+(x-316)*.04,240),(x-2,310),(x,y)],23,n,.62,f)
    ring(h,[(236,176),(406,180),(238,146),(408,146),(256,116),(392,116),(284,96),(364,94),(324,88)],22,lambda x,y:0);ring(h,[(258,176),(388,180),(268,146),(376,148),(294,124),(350,122),(322,116)],20,lambda x,y:0);ring(h,[(280,168),(366,172),(302,156),(342,158),(322,146)],18,lambda x,y:.25)
@part
def coilyB(h):
    random.seed(3);P=[(318+math.cos(a)*(118+random.uniform(-5,5)),172+math.sin(a)*(110+random.uniform(-5,5)),random.uniform(26,34)) for a in np.linspace(0,2*math.pi,21)[:-1]]+[(318,172,116),(300,172,108),(336,172,108)]
    h.cloud(P,'<radialGradient id="cb" gradientUnits="userSpaceOnUse" cx="318" cy="190" r="150"><stop offset=".62" stop-color="#000"/><stop offset=".95" stop-color="#fff"/></radialGradient>',['M330 320 C440 300 470 190 420 60 L520 60 L520 360 L330 360 Z','M180 240 L460 240 L460 340 L180 340 Z'],2,250,(176,34,462,316),lambda x,y:x<350 and y<190)
@part
def coilyF(h):
    P=[(x,y,14) for x,y in((243,206),(405,208),(238,186),(408,186),(244,167),(398,167),(258,153),(382,155),(276,145),(362,148),(298,141),(340,143),(318,140),(268,124),(374,124),(300,118),(344,118),(322,112),(252,140),(392,140))]+[(322,126,20),(284,132,18),(360,134,18)]
    h.a.append('<g id="cf">');h.cloud(P,'<linearGradient id="cg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000"/><stop offset="1" stop-color="#000"/></linearGradient>',['M372 100 C420 120 424 200 414 230 L386 220 Z'],7,64,(230,100,418,216),lambda x,y:x<330);h.a.append('</g>')
@part
def locsB(h):
    h.mass('M250 126 C218 180 214 260 214 320 L424 320 C426 260 424 180 396 126 Z',0,['M190 180 L450 180 L450 330 L190 330 Z'],line=0)
    for i,x in enumerate((208,428,226,410,246,392,266,372,288,350,310,330)):h.rope([(316+(x-316)*.62,176),(x+(x-316)*.03,264),(x,360),(x+(x-316)*.06,452+(i*37%40))],21,.68,.4,12,.15)
@part
def locsF(h):
    crown(h)
    for x,y in((236,196),(246,170),(262,152)):h.rope([(312,102),(284,112),(x+8,(y+118)/2+4),(x,y),(x-6,y+34)],17,.98,.7,11)
    for x,y in((410,204),(400,174),(384,156),(364,146)):h.rope([(314,102),(348,108),(x-12,(y+118)/2),(x,y),(x+4,y+30)],17,.98,.7,11)
    for x0,x,y in((384,418,436),(262,222,420),(388,402,396),(258,240,372)):h.rope([(x0,136),(x0+(x-x0)*.7,220),(x,320),(x+2,y)],19,.68,.75,12)
    h.rope([(312,104),(294,124),(272,148),(254,186),(248,232),(246,286)],18,.66,.8,12);h.rope([(316,104),(340,122),(372,148),(392,192),(398,250),(394,310)],18,.66,.8,12)
@part
def braidsB(h):h.mass('M250 126 C222 170 222 240 236 286 C280 306 360 306 404 286 C420 240 424 170 396 126 Z',0,['M200 170 L450 170 L450 320 L200 320 Z'])
@part
def braidsF(h):
    h.mass('M240 226 C218 168 236 99 322 95 C408 93 428 160 414 236 L394 226 C396 196 356 166 304 150 C272 164 250 192 240 226 Z',0,['M330 90 C400 92 420 160 420 240 L396 240 C402 190 390 130 330 90 Z'])
    SW(h,[([(306,112),(280,128),(256,164),(240,214)],),([(306,106),(268,120),(246,160),(240,206)],),([(310,112),(350,132),(386,170),(402,222)],),([(310,106),(364,116),(396,158),(405,210)],),([(306,130),(290,144),(264,172),(244,218)],(.3,.5)),([(312,130),(346,150),(380,180),(400,224)],(.3,.5))]);h.ink('M318 95 C308 112 304 130 304 150',2.6,.9)
    for a in(((252,192),(246,204),(251,216)),((392,206),(396,218),(389,230))):h.ink(D(spl(a)),2.2,.9)
    for x,y0,x1,y1,k in((222,232,212,436,-1),(406,234,418,446,1)):
        h.lock([(x1,y1-8),(x1-4,y1+20),(x1+5*k,y1+52)],24,.0,.5,2,root=.5,t1=.3);h.braid([(x,y0),(x+8*k,y0+70),(x1+4*k,y1-70),(x1,y1-6)],54,11);h.tie(x1,y1,21,4*k);h.tie(x,y0-2,30,-14*k)
def nape(h,n=0):
    h.mass('M340 130 C404 140 424 190 416 232 C412 262 396 282 366 296 L330 290 Z',0,['M330 190 L430 190 L430 300 L330 300 Z'],line=1,w=3.2)
    if n:
        for a,b,c in(((404,214),(414,246),(402,272)),((396,230),(402,262),(384,288)),((384,240),(384,274),(362,300))):h.lock([a,b,c],22,.6,.3,1)
@part
def shortB(h):nape(h,1)
@part
def fadeB(h):
    d='M340 130 C398 140 416 190 409 232 C404 256 388 270 366 278 L330 280 Z';h.fill(d);random.seed(6);h.clip(d,[h.lo('M380 180 L430 180 L430 290 L340 290 Z',.35)]+[f'<path d="M{random.uniform(384,414):.0f} {random.uniform(170,276):.0f}l-1 5" stroke="#00f" stroke-width="1.4" opacity=".45"/>' for _ in range(46)]);h.ink(d,3)
# side hair by the ear for short cuts
def side(h,f=0):
    d='M376 150 C396 140 418 176 416 214 L404 218 C398 208 392 212 389 226 C384 222 382 210 384 196 C386 180 382 166 376 150 Z';l='M240 214 C230 188 236 160 252 146 L262 158 C250 176 246 196 246 218 Z'
    if f:
        for q in(d,l):h.fill(q);h.clip(q,[h.lo('M400 150 L420 150 L420 230 L400 230 Z',.5)]+[f'<path d="M{random.uniform(234,418):.0f} {random.uniform(148,222):.0f}l1 5" stroke="{"#0f0" if _%3==0 else "#00f"}" stroke-width="1.4" opacity=".4"/>' for _ in range(260)]);h.ink(q,2.6)
    else:h.mass(d,0,['M400 150 L420 150 L420 230 L400 230 Z'],w=3);h.mass(l,0,w=3);h.ink('M392 160 C402 176 406 194 405 210',1.6,.5);h.ink('M384 166 C390 180 392 196 390 212',1.6,.5)
@part
def cropF(h):
    side(h);h.mass('M240 188 C228 140 250 97 322 93 C396 93 418 140 412 184 C396 158 366 156 318 158 C276 158 254 166 240 188 Z',line=1)
    for a,b,w in(((410,146),(424,202),30),((246,144),(228,204),28),((398,130),(402,212),30),((264,126),(240,204),32),((382,120),(378,206),32),((286,118),(258,201),34),((364,112),(352,204),34),((304,112),(282,204),32),((344,108),(320,198),34),((322,106),(302,203),24)):h.lock([(326+(a[0]-322)*.3,102),(a[0]+4,a[1]-10),((a[0]+b[0])/2+3,(a[1]+b[1])/2+2),b],w,.7,.85,1,sharp=1)
    for p in([(330,106),(306,86),(280,82),(252,94)],[(326,108),(350,88),(376,86),(402,102)],[(324,106),(318,88),(300,76)],[(328,106),(336,84),(354,74)]):h.lock(p,22,.6,.6,0,sharp=1)
@part
def sideF(h):
    side(h);h.mass('M240 192 C226 140 250 93 322 88 C396 88 420 136 414 188 C404 160 392 146 372 138 C330 150 270 156 240 192 Z',0,['M372 88 C410 104 424 150 414 200 L394 160 Z'])
    for p,w in(([(374,112),(402,130),(414,160),(414,196)],24),([(376,114),(392,134),(398,160),(396,186)],18),([(376,106),(330,84),(262,96),(232,150),(236,200)],32),([(376,110),(330,96),(272,112),(244,152),(242,194)],32),([(376,114),(338,110),(290,128),(260,160),(250,198)],32),([(376,118),(350,126),(310,146),(278,170),(262,194)],30),([(376,122),(362,140),(330,160),(296,176)],24)):h.lock(p,w,.72,.85,2,root=.5)
@part
def fluffF(h):
    side(h);h.mass('M232 200 C206 140 244 78 324 76 C406 76 436 140 416 202 C400 168 364 158 318 160 C276 160 250 174 232 200 Z',0,['M380 80 C430 110 430 180 420 220 L396 180 Z'],line=1)
    for p,w in(([(340,92),(396,104),(430,146),(430,204),(416,232)],36),([(304,92),(248,104),(214,148),(216,200),(230,226)],34),([(336,90),(384,110),(410,150),(402,210)],36),([(308,90),(262,112),(238,152),(244,204)],34),([(330,90),(364,120),(382,162),(370,210)],36),([(314,90),(284,120),(260,162),(266,210)],36),([(324,88),(336,124),(340,166),(320,209)],38),([(318,88),(306,124),(290,162),(293,206)],28)):h.lock(p,w,.68,.85,2)
    for p in([(322,100),(300,76),(270,76)],[(326,100),(350,72),(384,82)]):h.lock(p,18,.6,.5,0)
@part
def fadeF(h):
    side(h,1);random.seed(5);h.fill('M246 164 C236 120 260 84 322 82 C388 82 408 120 400 166 C370 150 280 148 246 164 Z',.3)
    for x,y in((254,150),(394,152),(250,126),(396,128),(268,104),(380,104),(296,90),(352,90),(324,84),(276,150),(372,152),(270,128),(376,130),(292,110),(356,110),(324,104),(298,150),(350,151),(298,130),(350,130),(324,126),(324,150)):h.curl(x,y,16+random.uniform(-1.5,2),random.choice((1,-1)),min(1,max(0,(150-y)/70+random.uniform(-.1,.3))),1,2.8)
@part
def buzzF(h):
    d='M240 214 C226 160 246 108 322 104 C402 104 420 160 414 214 L404 218 C398 208 393 212 390 224 C386 212 388 196 384 184 C372 164 344 156 316 156 C286 156 262 164 252 182 C246 192 246 204 246 216 Z';h.fill(d,.0)
    h.t.append('<linearGradient id="bz" x1="0" y1="0" x2="0" y2="1"><stop offset=".1" stop-color="#fff"/><stop offset=".62" stop-color="#777"/><stop offset=".95" stop-color="#000"/></linearGradient><path d="'+d+'" fill="url(#bz)"/>')
    random.seed(3);pp=[h.lo('M350 100 C410 120 420 180 418 230 L390 230 C396 180 390 130 350 100 Z',.55),h.hi(D(spl([(262,142),(286,122),(318,116)])),9,.55,'b4')]
    for i in range(210):x,y=random.uniform(238,416),random.uniform(106,214);pp.append(f'<path d="M{x:.0f} {y:.0f}l{(x-322)*.035:.1f} 5" stroke="{"#0f0" if i%3==0 and x<350 else "#00f"}" stroke-width="1.5" stroke-linecap="round" opacity=".42"/>')
    h.clip(d,pp);h.ink('M240 214 C226 160 246 108 322 104 C402 104 420 160 414 214',3.4);h.ink('M404 218 C398 208 393 212 390 224 C386 212 388 196 384 184 C372 164 344 156 316 156 C286 156 262 164 252 182 C246 192 246 204 246 216',1.8,.6)
def slick(h,to):
    h.mass('M240 216 C222 164 242 99 322 95 C406 95 424 160 414 218 L402 222 C396 206 392 210 389 224 C386 196 372 168 336 158 C300 150 266 162 252 186 C246 198 244 206 240 216 Z',0,['M350 92 C410 112 424 180 418 230 L396 230 C402 180 390 130 350 92 Z'])
    x,y=to
    for a in((246,196),(256,176),(276,162),(304,156),(336,158),(362,170),(382,190),(398,206)):m=(a[0]*.62+x*.38+(-10 if a[0]<x else 6),min(a[1]*.55+(y+30)*.45,136));h.strand([(a[0],a[1]-5),m,(x+(a[0]-x)*.12,y+22)],(.3,.62),.5)
@part
def knotF(h):
    slick(h,(346,78))
    h.bun(346,64,30,0,0);h.t[-1]=h.t[-1].replace('fill="rgb(0,0,0)"','fill="rgb(210,210,210)"').replace('stroke="rgb(0,0,0)"','stroke="rgb(210,210,210)"');h.tie(346,92,34,4)
    h.lock([(262,160),(244,184),(240,216),(246,244)],10,.5,.6,0);h.lock([(384,176),(394,204),(388,240)],10,.5,.6,0)
@part
def twistF(h):
    side(h,1);h.mass('M242 190 C230 142 250 103 322 99 C396 99 414 142 408 188 C390 160 356 154 318 154 C280 154 256 166 242 190 Z')
    for x,y,x1,y1 in((398,140,432,176),(250,138,216,172),(388,120,428,134),(262,118,222,128),(370,108,408,92),(280,106,244,88),(346,102,372,64),(302,100,282,60),(324,100,328,52),(388,150,404,196),(260,150,244,196),(366,136,386,186),(284,134,266,186),(344,130,358,182),(304,128,296,182),(324,124,328,180)):h.rope([(x,y),((x+x1)/2+(x1-x)*.05,(y+y1)/2-7),(x1,y1)],19,.5,.85,10)
@part
def spikyF(h):
    side(h);h.mass('M240 192 C228 140 250 97 322 93 C396 93 416 140 412 188 C396 158 366 154 318 156 C276 156 254 166 240 192 Z')
    for p,w in(([(384,140),(420,142),(452,166)],34),([(260,138),(224,140),(196,166)],32),([(376,120),(420,108),(454,116)],38),([(268,118),(226,104),(196,110)],36),([(358,108),(398,76),(434,66)],40),([(286,106),(250,72),(222,58)],38),([(338,104),(360,58),(388,32)],42),([(306,102),(290,56),(272,28)],42),([(322,106),(326,58),(338,14)],44)):h.lock(p,w*1.08,.45,.8,1,root=1,sharp=1)
    for p,w in(([(386,124),(408,158),(404,206)],26),([(260,124),(238,158),(240,204)],24),([(366,114),(386,150),(374,196)],30),([(282,114),(260,150),(264,194)],28),([(344,108),(356,146),(338,196)],32),([(304,108),(292,146),(292,190)],30),([(324,104),(326,146),(312,202)],28)):h.lock([(322+(p[0][0]-322)*.5,98)]+p,w*1.1,.66,.85,1,sharp=1)
@part
def curtainF(h):
    side(h);h.mass('M240 196 C224 146 244 92 322 86 C400 88 422 142 416 196 C406 170 372 154 300 144 C268 156 252 172 240 196 Z',0,['M372 88 C420 110 424 160 418 210 L396 170 Z'])
    for p,w in(([(308,100),(362,93),(412,132),(424,190),(412,244)],34),([(306,100),(252,98),(222,142),(220,196),(232,240)],32),([(308,104),(358,108),(396,144),(406,192),(396,232)],30),([(304,104),(264,112),(238,150),(236,196),(242,226)],28),([(306,106),(342,122),(376,156),(390,204)],28),([(298,106),(278,124),(256,156),(248,204)],26)):h.lock(p,w,.66,.9,2,root=.6)
    h.ink('M306 88 C300 104 299 122 302 144',2.4,.9)
@part
def wolfB(h):
    h.mass('M250 126 C212 180 214 260 222 310 L416 316 C428 260 428 180 396 126 Z',0,['M190 180 L450 180 L450 340 L190 340 Z'],line=0,grad=((0,220),(0,330),.4,.95))
    for x,y,d in((226,356,-22),(414,362,24),(250,384,-16),(394,392,16),(280,402,-8),(364,408,10),(322,410,2)):h.lock([(316+(x-316)*.7,190),(x,260),(x-d*.1,320),(x+d,y)],40,.5,.5,2,dark=.14)
@part
def wolfF(h):
    h.mass('M236 214 C208 150 240 84 322 80 C408 80 434 150 416 218 C402 170 366 156 318 158 C276 160 250 180 236 214 Z',0,['M380 84 C430 110 430 180 420 230 L398 190 Z'])
    for p,w in(([(352,96),(414,140),(424,210),(436,282)],34),([(290,96),(228,140),(216,206),(202,272)],32),([(350,94),(404,122),(428,170),(446,206)],30),([(294,94),(238,120),(212,166),(196,198)],28),([(346,94),(392,140),(400,204),(394,266)],32),([(298,94),(248,140),(238,200),(240,254)],30),([(338,92),(376,136),(382,206)],30),([(306,92),(268,136),(254,202)],28),([(330,90),(354,140),(358,210)],30),([(312,90),(286,140),(276,208)],28),([(322,88),(324,140),(308,213)],28),([(324,88),(342,140),(334,206)],18)):h.lock(p,w,.6,.85,1)
@part
def ponyB(h):
    # the tail lifts a little out of the tie, falls next to the head, and gets full in the middle before it thins out
    T=lambda o,y,e,m=0:[(392,114),(418+o*.3,92-o*.12),(448+o*.62,104-o*.1),(464+o*.95,150),(468+o*1.12,222),(462+o*1.15+m,306),(466+o*.9-m,y-78),(e,y)]
    for o,y,e,w,m,d in((34,452,488,38,5,.3),(-22,436,430,36,-4,.35),(20,486,484,40,4,.14),(-12,474,440,38,-3,.16),(6,512,464,44,3,0)):h.lock(T(o,y,e,m),w,.62,.85,2,root=.42,dark=d,t1=.95)
    h.lock([(396,116),(424,102),(444,122),(448,176),(442,244),(446,306),(436,352)],24,.66,.8,1,root=.5)
@part
def ponyF(h):
    slick(h,(388,110));h.tie(395,113,40,62)
    h.lock([(372,118),(396,160),(404,214),(396,268),(402,318)],18,.62,.85,1);h.lock([(296,108),(256,132),(236,178),(234,232),(226,292)],25,.62,.9,1)
    for p,w in(([(352,104),(382,132),(396,172),(394,222)],26),([(300,104),(268,126),(248,164),(244,218)],27),([(344,102),(356,132),(372,168),(376,207)],29),([(312,102),(286,130),(270,164),(264,206)],30),([(336,100),(334,134),(342,168),(350,203)],28),([(322,100),(308,134),(298,168),(294,205)],28),([(330,100),(322,136),(320,170),(322,201)],24)):h.lock(p,w,.7,.88,1)
@part
def bunsF(h):
    h.bun(240,88,37,.4);h.bun(404,86,38,2)
    for k in(-2,-1):h.t[k]=h.t[k].replace('rgb(0,0,0)','rgb(200,200,200)')
    crown(h);SW(h,[([(306,108),(282,110),(260,122)],),([(300,116),(270,112),(248,120)],),([(312,106),(350,106),(384,118)],),([(320,114),(360,110),(394,118)],),([(244,176),(238,146),(244,122)],),([(408,190),(412,150),(402,122)],)]);h.tie(250,117,30,-34);h.tie(396,115,32,32)
    h.lock([(376,140),(402,190),(402,250),(412,312)],20,.6,.85,1);h.lock([(258,140),(236,190),(234,246),(224,300)],18,.6,.85,1);blunt(h,.62)
@part
def puffsF(h):
    random.seed(9)
    for k,(cx,cy,R) in enumerate(((212,112,46),(432,110,48))):
        P=[(cx+math.cos(a)*R*.8,cy+math.sin(a)*R*.8,random.uniform(15,19)) for a in np.linspace(0,2*math.pi,13)[:-1]]+[(cx,cy,R*.86)]
        h.cloud(P,f'<radialGradient id="pf{k}" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{R*1.15}"><stop offset=".3" stop-color="#000"/><stop offset=".95" stop-color="#fff"/></radialGradient>',[f'M{cx} {cy+R*1.3} C{cx+R} {cy+R} {cx+R*1.1} {cy} {cx+R*.7} {cy-R} L{cx+R*1.6} {cy-R} L{cx+R*1.6} {cy+R*1.6} L{cx} {cy+R*1.6} Z'],k+3,46,(cx-R*1.2,cy-R*1.2,cx+R*1.2,cy+R*1.2),lambda x,y,cx=cx,cy=cy:x<cx+6 and y<cy+8)
    h.mass('M240 214 C222 166 240 99 322 95 C406 95 424 160 414 216 L402 220 C396 206 392 210 389 222 C384 194 356 168 304 152 C270 166 250 188 240 214 Z',0,['M350 92 C410 112 424 180 418 230 L396 230 C402 180 390 130 350 92 Z'])
    SW(h,[([(302,142),(276,138),(246,134)],(.3,.6)),([(280,162),(258,154),(240,142)],(.3,.6)),([(256,186),(244,168),(236,150)],(.3,.6)),([(308,140),(350,136),(404,132)],(.3,.6)),([(340,164),(376,152),(408,142)],(.3,.6)),([(372,184),(396,166),(412,150)],(.3,.6)),([(306,116),(272,112),(246,124)],(.3,.6)),([(312,114),(360,108),(400,120)],(.3,.6))]);h.ink('M318 95 C308 112 304 130 304 152',2.6,.9);h.tie(239,136,28,-72);h.tie(409,134,28,72)
    for a in(((254,190),(249,202),(256,212),(262,204)),((388,204),(392,216),(384,226),(379,217)),((282,166),(276,176),(284,182))):h.ink(D(spl(a)),2.1,.9)
K=1.6;W_,H_=1216,1200;items=[]
FIL=''.join(f'<filter id="{n}" x="-40%" y="-40%" width="180%" height="180%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="{v}"/></filter>' for n,v in(('b1',1.1),('b2',2.4),('b4',4.5),('b8',10)))
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=W_,height=H_))
    def shot(o):
        g.set_content(f'<body style="margin:0;background:none"><svg xmlns="http://www.w3.org/2000/svg" width="{W_}" height="{H_}" viewBox="0 0 {W_/K} {H_/K}">{FIL}{o}</svg>');return cv2.imdecode(np.frombuffer(g.screenshot(omit_background=True),np.uint8),-1)
    for n,h in H.items():
        a=shot(''.join(h.a));t=shot(''.join(h.t));ys,xs=np.where(a[...,3]>0);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;a=a[y0:y1,x0:x1].astype(np.float32);t=t[y0:y1,x0:x1].astype(np.float32)
        Bl,Gr,Rd,A=a[...,0]/255,a[...,1]/255,a[...,2]/255,a[...,3]/255;hh,ww=A.shape
        def lay(rgb,al):
            o=np.zeros((hh,ww,4),np.uint8);o[...,:3]=np.clip(rgb[...,::-1] if isinstance(rgb,np.ndarray) and rgb.ndim==3 else np.array(rgb)[::-1],0,255);o[...,3]=np.clip(al*255,0,255);return o
        sa=Rd*.5*A;ha=Gr*.42*A;tot=np.maximum(sa+ha,1e-4);col=(np.array([66,28,62.])*sa[...,None]+np.array([255,240,232.])*ha[...,None])/tot[...,None]
        for k,im in(('m',lay([255,255,255],A)),('s',lay(col,sa+ha)),('l',lay([255,255,255],Bl*A)),('t',lay([255,255,255],t[...,0]/255*A))):items.append((n+'_'+k,x0,y0,im))
    b.close()
if len(set(H)&{'shortB'})<1:sys.exit('missing')
W=2900;items.sort(key=lambda i:-i[3].shape[0]);x=y=h=0;C={};pl=[]
for n,x0,y0,im in items:
    hh,ww=im.shape[:2]
    if x+ww>W:x=0;y+=h+3;h=0
    C[n]=[round(x0/K/7.6,3),round(y0/K/12.9,3),round(ww/K/7.6,3),round(hh/K/12.9,3),x,y,ww,hh,'hair'];pl.append((x,y,im));x+=ww+3;h=max(h,hh)
A=np.zeros((y+h,W,4),np.uint8)
for x,y,im in pl:A[y:y+im.shape[0],x:x+im.shape[1]]=im
f=os.path.join(root,'art6/hair.webp');cv2.imwrite(f,A,[cv2.IMWRITE_WEBP_QUALITY,88])
q=os.path.join(root,'index.html');s=open(q).read();T='const HAIRART='+json.dumps(C,separators=(',',':'))+';\n'
if 'const HAIRART=' in s:s=re.sub(r'const HAIRART=.*?;\n',lambda m:T,s,count=1)
else:
    a='const HK=.9,HX=316,HY=304;';assert s.count(a)==1;s=s.replace(a,T+'Object.assign(META.core,HAIRART);\n'+a)
open(q,'w').write(s);print(A.shape,os.path.getsize(f)//1024,'KB',len(H))
