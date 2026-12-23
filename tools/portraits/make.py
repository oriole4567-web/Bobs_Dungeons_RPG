import sys;sys.path.insert(0,'tools/portraits')
from lib import *
import lib
def blend(a,b,t):t=np.clip(t,0,1)[:,None];return np.array(a)*(1-t)+np.array(b)*t
def row(m,xs,y,z,h,r,up=1,jx=.0,curve=None):
    for x in xs:
        yy=y(x);zz=z(x);l=h*(.75+.5*rng.random());t=rng.normal(0,.014)
        tube([(x,yy+.02,zz-up*.03),(x+t*.3,yy-.02,zz+up*l*.3),(x+t*.7,yy-.03,zz+up*l*.7),(x+t,yy-.02,zz+up*l*1.12)],[r,r*.95,r*.55,r*.04],m)
def grin(s,w,z0,lift,y,r=.07,k=.08):
    xs=np.linspace(0,w,8);p=[(x,y(x),z0+lift*(x/w)**2) for x in xs];s.c(p,[r]*6+[r*.8,r*.35],k,1);return lambda x:z0+lift*(abs(x)/w)**2
def bust(s,w=1.5,z=-2.3,neck=.6,y=.35):
    s.c([(0,y,-.6),(0,y+.1,z)],[neck,neck*1.2],.35);s.c([(0,y+.1,z-.15),(w,y+.15,z-.35)],[.62,.55],.4)
def tunic(w,z,nk,c='#4a3524'):
    s=Sdf(y=(-2,1.9));s.c([(0,.45,z+.12),(w,.5,z-.2)],[nk+.2,.62],.3);s.e((0,.35,z+.75),(nk+.1,nk+.15,.75),.2,cut=1);s.c([(0,-.15,z+.35),(0,-.4,z-.3)],[.1,.02],.1,1);v,f,n=s.mesh();obj(v,f,skin(c,'#21160e','#050302',.8,0,coat=0,bump=1.4))
def goblin():
    scene(yaw=-16,roll=4,bg='#2a2418')
    s=Sdf();s.e((0,.1,.35),(.88,.9,.82));s.e((0,-.25,-.35),(.62,.62,.6),.35);s.c([(0,-.55,-.9),(0,-.75,-.98)],[.2,.17],.2)
    s.c([(.1,-.75,.62),(.5,-.72,.58),(.82,-.35,.62)],[.15,.17,.1],.16);s.e((.55,-.48,-.12),(.3,.28,.2),.2)
    s.c([(0,-.75,.4),(0,-1.1,.12),(0,-1.5,-.14)],[.12,.17,.16],.14);s.e((.13,-1.28,-.1),(.12,.13,.09),.08);s.e((.07,-1.5,-.24),(.05,.07,.06),.04,cut=1)
    s.c([(.8,.1,.25),(1.4,.25,.5),(2.1,.35,.85)],[.24,.22,.04],.15);s.c([(.98,-.1,.27),(1.45,.02,.5),(1.95,.18,.76)],[.1,.14,.03],.1,1)
    s.lid((.36,-.64,.27),.22,.62,-14);z=grin(s,.56,-.5,.3,lambda x:-.83+.55*x*x,.1);bust(s,1.5,-2.2,.42)
    v,f,n=s.mesh();obj(v,f,skin('#7d9a3c','#4d6a26','#1c2a0c',spots='#5b4a20'),tint=lambda x,y,z:blend((1,1,1),(1.25,.72,.6),np.exp(-((np.abs(x)/.35)**2+((z+.14)/.25)**2+((y+1.5)/.35)**2))*1.2))
    eye((.36,-.64,.27),.22,'#f2b316','#b34a05',slit=1)
    b=bone('#d8c48a','#6b4a1c');xs=[x for x in np.linspace(-.46,.46,11)];row(b,xs,lambda x:-.83+.55*x*x,lambda x:z(x)+.09,.17,.042,-1);row(b,xs[::2],lambda x:-.83+.55*x*x,lambda x:z(x)-.11,.16,.045,1)
    tunic(1.5,-2.15,.5)
    fur(v,f,-n if FLIP else n,1500,lambda x,y,z:.28+0*x,lambda x,y,z:(z>.95)*(y>-.3)*1.,lambda x,y,z:(x*.5,0*x+1,0*x+.1),['#1a1208','#3a2a14'],.004,.7,.4)
def rat():
    scene(yaw=-32,pitch=4,roll=5,focus=-1.1,look=(-.15,0,-.15),bg='#1e2224')
    s=Sdf();s.e((0,.4,.1),(.78,.85,.72));s.c([(0,-.2,0),(0,-1.15,-.22),(0,-1.75,-.3)],[.58,.33,.17],.3);s.e((.2,-1.35,-.3),(.2,.3,.18),.15);s.c([(0,-.5,-.62),(0,-1.3,-.6)],[.24,.11],.14)
    s.e((.72,.55,.85),(.5,.1,.55),.1,(0,18,24));s.e((.74,.42,.87),(.4,.08,.45),.06,(0,18,24),1);s.e((0,-1.86,-.24),(.13,.1,.1),.05);s.e((.07,-1.95,-.26),(.035,.06,.03),.03,cut=1)
    s.lid((.43,-.5,.26),.17,.85,0,1.1,.1);s.c([(0,-1.8,-.5),(.2,-1.35,-.5),(.3,-.95,-.42)],[.05,.045,.02],.05,1);s.c([(0,.9,-.4),(0,1.2,-2.4)],[.95,1.3],.5);s.c([(0,.1,-1),(0,.2,-2.5)],[.6,.95],.4)
    v,f,n=s.mesh();N_=-n if FLIP else n
    obj(v,f,skin('#8a5d52','#5b3a36','#1c0f0d',sss=.4,coat=.3),tint=lambda x,y,z:blend((.5,.45,.42),(1.5,1.1,1.05),np.clip((np.exp(-((y+1.95)/.25)**2)+((z>.55)&(np.abs(x)>.35))),0,1)))
    eye((.43,-.5,.26),.17,'#3a0d05','#120402',size=.95,pupil=.55,sclera='#1a0805')
    ear=lambda x,y,z:np.clip(((np.abs(x)-.72*1)/.5)**2+((z-.87)/.5)**2,0,2)<1
    def mask(x,y,z):
        m=np.ones_like(x);m[(y<-1.78)]=.0;m[ear(x,y,z)&(z>.62)&(y<.62)]=.05;m[np.sqrt((np.abs(x)-.43)**2+(y+.5)**2+(z-.26)**2)<.24]=0;m[(np.abs(z+.5)<.06)&(y<-.9)&(y>-1.82)]=.2;return m
    fur(v,f,N_,230000,lambda x,y,z:np.clip(.07+(y+1.8)*.085,.05,.30),mask,lambda x,y,z:(x*.25,0*x+1,-.25+0*x),['#1d1510','#4a3626','#6b5138','#8d7558','#2c2018'],.0028,.8,.16)
    w=plain('#d8cdb8',.3)
    for i in range(26):
        a=rng.uniform(-.5,.45);l=rng.uniform(.8,1.5);sg=1 if i%2 else -1;y0=-1.5+rng.uniform(-.15,.15);z0=-.27+a*.14;tube([(sg*.2,y0,z0),(sg*(.2+l*.5),y0+.05*l,z0+a*l*.45),(sg*(.2+l),y0+.35*l,z0+a*l*.7-.12)],[.006,.004,.001],w,2)
    t=bone('#d9a648','#8a4e12',.25)
    for x in(-.055,.055):tube([(x,-1.82,-.42),(x,-1.9,-.6),(x*.9,-1.82,-.82)],[.055,.052,.025],t);tube([(x,-1.62,-.6),(x,-1.74,-.55),(x,-1.78,-.44)],[.045,.04,.02],t)
def slime():
    scene(look=(0,0,-.35),cam=(0,-9,1.6),focus=-.8,key=('#ffd9b0',700),rim=('#d8fff2',2200),rim2=('#7dffd0',500),fill=90)
    s=Sdf(z=(-2.2,2.3),y=(-2.2,2.1));s.e((0,0,-.75),(1.5,1.45,1.6),.3);s.e((1.2,-.5,-1.35),(.7,.7,.45),.5);s.e((.35,-1.2,-1.45),(.75,.6,.35),.4);s.c([(.9,-.95,-.6),(1.02,-1.1,-1.2)],[.1,.13],.2);s.d=np.maximum(s.d,-(s.Z+1.62))
    v,f,n=s.mesh();v[:,0]+=.12*np.sin(v[:,2]*1.7+.6);v[:,2]+=(v[:,2]+1.62)*.1*np.sin(v[:,0]*1.9)
    m,q,b=mat();b.inputs['Base Color'].default_value=(.93,1,.97,1);b.inputs['Transmission Weight'].default_value=1;b.inputs['IOR'].default_value=1.36;b.inputs['Roughness'].default_value=.03;b.inputs['Coat Weight'].default_value=1
    q.l.new(q('Bump',Height=q('TexNoise',Vector=q('TexCoord').outputs['Object'],Scale=2.6,Detail=2).outputs[0],Strength=.12,Distance=.25).outputs[0],b.inputs['Normal'])
    va=q('VolumeAbsorption',Color=rgb('#55d8b4'),Density=.34);vs=q('VolumeScatter',Color=rgb('#7df0cf'),Density=.16);ad=q('AddShader');q.l.new(va.outputs[0],ad.inputs[0]);q.l.new(vs.outputs[0],ad.inputs[1]);q.l.new(ad.outputs[0],q.n['Material Output'].inputs['Volume']);obj(v,f,m,12)
    skull(.6,(.1,-.5,-.65),18,-14)
    b2=bone();tube([(-.95,-.2,-1.2),(-.5,-.5,-.9),(-.1,-.75,-1.15)],[.1,.06,.1],b2);tube([(.6,.1,-1.3),(.9,-.2,-.8)],[.07,.07],b2);gl=plain('#eafff6',.05)
    g,_,bb=mat();bb.inputs['Transmission Weight'].default_value=1;bb.inputs['IOR'].default_value=.75;bb.inputs['Roughness'].default_value=0
    for i in range(70):
        p=rng.uniform((-1.1,-1.0,-1.4),(1.1,.8,.5))
        if (p[0]/1.3)**2+(p[1]/1.2)**2+((p[2]+.75)/1.4)**2<1:ball(p,rng.uniform(.015,.08),g)
    for p in((-.75,-.8,-1.35),(.75,-.8,-1.2),(.45,-.9,-1.4)):
        bpy.ops.mesh.primitive_cylinder_add(radius=.16,depth=.035,vertices=48,location=p,rotation=rng.uniform(0,2,3));bpy.context.object.data.materials.append(plain('#f0b840',.22,1))
    m,q,b=mat();co=q('TexCoord').outputs['Object'];ns=q('TexNoise',Vector=co,Scale=1.6,Detail=10,Roughness=.7).outputs[0];vo=q('TexVoronoi',Vector=co,Scale=.75,_feature='DISTANCE_TO_EDGE').outputs[0];e=ramp(q,vo,[(0,0,0),(1,1,1)],[0,.06]);q.l.new(mixc(q,mixc(q,rgb('#16130f'),rgb('#5a5044'),ns),e,.85,'MULTIPLY'),b.inputs['Base Color']);q.l.new(ramp(q,ns,[(.08,)*3,(.6,)*3],[.42,.6]),b.inputs['Roughness']);h=q('Bump',Height=e,Strength=.8,Distance=.1);q.l.new(q('Bump',Height=ns,Strength=.6,Distance=.12,Normal=h.outputs[0]).outputs[0],b.inputs['Normal'])
    bpy.ops.mesh.primitive_plane_add(size=24,location=(0,0,-1.6));bpy.context.object.data.materials.append(m)
def skull_sdf(st=.022):
    s=Sdf(st);s.e((0,.25,.5),(.95,1.15,.95));s.e((0,-.4,.05),(.66,.55,.6),.3);s.c([(.1,-.82,.5),(.5,-.8,.55),(.83,-.42,.42)],[.1,.12,.09],.14);s.c([(.42,-.72,-.18),(.74,-.42,-.1),(.82,.15,-.02)],[.15,.12,.07],.12)
    s.e((0,-.6,-.42),(.46,.42,.28),.2);s.e((.38,-.86,.17),(.27,.42,.25),.1,(0,12,0),1);s.e((.4,-.5,.15),(.2,.3,.18),.1,cut=1);s.e((.075,-1.05,-.14),(.085,.35,.2),.05,(0,-14,0),1);s.e((.86,-.02,.35),(.2,.42,.35),.2,cut=1);s.e((.72,-.25,-.45),(.2,.5,.26),.12,cut=1)
    j=Sdf(st);j.c([(0,-.86,-1.1),(.3,-.78,-1.08),(.62,-.2,-.92),(.78,.12,-.5),(.8,.14,.02)],[.17,.17,.16,.16,.09],.1);j.e((0,-.95,-1.2),(.2,.12,.13),.12);return s,j
def skull(sc=1,loc=(0,0,0),yaw=0,pitch=0,mt=None):
    s,j=skull_sdf(.022 if sc==1 else .035);mt=mt or bone('#dccfae','#7c6240',.5,6);P=bpy.data.objects.new('p',None);bpy.context.collection.objects.link(P);P.scale=(sc,)*3;P.location=loc;P.rotation_euler=(math.radians(pitch),0,math.radians(yaw));P.parent=lib.HEAD;old=lib.HEAD;lib.HEAD=P
    for q in(s,j):v,f,n=q.mesh();obj(v,f,mt,5)
    t=bone('#e0d2a0','#8a6a34',.3)
    for i in range(-5,6):
        x=i*.078;y=-.99+.9*x*x;l=.17 if abs(i)!=3 else .22
        tube([(x,y+.05,-.56),(x,y,-.66),(x,y+.01,-.6-l*.8)],[.038,.043,.03],t);tube([(x,y+.07,-1.0),(x,y+.05,-.95),(x,y+.05,-.87)],[.036,.04,.028],t)
    lib.HEAD=old
def skeleton():
    scene(yaw=-20,pitch=-3,roll=-5,look=(0,0,-.35),bg='#1d2226');skull()
    em=plain('#ff6a1e',emit=14)
    for x in(-.36,.36):
        ball((x,-.42,.14),.06,em);l=bpy.data.lights.new('e','POINT');l.energy=2;l.color=(1,.28,.05);l.shadow_soft_size=.05;o=bpy.data.objects.new('e',l);bpy.context.collection.objects.link(o);o.location=(x,-.55,.14);o.parent=HEAD_()
    b=bone('#c9b98f','#5e4525',.5)
    for i in range(6):z=-.75-i*.33;ball((0,.35+.03*i,z),(.25,.24,.13),b);tube([(0,.45+.03*i,z),(.22,.5,z+.02),(.36,.5,z-.06)],[.08,.06,.02],b,mirror=True)
    tube([(.15,-.1,-2.05),(.8,-.2,-1.9),(1.6,.2,-1.85)],[.1,.08,.13],b,mirror=True)
    for i in range(3):tube([(0.1,-.15,-2.3-.25*i),(.9,-.35,-2.15-.25*i),(1.35,.4,-2.2-.25*i)],[.06,.08,.07],b,mirror=True)
    r=skin('#4a3a2c','#2a1f18','#0a0705',.9,0,coat=0,bump=1);s=Sdf();s.c([(1.3,.2,-1.95),(2.2,.35,-2.3)],[.45,.5],.2);s.c([(0,.85,-1.5),(1.4,.6,-1.75)],[.3,.35],.2);v,f,n=s.mesh();obj(v,f,r)
HEAD_=lambda:lib.HEAD
def spider():
    scene(yaw=-14,pitch=6,look=(0,0,-.25),focus=-1.1,bg='#20241f',key=('#ffdcb0',700),rim=('#9fd8ff',900))
    s=Sdf();s.e((0,.4,.1),(.95,1.1,.78));s.e((0,-.45,.2),(.62,.5,.52),.25);s.c([(.27,-.8,-.1),(.33,-1.05,-.45),(.3,-1.0,-.95)],[.28,.31,.2],.07);s.e((0,1.6,.7),(1.4,1.1,1.2),.2)
    s.c([(.62,-.6,-.2),(.95,-1.15,.0),(.95,-1.5,-.5),(.8,-1.55,-1.1)],[.14,.15,.14,.16],.08)
    v,f,n=s.mesh();obj(v,f,skin('#3d2c20','#1c130e','#060403',.4,.05,coat=.4))
    for c,r in(((.2,-.97,.28),.175),((.5,-.8,.36),.115),((.17,-.83,.6),.085),((.42,-.62,.62),.1)):
        eye(c,r,'#1a0a06','#050202',size=.98,pupil=.7,sclera='#100606')
    bk=plain('#120a08',.12,coat=1);tube([(.3,-1.05,-1.05),(.3,-1.2,-1.35),(.16,-1.12,-1.75)],[.12,.085,.012],bk,mirror=True)
    def mask(x,y,z):
        m=np.ones_like(x)*.95
        for c,r in(((.2,-.97,.28),.2),((.5,-.8,.36),.14),((.17,-.83,.6),.11),((.42,-.62,.62),.125)):m[np.sqrt((np.abs(x)-c[0])**2+(y-c[1])**2+(z-c[2])**2)<r]=0
        return m
    N_=-n if FLIP else n;fur(v,f,N_,120000,lambda x,y,z:np.clip(.13+.08*(y+1),.09,.28),mask,lambda x,y,z:(x*.4,.6+0*x,-.4+0*x),['#1a110b','#4b3320','#8a6238','#c49a5e'],.0032,.55,.3)
    for i,(pts,rs) in enumerate([([(.7,.1,-.1),(1.5,-.5,1.25),(2.1,-1.1,.2),(2.3,-1.4,-2.4)],[.2,.17,.13,.07]),([(.8,.4,-.1),(1.9,.2,1.7),(2.7,0,.4),(3,0,-2.5)],[.2,.17,.13,.07]),([(.55,-.1,-.3),(1.25,-1.0,.35),(1.5,-1.75,-.8),(1.35,-2,-2.6)],[.19,.16,.12,.07])]):
        q=Sdf(.03,3.3,(-2.3,1.2),(-2.7,2.3));P=[Vector(a) for a in pts];q.c(pts,rs,.05)
        for a,r in zip(pts[1:-1],rs[1:-1]):q.e(a,r*1.25,.08)
        v,f,n=q.mesh();obj(v,f,skin('#3d2c20','#140d09','#060403',.4,.05,coat=.4));fur(v,f,-n if FLIP else n,26000,lambda x,y,z:.17+0*x,lambda x,y,z:1+0*x,lambda x,y,z:(.2*x,0*x,-1+0*x),['#1a110b','#5b4026','#a87c48'],.0036,.4,.35)
def orc():
    scene(yaw=18,pitch=-2,bg='#2a1c16',key=('#ffbe86',620))
    s=Sdf();s.e((0,.15,.3),(.88,.95,.85));s.e((0,-.3,-.5),(.78,.65,.58),.3);s.c([(0,-.72,-.98),(.35,-.6,-.95)],[.2,.18],.2);s.c([(0,-.78,.5),(.5,-.75,.5),(.85,-.3,.55)],[.19,.2,.12],.14);s.e((.6,-.48,-.08),(.3,.28,.2),.2)
    s.c([(0,-.75,.3),(0,-.98,-.02)],[.13,.17],.12);s.e((.19,-.92,-.07),(.15,.16,.12),.08);s.e((.12,-1.08,-.13),(.055,.08,.045),.04,cut=1);s.c([(.85,.1,.2),(1.15,.25,.4),(1.38,.35,.52)],[.2,.17,.04],.12);s.c([(.95,-.05,.22),(1.2,.1,.4)],[.08,.05],.06,1)
    s.lid((.37,-.66,.2),.17,.5,-16);z=grin(s,.55,-.5,-.12,lambda x:-.95+.6*x*x,.06);s.c([(0,-.98,-.64),(.4,-.86,-.68)],[.1,.07],.1);bust(s,1.8,-2.0,.82)
    v,f,n=s.mesh();obj(v,f,skin('#6f7d55','#46553a','#171c10',spots='#54603c',coat=.3),tint=lambda x,y,z:blend((1,1,1),(1.7,.6,.5),np.exp(-((x-.33-(z-.1)*.25)/.028)**2)*(z>-.35)*(z<.95)*(y<0)))
    eye((.37,-.66,.2),.17,'#c8401a','#5a1005',sclera='#c9a878',pupil=.18);b=bone('#e0cf9c','#80602c',.3)
    tube([(.36,-.8,-.72),(.45,-.98,-.5),(.45,-.95,-.14)],[.105,.085,.012],b,mirror=True);row(b,[-.2,-.07,.07,.2],lambda x:-.93+.6*x*x,lambda x:-.6,.12,.05,1);tube([(.16,-.98,-.12),(.1,-1.16,-.2),(0,-1.2,-.26)],[.026]*3,plain('#c9ccd0',.2,1),mirror=True)
    N_=-n if FLIP else n;fur(v,f,N_,30000,lambda x,y,z:.75+0*x,lambda x,y,z:((z>.75)&(np.abs(x)<.3)&(y>-.45))*1.,lambda x,y,z:(x*.3,1+0*x,.15+0*x),['#0c0806','#241610','#3a2418'],.004,.75,.1)
    r=skin('#5a3a24','#2f1d12','#080503',.55,0,coat=.2,bump=1);s=Sdf(y=(-2,1.9));s.c([(1.2,.3,-1.95),(2.1,.4,-2.2)],[.6,.62],.2);v,f,n=s.mesh();obj(v,f,r)
    for i in range(5):a=i/4;tube([(1.05+.95*a,-.05,-1.5-.12*a),(1.08+1.0*a,-.3,-1.25-.1*a)],[.1,.008],plain('#8d9096',.3,1),mirror=True)
def imp():
    scene(yaw=-18,roll=-6,rim=('#ff8a50',800),rim2=('#ff3c10',700),bg='#2c130c')
    s=Sdf();s.e((0,.1,.35),(.8,.85,.8));s.e((0,-.3,-.3),(.55,.55,.55),.3);s.c([(0,-.55,-.82),(0,-.85,-1.1)],[.2,.07],.16);s.c([(.08,-.78,.45),(.45,-.75,.68),(.75,-.35,.85)],[.12,.15,.07],.12);s.e((.5,-.45,-.05),(.26,.26,.16),.16)
    s.c([(0,-.75,.25),(0,-1.02,-.08)],[.09,.13],.1);s.e((.1,-.98,-.1),(.09,.1,.07),.06);s.c([(.72,.1,.2),(1.2,.3,.35),(1.75,.5,.75)],[.2,.17,.03],.12);s.c([(.85,-.05,.22),(1.2,.12,.36),(1.6,.32,.62)],[.08,.1,.02],.07,1)
    s.lid((.34,-.62,.22),.2,.58,-24);z=grin(s,.56,-.5,.36,lambda x:-.83+.6*x*x,.085);bust(s,1.2,-2.2,.34)
    v,f,n=s.mesh();obj(v,f,skin('#a82c18','#5e120c','#1c0303',.35,.35,coat=.5),tint=lambda x,y,z:blend((1,1,1),(.3,.25,.3),(z-.7)*1.4))
    eye((.34,-.62,.22),.2,'#ffd030','#ff5a08',slit=1,sclera='#f0a020',glow=1.1);b=bone('#e3d4a4','#8a6a34');xs=np.linspace(-.48,.48,13);row(b,xs,lambda x:-.81+.6*x*x,lambda x:z(x)+.08,.15,.034,-1);row(b,xs[::2],lambda x:-.8+.6*x*x,lambda x:z(x)-.09,.13,.036,1)
    h=bone('#4a3b34','#120c0a',.35,14);P=[(.4,-.25,.95),(.62,-.4,1.35),(.95,-.2,1.75),(1.0,.2,2.05)];tube(P,[.2,.16,.1,.01],h,mirror=True)
    for i in range(9):
        t=i/9;k=min(int(t*3),2);u=t*3-k;p=[P[k][j]*(1-u)+P[k+1][j]*u for j in range(3)];p[0]+=(.06 if k==1 else .0)
    s=Sdf(.03,3.2,(0,1.9));s.e((1.9,1.2,.2),(1.0,.05,1.5),.1,(0,25,-15));s.c([(.6,.9,-1.6),(1.5,1.0,.9),(2.2,1.1,1.8)],[.12,.1,.04],.08);s.c([(1.5,1.0,.9),(2.8,1.1,.2)],[.09,.03],.08);v,f,n=s.mesh();obj(v,f,skin('#7a1a10','#3a0906','#100202',.5,.5))
def wraith():
    scene(yaw=-10,look=(0,0,-.2),key=('#bcd4ff',420),rim=('#7fb4ff',1100),rim2=('#8a5cff',500),bg='#151a26',fill=20)
    s=Sdf(y=(-2.2,2.0));s.e((0,.25,.3),(1.15,1.25,1.4),.3);s.c([(0,.7,1.3),(0,1.2,1.75)],[.45,.15],.5);s.c([(0,.4,-1.2),(1.5,.5,-2.5)],[.95,1.0],.6);s.e((0,-.75,.0),(.74,1.15,1.02),.12,cut=1);s.e((0,-.2,-.1),(.8,.75,.95),.12,cut=1);s.c([(0,-.9,-1.1),(0,-.8,-1.9)],[.3,.05],.2,1)
    ang=np.arctan2(s.X,s.Z+.4);s.d+=.035*np.sin(ang*17+3*s.Y+1.5*np.sin(s.Z*3))*np.clip(1.2-s.Z*.4,0,2)*.8+.03*np.sin(s.X*9+s.Z*1.2)*(s.Z<-.9)
    v,f,n=s.mesh();v[:,0]+=.05*np.sin(v[:,2]*2.3);m,q,b=mat();co=q('TexCoord').outputs['Object'];w=q('TexNoise',Vector=co,Scale=90,Detail=3).outputs[0];g=q('TexNoise',Vector=co,Scale=3,Detail=9,Roughness=.7).outputs[0];q.l.new(ramp(q,g,[rgb('#0c0d14'),rgb('#2c2a3c'),rgb('#3c3a4c')],[.3,.55,.8]),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.95;b.inputs['Sheen Weight'].default_value=.5
    h=q('Bump',Height=g,Strength=.7,Distance=.12);q.l.new(q('Bump',Height=w,Strength=.5,Distance=.012,Normal=h.outputs[0]).outputs[0],b.inputs['Normal']);obj(v,f,m,4)
    skull(.72,(0,-.02,-.05),0,2,bone('#6f7686','#20242f',.6,6));em=plain('#8fd8ff',emit=26)
    for x in(-.27,.27):
        ball((x,-.36,.07),.045,em);l=bpy.data.lights.new('e','POINT');l.energy=3;l.color=(.2,.6,1);l.shadow_soft_size=.04;o=bpy.data.objects.new('e',l);bpy.context.collection.objects.link(o);o.location=(x,-.55,.08);o.parent=HEAD_()
def ogre():
    scene(yaw=-14,pitch=-4,look=(0,0,-.2),bg='#2a2018')
    s=Sdf();s.e((0,.2,.35),(.85,.95,.9));s.e((0,-.2,-.5),(1.0,.8,.65),.35);s.e((.62,-.35,-.45),(.42,.42,.42),.25);s.c([(0,-.85,.45),(.45,-.78,.46),(.78,-.35,.45)],[.16,.17,.12],.14)
    s.e((0,-.98,.02),(.25,.3,.24),.14);s.e((.22,-.9,-.04),(.16,.18,.14),.08);s.e((.13,-1.14,-.12),(.07,.1,.05),.04,cut=1);s.e((.95,.15,.15),(.13,.22,.3),.1,(0,15,20));s.e((1.02,.02,.15),(.07,.12,.18),.06,cut=1)
    s.lid((.34,-.74,.23),.13,.55,-8);z=grin(s,.62,-.55,-.16,lambda x:-1.0+.5*x*x,.06);s.c([(0,-1.04,-.7),(.5,-.88,-.78)],[.14,.1],.12);s.e((0,-.6,-1.15),(.75,.55,.35),.25);bust(s,1.9,-2.0,.95)
    for c,r in(((.5,-.92,-.25),.07),((-.0,-.82,.75),.06),((.3,-.68,.95),.05),((.75,-.65,-.75),.08),((.12,-1.27,.1),.05)):s.e(c,r,.05)
    v,f,n=s.mesh();obj(v,f,skin('#b98a68','#8a5c48','#2c140e',sss=.35,spots='#9c5a48',coat=.35),tint=lambda x,y,z:blend((1,1,1),(1.3,.75,.7),np.exp(-((z-.0)/.25)**2-((y+1.1)/.35)**2)))
    eye((.34,-.74,.23),.13,'#7a9a50','#2a3a14',sclera='#d8c08c',pupil=.2);b=bone('#c9ac62','#6b4518',.35);tube([(.3,-.92,-.78),(.34,-1.08,-.58),(.31,-1.06,-.33)],[.1,.085,.03],b,mirror=True);row(b,[-.12,.05],lambda x:-1.0,lambda x:-.64,.15,.075,1)
    N_=-n if FLIP else n;fur(v,f,N_,26000,lambda x,y,z:.42+0*x,lambda x,y,z:((z<-.95)&(z>-1.5)&(y<-.45)&(np.abs(x)<.75))*.9,lambda x,y,z:(x*.2,-.2+0*x,-1+0*x),['#1a0f08','#4a2a16','#6b4022'],.0042,.6,.3);fur(v,f,N_,2600,lambda x,y,z:.35+0*x,lambda x,y,z:((z>.95))*1.,lambda x,y,z:(x,y,.3+0*x),['#1a0f08','#4a2a16'],.004,.6,.4)
    fur(v,f,N_,9000,lambda x,y,z:.12+0*x,lambda x,y,z:((np.abs(z-.5)<.09)&(np.abs(x)>.12)&(np.abs(x)<.62)&(y<-.6))*1.,lambda x,y,z:(np.sign(x),0*x,.4+0*x),['#1a0f08','#3a2212'],.004,.6,.3)
def wyrm():
    scene(yaw=-36,pitch=3,roll=3,look=(-.1,0,-.05),focus=-1.2,lens=72,key=('#ffc080',700),rim=('#ff9a50',900),rim2=('#ff5a20',500),bg='#2a1610')
    s=Sdf(z=(-2.7,2.2));s.e((0,.45,.3),(.75,.95,.62));s.c([(0,-.1,.12),(0,-1.1,-.05),(0,-1.75,-.12)],[.58,.4,.3],.3);s.e((.2,-1.8,.08),(.16,.2,.14),.12);s.e((.2,-2.0,.12),(.06,.12,.05),.05,cut=1)
    s.c([(0,.2,-.6),(0,-1.0,-.78),(0,-1.6,-.72)],[.42,.26,.17],.1);s.c([(0,-2.1,-.42),(.28,-1.6,-.46),(.42,-.9,-.42),(.55,-.2,-.25)],[.11,.12,.11,.03],.06,1);s.c([(.25,-1.0,.42),(.5,-.5,.62),(.68,.2,.72)],[.1,.16,.1],.12);s.lid((.5,-.45,.33),.19,.62,-20,1.1,.1)
    s.c([(0,.9,-.2),(0,1.1,-1.3),(0,.6,-2.7)],[.7,.75,.85],.4);s.c([(.6,.4,-.25),(.95,.9,-.35)],[.25,.06],.15)
    v,f,n=s.mesh();obj(v,f,skin('#a03a20','#5a1a12','#160504',.35,.05,pore=11,scale=1,bump=.8,coat=.35),tint=lambda x,y,z:blend((1,1,1),(1.5,1.9,1.5),np.clip((-z-.6)*1.6,0,1)*(y<.6)))
    eye((.5,-.45,.33),.19,'#ffc01a','#e04a04',slit=1,sclera='#b06010',size=.9,glow=.7,aim=.55);h=bone('#54423a','#16100d',.35,14);tube([(.42,.45,.8),(.6,1.0,1.25),(.72,1.35,1.85),(.6,1.3,2.35)],[.2,.16,.09,.01],h,mirror=True);tube([(.7,.5,.4),(1.05,.95,.6),(1.25,1.3,.95)],[.13,.09,.01],h,mirror=True)
    for i in range(6):tube([(0,-.55+i*.28,.62+.06*min(i,3)),(0,-.45+i*.3,.85+.1*min(i,3)),(0,-.25+i*.32,.95+.14*min(i,3))],[.08,.05,.006],h)
    b=bone('#e6d7a8','#8a6a30',.28)
    for i in range(9):
        y=-1.95+i*.17;x=.17+.028*i;l=(.28 if i in(1,4) else .17);tube([(x,y,-.34),(x+.02,y-.03,-.34-l*.5),(x,y+.02,-.34-l)],[.05,.04,.005],b,mirror=True)
        if i%1==0 and i<8:tube([(x-.05,y+.2,-.62),(x-.03,y+.17,-.52),(x-.04,y+.2,-.42)],[.045,.035,.005],b,mirror=True)
    em=bpy.data.lights.new('e','POINT');em.energy=16;em.color=(1,.3,.05);o=bpy.data.objects.new('e',em);bpy.context.collection.objects.link(o);o.location=(0,-.9,-.45);o.parent=HEAD_()
FLIP=True
if __name__=='__main__':
    q=sys.argv[1];names=sys.argv[2:] or ['rat','goblin','slime','skeleton','spider','orc','imp','wraith','ogre','wyrm']
    import time
    for nm in names:
        t=time.time();globals()[nm]()
        render(f'tools/portraits/{q}_{nm}.jpg',*((384,512,40) if q=='p' else (1080,1440,24)));print('DONE',nm,round(time.time()-t),flush=True)
