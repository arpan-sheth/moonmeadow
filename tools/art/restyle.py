"""Redraws the packed character art in the soft storybook style:
bold plum outlines, flat two-tone shading, pastel cloth. Run: python3 restyle.py OLD_DIR NEW_DIR"""
import cv2,json,numpy as np,os,sys
here=os.path.dirname(os.path.abspath(__file__));src,dst=sys.argv[1:3]
s=open(os.path.join(here,'../../index.html')).read();i=s.index('const META=')+11;META,_=json.JSONDecoder().raw_decode(s[i:])
EL=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
INK=np.array([0x59,0x41,0x5b],np.float32)  # BGR of #5b4159
step=lambda x,a,b:np.clip((x-a)/(b-a),0,1)
def lines(l):
    a=l[...,3];b=(a>110).astype(np.uint8);strong=cv2.morphologyEx(b,cv2.MORPH_OPEN,EL(3));strong=cv2.dilate(strong,EL(5))&b
    f=cv2.dilate(np.where(strong>0,a,0).astype(np.uint8),EL(3));thin=np.where(strong>0,0,a)*.42
    o=l.copy();o[...,:3]=255;o[...,3]=np.maximum(f,thin).astype(np.uint8);return o
def shade(sh,m,skin):
    a=sh[...,3].astype(np.float32)/255;lum=sh[...,:3].mean(2);d=np.where(lum<165,a,0);d=cv2.GaussianBlur(cv2.medianBlur((d*255).astype(np.uint8),17),(0,0),2.2)/255.
    k=step(d,.17,.21)
    if m is not None:k=k*(m[...,3]/255.)
    o=np.zeros_like(sh);o[...,:3]=(0x62,0x48,0xa8) if skin else (0x6e,0x3e,0x5a);o[...,3]=(k*(58 if skin else 50)).astype(np.uint8);return o
def pastel(c):
    h=cv2.cvtColor(c.astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32);h[...,1]*=.70;h[...,2]=h[...,2]+(255-h[...,2])*.42;h[...,1]=np.minimum(h[...,1],128);return cv2.cvtColor(np.clip(h,0,255).astype(np.uint8),cv2.COLOR_HSV2BGR).astype(np.float32)
def cloth(im,name):
    a=im[...,3].astype(np.float32)/255;solid=(a>.62).astype(np.uint8);solid=cv2.morphologyEx(solid,cv2.MORPH_OPEN,EL(3));a=a*cv2.dilate(solid,EL(3))
    c=im[...,:3].copy();far=cv2.inpaint(c,(1-cv2.erode(solid,EL(3))).astype(np.uint8),2,cv2.INPAINT_TELEA) if im.size<9e6 else c
    g=cv2.cvtColor(far,cv2.COLOR_BGR2GRAY);bh=cv2.morphologyEx(g,cv2.MORPH_CLOSE,EL(11)).astype(np.float32)-g;ln=step(bh,30,72)*(1-step(g.astype(np.float32),112,140))*solid
    base=cv2.inpaint(far,cv2.dilate(((bh>22)&(g<150)).astype(np.uint8),EL(3)),4,cv2.INPAINT_TELEA);base=cv2.pyrMeanShiftFiltering(base,12,34);base=cv2.medianBlur(base,5);base=pastel(base)
    edge=np.clip(a-cv2.GaussianBlur(cv2.erode((a*255).astype(np.uint8),EL(9)),(0,0),.8)/255.,0,1);big=cv2.dilate(ln.astype(np.float32),EL(2))
    small=min(im.shape[:2])<130;k=np.maximum(big*.92,edge*(0 if small and 'chair' not in name else 1))[...,None];ink=INK if name not in('chair','chairfl') else INK
    o=np.dstack([base*(1-k)+ink*k,a*255]);return np.clip(o,0,255).astype(np.uint8)
def shorten(im):
    # the skirt of the pinafore ends higher up the leg; the bib stays as it was
    h=im.shape[0];y0=int(h*.40);k=.76;H=int((h-y0)*k);o=np.zeros_like(im);o[:y0]=im[:y0];o[y0:y0+H]=cv2.resize(im[y0:],(im.shape[1],H),interpolation=cv2.INTER_AREA);return o
files={}
for g in META:
    for n,b in META[g].items():
        f=b[8]
        if f not in files:
            p=cv2.imread(f'{src}/{f}.webp',-1);files[f]=(p,np.zeros_like(p))
        A,B=files[f];x,y,w,h=map(int,b[4:8]);im=A[y:y+h,x:x+w].copy();t=n[-2:]
        if n in('bramble','coral','nib','pim','puff'):continue
        if t=='_m':o=im
        elif t=='_l':o=lines(im)
        elif t=='_s':
            q=META[g][n[:-1]+'m'];M=files.get(q[8],(cv2.imread(f'{src}/{q[8]}.webp',-1),))[0];o=shade(im,M[int(q[5]):int(q[5])+h,int(q[4]):int(q[4])+w],n.startswith(('skin','face')))
        elif g.startswith('t_') and False:o=im
        else:o=cloth(shorten(im) if n=='pinafore' else im,n)
        B[y:y+h,x:x+w]=o
for f,(A,B) in files.items():cv2.imwrite(f'{dst}/{f}.webp',B,[cv2.IMWRITE_WEBP_QUALITY,90])
print({f:os.path.getsize(f'{dst}/{f}.webp')//1024 for f in files})
