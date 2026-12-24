from lib import *
import json
def build(w=1280,h=800,spp=48):
    s=reset(w,h,spp);C=bpy.context
    wood=M('wood',Roughness=.45);t=wood.n('TexCoord').outputs['Object'];mp=wood.n('Mapping');mp.inputs['Scale'].default_value=(1.2,14,14);wood.l(t,mp.inputs[0]);nz=wood.n('TexNoise');nz.inputs['Scale'].default_value=2.4;nz.inputs['Detail'].default_value=8;wood.l(mp.outputs[0],nz.inputs[0]);cr=wood.n('ValToRGB');cr.color_ramp.elements[0].color=lin('#5a3520');cr.color_ramp.elements[1].color=lin('#a9713f');cr.color_ramp.elements[0].position=.3;cr.color_ramp.elements[1].position=.7;wood.l(nz.outputs[0],cr.inputs[0]);wood.l(cr.outputs[0],wood.b.inputs[0])
    for i in range(26):
        o=mesh('fl',[(-3,-.095,0),(3,-.095,0),(3,.095,0),(-3,.095,0)],[(0,1,2,3)],wood.m,smooth=False);o.location=(R.uniform(-.4,.4),-1.2+i*.19*1.02,-.001)
    # the room behind the opening: a wall and a real window
    wall=M('wall',Base_Color=lin('#e9d9cf'),Roughness=.95);
    def box(n,c,d,m,bev=.006):
        x,y,z=[q/2 for q in d];o=mesh(n,[(a*x,b*y,e*z) for a in(-1,1) for b in(-1,1) for e in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,smooth=False);o.location=c;b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3;return o
    Y=2.75
    for c,d in(((0,Y,.3),(6,.1,.72)),((0,Y,2.35),(6,.1,1.0)),((-1.86,Y,1.25),(2.6,.1,1.2)),((1.86,Y,1.25),(2.6,.1,1.2))):box('w',c,d,wall.m)
    fr=M('frame',Base_Color=lin('#f7f1ea'),Roughness=.4)
    for c,d in(((0,Y-.06,.64),(1.28,.14,.07)),((0,Y-.05,1.87),(1.22,.08,.07)),((-.58,Y-.05,1.25),(.06,.08,1.24)),((.58,Y-.05,1.25),(.06,.08,1.24)),((0,Y-.03,1.25),(.035,.05,1.2)),((0,Y-.03,1.3),(1.16,.05,.035))):box('f',c,d,fr.m)
    # blankets: a draped tent over a broomstick
    cream=cloth('cream','#efe3d2',240,trans=.38,sheen=.35,uvs=1);dots=cloth('dots','#e6b9ae',240,'dots','#f8ece2',trans=.34,sheen=.35);sage=cloth('sage','#a9b69b',240,trans=.3)
    zr=1.36
    def side(sg,ph,n=9,sp=1.28,mat=None,y0=-.95,y1=1.62,top=zr,off=0):
        def f(u,v):
            y=y0+(y1-y0)*u;sag=.05*math.sin(u*math.pi*3)**2+.02*math.sin(u*17+ph);z0=top-sag-off;k=v;x=sg*(.015+off*.4+sp*k**.92);z=z0*(1-k)**1.0-.13*math.sin(math.pi*k)*(1+.25*math.sin(u*5+ph))
            fo=(.012+.062*k**1.3)*(math.sin(u*n*6.283+ph+1.3*math.sin(k*3+u*4))+.45*math.sin(u*n*2*6.283+ph*2+k*2.4));x+=sg*fo*.6;z+=fo*.55*(1-k*.6);y+=.03*math.sin(k*6+u*20)
            if k>.9:z=max(z,.006+.012*(1+math.sin(u*60)));x+=sg*(k-.9)*1.2
            return(x,y,max(z,.004))
        o=grid('side',f,230,120,mat);solidify(o,.006,1);return o
    side(-1,.4,8,1.3,cream);side(1,2.1,7,1.32,dots);
    tube('stick',[(0,-1.2,zr+.0),(0,0,zr+.004),(0,2.0,zr)],.014,wood.m)
    # floor: quilt, rug, cushion
    qu=cloth('quilt','#d9a7a0',200,'quilt','#efe0cd',bump=.5,uvs=1);
    def qf(u,v):
        x,y=(u-.5)*2.15,-1.0+v*2.35;a=abs(math.sin(u*9*math.pi))**.35*abs(math.sin(v*9*math.pi))**.35;w=.012*math.sin(x*4+y*3)+.01*math.sin(x*9-y*5);return(x+.02*math.sin(y*6),y+.03*math.sin(x*4),.016+.034*a+w+.02)
    solidify(grid('quilt',qf,300,300,qu),.012,0)
    cu=cloth('cushion','#f0dcc6',150,bump=.7,sheen=.9,uvs=1)
    def bed(u,v):
        a=u*6.28318;q=v;r=.44*math.sin(min(1,q/.82)*math.pi/2)**1.0 if q<.82 else .44+.035*math.sin((q-.82)/.18*math.pi);ph=3.1416*min(1,max(0,(q-.42)/.58));rim=abs(math.sin(ph))**.8 if q>.42 else 0;z=.085+.075*rim*(1 if q<.82 else 1)+.004*math.sin(a*26+q*6)*rim+.003*math.sin(a*11);
        if q>.88:z=.085+.075*rim-(q-.88)/.12*.085
        return(math.cos(a)*r*(1+.01*math.sin(a*7))*1.06,math.sin(a)*r*.86,z)
    b=grid('bed',bed,180,80,cu);b.location=(0,.02,.02);
    knit=cloth('knit','#b9615f',90,bump=1.0,sheen=1);pl=cloth('plaid','#8c3f44',240,'plaid','#2f4a45','#e8c98a');vel=cloth('velvet','#5f7f78',300,sheen=1.0,rough=.6);lin_=cloth('linen','#f1e8dc',180,bump=.5);mus=cloth('mustard','#d59a3e',170,bump=.6)
    pillow('p1',.62,.62,.26,lin_,(-.66,.86,.33),(1.12,.12,.35),1);pillow('p2',.56,.56,.25,vel,(-.36,1.02,.30),(1.2,-.1,-.12),2);pillow('p3',.58,.42,.22,pl,(.62,.90,.24),(1.1,.05,-.4),3);pillow('p4',.50,.50,.24,mus,(.36,1.06,.28),(1.2,.08,.1),4);pillow('p5',.46,.34,.18,dots,(-.80,.45,.15),(.35,.2,.7),5)
    # folded knit throw spilling over the front
    def th(u,v):
        x=-1.02+.60*u;y=-.62+v*.66;e=min(u,1-u,v,1-v);z=.095+.030*math.sin(v*9.5+u*2.2)+.016*math.sin(u*11+v*4)+.007*math.sin(v*24+u*5);z=.055+(z-.055)*min(1,e*8)**.6;return(x+.03*math.sin(v*7),y+.035*math.sin(u*6),z)
    solidify(grid('throw',th,150,150,knit),.016,1)
    # books and cocoa
    bk=[('#3f5d6b',.24,.17,.035,.1),('#b5653f',.22,.16,.028,-.15),('#e3cfa4',.2,.145,.03,.22)];z=.062
    for i,(c,a,d,e,ro) in enumerate(bk):
        m=M('bk',Base_Color=lin(c),Roughness=.6);pg=M('pg',Base_Color=lin('#efe4cc'),Roughness=.9)
        for dz,t in((0,.004),(e-.004,.004)):o=box('c',(.68,.02,z+dz+.002),(a,d,t),m.m,.0015);o.rotation_euler[2]=ro
        o=box('p',(.68,.02,z+e/2),(a-.012,d-.012,e-.008),pg.m,.001);o.rotation_euler[2]=ro;sp=box('s',(.68-(a/2)*math.cos(ro),.02-(a/2)*math.sin(ro),z+e/2),(.005,d,e),m.m,.002);sp.rotation_euler[2]=ro;z+=e+.001
    cer=M('mug',Base_Color=lin('#e9e2d6'),Roughness=.18,Coat_Weight=.6);nzz=cer.n('TexNoise');nzz.inputs['Scale'].default_value=260;crr=cer.n('ValToRGB');crr.color_ramp.elements[0].position=.68;crr.color_ramp.elements[0].color=lin('#ece5d9');crr.color_ramp.elements[1].position=.72;crr.color_ramp.elements[1].color=lin('#8a6a52');cer.l(nzz.outputs[0],crr.inputs[0]);cer.l(crr.outputs[0],cer.b.inputs[0])
    def rev(name,prof,m,loc,n=72):
        o=grid(name,lambda u,v:(math.cos(u*6.28318)*np.interp(v,np.linspace(0,1,len(prof)),[p[0] for p in prof]),math.sin(u*6.28318)*np.interp(v,np.linspace(0,1,len(prof)),[p[0] for p in prof]),np.interp(v,np.linspace(0,1,len(prof)),[p[1] for p in prof])),n,len(prof)-1,m);o.location=loc;return o
    mx,my=.67,.02
    rev('mug',[(0,0),(.030,0),(.036,.004),(.039,.02),(.040,.08),(.0405,.088),(.039,.0905),(.0372,.088),(.0365,.075),(.035,.02),(.0,.012)],cer.m,(mx,my,z)).modifiers.new('b','SUBSURF').render_levels=2
    tube('handle',[(mx+.038,my-.005,z+.072),(mx+.062,my-.008,z+.076),(mx+.07,my-.009,z+.045),(mx+.058,my-.008,z+.02),(mx+.037,my-.005,z+.022)],.0055,cer.m)
    co=M('cocoa',Base_Color=lin('#5a3220'),Roughness=.25,Coat_Weight=.4);rev('cocoa',[(0,.0),(.0368,.0)],co.m,(mx,my,z+.074));ms=M('marsh',Base_Color=lin('#fff8ee'),Roughness=.7,Subsurface_Weight=.5,Subsurface_Scale=.01)
    for i in range(6):
        a=i*1.1;o=box('ms',(mx+math.cos(a)*.017*(i>0),my+math.sin(a)*.017*(i>0),z+.079),(.013,.012,.011),ms.m,.004);o.rotation_euler=(R.uniform(-.4,.4),R.uniform(-.4,.4),a);[setattr(p,'use_smooth',True) for p in o.data.polygons]
    # candle lantern
    met=M('metal',Base_Color=lin('#c08a4a'),Metallic=1,Roughness=.3);gl=M('glass',Base_Color=(1,1,1,1),Roughness=.02,Transmission_Weight=1,IOR=1.45,Thin_Wall=True) if 0 else M('glass',Base_Color=(1,1,1,1),Roughness=.02,Transmission_Weight=1,IOR=1.05)
    lx,ly,lz=-.62,.18,.07;rev('lb',[(0,0),(.062,0),(.064,.008),(.056,.014),(0,.016)],met.m,(lx,ly,lz));rev('lt',[(.058,0),(.06,.006),(.04,.03),(.018,.045),(0,.047)],met.m,(lx,ly,lz+.17))
    for i in range(4):a=i*math.pi/2+.5;tube('b',[(lx+math.cos(a)*.055,ly+math.sin(a)*.055,lz+.01),(lx+math.cos(a)*.057,ly+math.sin(a)*.057,lz+.09),(lx+math.cos(a)*.055,ly+math.sin(a)*.055,lz+.175)],.0022,met.m)
    tube('lh',[(lx-.03,ly,lz+.2),(lx-.032,ly,lz+.25),(lx,ly,lz+.268),(lx+.032,ly,lz+.25),(lx+.03,ly,lz+.2)],.002,met.m);wax=M('wax',Base_Color=lin('#f6e7c8'),Roughness=.5,Subsurface_Weight=1,Subsurface_Scale=.03);rev('wax',[(0,0),(.027,0),(.028,.07),(.024,.074),(0,.068)],wax.m,(lx,ly,lz+.016))
    fl=M('flame');fl.set(Emission_Color=lin('#ffb45a'),Emission_Strength=0);rev('flame',[(0,0),(.004,.004),(.0058,.012),(.003,.024),(0,.036)],fl.m,(lx,ly,lz+.088),24);fl.m['fairy']=130.
    # fairy lights
    bulbs=[];wire=M('wire',Base_Color=lin('#6b5a40'),Metallic=.8,Roughness=.4);bu=M('bulb',Base_Color=lin('#ffe2b0'));bu.set(Emission_Color=lin('#ffb866'),Emission_Strength=0);bu.m['fairy']=48.
    def string(P,n):
        p=[Vector(q) for q in P];tube('wire',[tuple(q) for q in p],.0016,wire.m,20);D=[0]
        for a,b_ in zip(p,p[1:]):D.append(D[-1]+(b_-a).length)
        for i in range(n):
            t=(i+.5)/n*D[-1];j=max(k for k in range(len(D)) if D[k]<=t);j=min(j,len(p)-2);q=p[j].lerp(p[j+1],(t-D[j])/(D[j+1]-D[j]));q=q+Vector((R.uniform(-.008,.008),R.uniform(-.01,.01),-.012));bpy.ops.mesh.primitive_uv_sphere_add(segments=14,ring_count=9,radius=.0075,location=q);o=C.object;o.scale=(1,1,1.5);o.data.materials.append(bu.m);bulbs.append(tuple(q))
    def sw(sg,z0,xk,ph,sag=.07,y0=-.5,y1=1.5,n=5,m=20):
        L=[]
        for i in range(n*8+1):
            u=i/(n*8);y=y0+(y1-y0)*u;L.append((sg*(xk+.0),y,z0-sag*abs(math.sin(u*n*math.pi+ph))))
        string(L,m)
    sw(-1,1.0,.24,.0,.09);sw(1,1.0,.25,.6,.09);sw(-1,.66,.50,.4,.08,m=15);sw(1,.66,.52,0,.08,m=15)
    string([(-1.02,.1,.10),(-.8,-.12,.10),(-.6,-.16,.11),(-.52,-.34,.10),(-.7,-.5,.12)],8)
    # window light
    a=bpy.data.lights.new('win','AREA');a.shape='RECTANGLE';a.size=1.2;a.size_y=1.25;a.energy=0;o=bpy.data.objects.new('win',a);C.collection.objects.link(o);o.location=(0,Y+.25,1.3);o.rotation_euler=(math.radians(-90),0,0);a['day']=70.
    sk=M('sky');sk.set(Base_Color=(0,0,0,1),Emission_Color=lin('#dfeaf5'),Emission_Strength=0);sk.m['day']=2.2;mesh('sky',[(-2,Y+.5,-.5),(2,Y+.5,-.5),(2,Y+.5,3),(-2,Y+.5,3)],[(0,1,2,3)],sk.m)
    f=bpy.data.lights.new('fill','AREA');f.size=1.6;f.energy=0;f['fairy']=6.5;f['day']=5.0;f.color=(1,.82,.62);o=bpy.data.objects.new('fill',f);C.collection.objects.link(o);o.location=(0,-1.5,1.1);o.rotation_euler=(math.radians(62),0,0)
    cd=bpy.data.cameras.new('c');cd.lens=30;cam=bpy.data.objects.new('c',cd);C.collection.objects.link(cam);s.camera=cam;cam.location=(0,-1.42,.62);d=Vector((0,.25,.36))-cam.location;cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler();cd.dof.use_dof=True;cd.dof.focus_distance=1.36;cd.dof.aperture_fstop=3.2
    return s,cam,bulbs
def light(k):
    for m in bpy.data.materials:
        if 'fairy' in m or 'day' in m:m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=float(m.get(k,0))
    for l in bpy.data.lights:
        if 'fairy' in l or 'day' in l:l.energy=float(l.get(k,0))
if __name__=='__main__':
    from bpy_extras.object_utils import world_to_camera_view as W
    w,h,sp=map(int,sys.argv[1:4]);s,cam,bulbs=build(w,h,sp)
    json.dump([[round(q.x,4),round(1-q.y,4),round(q.z,3)] for q in(W(s,cam,Vector(b)) for b in bulbs)],open('bulbs.json','w'))
    for k in sys.argv[4:]:light(k);s.render.filepath=f'/home/claude/fort/bg_{k}.png';bpy.ops.render.render(write_still=True)
