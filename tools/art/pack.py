"""Cuts the big art6 sheets into small art7 ones that a phone can open easily, and leaves out what nothing uses.
Run last, after closet.py, hair.py and pose.py: python3 pack.py  (writes art7/, the PACK table in index.html and the list in sw.js)"""
import os,re,json,glob,threading,functools,http.server,numpy as np,cv2
from playwright.sync_api import sync_playwright
here=os.path.dirname(os.path.abspath(__file__));root=os.path.abspath(os.path.join(here,'../..'));F=os.path.join(root,'index.html');src=open(F).read()
bare=re.sub(r'const PACK=\{.*?\};\n','const PACK={};\n',src,count=1);i=bare.rindex('}\n</script>');bare=bare[:i]+'window.__m=()=>JSON.stringify([META,Object.fromEntries(ITEMS.map(i=>[i.id,i.s]))]);\n'+bare[i:]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
    def do_GET(s):
        if s.path=='/':b=bare.encode();s.send_response(200);s.send_header('Content-Type','text/html');s.end_headers();s.wfile.write(b)
        else:super().do_GET()
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=root));threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page();g.goto(f'http://127.0.0.1:{srv.server_port}/');M,SL=json.loads(g.evaluate('()=>window.__m()'));b.close()
def group(b,n):
    if b=='core':
        if re.search(r'[BF]_[mslt]$',n):return'hair-'+re.sub(r'[BF]_[mslt]$','',n)
        if n.startswith('face_'):return'face'
        return None if n in('pim','puff','nib','bramble','coral') else'bits'
    if b.startswith('t_'):return'bodies'
    k=re.split(r'[@^_~]',n)[0]
    if '^' in n:return b+('-up' if k=='skin' else '-up'+SL.get(k,'outer'))
    if '@' in n or k in('frame','chair','chairfl'):return b+('-sitlow' if SL.get(k)=='bottom' else '-sitfeet' if SL.get(k)=='shoes' else '-sit')
    if k in('skin','under'):return b+'-skin'
    return b+{'top':'-top','outer':'-top','bottom':'-low','cloakf':'-top'}.get(SL.get(k,'outer' if k[:5]=='cloak' else ''),'-feet')
G={};seen={}
for b in sorted(M,key=lambda b:b.startswith('t_')):
    for n,m in M[b].items():
        if not(isinstance(m,list) and len(m)==9 and os.path.exists(os.path.join(root,'art6',m[8]+'.webp'))):continue
        key=','.join(map(str,[m[8],m[4],m[5]]));q=group(b,n)
        if q and key not in seen:seen[key]=q;G.setdefault(q,[]).append((key,m[8],m[4],m[5],m[6],m[7]))
out=os.path.join(root,'art7');os.makedirs(out,exist_ok=True)
for f in glob.glob(out+'/*.webp'):os.remove(f)
A={};PACK={};tot=0
# nothing over about 4 megapixels
for q in list(G):
    L=sorted(G[q],key=lambda t:-t[5]);n=-(-sum(t[4]*t[5] for t in L)//3900000)
    if n>1:
        del G[q]
        for i in range(n):G[q if not i else q+str(i+1)]=L[i::n]
for q,L in G.items():
    L.sort(key=lambda t:-t[5]);W=max(1500,max(t[4] for t in L));x=y=h=0;w1=0;P=[]
    for key,a,sx,sy,w,hh in L:
        if x+w>W:x=0;y+=h+3;h=0
        P.append((key,a,sx,sy,w,hh,x,y));x+=w+3;h=max(h,hh);w1=max(w1,x-3)
    S=np.zeros((y+h,w1,4),np.uint8)
    for key,a,sx,sy,w,hh,x,y in P:
        if a not in A:A[a]=cv2.imread(os.path.join(root,'art6',a+'.webp'),-1)
        S[y:y+hh,x:x+w]=A[a][sy:sy+hh,sx:sx+w];PACK[key]=[x,y,q]
    f=os.path.join(out,q+'.webp');cv2.imwrite(f,S,[cv2.IMWRITE_WEBP_QUALITY,93]);tot+=os.path.getsize(f);print(q,S.shape[1],S.shape[0],round(S.shape[0]*S.shape[1]/1e6,2),'MP',os.path.getsize(f)//1024,'KB')
open(F,'w').write(re.sub(r'const PACK=\{.*?\};\n',lambda m:'const PACK='+json.dumps(PACK,separators=(',',':'))+';\n',src,count=1))
f=os.path.join(root,'sw.js');s=open(f).read();L=json.loads(re.search(r'const FILES=(\[.*?\]);',s)[1]);L=[x for x in L if not re.match('art[67]/',x)];k=L.index('fort/bg_day.webp');L[k:k]=['art7/'+q+'.webp' for q in sorted(G)]
open(f,'w').write(re.sub(r'const FILES=\[.*?\];',lambda m:'const FILES='+json.dumps(L)+';',s,count=1));print(len(G),'files',tot//1024,'KB')
