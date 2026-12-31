"""Makes the resting pose: both arms hanging down. It lifts the raised arm off each body, top and jacket
and hangs a mirrored copy of the other arm there. The raised drawings stay, and are used when she waves.
Run after closet.py: python3 pose.py  (writes art6/rest.webp and the REST table in index.html)"""
import json,os,re,math,numpy as np,cv2
from closet_warp import warp,SHAPES
here=os.path.dirname(os.path.abspath(__file__));root=os.path.join(here,'../..')
s=open(os.path.join(root,'index.html')).read()
def table(k):
    m='const %s='%k;i=s.index(m)+len(m);return json.JSONDecoder().raw_decode(s[i:])[0]
META=table('META');CL=table('CLOSET')
for b in CL:
    META[b]={**META[b],**CL[b]}
ARM={k:v for k,v in ((m[0],json.loads(m[1])) for m in re.findall(r'"(slim|avg|curvy|plus|broad)":(\[\[[\d.,]+\],\[[\d.,]+\]\])',s))}
K=1.2;W,H=912,1548;OX=120  # room on the left for the hanging arm
AT={}
def full(b,n):
    m=META[b][n];a=AT.setdefault(m[8],cv2.imread(os.path.join(root,'art6',m[8]+'.webp'),-1));c=a[m[5]:m[5]+m[7],m[4]:m[4]+m[6]];F=np.zeros((H,W+2*OX,4),np.uint8);x,y=round(m[0]*9.12)+OX,round(m[1]*15.48)
    x0,y0=max(0,-x),max(0,-y);c=c[y0:,x0:];x+=x0;y+=y0;c=c[:H-y,:W+2*OX-x];F[y:y+c.shape[0],x:x+c.shape[1]]=c;return F
P=lambda x,y:(int(round((x*K+OX)*16)),int(round(y*K*16)))
def poly(pts):
    M=np.zeros((H,W+2*OX),np.uint8);cv2.fillPoly(M,[np.array([P(*p) for p in pts])],255,cv2.LINE_AA,4);return M
def geom(b):
    X=ARM[b][0];sk=full(b,'skin_m')[...,3];r=np.where(sk[int(600*K)]>128)[0];sp=np.split(r,np.where(np.diff(r)>3)[0]+1);t=max(sp,key=len);TL=(t[0]-OX)/K
    # cut line on the left side, following the armpit
    J=lambda x,y:warp(x,y,b,0)
    A2=J(252,372)[0]+X[0];in6=X[7]+(X[8]-X[7])*.67;want=TL-7;ang=math.atan(((A2-in6)-want)/230);return X,A2,ang,(A2-X[0],368)
CUT=[(256,318),(253,345),(251,400),(249,424),(238,446),(212,464),(205,520),(205,560)]
def right(b,y0):
    X=geom(b)[0];L=[(900,y0),(X[0],y0)]+[(x,370+i*30) for i,x in enumerate(X) if 370+i*30>y0]+[(X[-1],706),(900,706)];return poly(L)
def turn(im,b,extra=0):
    X,A2,a,(px,py)=geom(b);c,q=math.cos(a),math.sin(a)
    # mirror about A2/2 then swing the hand outward
    M=np.array([[-1,0,A2+extra],[0,1,0]],float);R=np.array([[c,-q,px-c*px+q*py],[q,c,py-q*px-c*py]]);T=np.vstack([R,[0,0,1]])@np.vstack([M,[0,0,1]]);S_=np.array([[K,0,OX],[0,K,0],[0,0,1]]);T=S_@T@np.linalg.inv(S_)
    return cv2.warpAffine(im,T[:2],(im.shape[1],im.shape[0]),flags=cv2.INTER_CUBIC if 0 else cv2.INTER_LINEAR)
pm=lambda F:np.dstack([F[...,:3].astype(np.float32)*(F[...,3:]/255.),F[...,3].astype(np.float32)])
def un(F):
    a=F[...,3:];o=np.zeros(F.shape,np.uint8);o[...,:3]=np.clip(np.where(a>0,F[...,:3]*255/np.maximum(a,1e-3),0),0,255);o[...,3]=np.clip(a[...,0],0,255);return o
over=lambda A,B:B+A*(1-B[...,3:]/255.)
SHORT=[(240,438),(230,456),(228,480),(212,520),(205,560)]
def keepmask(b,short=0):
    X,A2,a,(px,py)=geom(b);c_,q=math.cos(a),math.sin(a)
    def inner(y):
        x=A2-float(np.interp(y,[370+30*i for i in range(12)],X));return px+c_*(x-px)-q*(y-py)
    c=[(inner(y)-4,y) for y in(318,345,372,400,424)]+[warp(x,y,b,0) for x,y in (SHORT if short else CUT[4:])];return 255-poly([(-99,90),(c[0][0]-30,90),(c[0][0]-30,c[0][1]-60),(c[0][0],c[0][1]-60)]+c+[(-99,560)]),c
INK=(0x59,0x41,0x5b)
def rest_rgba(b,n):
    F=full(b,n);e=warp(105,430,b,0);k,c=keepmask(b,F[int(e[1]*K),int(e[0]*K)+OX,3]<40);T=pm(F)*(k[...,None]/255.)
    A=right(b,312)
    arm=pm(F)*(A[...,None]/255.);return un(over(T,turn(arm,b)))
def rest_skin(b,q):
    L={x:full(b,'skin%s_%s'%(q,x)) for x in 'msl'};k,c=keepmask(b);R=right(b,345);o={}
    am=turn(pm(L['m'])*(R[...,None]/255.),b);cov=1-am[...,3:]/255.
    for x in 'msl':
        T=pm(L[x])*(k[...,None]/255.)
        a=turn(pm(L[x])*(R[...,None]/255.),b);o[x]=un(a+T*(cov if x!='m' else (1-a[...,3:]/255.)))
    return o
ARMED=[n for n in META['avg'] if n in('blouse','stripe','turtleneck','sweater','hoodie','cardigan','jacket','denim')]
def hand(b,a):
    M=turn(pm(full(b,'skin_m'))*(right(b,345)[...,None]/255.),b)[...,3];o=[]
    for i in range(12):
        y=370+30*i;r=M[int((y-16)*K):int((y+16)*K)];x=np.where(r.max(0)>25)[0];o.append(round(float((x.max()-OX)/K+2),1))
    return o
if __name__=='__main__':
    extra=re.findall(r"\{id:'(\w+)',s:'(?:top|outer)'",s);names=[n for n in extra if n in META['avg']];out={b:{} for b in SHAPES}
    for b in SHAPES:
        for q in('','@'):
            for x,F in rest_skin(b,q).items():out[b]['skin%s_%s'%(q,x)]=F
        for n in names+['cloaks']:
            if n!='cloak':out[b][n]=rest_rgba(b,n)
        out[b]['cloak']=un(over(pm(full(b,'cloakf')),pm(out[b]['cloaks'])))
    it=[]
    for b in out:
        box=None
        for n,F in out[b].items():
            if n.startswith('skin'):
                ys,xs=np.where(out[b][n[:-1]+'m'][...,3]>0)
            else:ys,xs=np.where(F[...,3]>0)
            y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;it.append((b,n,x0-OX,y0,F[y0:y1,x0:x1]))
    from sheets import pack
    C=pack('rest',it,root)
    for b in SHAPES:
        X,A2,a,(px,py)=geom(b);c_,q=math.cos(a),math.sin(a);g=lambda x,y:(px+c_*(A2-x-px)-q*(y-py),py+q*(A2-x-px)+c_*(y-py));pts=[g(x,370+30*i) for i,x in enumerate(X)]
        C[b]['arm']=[[round(float(np.interp(370+30*i,[p[1] for p in pts],[p[0] for p in pts])),1) for i in range(12)],[round(px-14,1),366],[round(px-34,1),500],hand(b,a)]
    T='const REST='+json.dumps(C,separators=(',',':'))+';\n'
    if 'const REST=' in s:s=re.sub(r'const REST=.*?;\n',lambda m:T,s,count=1)
    else:
        i=s.index('for(const b in CLOSET)');j=s.index('\n',i)+1
        s=s[:j]+T+"// the raised-arm drawings keep a ^ in their name, everything else rests\nfor(const b in REST)for(const k of[b,'t_'+b]){const M=META[k];if(M)for(const n in REST[b]){if(!M[n]||n==='arm')continue;M[n.replace(/^(skin@?|[a-z0-9]+)/,'$1^')]=M[n];M[n]=REST[b][n]}}\n"+s[j:]
    open(os.path.join(root,'index.html'),'w').write(s);print(len(it),'pieces')
