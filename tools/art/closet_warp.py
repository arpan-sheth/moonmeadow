import math,numpy as np
# ---- body shape and seated warps, same numbers as build_art.py
YS=[405,460,550,660,800,900,1000,1180]
SHAPES={'slim':([.92,.88,.85,.86,.85,.9,.9,.97],.92),'avg':([1]*8,1),'curvy':([1.02,1.15,1.0,1.27,1.24,1.1,1.07,1.03],1.04),'plus':([1.18,1.34,1.46,1.42,1.35,1.21,1.15,1.06],1.16),'broad':([1.27,1.22,1.05,1.0,1.06,1.05,1.05,1.05],1.12)}
st=lambda v:min(1,max(0,v))**2*(3-2*min(1,max(0,v)))
def warp(x,y,B,sit):
    x+=190;y+=40;ks,ka=SHAPES[B];c=506-30*math.sin(math.pi*min(1,max(0,(y-380)/870)));d=x-c;ad=abs(d);k=float(np.interp(y,YS,ks))
    g=max(st((y-372)/33),st((ad-95)/40))
    if y<405:k=1+(ks[0]-1)*g
    up=min(ad,78)*k+max(ad-78,0)*(1+(ka-1)*(g if y<405 else 1));lo=ad*k;b=st((y-690)/90);x=c+math.copysign(up*(1-b)+lo*b,d)
    if sit:s=1+.16*st((y-640)/200);y=float(np.interp(y,[0,640,900,2000],[0,640,765,1865]));x=500+(x-500)*s
    return x-190,y-40
