import bpy,numpy as np,math,sys
from mathutils import Vector,Euler,Matrix
from skimage.measure import marching_cubes
rng=np.random.default_rng(4)
class Sdf:
    def __init__(s,step=.022,x=2.5,y=(-2.3,1.9),z=(-2.7,2.3)):
        s.st=step;s.o=(-2*step,y[0],z[0])
        a=[np.arange(s.o[0],x,step,dtype='f4'),np.arange(*y,step,dtype='f4'),np.arange(*z,step,dtype='f4')]
        s.X,s.Y,s.Z=np.meshgrid(*a,indexing='ij');s.d=np.full(s.X.shape,9,'f4')
    def mix(s,q,k,cut):
        if cut: a,b=-s.d,q
        else: a,b=s.d,q
        h=np.maximum(k-np.abs(a-b),0)/k;m=np.minimum(a,b)-h*h*k*.25;s.d=-m if cut else m
    def e(s,c,r,k=.2,rot=(0,0,0),cut=0):
        if np.isscalar(r):r=(r,)*3
        P=[s.X-c[0],s.Y-c[1],s.Z-c[2]]
        if any(rot):
            M=np.array(Euler([math.radians(v) for v in rot]).to_matrix().transposed(),'f4');P=[M[i,0]*P[0]+M[i,1]*P[1]+M[i,2]*P[2] for i in range(3)]
        k0=np.sqrt(sum((p/q)**2 for p,q in zip(P,r)));k1=np.sqrt(sum((p/q/q)**2 for p,q in zip(P,r)))+1e-6
        s.mix(k0*(k0-1)/k1,k,cut);return s
    def c(s,pts,rs,k=.2,cut=0):
        if np.isscalar(rs):rs=[rs]*len(pts)
        q=None
        for a,b,r,t in zip(pts,pts[1:],rs,rs[1:]):
            a=np.array(a,'f4');v=np.array(b,'f4')-a;P=(s.X-a[0],s.Y-a[1],s.Z-a[2]);h=np.clip(sum(p*w for p,w in zip(P,v))/(v@v),0,1)
            d=np.sqrt(sum((p-h*w)**2 for p,w in zip(P,v)))-(r+(t-r)*h);q=d if q is None else np.minimum(q,d)
        s.mix(q,k,cut);return s
    def lid(s,c,r,open=.5,tilt=0,w=1.05,k=.12):
        s.e(c,r*1.22,k);s.e((c[0],c[1]-r*1.1,c[2]),(r*w,r*.9,r*open),.04,(0,tilt,0),1);s.e(c,r*1.03,.02,cut=1);return s
    def mesh(s):
        d=np.concatenate([s.d[:2:-1],s.d[2:]],0);f=-(s.d.shape[0]-3)*s.st
        d[:, :, 0]=1;d[:,-1,:]=1;d[0]=1;d[-1]=1
        v,fa,n,_=marching_cubes(d,0);v=v*s.st+np.array([f,s.o[1],s.o[2]]);return v,fa[:,::-1],n
def obj(v,f,mat,smooth=8,tint=None,yaw=True):
    m=bpy.data.meshes.new('m');m.from_pydata(v.tolist(),[],f.tolist()) if len(v)<500 else fast(m,v,f);m.update()
    m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool))
    t=np.ones((len(m.vertices),4),'f4')
    if tint is not None:t[:,:3]=tint(*np.asarray(v).T)
    a=m.attributes.new('tint','FLOAT_COLOR','POINT');a.data.foreach_set('color',t.ravel())
    o=bpy.data.objects.new('o',m);bpy.context.collection.objects.link(o);m.materials.append(mat)
    if smooth:
        q=o.modifiers.new('s','SMOOTH');q.iterations=smooth;q.factor=.5
    if yaw:o.parent=HEAD
    return o
def fast(m,v,f):
    m.vertices.add(len(v));m.vertices.foreach_set('co',np.asarray(v,'f4').ravel());m.loops.add(len(f)*3);m.loops.foreach_set('vertex_index',np.asarray(f,'i4').ravel())
    m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,len(f)*3,3,dtype='i4'));m.validate()
class N:
    def __init__(s,m):s.t=m.node_tree;s.n=s.t.nodes;s.l=s.t.links
    def __call__(s,ty,**k):
        n=s.n.new('ShaderNode'+ty)
        for a,b in k.items():
            if a[0]=='_':setattr(n,a[1:],b)
            else:
                q=n.inputs[int(a[1:])] if a[0]=='i' and a[1:].isdigit() else n.inputs[a.replace('_',' ')]
                if isinstance(b,bpy.types.NodeSocket):s.l.new(b,q)
                else:q.default_value=b
        return n
def mat():
    m=bpy.data.materials.new('x');m.use_nodes=True;n=N(m);return m,n,n.n['Principled BSDF']
def rgb(h,a=1):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return tuple(((x+.055)/1.055)**2.4 if x>.04 else x/12.92 for x in c)+(a,)
def ramp(n,f,cols,pos):
    r=n('ValToRGB');n.l.new(f,r.inputs[0]);e=r.color_ramp.elements
    while len(e)<len(cols):e.new(.5)
    for q,c,p in zip(e,cols,pos):q.position=p;q.color=c if len(c)==4 else (*c,1)
    return r.outputs[0]
def mixc(n,a,b,f,mode='MIX'):
    x=n('MixRGB',_blend_type=mode);
    for i,v in zip((0,1,2),(f,a,b)):
        if isinstance(v,bpy.types.NodeSocket):n.l.new(v,x.inputs[i])
        else:x.inputs[i].default_value=v
    return x.outputs[0]
def skin(c1,c2,dark,rough=.45,sss=.25,sr=(1,.35,.2),pore=34,scale=0,bump=.5,coat=.15,metal=0,spots=None):
    m,n,b=mat();co=n('TexCoord').outputs['Object']
    big=n('TexNoise',Vector=co,Scale=2.2,Detail=8,Roughness=.65).outputs[0];fine=n('TexNoise',Vector=co,Scale=16,Detail=8,Roughness=.7).outputs[0]
    c=ramp(n,big,[rgb(c2),rgb(c1),rgb(c1)],[.32,.55,1]);c=mixc(n,c,ramp(n,fine,[(.35,.35,.35),(1,1,1)],[.3,.62]),.55,'MULTIPLY')
    if spots:c=mixc(n,c,rgb(spots),ramp(n,n('TexNoise',Vector=co,Scale=6,Detail=4).outputs[0],[(0,0,0),(1,1,1)],[.6,.68]))
    ao=n('AmbientOcclusion',Distance=.22,_samples=8).outputs[1];c=mixc(n,rgb(dark),c,ramp(n,ao,[(0,0,0),(1,1,1)],[.25,.85]))
    c=mixc(n,c,n('Attribute',_attribute_name='tint').outputs[0],1,'MULTIPLY');n.l.new(c,b.inputs['Base Color'])
    vs=n('TexVoronoi',Vector=co,Scale=pore,_feature='DISTANCE_TO_EDGE').outputs[0]
    wr=n('TexNoise',Vector=n('Mapping',Vector=co,Scale=(5,5,14)).outputs[0],Scale=1.3,Detail=9,Roughness=.68,Distortion=1.1).outputs[0]
    h=n('Bump',Height=wr,Strength=min(1,bump*1.5),Distance=.2)
    h=n('Bump',Height=ramp(n,vs,[(0,0,0),(1,1,1)],[0,.22 if not scale else .12]),Strength=min(1,bump*(1 if not scale else 1.2)),Distance=.03 if not scale else .08,Normal=h.outputs[0])
    h=n('Bump',Height=fine,Strength=min(1,bump*1.4),Distance=.035,Normal=h.outputs[0]);n.l.new(h.outputs[0],b.inputs['Normal'])
    if scale:n.l.new(mixc(n,c,rgb(dark),ramp(n,vs,[(1,1,1),(0,0,0)],[0,.09])),b.inputs['Base Color'])
    n.l.new(ramp(n,fine,[(rough-.14,)*3,(rough+.2,)*3],[.35,.7]),b.inputs['Roughness'])
    b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=sr;b.inputs['Subsurface Scale'].default_value=.09
    b.inputs['Coat Weight'].default_value=coat*.6;b.inputs['Coat Roughness'].default_value=.35;b.inputs['Metallic'].default_value=metal;return m
def bone(c1='#d9cba4',c2='#7b5f38',rough=.4,st=9):
    m,n,b=mat();co=n('TexCoord').outputs['Object'];f=n('TexNoise',Vector=co,Scale=st,Detail=9,Roughness=.7).outputs[0]
    c=ramp(n,f,[rgb(c2),rgb(c1),rgb(c1)],[.33,.56,1]);ao=n('AmbientOcclusion',Distance=.25,_samples=8).outputs[1];c=mixc(n,rgb('#1c1008'),c,ramp(n,ao,[(0,0,0),(1,1,1)],[.2,.85]));n.l.new(c,b.inputs['Base Color'])
    n.l.new(n('Bump',Height=f,Strength=.5,Distance=.04).outputs[0],b.inputs['Normal']);b.inputs['Roughness'].default_value=rough;b.inputs['Subsurface Weight'].default_value=.15;b.inputs['Subsurface Scale'].default_value=.06;return m
def plain(c,rough=.4,metal=0,emit=0,coat=0):
    m,n,b=mat();b.inputs['Base Color'].default_value=rgb(c);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat
    if emit:b.inputs['Emission Color'].default_value=rgb(c);b.inputs['Emission Strength'].default_value=emit
    return m
def eye(c,r,iris,iris2,slit=0,sclera='#d8c9a0',glow=0,size=.55,pupil=.2,both=True,aim=.75):
    m,n,b=mat();g=n('SeparateXYZ',Vector=n('TexCoord').outputs['Object'])
    xx=n('Math',_operation='MULTIPLY',i0=g.outputs[0],i1=1.0);ln=lambda sx:n('VectorMath',_operation='LENGTH',i0=n('CombineXYZ',X=n('Math',_operation='MULTIPLY',i0=g.outputs[0],i1=sx).outputs[0],Z=n('Math',_operation='MULTIPLY',i0=g.outputs[2],i1=.62 if sx>1 else 1).outputs[0]).outputs[0]).outputs['Value']
    f=n('TexNoise',Vector=n('TexCoord').outputs['Object'],Scale=7,Detail=6,Distortion=.6).outputs[0];R=ln(1.0)
    ir=ramp(n,R,[rgb(iris2),rgb(iris),rgb(iris2),(0.01,.008,.004,1),rgb(sclera),rgb(sclera)],[0,size*.55,size*.9,size,size*1.12,1])
    ir=mixc(n,ir,ramp(n,f,[(.35,.25,.2),(1,1,1)],[.35,.6]),.7,'MULTIPLY');pu=ramp(n,ln(3.4 if slit else 1.0),[(0,0,0),(1,1,1)],[pupil,pupil*1.15]);c2=mixc(n,ir,pu,1,'MULTIPLY')
    n.l.new(c2,b.inputs['Base Color']);b.inputs['Roughness'].default_value=.25;b.inputs['Coat Weight'].default_value=1;b.inputs['Coat Roughness'].default_value=.02
    if glow:n.l.new(c2,b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=glow
    for s in((1,-1) if both else (1,)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1);o=bpy.context.object;bpy.ops.object.shade_smooth();o.data.materials.append(m);o.scale=(r,r,r)
        p=HEAD.matrix_world@Vector((s*c[0],c[1],c[2]));o.location=p;d=(Vector(CAM)-p).normalized();h=HEAD.matrix_world.to_3x3()@Vector((0,-1,0));d=(h*(1-aim)+d*aim).normalized()
        o.rotation_euler=Vector((0,-1,0)).rotation_difference(d).to_euler()
def tube(pts,rs,m,res=10,yaw=True,mirror=False):
    for s in((1,-1) if mirror else (1,)):
        cu=bpy.data.curves.new('t','CURVE');cu.dimensions='3D';cu.bevel_depth=1;cu.bevel_resolution=res;cu.use_fill_caps=True;sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1);sp.resolution_u=14
        for p,q,r in zip(sp.bezier_points,pts,rs):p.co=(s*q[0],q[1],q[2]);p.radius=r;p.handle_left_type=p.handle_right_type='AUTO'
        o=bpy.data.objects.new('t',cu);bpy.context.collection.objects.link(o);cu.materials.append(m)
        if yaw:o.parent=HEAD
def ball(c,r,m,yaw=True):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=1,location=c);o=bpy.context.object;bpy.ops.object.shade_smooth();o.scale=(r,)*3 if np.isscalar(r) else r;o.data.materials.append(m)
    if yaw:o.parent=HEAD
    return o
def fur(v,f,nr,count,length,mask,comb,cols,rad=.0035,lay=.75,jit=.25,rough=.35):
    """nr outward normals per vertex"""
    a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]];ar=np.linalg.norm(np.cross(b-a,c-a),axis=1);i=rng.choice(len(f),count,p=ar/ar.sum());u=np.sqrt(rng.random((count,1)));w=rng.random((count,1))
    p=a[i]*(1-u)+b[i]*u*(1-w)+c[i]*u*w;n=nr[f[i,0]];k=mask(*p.T)>rng.random(count);p,n=p[k],n[k];L=length(*p.T)*(.6+.6*rng.random(len(p)));cm=np.stack(comb(*p.T),1);cm=cm-n*(cm*n).sum(1,keepdims=True);cm/=np.linalg.norm(cm,axis=1,keepdims=True)+1e-6
    j=rng.normal(0,jit,p.shape);T=np.linspace(0,1,6)[None,:,None];q=p[:,None]+L[:,None,None]*(n[:,None]*(T*(1-lay*T*.6))*(1-lay*.5)+(cm+j)[:,None]*(T**1.4)*lay)+np.array([0,0,-.12])*L[:,None,None]*T**2
    h=bpy.data.hair_curves.new('h');h.add_curves([6]*len(p));h.attributes['position'].data.foreach_set('vector',q.astype('f4').ravel())
    r=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT');r.data.foreach_set('value',(np.tile(np.array([1,.95,.85,.7,.45,.08],'f4'),len(p))*rad).astype('f4'))
    m,nn,bs=mat();hi=nn('HairInfo');col=ramp(nn,hi.outputs['Random'],[rgb(x) for x in cols],np.linspace(0,1,len(cols)));hb=nn('BsdfHairPrincipled');nn.l.new(col,hb.inputs['Color']);hb.inputs['Roughness'].default_value=rough;nn.l.new(hb.outputs[0],nn.n['Material Output'].inputs[0])
    h.materials.append(m);o=bpy.data.objects.new('h',h);bpy.context.collection.objects.link(o);o.parent=HEAD;return o
def light(p,t,size,col,w):
    l=bpy.data.lights.new('l','AREA');l.size=size;l.energy=w;l.color=rgb(col)[:3];o=bpy.data.objects.new('l',l);bpy.context.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
CAM=(0,-9,.1)
def scene(yaw=0,pitch=0,roll=0,key=('#ffc894',520),rim=('#8fd0ff',620),rim2=('#ff7a30',300),focus=-.9,cam=(0,-9,.1),look=(0,0,-.1),lens=78,fstop=.75,bg='#241c18',fill=45):
    global HEAD,CAM
    bpy.ops.wm.read_factory_settings(use_empty=True);CAM=cam;HEAD=bpy.data.objects.new('H',None);bpy.context.collection.objects.link(HEAD);HEAD.rotation_euler=[math.radians(a) for a in(pitch,roll,yaw)];bpy.context.view_layer.update()
    c=bpy.data.cameras.new('c');c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36;c.dof.use_dof=True;c.dof.aperture_fstop=fstop/4;c.dof.focus_distance=abs(cam[1])+focus;o=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(o);o.location=cam;o.rotation_euler=(Vector(look)-Vector(cam)).to_track_quat('-Z','Y').to_euler();bpy.context.scene.camera=o
    light((-3.4,-4.2,3.6),(0,-.5,0),1.3,*key);light((3.6,2.4,2.4),(0,0,0),1.6,*rim);light((-3.6,2.2,-.2),(0,0,0),1.4,*rim2);light((2.5,-6,-1.5),(0,0,-.3),4,'#b9c8d8',fill)
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes.get('Background');
    if b:b.inputs[0].default_value=(.012,.016,.02,1)
    m,n,b=mat();co=n('TexCoord').outputs['Object'];br=n('TexBrick',Vector=n('Mapping',Vector=co,Scale=(.35,.35,.35)).outputs[0],Scale=1.6,Color1=rgb(bg),Color2=rgb('#15110f'),Mortar=(.004,.004,.004,1));ns=n('TexNoise',Vector=co,Scale=2,Detail=8);n.l.new(mixc(n,br.outputs[0],ns.outputs[0],.6,'MULTIPLY'),b.inputs['Base Color']);n.l.new(n('Bump',Height=ns.outputs[0],Strength=1,Distance=.3).outputs[0],b.inputs['Normal'])
    bpy.ops.mesh.primitive_plane_add(size=30,location=(0,6,0),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(m)
    l=bpy.data.lights.new('b','POINT');l.energy=420;l.color=rgb('#ff8a3c')[:3];l.shadow_soft_size=.4;o=bpy.data.objects.new('b',l);bpy.context.collection.objects.link(o);o.location=(2.6,4.6,1.8)
    fl=plain('#ff9a3a',emit=22)
    for x,z,r in((2.6,1.7,.13),(2.45,1.5,.08),(-3.2,.6,.09),(-2.5,2.4,.06)):ball((x,5,z),r,fl,yaw=False)
def render(path,w,h,spp):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=spp;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.02;s.cycles.max_bounces=8;s.cycles.sample_clamp_indirect=6;s.render.resolution_x=w;s.render.resolution_y=h
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.35;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88;s.render.filepath=path;bpy.ops.render.render(write_still=True)
