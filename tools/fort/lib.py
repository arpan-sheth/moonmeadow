import bpy,math,numpy as np,sys
from mathutils import Vector
R=np.random.default_rng(4)
def reset(w=1280,h=800,spp=64):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=7;c.diffuse_bounces=4;c.transmission_bounces=5;c.transparent_max_bounces=12;c.sample_clamp_indirect=4;c.caustics_reflective=c.caustics_refractive=False
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.view_settings.view_transform='Standard';s.render.image_settings.file_format='PNG';w_=bpy.data.worlds.new('w');s.world=w_;w_.use_nodes=True;w_.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1);return s
def lin(h):
    v=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in v)+(1,)
class M:
    def __init__(s,name,**k):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.b=s.t.nodes['Principled BSDF'];s.set(**k)
    def set(s,**k):
        for a,v in k.items():s.b.inputs[a.replace('_',' ')].default_value=v
    def n(s,t,**k):
        q=s.t.nodes.new('ShaderNode'+t)
        for a,v in k.items():setattr(q,a,v)
        return q
    def l(s,a,b):s.t.links.new(a,b)
def cloth(name,col,scale=260,pattern=None,col2=None,col3=None,sheen=.6,trans=0,bump=.25,rough=.9,uvs=1):
    m=M(name,Base_Color=lin(col),Roughness=rough,Sheen_Weight=sheen,Sheen_Roughness=.45);uv=m.n('TexCoord').outputs['UV'];mp=m.n('Mapping');mp.inputs['Scale'].default_value=(uvs,uvs,uvs);m.l(uv,mp.inputs[0]);uv=mp.outputs[0]
    def wave(sc,axis):
        w=m.n('TexWave',wave_type='BANDS',bands_direction=axis,wave_profile='SIN');w.inputs['Scale'].default_value=sc;m.l(uv,w.inputs[0]);return w.outputs['Fac']
    def math_(op,a,b):
        q=m.n('Math',operation=op)
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)):q.inputs[i].default_value=v
            else:m.l(v,q.inputs[i])
        return q.outputs[0]
    hgt=math_('ADD',wave(scale,'X'),wave(scale,'Y'));nz=m.n('TexNoise');nz.inputs['Scale'].default_value=14;nz.inputs['Detail'].default_value=6;m.l(uv,nz.inputs[0]);hgt=math_('ADD',hgt,math_('MULTIPLY',nz.outputs[0],3));bp=m.n('Bump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.002;m.l(hgt,bp.inputs['Height']);m.l(bp.outputs[0],m.b.inputs['Normal'])
    def mixc(f,a,b):
        q=m.n('Mix',data_type='RGBA');m.l(f,q.inputs[0]) if not isinstance(f,float) else setattr(q.inputs[0],'default_value',f)
        for i,v in((6,a),(7,b)):
            if isinstance(v,tuple):q.inputs[i].default_value=v
            else:m.l(v,q.inputs[i])
        return q.outputs[2]
    c=lin(col)
    if pattern=='plaid':
        for sc,ax,cc,th in((7,'X',col2,.62),(7,'Y',col2,.62),(3.5,'X',col3,.985),(3.5,'Y',col3,.985)):
            f=math_('MULTIPLY',math_('GREATER_THAN',wave(sc/3.1416,ax),th),.55);c=mixc(f,c,lin(cc))
    if pattern=='dots':
        v=m.n('TexVoronoi',feature='F1');v.inputs['Scale'].default_value=22;v.inputs['Randomness'].default_value=.0;m.l(uv,v.inputs[0]);c=mixc(math_('LESS_THAN',v.outputs['Distance'],.16),c,lin(col2))
    if pattern=='quilt':
        br=m.n('TexChecker');br.inputs['Scale'].default_value=9;m.l(uv,br.inputs[0]);c=mixc(br.outputs['Fac'],lin(col),lin(col2))
    nz2=m.n('TexNoise');nz2.inputs['Scale'].default_value=5;m.l(uv,nz2.inputs[0]);c=mixc(math_('MULTIPLY',nz2.outputs[0],.18),c,(.02,.015,.01,1));m.l(c,m.b.inputs['Base Color'])
    if trans:
        o=m.t.nodes['Material Output'];tr=m.n('BsdfTranslucent');m.l(c,tr.inputs[0]);m.l(bp.outputs[0],tr.inputs['Normal']);mx=m.n('MixShader');mx.inputs[0].default_value=trans;m.l(m.b.outputs[0],mx.inputs[1]);m.l(tr.outputs[0],mx.inputs[2]);m.l(mx.outputs[0],o.inputs[0])
    return m.m
def mesh(name,v,f,mat=None,uv=None,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(map(float,x)) for x in v],[],[tuple(map(int,x)) for x in f]);
    if uv is not None:
        L=me.uv_layers.new();
        for lo in me.loops:L.data[lo.index].uv=tuple(map(float,uv[lo.vertex_index]))
    me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    if mat:me.materials.append(mat)
    if smooth:me.shade_smooth()
    return o
def grid(name,fn,nu,nv,mat):
    V=[];U=[]
    for j in range(nv+1):
        for i in range(nu+1):u,w=i/nu,j/nv;V.append(fn(u,w));U.append((u,w))
    F=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)];return mesh(name,V,F,mat,U)
def solidify(o,t=.012,sub=1):
    a=o.modifiers.new('s','SOLIDIFY');a.thickness=t;a.offset=0
    if sub:b=o.modifiers.new('b','SUBSURF');b.levels=sub;b.render_levels=sub
def tube(name,pts,r,mat,res=8):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=4;s=c.splines.new('NURBS');s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts):p.co=(*q,1)
    s.use_endpoint_u=True;s.order_u=4;c.resolution_u=res;o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);c.materials.append(mat);return o
def pillow(name,w,d,h,mat,loc,rot,seed=0,puff=1):
    rr=np.random.default_rng(seed);ph=rr.uniform(0,6,8);V=[];U=[];F=[];n=44
    for s in(1,-1):
        for j in range(n+1):
            for i in range(n+1):
                x,y=i/n*2-1,j/n*2-1;e=(1-abs(x)**2.6)*(1-abs(y)**2.6);z=max(0,e)**.42;pin=1-.09*(abs(x)**3*(1-y*y)*0+ (1-abs(y))*abs(x)**6+(1-abs(x))*abs(y)**6)
                r=math.hypot(x,y);wr=.035*math.sin(11*math.atan2(y,x)+ph[0]+2*r)*max(0,r-.45)*z**.3+.018*math.sin(x*7+ph[1]+3*math.sin(y*3+ph[2]))*z+.014*math.sin(y*9+ph[3]+x*4)*z
                V.append((x*w/2*pin,y*d/2*pin,s*(z*h/2*puff+wr*h*1.4)));U.append(((x+1)/2,(y+1)/2))
    for k in range(2):
        b=k*(n+1)**2
        for j in range(n):
            for i in range(n):q=(b+j*(n+1)+i,b+j*(n+1)+i+1,b+(j+1)*(n+1)+i+1,b+(j+1)*(n+1)+i);F.append(q if k==0 else q[::-1])
    o=mesh(name,V,F,mat,U);o.location=loc;o.rotation_euler=rot;m=o.modifiers.new('w','WELD');m.merge_threshold=.002;b=o.modifiers.new('b','SUBSURF');b.levels=b.render_levels=1;return o
