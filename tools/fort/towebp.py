from PIL import Image;import glob,os
O='/home/claude/game/fort';os.makedirs(O,exist_ok=True)
for f in glob.glob('pet_*.png')+['bg_fairy.png','bg_day.png']:
    i=Image.open(f);m=f.endswith('_m.png');i=i if f[0]=='p' else i.convert('RGB')
    if f[0]=='p':
        import numpy as np;a=np.array(i);n=a.shape[0];a[int(n*.915):,:,3]=0;i=Image.fromarray(a)
    if m:i=i.resize((i.width//2,i.height//2),1)
    i.save(f'{O}/{f[:-4]}.webp',quality=84 if not m else 80,method=5,alpha_quality=90)
print(sum(os.path.getsize(O+'/'+x) for x in os.listdir(O))//1024,'KB')
