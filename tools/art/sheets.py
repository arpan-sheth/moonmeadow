"""Packs pictures into one sheet for each body shape, so a phone only opens the ones it needs."""
import os,numpy as np,cv2
def pack(name,items,root,q=89,W=2000):
    C={}
    for b in dict.fromkeys(i[0] for i in items):
        L=sorted((i for i in items if i[0]==b),key=lambda i:-i[4].shape[0]);x=y=h=0;pl=[]
        for _,n,x0,y0,im in L:
            hh,ww=im.shape[:2]
            if x+ww>W:x=0;y+=h+3;h=0
            C.setdefault(b,{})[n]=[round(x0/9.12,3),round(y0/15.48,3),round(ww/9.12,3),round(hh/15.48,3),x,y,ww,hh,name+'-'+b];pl.append((x,y,im));x+=ww+3;h=max(h,hh)
        A=np.zeros((y+h,W,4),np.uint8)
        for x,y,im in pl:A[y:y+im.shape[0],x:x+im.shape[1]]=im
        f=os.path.join(root,'art6',name+'-'+b+'.webp');cv2.imwrite(f,A,[cv2.IMWRITE_WEBP_QUALITY,q]);print(name,b,A.shape,os.path.getsize(f)//1024,'KB')
    return C
