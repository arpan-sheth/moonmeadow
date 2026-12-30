from lib import *
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates
def cap(p,a,b,ra,rb):
    a,b=np.array(a,float),np.array(b,float);d=b-a;t=np.clip(((p-a)@d)/max(d@d,1e-9),0,1);return np.linalg.norm(p-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def ell(p,c,r,B=np.eye(3)):
    q=(p-np.array(c,float))@np.array(B).T;r=np.array(r,float);k=np.linalg.norm(q/r,axis=-1);return(k-1)*r.min()*np.where(k<1,1,1)*1.0 if 0 else k*(k-1)/np.maximum(np.linalg.norm(q/(r*r),axis=-1),1e-6)
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def unit(v):v=np.array(v,float);return v/np.linalg.norm(v)
class Pet:
    """prims: (kind, args, blend, tag). Tags pick hair length and color zones."""
    def __init__(s):s.P=[];s.fix=[]
    def c(s,a,b,ra,rb=None,k=.02,t='body'):s.P.append(('c',(a,b,ra,ra if rb is None else rb),k,t));return s
    def e(s,c,r,B=np.eye(3),k=.02,t='body'):s.P.append(('e',(c,r,B),k,t));return s
    def path(s,pts,rs,k=.02,t='body'):
        for i in range(len(pts)-1):s.c(pts[i],pts[i+1],rs[i],rs[i+1],k,t)
        return s
    def f(s,p,tags=False):
        d=None;best=None;T=None
        for kind,a,k,t in s.P:
            q=cap(p,*a) if kind=='c' else ell(p,*a)
            if d is None:d=q.copy();best=q.copy();T=np.zeros(q.shape,int)
            else:
                d=smin(d,q,k)
                if tags:m=q<best;best=np.where(m,q,best);T[m]=s.tn.index(t)
        return(d,T) if tags else d
    def build(s,res=.0045,bump=None):
        s.tn=sorted({t for *_,t in s.P},key=[t for *_,t in s.P].index);lo=np.array([-.34,-.30,-.02]);hi=np.array([.36,.30,.42]);n=((hi-lo)/res).astype(int);ax=[lo[i]+np.arange(n[i])*res for i in range(3)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1);D=s.f(G)
        if bump:D=D+bump(G)
        v,f,_,_=marching_cubes(D,0,spacing=(res,)*3);v=v+lo;s.v=v;s.f_=f[:,::-1];s.grad=lambda p:np.stack([s.f(p+np.eye(3)[i]*.002)-s.f(p-np.eye(3)[i]*.002) for i in range(3)],-1);return s
    def cast(s,o,d):
        o=np.array(o,float);d=unit(d)
        for _ in range(60):o=o+d*max(float(s.f(o[None])[0]),-.01)*.8
        return o
    def tagof(s,p):return np.array(s.tn)[s.f(p,True)[1]]
def noise3(p,sc,seed=0):
    r=np.random.default_rng(seed);g=r.random((32,32,32));q=(p*sc)%32;return map_coordinates(g,q.reshape(-1,3).T,order=1,mode='grid-wrap').reshape(p.shape[:-1])
def curled(kind):
    z=Pet();C={'cat':(1,.060,.062),'dog':(1.08,.064,.066),'fox':(1.0,.056,.058),'dragon':(1.05,.058,.062),'bunny':(.86,.068,.056),'bear':(1.10,.066,.074)}[kind];S,B,H=C
    A=[(200,.066),(165,.080),(125,.082),(85,.079),(45,.073),(10,.066),(-18,.056)];pts=[(math.cos(math.radians(a))*.138*S+0,math.sin(math.radians(a))*.108*S+.045,r*1.02*S*.98) for a,r in A];z.path(pts,[r*S for _,r in A],.03)
    z.c((-.125*S,-.01,.05),(-.06*S,-.085,.03),.050*S,.024*S,.03,'leg');z.c((-.06*S,-.085,.026),(.0,-.125,.021),.021*S,.019*S,.012,'paw')
    hc=np.array((.080*S,-.095,.068 if kind!='bunny' else .075));f=unit((-.38,-1,-.10));u=unit(np.array((.16,0,1))-f*np.dot((.16,0,1),f));r=np.cross(f,u);z.hc,z.F,z.U,z.R,z.H=hc,f,u,r,H;B3=np.array([r,f,u]);W=lambda a,b,c:hc+r*a*H+f*b*H+u*c*H
    z.c(pts[-1],hc-f*.02,.05*S,.045,.03,'neck');z.W=W;z.e(hc,(H*1.06,H*.98,H*.93),B3,.02,'head')
    z.c((.03,-.17,.022),(-.045,-.185,.018),.021,.019,.012,'paw');z.c((.12,-.09,.03),(.03,-.165,.022),.026,.021,.02,'leg')
    if kind=='cat':
        z.e(W(0,.78,-.28),(H*.44,H*.36,H*.30),B3,.018,'muzzle')
        for q in(-1,1):z.c(W(q*.62,-.05,.62),W(q*.78,-.12,1.42),.019,.004,.012,'ear');z.c(W(q*.40,.0,.75),W(q*.76,-.12,1.36),.012,.003,.012,'ear')
        T=[(-.19,.01,.035),(-.20,-.08,.026),(-.16,-.165,.024),(-.07,-.215,.022),(.03,-.225,.021),(.10,-.20,.02)];z.path(T,[.026,.023,.022,.021,.019,.015],.01,'tail')
    if kind=='dog':
        z.c(W(0,.6,-.22),W(0,1.42,-.34),H*.42,H*.30,.02,'muzzle')
        for q in(-1,1):z.c(W(q*.80,-.05,.62),W(q*1.18,.12,-.02),.017,.021,.010,'ear');z.c(W(q*1.18,.12,-.02),W(q*1.16,.26,-.62),.021,.011,.010,'ear')
        T=[(-.20,.02,.05),(-.23,-.07,.04),(-.21,-.15,.03),(-.14,-.20,.026)];z.path(T,[.026,.022,.018,.012],.012,'tail')
    if kind=='bear':
        z.e(W(0,.82,-.26),(H*.50,H*.50,H*.38),B3,.018,'muzzle')
        for q in(-1,1):z.e(W(q*.70,-.10,.80),(H*.40,H*.20,H*.40),B3,.010,'ear')
        z.e((-.205,.0,.075),(.032,.030,.030),np.eye(3),.012,'tail')
    if kind=='fox':
        z.c(W(0,.55,-.2),W(0,1.62,-.34),H*.36,H*.15,.024,'muzzle')
        for q in(-1,1):z.c(W(q*.60,-.05,.6),W(q*.86,-.1,1.72),.022,.004,.012,'ear');z.c(W(q*.36,.0,.7),W(q*.82,-.1,1.6),.012,.003,.012,'ear')
        T=[(-.18,.02,.045),(-.215,-.07,.034),(-.20,-.16,.034),(-.13,-.225,.034),(-.03,-.240,.030),(.05,-.228,.022)];z.path(T,[.022,.028,.034,.035,.028,.009],.016,'tail')
    if kind=='bunny':
        z.e(W(0,.72,-.22),(H*.5,H*.42,H*.38),B3,.02,'muzzle')
        for q in(-1,1):z.c(W(q*.42,-.35,.72),W(q*.78,-1.3,1.55),.013,.022,.012,'ear');z.c(W(q*.78,-1.3,1.55),W(q*1.0,-2.5,1.75),.022,.009,.012,'ear')
        z.e((-.185,-.03,.06),(.034,.034,.034),np.eye(3),.01,'tail')
    if kind=='dragon':
        z.c(W(0,.5,-.18),W(0,1.35,-.30),H*.46,H*.36,.024,'muzzle')
        for q in(-1,1):z.c(W(q*.55,-.45,.62),W(q*.8,-1.3,1.15),.014,.003,.008,'horn');z.c(W(q*.92,-.35,.1),W(q*1.45,-.9,.35),.012,.003,.008,'fin')
        T=[(-.19,.01,.035),(-.205,-.08,.026),(-.16,-.165,.022),(-.07,-.215,.018),(.03,-.23,.014),(.10,-.205,.011)];z.path(T,[.032,.027,.022,.018,.013,.007],.01,'tail');z.e((.125,-.196,.013),(.024,.013,.007),np.eye(3),.004,'fin')
        for i in range(13):
            a=math.radians(190-i*17);q=(math.cos(a)*.138*S,math.sin(a)*.108*S+.045);h=.066+.072*S;z.c((q[0],q[1],h-.012),(q[0]*1.03,q[1]+.012,h+.026-abs(i-6)*.002),.010,.002,.006,'fin')
    return z
def round_(kind):
    z=Pet()
    if kind=='hamster':
        z.e((0,.02,.095),(.128,.125,.100),k=.03);z.hc=np.array((.0,-.045,.112));z.F=unit((-.12,-1,-.16));z.H=.074
    if kind=='duck':
        z.e((.01,.04,.088),(.150,.150,.092),k=.03);z.c((-.12,.10,.10),(-.20,.13,.15),.045,.012,.03,'tail');z.c((.06,-.05,.12),(.055,-.065,.185),.05,.044,.03,'neck');z.hc=np.array((.055,-.075,.205));z.F=unit((-.35,-1,-.22));z.H=.054
    if kind=='frog':
        z.e((0,.05,.075),(.135,.135,.080),k=.03);z.hc=np.array((0,-.055,.092));z.F=unit((-.12,-1,-.05));z.H=.086
    if kind=='turtle':
        z.hc=np.array((.05,-.215,.052));z.F=unit((-.25,-1,-.12));z.H=.050
    f=z.F;u=unit(np.array((.0,0,1))-f*f[2]);r=np.cross(f,u);z.U,z.R=u,r;H=z.H;hc=z.hc;W=z.W=lambda a,b,c:hc+r*a*H+f*b*H+u*c*H;B3=np.array([r,f,u])
    if kind=='hamster':
        z.e(hc,(H*1.12,H*.95,H*.92),B3,.03,'head');z.e(W(0,.78,-.22),(H*.42,H*.34,H*.3),B3,.02,'muzzle')
        for q in(-1,1):z.e(W(q*.72,.38,-.38),(H*.46,H*.42,H*.4),B3,.025,'muzzle');z.e(W(q*.78,-.15,.92),(.022,.009,.024),B3,.008,'ear');z.c(W(q*.38,.75,-.95),W(q*.2,1.05,-.92),.013,.010,.01,'paw')
    if kind=='duck':
        z.e(hc,(H*.98,H*1.04,H*.98),B3,.02,'head');z.e(W(0,1.35,-.24),(H*.44,H*.75,H*.17),B3,.006,'bill');z.e(W(0,.95,-.12),(H*.38,H*.5,H*.28),B3,.006,'bill')
        for q in(-1,1):z.e((.01+q*.128,.06,.10),(.038,.115,.058),np.array([[1,0,0],[0,.97,-.24],[0,.24,.97]]),.012,'wing')
    if kind=='frog':
        z.e(hc,(H*1.18,H*.86,H*.62),B3,.03,'head')
        for q in(-1,1):z.e(W(q*.62,.05,.56),(.030,.030,.029),B3,.008,'lid');z.e((q*.125,.05,.05),(.050,.095,.052),k=.02,t='leg');z.c((q*.09,-.10,.05),(q*.105,-.150,.014),.022,.017,.012,'leg');[z.c((q*.105,-.150,.010),(q*(.105+.03*math.sin(a)),-.150-.034*math.cos(a),.006),.007,.0075,.004,'paw') for a in(-.7,0,.7,1.3)]
    if kind=='turtle':
        z.e((0,.03,.062),(.170,.190,.040),k=.01,t='body');z.e((0,.03,.066),(.168,.188,.118),k=.006,t='shell');z.c((.03,-.12,.045),hc,.036,.040,.02,'neck');z.e(hc,(H*.95,H*1.12,H*.84),B3,.015,'head')
        for q in(-1,1):z.c((q*.12,-.10,.035),(q*.165,-.165,.018),.034,.026,.014,'leg');z.c((q*.13,.15,.03),(q*.17,.20,.018),.03,.022,.014,'leg')
    return z
SC=1.24
FURRY={'cat':.017,'dog':.019,'fox':.024,'bunny':.021,'bear':.022,'hamster':.018,'duck':.007}
def vcol(o,name,c):
    a=o.data.attributes.new(name,'FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([c,np.ones((len(c),1))],1).astype(np.float32).ravel())
def attr_mat(name,rough=.6,**k):
    m=M(name,Roughness=rough,**k);a=m.n('Attribute');a.attribute_name='Cd';m.l(a.outputs['Color'],m.b.inputs['Base Color']);return m
def zones(kind,z,p):
    """mask per point: R second color, G spots, B stripes"""
    t=z.tagof(p);n=len(p);R_=np.zeros(n);H=z.H;loc=(p-z.hc);a,b,c=loc@z.R/H,loc@z.F/H,loc@z.U/H;face=np.linalg.norm(loc,axis=1)<H*1.9;nz=noise3(p,38,3)*.5+noise3(p,90,4)*.25-.37
    soft=lambda x,w=.12:np.clip(x/w+.5,0,1)
    if kind in('cat','fox','dog','bunny','bear','hamster','dragon'):R_=np.maximum(R_,(t=='muzzle')*soft(-c-.02+nz*.4)*1.0);R_=np.maximum(R_,face*(t!='ear')*soft(-c-.52+nz*.5)*(b>.1))
    if kind in('cat','fox','dog','bunny','bear'):R_=np.maximum(R_,(t=='paw')*1.0)
    if kind=='fox':R_=np.maximum(R_,(t=='tail')*soft(p[:,0]+.035+nz*.09,.04));
    if kind=='cat':R_=np.maximum(R_,(t=='tail')*soft(p[:,0]-.045+nz*.05,.03))
    if kind=='dog':R_=np.maximum(R_,(t=='ear')*1.0)
    if kind=='hamster':R_=np.maximum(R_,(t=='body')*soft(-(p[:,2]-.075)+nz*.07,.03)*(p[:,1]<.05))
    if kind=='duck':R_=np.maximum(R_,(t=='wing')*1.0)
    if kind=='frog':R_=np.maximum(R_,((t=='head')|(t=='body'))*soft(-(p[:,2]-.066),.012)*(p[:,1]<0))
    if kind=='turtle':R_=np.maximum(R_,(t=='shell')*1.0)
    if kind=='dragon':R_=np.maximum(R_,((t=='fin')|(t=='horn'))*1.0)
    sp=noise3(p,17,8)*.75+noise3(p,44,9)*.25;G_=soft(sp-.62,.05)*(t!='muzzle');ang=np.arctan2(p[:,1]-.045,p[:,0]);w=np.sin(ang*15+nz*4)+.25*np.sin(p[:,2]*60);B_=soft(w-.45,.4);hs=np.sin(a*8+nz*2.5);B_=np.where(face,soft(hs-.35,.4)*(c>.25)*(b<.8),B_);B_=np.where(t=='tail',soft(np.sin(p[:,0]*75+p[:,1]*40+nz*3)-.3,.4),B_)*(t!='muzzle')*(t!='paw')
    return np.stack([R_,G_,B_],1).clip(0,1)
def blob(name,c,r,B,m,seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2);o=bpy.context.object;v=np.array([q.co[:] for q in o.data.vertices])*np.array(r)@np.array(B)+np.array(c)
    for q,x in zip(o.data.vertices,v):q.co=x
    o.data.shade_smooth();o.data.materials.append(m);return o
def make(kind,mask=False,density=1.0,root=(0,0,0)):
    z=(round_ if kind in('hamster','duck','frog','turtle') else curled)(kind);H=z.H;bump=None
    if kind=='turtle':
        def bump(p):
            q=p-np.array((0,.03,.066));u=q[...,0]/.056;w=q[...,1]/.060;r_=np.round(w);uu=u+.5*(r_%2);du=np.abs(uu-np.round(uu));dw=np.abs(w-r_);e=np.maximum(du,dw*.9);return np.where((p[...,2]>.055),np.clip((e-.40)*.05,0,.006),0)
    if kind=='dragon':
        def bump(p):
            q=p*78;g=np.sin(q[...,0]+q[...,2]*.8)*np.sin(q[...,1]*1.0+q[...,2]*.8);return -.0011*np.abs(g)
    z.build(.0032 if kind in('dragon','turtle','frog') else .0042,bump);v,f=z.v,z.f_;ms=zones(kind,z,v)
    dark=lin('#1d1413');pink=lin('#c98583');W=z.W;B3=np.array([z.R,z.F,z.U]);fur=kind in FURRY;t=z.tagof(v)
    if mask:base=M('msk',Base_Color=(0,0,0,1),Roughness=1,Specular_IOR_Level=0);a=base.n('Attribute');a.attribute_name='Cd';base.l(a.outputs['Color'],base.b.inputs['Emission Color']);base.b.inputs['Emission Strength'].default_value=1;col=ms
    else:
        base=attr_mat('skin',.75 if fur else (.24 if kind=='frog' else .42),Subsurface_Weight=.25,Subsurface_Scale=.012,Coat_Weight=0 if fur else (.7 if kind=='frog' else .25),Coat_Roughness=.15);col=np.full((len(v),3),.60)
        if kind=='duck':col[t=='bill']=lin('#d98a2c')[:3]
        if kind in('frog','turtle','dragon'):col*=(.80+.35*noise3(v,120,5))[:,None]
        if kind=='dragon':col[t=='horn']=lin('#e9dcc0')[:3]
        if fur:
            e=(t=='ear');loc=(v-z.hc)@z.F;g=z.grad(v);g/=np.linalg.norm(g,axis=1)[:,None]+1e-9;inn=e&((g@z.F)>.35)
            if kind in('cat','fox','bunny','bear'):col[inn]=lin('#d9a29a')[:3]
    if mask and kind=='duck':col=col*(t!='bill')[:,None]
    body=mesh('pet',v,f,base.m);vcol(body,'Cd',col);body.location=root;body.scale=(SC,)*3
    fx=(lambda c,**k:M('fx',Base_Color=(0,0,0,1),Roughness=1,Specular_IOR_Level=0)) if mask else (lambda c,**k:M('fx',Base_Color=c,**k));O=[]
    # shut eyes, nose, mouth
    dk=fx(dark,Roughness=.4);eyeA={'cat':(.44,.10,.85),'dog':(.46,.14,.85),'bear':(.46,.16,.85),'fox':(.44,.10,.9),'bunny':(.62,.12,.75),'dragon':(.52,.12,.85),'hamster':(.46,.16,.85),'duck':(.62,.18,.72),'frog':(.62,.50,.80),'turtle':(.55,.22,.8)}[kind];lift=.0025+(.0035 if fur else 0)
    for q in(-1,1):
        L=[]
        for i in range(9):
            s_=i/8*2-1;w=.22*(1.15 if kind in('hamster','bunny','frog') else 1);o=W(q*eyeA[0]+s_*w,2.6,eyeA[1]-.10*(1-s_*s_)+(.05*s_*q));h=z.cast(o,-z.F);n=unit(z.grad(h[None])[0]);L.append(tuple(h+n*lift))
        o=tube('eye',L,.0026,dk.m,6);O.append(o)
    if kind in('cat','dog','fox','bunny','bear','hamster','dragon'):
        nc={'bear':dark,'cat':pink,'dog':dark,'fox':dark,'bunny':pink,'hamster':pink,'dragon':dark}[kind];cy={'bear':-.08,'cat':-.13,'dog':-.12,'fox':-.26,'bunny':-.06,'hamster':-.1,'dragon':-.1}[kind];h=z.cast(W(0,3,cy),-z.F);nr={'bear':.0135,'cat':.0085,'dog':.0125,'fox':.0095,'bunny':.0075,'hamster':.007,'dragon':0}[kind]
        if nr:O.append(blob('nose',h+z.F*(.002+lift*.6),(nr*1.25,nr*.8,nr*.85),B3,fx(nc,Roughness=.28,Coat_Weight=.5).m))
        else:
            for q in(-1,1):O.append(blob('nose',z.cast(W(q*.18,3,cy+.03),-z.F),(.0045,.003,.003),B3,dk.m))
        if kind!='dragon':
            for q in(-1,1):L=[tuple((lambda h_:h_+z.F*lift*.8)(z.cast(W(q*x,3,cy-y),-z.F))) for x,y in((0,.16),(.02,.25),(.12,.31),(.22,.27))];O.append(tube('mouth',L,.0011,dk.m,6))
            wh=fx(lin('#f7f1ea'),Roughness=.4)
            for q in(-1,1):
                for i in range(0 if kind=='bear' else 6):p0=z.cast(W(q*.30,3,cy-.10-.04*i%3),-z.F);d=unit(z.R*q*1.0+z.F*.25+z.U*(.22-.10*i));ln=.055+.012*(i%3);O.append(tube('wh',[tuple(p0),tuple(p0+d*ln*.5+z.U*.002),tuple(p0+d*ln-z.U*.010)],.00032,wh.m,6))
    if kind in('frog','turtle','duck'):
        L=[]
        for i in range(13):
            s_=i/12*2-1;y=-.18+.13*s_*s_
            if kind=='duck':break
            h=z.cast(W(s_*(.95 if kind=='frog' else .62),3,y if kind=='frog' else y-.12),-z.F);L.append(tuple(h+z.F*.0006))
        if L:O.append(tube('mouth',L,.0014,dk.m,6))
        for q in(-1,1):
            h=z.cast(W(q*(.14 if kind!='duck' else .16),3,.0 if kind!='duck' else -.14),-z.F);O.append(blob('nostril',h,(.0022,.0016,.0018),B3,dk.m,12))
    for o in O:o.location=root;o.scale=(SC,)*3
    if fur:
        n=int(210000*density);tri=v[f];ar=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1);cz=tri.mean(1);ar=ar*(cz[:,2]>.004);rr=np.random.default_rng(1);i=rr.choice(len(f),n,p=ar/ar.sum());u=rr.random((n,2));m=u.sum(1)>1;u[m]=1-u[m];p=tri[i,0]+u[:,:1]*(tri[i,1]-tri[i,0])+u[:,1:]*(tri[i,2]-tri[i,0]);g=z.grad(p);g/=np.linalg.norm(g,axis=1)[:,None]+1e-9;tg=z.tagof(p);H=z.H
        loc=p-z.hc;a,b,c=loc@z.R/H,loc@z.F/H,loc@z.U/H;near=np.linalg.norm(loc,axis=1)/H;L=FURRY[kind]*np.ones(n);L*=np.where(near<1.5,.55,1);L[tg=='muzzle']*=.62;L[tg=='paw']=.0065;L[tg=='ear']*=.5;L[tg=='tail']*={'fox':1.15,'cat':1.05}.get(kind,1.0);L*=rr.uniform(.65,1.15,n)
        keep=np.ones(n,bool);hy=np.array([z.cast(W(0,3,-.12),-z.F)])[0];keep&=np.linalg.norm(p-hy,axis=1)>.0085;
        if kind=='duck':keep&=tg!='bill'
        if kind in('cat','fox','bunny','bear'):keep&=~((tg=='ear')&((g@z.F)>.35)&(rr.random(n)<.8))
        # hair lies backward along the body, away from the face
        th=np.arctan2(p[:,1]-.045,p[:,0]);al=np.stack([-np.sin(th),np.cos(th),np.zeros(n)],1);fl=np.where((near<1.6)[:,None],-z.F*.9+(a[:,None]*z.R)*.35+(c[:,None]*z.U)*.25,al)
        if kind in('hamster','duck'):fl=np.where((near<1.5)[:,None],fl,np.array([0,1,-.25]))
        tt=tg=='tail';fl[tt]=np.stack([np.sign(p[tt,1]+.12)*0-1*np.where(p[tt,1]<-.13,-1,0),np.where(p[tt,1]>-.13,-1,0)*1.,0*p[tt,0]],1)
        cl=np.stack([noise3(p,75,s_)-.5 for s_ in(11,12,13)],1)*1.5+rr.normal(0,.16,(n,3));fl=fl+cl;fl-=g*(fl*g).sum(1)[:,None];fl/=np.linalg.norm(fl,axis=1)[:,None]+1e-9
        lay={'duck':.25}.get(kind,.62);p,g,fl,L=p[keep],g[keep],fl[keep],L[keep];n=len(p);K=5;P=np.zeros((n,K,3))
        for k in range(K):s_=k/(K-1);w=s_**1.5;P[:,k]=p+L[:,None]*s_*(g*(lay+.12*(1-s_))+fl*(1.05-lay)*w*1.25)+np.array([0,0,-1])*(L*w*.14)[:,None]
        P[...,2]=np.maximum(P[...,2],.002);cu=bpy.data.hair_curves.new('fur');cu.add_curves([K]*n);cu.points.foreach_set('position',P.astype(np.float32).ravel());ra=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT');rad=np.tile(np.array([1,.95,.8,.55,.12]),(n,1))*(.00042 if kind!='duck' else .0008);ra.data.foreach_set('value',rad.astype(np.float32).ravel())
        if mask:cc=zones(kind,z,p)
        else:cc=np.full((n,3),.60)*(1+rr.normal(0,.10,(n,1)))*(.86+.3*noise3(p,55,6)[:,None])
        at=cu.attributes.new('Cd','FLOAT_COLOR','CURVE');at.data.foreach_set('color',np.concatenate([cc,np.ones((n,1))],1).astype(np.float32).ravel())
        if mask:hm=base
        else:hm=attr_mat('hair',.42,Specular_IOR_Level=.35,Sheen_Weight=.25,Subsurface_Weight=.0)
        cu.materials.append(hm.m);ho=bpy.data.objects.new('fur',cu);bpy.context.collection.objects.link(ho);ho.location=root;ho.scale=(SC,)*3
    return z
