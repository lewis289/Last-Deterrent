"""10 s intro. python intro.py <shot> <outdir> [every_nth_frame] [start]   240 frames at 24 fps."""
import sys,os,math,random; sys.dont_write_bytecode=True; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,kit,land,sea,air
import super as sup
from mathutils import Vector,Euler,Matrix
FPS=24; R=math.radians
SHOTS=[('orbit',26),('land',36),('sea',34),('air',28),('poseidon',12),('hwasong',20),('railgun',14),('ironbeam',14),('hurricane',14),('title',42)]
dyn=[]
def node_mat(name,build):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name)
    if m.node_tree is None: m.use_nodes=True
    t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); build(t,o); return m
def N(t,k,**v):
    n=t.nodes.new(k)
    for a,b in v.items():
        if a.startswith('i_'): n.inputs[int(a[2:]) if a[2:].isdigit() else a[2:].replace('_',' ')].default_value=b
        else: setattr(n,a,b)
    return n
def soft(name,col,strength,alpha=.8,p=1.6,noisy=True):
    """soft-edged puff: lit when strength is 0, else emissive"""
    def b(t,o):
        lw=N(t,'ShaderNodeLayerWeight',i_0=.5); iv=N(t,'ShaderNodeMath',operation='SUBTRACT'); iv.inputs[0].default_value=1; t.links.new(lw.outputs['Facing'],iv.inputs[1])
        pw=N(t,'ShaderNodeMath',operation='POWER'); pw.inputs[1].default_value=p; t.links.new(iv.outputs[0],pw.inputs[0]); mu=N(t,'ShaderNodeMath',operation='MULTIPLY'); mu.inputs[1].default_value=alpha; t.links.new(pw.outputs[0],mu.inputs[0]); out=mu
        if noisy:
            ns=N(t,'ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=2.2; ns.inputs['Detail'].default_value=3; tc=N(t,'ShaderNodeTexCoord'); t.links.new(tc.outputs['Object'],ns.inputs['Vector']); m2=N(t,'ShaderNodeMath',operation='MULTIPLY'); t.links.new(mu.outputs[0],m2.inputs[0]); mr=N(t,'ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.6; t.links.new(ns.outputs[0],mr.inputs[0]); t.links.new(mr.outputs[0],m2.inputs[1]); out=m2
        tr=N(t,'ShaderNodeBsdfTransparent'); c=(*kit.lin(col),1)
        s=N(t,'ShaderNodeEmission',i_0=c,i_1=strength) if strength else N(t,'ShaderNodeBsdfDiffuse',i_0=c)
        mx=N(t,'ShaderNodeMixShader'); t.links.new(out.outputs[0],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(s.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0])
    return node_mat(name,b)
def emit(name,col,s): return node_mat(name,lambda t,o:t.links.new(N(t,'ShaderNodeEmission',i_0=(*kit.lin(col),1),i_1=s).outputs[0],o.inputs[0]))
def world(top,hor,strength=1,stars=False):
    w=bpy.data.worlds.new('W'); bpy.context.scene.world=w; w.use_nodes=True; t=w.node_tree; t.nodes.clear(); o=N(t,'ShaderNodeOutputWorld'); bg=N(t,'ShaderNodeBackground',i_1=strength); tc=N(t,'ShaderNodeTexCoord'); sx=N(t,'ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Generated'],sx.inputs[0])
    cr=N(t,'ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=0; e[0].color=(*kit.lin(hor),1); e[1].position=.55; e[1].color=(*kit.lin(top),1); t.links.new(sx.outputs[2],cr.inputs[0]); src=cr.outputs[0]
    if stars:
        v=N(t,'ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=170; t.links.new(tc.outputs['Generated'],v.inputs['Vector']); lt=N(t,'ShaderNodeMath',operation='LESS_THAN'); lt.inputs[1].default_value=.07; t.links.new(v.outputs['Distance'],lt.inputs[0]); src=lt.outputs[0]
    t.links.new(src,bg.inputs[0]); t.links.new(bg.outputs[0],o.inputs[0])
def light(kind,loc,e,col='#FFFFFF',rot=None,size=1,ang=.02):
    l=bpy.data.lights.new('L',kind); l.energy=e; l.color=kit.lin(col); o=bpy.data.objects.new('L',l); bpy.context.scene.collection.objects.link(o); o.location=loc
    if kind=='SUN': l.angle=ang
    elif kind=='AREA': l.size=size
    else: l.shadow_soft_size=size
    if rot: o.rotation_euler=[R(a) for a in rot]
    return o
def aim(o,to): o.rotation_euler=(Vector(to)-o.location).to_track_quat('-Z' if o.type!='EMPTY' else 'Y','Y').to_euler()
def ground(col1,col2,hor,far=(60,420),kind='sand',size=3000,seed=1):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=140,y_subdivisions=140,size=size if kind=='water' else 700); g=bpy.context.object
    if kind=='sand':
        from mathutils import noise
        for v in g.data.vertices:
            d=max(0,(Vector((v.co.x,v.co.y)).length-55)/80); v.co.z=noise.noise(Vector((v.co.x*.03,v.co.y*.03,seed)))*min(6,d*7)+min(16,d*d*1.4)*max(0,noise.noise(Vector((v.co.x*.013,v.co.y*.013,seed+9)))+.25)
        g.data.shade_smooth()
        bpy.ops.mesh.primitive_plane_add(size=6000,location=(0,0,-6)); g2=bpy.context.object
    def b(t,o):
        tc=N(t,'ShaderNodeTexCoord'); ns=N(t,'ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=.35 if kind=='sand' else .11; ns.inputs['Detail'].default_value=3; t.links.new(tc.outputs['Object'],ns.inputs['Vector'])
        cr=N(t,'ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.35; cr.color_ramp.elements[1].position=.65; cr.color_ramp.elements[0].color=(*kit.lin(col1),1); cr.color_ramp.elements[1].color=(*kit.lin(col2),1); t.links.new(ns.outputs[0],cr.inputs[0])
        p=N(t,'ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value=.95 if kind=='sand' else .12; t.links.new(cr.outputs[0],p.inputs['Base Color'])
        bu=N(t,'ShaderNodeBump'); bu.inputs['Strength'].default_value=.5 if kind=='sand' else .55; bu.inputs['Distance'].default_value=.4 if kind=='sand' else 2.2; n2=N(t,'ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=2.2 if kind=='sand' else .16; n2.inputs['Detail'].default_value=3; t.links.new(tc.outputs['Object'],n2.inputs['Vector']); t.links.new(n2.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],p.inputs['Normal'])
        cd=N(t,'ShaderNodeCameraData'); mr=N(t,'ShaderNodeMapRange'); mr.inputs[1].default_value,mr.inputs[2].default_value=far; t.links.new(cd.outputs['View Distance'],mr.inputs[0]); em=N(t,'ShaderNodeEmission',i_0=(*kit.lin(hor),1)); mx=N(t,'ShaderNodeMixShader'); t.links.new(mr.outputs[0],mx.inputs[0]); t.links.new(p.outputs[0],mx.inputs[1]); t.links.new(em.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0])
    m=node_mat('Ground',b); g.data.materials.append(m)
    if kind=='sand': g2.data.materials.append(m)
    return g
def place(f,loc=(0,0,0),rz=0,s=1,anim=False):
    root=f().finish(); root.location=loc; root.rotation_euler=(0,0,R(rz)); root.scale=(s,)*3
    if anim: dyn.append(root)
    return root
def part(root,n):
    o=next(o for o in root.children_recursive if o.name.split('.')[0].endswith('_'+n)); 
    if o not in dyn: dyn.append(o)
    return o
def cone(p=(0,0,0),r0=1,r1=.2,L=5,mat=None,n=16,parent=None):
    """flame/beam along +Y of its own space, base at origin"""
    v=[];f=[]; k=8
    for j in range(k+1): 
        t=j/k; q=(r0+(r1-r0)*t)*(1+.25*math.sin(t*math.pi))
        v+=[(q*math.cos(2*math.pi*i/n),L*t,q*math.sin(2*math.pi*i/n)) for i in range(n)]
    f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k) for i in range(n)]
    me=bpy.data.meshes.new('Cone'); me.from_pydata(v,[],f); me.shade_smooth(); me.materials.append(mat); o=bpy.data.objects.new('Cone',me); bpy.context.scene.collection.objects.link(o); o.location=p; o.visible_shadow=False
    if parent: o.parent=parent
    dyn.append(o); return o
_b=[None]
def puff(mat,loc=(0,0,0),s=0):
    if _b[0] is None or _b[0].users==0:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1); q=bpy.context.object; q.data.shade_smooth(); _b[0]=q.data; bpy.data.objects.remove(q)
    me=_b[0]; o=bpy.data.objects.new('Puff',me); bpy.context.scene.collection.objects.link(o)
    if not me.materials: me.materials.append(mat)
    o.material_slots[0].link='OBJECT'; o.material_slots[0].material=mat; o.location=loc; o.scale=(s,)*3; o.visible_shadow=False; o.rotation_euler=[random.random()*6 for _ in range(3)]; dyn.append(o); return o
class Boom:
    """fireball, smoke and light"""
    def __init__(s,p,t0,size=4,col=None,smoke='#4A4038'):
        s.p,s.t0,s.z=Vector(p),t0,size; s.f=[(puff(soft('Fire','#FF7A18',3.6,1,1.1) if not col else col),Vector((random.gauss(0,1),random.gauss(0,1),abs(random.gauss(.4,.7))))) for _ in range(7)]
        s.s=[(puff(soft('Smoke'+smoke,smoke,0,.85,1.2)),Vector((random.gauss(0,1),random.gauss(0,1),abs(random.gauss(1,.8))))) for _ in range(9)]; s.l=light('POINT',s.p+Vector((0,0,size)),0,'#FF9A40',size=size*.4)
        s.l.scale=(1,1,1); s.e=size*size*900
    def __call__(s,t):
        a=t-s.t0
        for o,d in s.f: k=0 if a<0 else s.z*.55*min(1,a*9)*max(0,1-a/.55); o.scale=(k,)*3; o.location=s.p+d*s.z*.6*(1-math.exp(-max(a,0)*7))
        for o,d in s.s: k=0 if a<.04 else s.z*(.35+.9*(1-math.exp(-(a-.04)*2.2)))*min(1,a*6); o.scale=(k,)*3; o.location=s.p+d*s.z*.9*(1-math.exp(-max(a,0)*2.5))+Vector((0,0,max(a,0)*s.z*.5))
        s.l.data.energy=0 if a<0 else s.e*max(0,1-a/.4); s.l.data.keyframe_insert('energy')
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def lerp(a,b,x): return Vector(a).lerp(Vector(b),x)
def shake(t,a): return Vector((math.sin(t*61)*a,math.sin(t*47+1)*a,math.sin(t*73+2)*a))
def cam(lens=35): 
    c=bpy.data.cameras.new('Cam'); c.lens=lens; c.clip_end=8000; c.clip_start=.2; o=bpy.data.objects.new('Cam',c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera=o; dyn.append(o); return o
def look(c,p,to,roll=0): c.location=p; c.rotation_euler=((Vector(to)-Vector(p)).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(R(roll),3,'Z')).to_euler('XYZ',c.rotation_euler)
def dusk(e=3.2,az=130,el=14,col='#FFB070'): return light('SUN',(0,0,0),e,col,(90-el,0,az))

# ---------------------------------------------------------------- shots
def orbit():
    world('#000000','#000000',1.2,True); light('SUN',(0,0,0),3.4,'#FFF4E4',(62,0,58)); sat=place(sup.thorsat,(0,0,0),20,1,True); c=cam(34)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=900,location=(-120,520,-1010)); e=bpy.context.object; e.data.shade_smooth()
    def b(t,o):
        tc=N(t,'ShaderNodeTexCoord'); P=N(t,'ShaderNodeBsdfPrincipled'); P.inputs['Roughness'].default_value=.6
        def ns(sc,d,a,b_): n=N(t,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=d; t.links.new(tc.outputs['Object'],n.inputs['Vector']); m=N(t,'ShaderNodeMapRange'); m.inputs[1].default_value=a; m.inputs[2].default_value=b_; t.links.new(n.outputs[0],m.inputs[0]); return m.outputs[0]
        def mix(f,A,B): 
            m=N(t,'ShaderNodeMix',data_type='RGBA'); t.links.new(f,m.inputs[0])
            for k,v in ((6,A),(7,B)):
                if isinstance(v,str): m.inputs[k].default_value=(*kit.lin(v),1)
                else: t.links.new(v,m.inputs[k])
            return m.outputs[2]
        ld=mix(ns(.02,6,.4,.6),'#2C4526','#80683F'); s=mix(ns(.0065,10,.47,.5),'#041531',ld); cl=mix(ns(.012,12,.52,.68),s,'#F4F7FA'); lw=N(t,'ShaderNodeLayerWeight',i_0=.08); atm=mix(lw.outputs['Facing'],cl,'#6FB2F2'); t.links.new(atm,P.inputs['Base Color']); t.links.new(P.outputs[0],o.inputs[0])
    e.data.materials.append(node_mat('Earth',b))
    halo=e.copy(); halo.data=e.data.copy(); halo.scale=(1.018,)*3; bpy.context.scene.collection.objects.link(halo); halo.data.materials.clear()
    def h(t,o):
        lw=N(t,'ShaderNodeLayerWeight',i_0=.5); f=N(t,'ShaderNodeMapRange'); [setattr(f.inputs[i],'default_value',v) for i,v in ((1,1.0),(2,.72),(3,0),(4,.55))]; t.links.new(lw.outputs['Facing'],f.inputs[0]); m=N(t,'ShaderNodeMixShader'); t.links.new(f.outputs[0],m.inputs[0]); t.links.new(N(t,'ShaderNodeBsdfTransparent').outputs[0],m.inputs[1]); t.links.new(N(t,'ShaderNodeEmission',i_0=(*kit.lin('#4EA0FF'),1),i_1=1.1).outputs[0],m.inputs[2]); t.links.new(m.outputs[0],o.inputs[0])
    halo.data.materials.append(node_mat('Halo',h)); halo.visible_shadow=False
    rods=[]
    for i in range(3):
        k=kit.Unit(f'Rod{i}','US'); k.cyl((0,0,0),(0,0,-7),.34,mat='steel',n=12); k.cyl((0,0,-7),(0,0,-8.8),.34,.02,12,'steel'); r=k.finish(); dyn.append(r); f=cone((0,0,0),.36,.05,1,emit('Plasma','#59C8FF',3.5),12,r); f.rotation_euler=(R(90),0,0); rods.append(r)
    def up(t):
        sat.rotation_euler=(R(4),R(-6),R(20+7*t)); look(c,lerp((21,-30,4),(15,-25,-1),t/1.1),(1,0,-4.5-1.5*t),-9+3*t)
        for i,r in enumerate(rods): a=max(0,t-.38-.17*i); r.location=Vector((1.2*math.cos(i*2.1)-.4,1.9*(i-1)*.8,-2.2))+Vector((0,.6,-5))*(a*5+a*a*34)/5; r.children_recursive[0].hide_render=False; [setattr(q,'scale',(1,max(.001,min(16,(-2.6-r.location.z)*.95)),1) if a>.05 else (.001,)*3) for q in r.children if q.name.startswith('Cone')]
    return up
def land_():
    hz='#C98A5A'; world('#3B4A6B',hz,.75); dusk(3.6,118,15); ground('#8F6F48','#B08C5E',hz,(50,330)); c=cam(30)
    ab=place(land.abrams,(3.6,-3,0),180,1,True); a2=place(land.abrams,(13,4,0),172,1,True); mk=place(land.mshorad,(-9.5,-2.5,0),184,1,True); en=[place(f,p,rz,1,True) for f,p,rz in ((land.t90,(-3.5,40,0),6),(land.t90,(7,48,0),-4),(land.tos1,(-14,54,0),8),(land.t90,(17,45,0),-12))]; ka=[place(air.ka52,(-14,70,13),8,1,True),place(air.ka52,(12,84,17),-6,1,True)]
    t1=part(ab,'Turret'); tm=part(mk,'Turret'); bar=part(ab,'Barrel'); b0=bar.location.copy(); rot=[(part(k,'RotorLower'),part(k,'RotorUpper')) for k in ka]
    fire=emit('Muzzle','#FFC060',14); mf=cone((0,-5.0,0),.25,.9,3.6,soft('MF','#FF9A30',5,1,.8,False),14,bar); mf.rotation_euler=(R(3),0,R(180)); et=[part(e,'Barrel') for e in en if 'T90' in e.name]; ef=[puff(soft('MF2','#FFA040',6,1,1.6),(0,-5.8,0)) for b in et]
    for f,b in zip(ef,et): f.parent=b
    tr=puff(emit('Tracer','#FFC070',10)); ds=soft('Dust','#B48F66',0,.5,1.3); random.seed(3); du=[(puff(ds),e,random.uniform(-1.5,1.5),random.random()) for e in en+[ab,a2,mk] for _ in range(6)]
    B=[Boom((-3.5,33.5,.6),.62,3.4),Boom((9.5,16,.3),1.02,3.0),Boom((-20,60,0),.12,6),Boom((28,75,0),.8,7),Boom((-7.5,8,0),.36,2.2)]; fl=light('POINT',(3.6,7,3),0,'#FFB050',size=.6)
    P0=[r.location.copy() for r in en+ka+[ab,a2,mk]]
    def up(t):
        for r,p in zip(en+ka+[ab,a2,mk],P0): sp=0 if r in(en[0],) and t>.66 else (6 if r in ka else 5); k=r in (ab,a2,mk); r.location=p+Vector((0,(3.0 if k else -sp)*(min(t,.64) if r==en[0] else t),0)); r.rotation_euler.x=R(.5*math.sin(t*17+p.x)) if r not in ka else R(9)
        t1.rotation_euler.z=R(4-11*ease(t/.5)*.35); tm.rotation_euler.z=R(12*math.sin(t*2)); a=t-.52; bar.location=b0+Vector((0,.55*max(0,1-abs(a-.05)/.12) if a>0 else 0,0)); mf.scale=(1,)*3 if 0<a<.1 else (.001,)*3
        for i,f in enumerate(ef): f.scale=(1.1,1.7,1.1) if 0<t-(.3+.35*i)<.09 else (.001,)*3
        fl.data.energy=9000 if 0<a<.1 else 0; fl.data.keyframe_insert('energy'); k=max(0,min(1,a/.1)); tr.location=lerp((3.3,6,2.4),(-3.5,33,1.5),k); tr.scale=(.12,1.6,.12) if 0<k<1 else (.001,)*3; tr.rotation_euler=(0,0,R(13))
        for lo,up_ in rot: lo.rotation_euler.z=t*24; up_.rotation_euler.z=-t*24
        for o,e,x,ph in du:
            q=(t*1.1+ph)%1; s=1 if e in(ab,a2,mk) else -1; o.location=e.location+Vector((x,-s*(3.4+q*(2.4 if s>0 else 5)),.3+q*(.3 if s>0 else 1.1))); o.scale=((.35+(.7 if s>0 else 2.0)*q)*(1 if q<.85 else (1-q)/.15),)*3
        for b in B: b(t)
        look(c,lerp((8.0,-14,3.3),(6.6,-10.8,2.7),t/1.5)+shake(t,.09*max(0,1-abs(a)/.25)),(-.5,22,2.6),2)
    return up
def wake(L,W,s=1):
    v=[(0,-L*.5,.06),(W*.6,L*.45,.06),(W*2.0,L*1.6,.06),(0,L*2.2,.06),(-W*2.0,L*1.6,.06),(-W*.6,L*.45,.06)]
    me=bpy.data.meshes.new('Wake'); me.from_pydata(v,[],[tuple(range(6))])
    def b(t,o):
        tc=N(t,'ShaderNodeTexCoord'); n=N(t,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.22; n.inputs['Detail'].default_value=9; t.links.new(tc.outputs['Object'],n.inputs['Vector']); m=N(t,'ShaderNodeMapRange'); m.inputs[1].default_value=.46; m.inputs[2].default_value=.7; t.links.new(n.outputs[0],m.inputs[0]); x=N(t,'ShaderNodeMixShader'); t.links.new(m.outputs[0],x.inputs[0]); t.links.new(N(t,'ShaderNodeBsdfTransparent').outputs[0],x.inputs[1]); t.links.new(N(t,'ShaderNodeBsdfDiffuse',i_0=(.85,.92,.95,1)).outputs[0],x.inputs[2]); t.links.new(x.outputs[0],o.inputs[0])
    me.materials.append(node_mat('Foam',b)); o=bpy.data.objects.new('Wake',me); bpy.context.scene.collection.objects.link(o); return o
def sea_():
    hz='#A9B9C4'; world('#33557D',hz,.85); dusk(4.2,60,24,'#FFE0B8'); ground('#0B3346','#0F4256',hz,(350,1500),'water'); c=cam(32); L=[]
    for f,p,rz,l,w in ((sea.type055,(0,0,0),0,180,20),(sea.fujian,(-120,190,0),0,300,40),(sea.choehyon,(75,120,0),0,145,17),(sea.herokim,(52,-28,0),0,77,7)): r=place(f,p,rz,1,True); k=wake(l,w); k.parent=r; L.append((r,Vector(p)))
    J=[(place(air.j20,(0,0,0),0,2.0,True),Vector(o)) for o in ((-4,0,0),(26,24,4),(-32,28,3))]; fm=emit('AB','#FF7A20',4)
    for j,_ in J:
        for s in (1,-1): f=cone((.72*s,8.4,0),.42,.05,5.5,fm,10,j)
    ms=[]; sm=soft('Trail','#E8E6E0',0,.75,1.1)
    for i in range(3):
        k=kit.Unit(f'M{i}','China'); k.missile((0,0,-3.5),(0,0,3.5),.42); r=k.finish(); r.scale=(1.3,)*3; dyn.append(r); f=cone((0,0,-3.5),.4,.05,7,emit('AB','#FF7A20',4),10,r); f.rotation_euler=(R(-90),0,0); l=light('POINT',(0,0,-6),30000,'#FFA050',size=2); l.parent=r; ms.append((r,.18+.3*i,Vector((4*(i%2)-2,-49-3*i,7)),[puff(sm) for _ in range(16)]))
    def up(t):
        for r,p in L: r.location=p+Vector((0,-14*t,.35*math.sin(t*2+p.x))); r.rotation_euler.x=R(.5*math.sin(t*2.2+p.y))
        for j,o in J: j.location=Vector((34,150,62))+o+Vector((-26,-215,-18))*t; j.rotation_euler=(R(4),R(-16+10*t),R(-7))
        for r,t0,p,tr in ms:
            a=t-t0; h=lambda q:Vector((0,-14*t0-6*q*q,q*16+q*q*52)); r.location=p+(h(a) if a>0 else Vector((0,0,-30))); r.rotation_euler.x=R(9*max(a,0)); r.scale=(1.3,)*3 if a>0 else (.001,)*3
            for i,o in enumerate(tr): q=a-(i+1)*.05; o.location=p+h(max(q,0))+Vector((math.sin(i*2.3)*.8,0,-6)); g=max(0,min(1,(a-q)*2.2)); o.scale=((1.1+3.4*g),)*3 if q>-.02 and a>0 else (.001,)*3
        look(c,lerp((78,-150,17),(66,-138,24),t/1.4),lerp((4,-28,16),(4,-28,25),t/1.4),-2)
    return up
def air_():
    hz='#86A9CC'; world('#1F4E92',hz,.95); dusk(4.6,70,22,'#FFD9A8'); c=cam(38); random.seed(5); cl=soft('Cloud','#FFFFFF',0,.95,1.0)
    C=[]
    for i in range(70): x,y=random.uniform(-260,260),random.uniform(-60,520); s=random.uniform(14,38); o=puff(cl,(x,y,-62-random.random()*14+max(0,y-250)*.05),s); o.scale=(s*1.6,s*1.3,s*.5); o.rotation_euler=(0,0,random.random()*6); C.append((o,o.location.copy()))
    near=[(puff(soft('CloudN','#FFFFFF',0,.4,1.2)),Vector((random.uniform(-26,26),random.uniform(20,170),random.uniform(-14,12)))) for _ in range(0)]
    su=place(air.su57,(0,0,0),0,1,True); f22=place(air.f22,(0,0,0),0,1,True); f35=place(air.f35,(0,0,0),0,1,True); fm=emit('AB','#FF7A20',4); fb=emit('AB2','#4A90FF',4)
    for s in (1,-1): cone((1.75*s,7.6,-.15),.42,.04,5,fm,10,su); cone((.85*s,8.6,0),.4,.04,5,fb,10,f22)
    cone((0,6.8,.05),.5,.04,5,fb,10,f35); k=kit.Unit('AAM','US'); k.missile((-1.8,0,0),(1.8,0,0),.13); m=k.finish(); dyn.append(m); cone((0,1.8,0),.16,.03,2.6,emit('Hot','#FFB050',8),8,m); tr=[puff(soft('Trail','#F2F0EC',0,.7,1.1)) for _ in range(26)]
    fl=[puff(emit('Flare','#FFC860',14)) for _ in range(7)]
    B=Boom((0,0,0),99,4)
    def mp(t): a=max(0,t-.38); return lerp((8.5,19,1.4),(-1,-9,.5),min(1,a/.75))+Vector((math.sin(a*5)*1.2,0,0))
    def up(t):
        su.location=Vector((-1.5-3*ease(t/1.1),-8,.6+1.4*math.sin(t*2.5))); su.rotation_euler=(R(-3),R(-20-62*ease((t-.25)/.7)),R(5*math.sin(t*3))); f22.location=Vector((9.5-1.5*t,20-3*t,2.2)); f22.rotation_euler=(R(-2),R(14-26*ease(t/1.1)),R(-7)); f35.location=Vector((-15+1.5*t,31-5*t,5.5)); f35.rotation_euler=(R(-2),R(-18+16*t),R(6))
        a=t-.38; m.location=mp(t) if a>0 else f22.location+Vector((0,-2,-1)); m.scale=(1.2,)*3 if a>0 else (.001,)*3; m.rotation_euler=(0,0,R(-18))
        for i,o in enumerate(tr): q=a-(i+1)*.025; o.location=mp(q+.38)+Vector((0,(i+1)*.9,0)); g=i/26; o.scale=((.16+.75*g),)*3 if q>0 else (.001,)*3
        for i,o in enumerate(fl): q=t-.45-.07*i; o.location=Vector((-2-3*t+(-1)**i*q*9,-2+q*30,-q*q*16)); o.scale=(.17,)*3 if q>0 else (.001,)*3
        for o,p in C: o.location=p+Vector((0,75*t,0))
        for o,p in near: o.location=p+Vector((0,190*t-120,0)); o.scale=(9,14,5)
        look(c,lerp((14,-31,5.5),(9,-30,3),t/1.17)+shake(t,.05),(-1,4,1.5),-10+15*t)
    return up
def night(hz='#5A3A4E',top='#0B1226',sun=1.5,az=130,g=('#4A4240','#5C5250')):
    world(top,hz,.6); dusk(sun,az,20,'#FFA873'); light('SUN',(0,0,0),.7,'#7FA4FF',(40,0,-60)); ground(g[0],g[1],hz,(60,330))
def poseidon_():
    hz='#5B4A5E'; world('#0B1430',hz,.6); dusk(1.8,120,16,'#FF9E68'); light('SUN',(0,0,0),.9,'#86A8FF',(45,0,-50)); ground('#0B2B3C','#0F3A4C',hz,(120,900),'water'); r=place(sup.poseidon,(0,0,-1.0),0); T=part(r,'Torpedo'); T0=T.location.copy(); c=cam(30); fm=soft('Foam2','#DDEBF0',0,.55,1.2); random.seed(2); F=[(puff(fm),random.uniform(-2.6,2.6),random.random()) for _ in range(46)]
    light('POINT',(6,-14,9),2600,'#FF5030',size=1); light('POINT',(-7,6,9),2600,'#FFD8A0',size=1); cone((0,12.3,0),.8,.1,5,soft('Hot2','#FF7A30',9,1,1,False),14,T)
    def up(t):
        y=-4-26*t*t-9*t; T.location=T0+Vector((0,y,-.9)); T.rotation_euler.y=R(3*math.sin(t*9))
        for o,x,ph in F: q=(ph+t*2.2)%1; o.location=Vector((x*(.8+1.2*q),y-14+q*30,.2)); o.scale=(.9+1.1*q,.9+1.6*q,.3+.4*q)
        look(c,lerp((10,-44,3.6),(8.4,-41,3.0),t/.5)+shake(t,.05),(0,-12,3.6),4)
    return up
def hwasong_():
    night('#6A4038'); r=place(sup.hwasong,(0,0,0),0); M=part(r,'Missile'); M0=M.location.copy(); c=cam(23); f1=cone((0,0,-.2),1.1,.35,13,soft('F1','#FF6A12',4.5,1,.7,False),16,M); f2=cone((0,0,-.2),.55,.1,8,emit('F2','#FFB850',7),14,M)
    for f in (f1,f2): f.rotation_euler=(R(-90),0,0)
    l=light('POINT',(0,17.4,3),0,'#FF9A48',size=2); dyn.append(l); random.seed(8); S=[(puff(soft('Exh','#C9B8A4',0,.9,1.05)),random.uniform(0,6.28),random.uniform(.55,1.25),random.uniform(0,.4)) for _ in range(75)]
    def up(t):
        a=max(0,t-.1); z=5*a+22*a*a; M.location=M0+Vector((0,0,z)); fl=min(1,t*8)*(1+.12*math.sin(t*90)); f1.scale=(1,fl,1); f2.scale=(1,fl,1); l.location=(0,17.4,2.5+z*.6); l.data.energy=60000*fl; l.data.keyframe_insert('energy')
        for o,an,v,d in S: q=max(0,t-d*.8); k=1-math.exp(-q*2.6); o.location=Vector((math.cos(an)*k*19*v,17.4+math.sin(an)*k*19*v,.8+k*3.6*v)); s=(.4+4.0*k) if q>0 else .001; o.scale=(s,s,s*.8)
        look(c,lerp((-19,-15,2.6),(-17.5,-13,2.2),t/.83)+shake(t,.13),(1,15,10.5+z*.72),0)
    return up
def railgun_():
    night('#43406A','#090E24',1.2); r=place(sup.railgun,(0,0,0),0); b=part(r,'Barrel'); b0=b.location.copy(); T=part(r,'Turret'); c=cam(20); e=Matrix.Rotation(R(22),3,'X'); d=Vector((0,-math.cos(R(22)),math.sin(R(22)))); pl=emit('Slug','#A8E4FF',9); bm=cone((0,0,0),.45,.2,260,soft('Bolt','#2E9CFF',5,1,.6,False),14,b); core=cone((0,0,0),.16,.1,260,emit('Core','#C8F0FF',10),10,b)
    fl=cone((0,0,0),.6,4.2,9,soft('RF','#3AA4FF',4,.85,.8),16,b); mz=d*27
    for o in (bm,core,fl): o.location=mz; o.rotation_euler=(R(22),0,R(180))
    fire=[puff(soft('RP','#FF8A30',4,1,1)) for _ in range(6)]; l=light('POINT',(0,-28,22),0,'#7CCBFF',size=2)
    def up(t):
        a=t-.2; on=0<a<.17; k=max(0,1-a/.17) if a>0 else 0; b.location=b0-d*2.4*(max(0,1-abs(a-.04)/.2) if a>0 else 0)
        bm.scale=(k*1.5+.001,1 if on else .001,k*1.5+.001); core.scale=(k+.001,1 if on else .001,k+.001); fl.scale=(min(1,a*18)*k**.4,)*3 if on else (.001,)*3; l.data.energy=260000*k; l.data.keyframe_insert('energy')
        for i,o in enumerate(fire): o.parent=None; q=max(0,a); o.location=b0+Vector((0,0,4.2))+mz+d*(q*14+i*1.6)+Vector((math.sin(i*3)*1.6,0,math.cos(i*5)*1.6)); s=2.0*max(0,1-q/.36)*min(1,q*20); o.scale=(s+.001,)*3
        look(c,lerp((25,-36,7),(22.5,-34,6.2),t/.58)+shake(t,.28*k),(1,-9,11.5),-6)
    return up
def ironbeam_():
    night('#3F4F62','#08101F',1.3,150); r=place(sup.ironbeam,(0,0,0),0); A=part(r,'Azimuth'); D=part(r,'Director'); c=cam(24); g=soft('LB','#18E870',4,.9,.5,False); bm=cone((0,0,0),1.0,.8,120,g,16,D); co=cone((0,0,0),.35,.3,120,emit('LC','#A8FFD0',9),10,D)
    for o in (bm,co): o.rotation_euler=(R(28),0,R(180)); o.location=Vector((0,-5.6*math.cos(R(28)),5.6*math.sin(R(28))))
    l=light('POINT',(0,-9,21),0,'#40FF98',size=2); random.seed(4); dr=[place(air.heron,(0,0,0),0,.8,True) for _ in range(5)]; org=Vector((0,0,15.8)); az=[-34,-17,0,17,33]; P=[org+Vector((math.sin(R(a))*70,-math.cos(R(a))*70,37.2)) for a in az]; tb=[.14+.095*i for i in range(5)]; B=[Boom(p,t0,4.2) for p,t0 in zip(P,tb)]
    def up(t):
        k=1 if t>.1 else 0; a=-34+67*max(0,min(1,(t-.14)/.38)); A.rotation_euler.z=R(a); w=k*(1+.15*math.sin(t*120)); bm.scale=co.scale=(w+.001,k+.001,w+.001); l.data.energy=22000*k; l.data.keyframe_insert('energy')
        for q,p,t0,b in zip(dr,P,tb,B): q.location=p+Vector((0,(t0-t)*-6,0)); q.rotation_euler.z=R(180); q.scale=(.8,)*3 if t<t0+.04 else (.001,)*3; b(t)
        look(c,lerp((19,34,14),(17,32,12.5),t/.58),(-1,-12,19.5),3)
    return up
def hurricane_():
    night('#4E4A3C','#0B1020',1.3); r=place(sup.hurricane,(0,0,0),0); A=part(r,'Array'); c=cam(24); el=R(18); d=Vector((0,-math.cos(el),math.sin(el))); o0=Vector((0,0,14.2)); W=[]
    for i in range(7):
        bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=.022,major_segments=64,minor_segments=8); o=bpy.context.object; o.data.materials.append(emit('Wave','#18A8F0',2.6)); o.rotation_euler=(R(90)-el,0,0); o.visible_shadow=False; dyn.append(o); W.append(o)
    disc=cone(tuple(o0+d*1.6),5,5,.3,soft('HP','#5AD8FF',5,.6,.6),24); l=light('POINT',tuple(o0+d*7),0,'#4AD0FF',size=3); f=[place(air.apache,(-15,-31,25),200,1,True),place(air.f35,(12,-46,33),170,1,True)]; ro=part(f[0],'MainRotor')
    def up(t):
        for i,o in enumerate(W): q=(t-.12-.055*i)/.42; q=max(0,q); o.location=o0+d*(2+q*46); s=5+q*20; o.scale=(s,s,s*max(.15,1-q*.7)) if 0<q<1.2 else (.001,)*3
        k=max(0,1-abs(t-.17)/.16)+.25*(t>.17); disc.scale=(1,1,1) if False else (.001,)*3; l.data.energy=52000*k; l.data.keyframe_insert('energy')
        a=max(0,t-.3); f[0].location=Vector((-13,-30,25))+Vector((-3,0,-30*a*a-4*a)); f[0].rotation_euler=(R(-60*a),R(130*a),R(20+160*a)); f[1].location=Vector((13-9*t,-36+4*t,31-26*a*a)); f[1].rotation_euler=(R(30*a),R(260*a),R(-60)); ro.rotation_euler.z=20*min(t,.3)+4*a
        look(c,lerp((23,-38,5),(21,-35.5,4.6),t/.58)+shake(t,.1*k),(-1,-10,14.5),-5)
    return up
def title():
    hz='#8A3A22'; world('#0A1020',hz,.8); ground('#2E2826','#3B322E',hz,(35,170)); light('SUN',(0,0,0),2.6,'#C8D4FF',(50,0,-35)); light('SUN',(0,0,0),6,'#FF8A4C',(74,0,165)); c=cam(26); T=[]
    for i,(f,k) in enumerate(((land.type10,'Japan'),(land.merkava,'Israel'),(land.abrams,'US'),(land.t90,'Russia'),(land.type99,'China'),(land.chonma,'NKorea'))):
        x=(i-2.5)*5.6; y=abs(i-2.5)*2.0; r=place(f,(x,y,0),(i-2.5)*3.2,1,True); T.append((r,Vector((x,y,0)),part(r,'Turret'),i)); l=light('AREA',(x,y-7.5,4.6),1500,kit.FACTIONS[k]['team'],size=3); aim(l,(x,y-1,1))
    J=[(place(f,(0,0,0),0,1.2,True),Vector(o)) for f,o in ((air.f22,(-15,0,0)),(air.su57,(0,-6,1)),(air.j20,(15,0,0)))]
    for j,_ in J: cone((0,8.6,0),.6,.05,8,emit('AB','#FF7A20',5),10,j)
    random.seed(6); ds=soft('Dust2','#6A4A3C',0,.32,1.3); du=[(puff(ds),random.uniform(-26,26),random.uniform(6,24),random.uniform(1,3.5)) for _ in range(40)]
    def up(t):
        for r,p,tu,i in T: r.location=p+Vector((0,-2.2*t,0)) if t<.75 else p+Vector((0,-1.65-.25*(1-math.exp(-(t-.75)*6)),0)); tu.rotation_euler.z=R((2.5-i)*7*(1-ease(t/.8)))
        for j,o in J: j.location=o+Vector((0,75-120*max(0,t-.1),23)); j.rotation_euler=(R(3),0,0)
        for o,x,y,s in du: o.location=(x+t*1.4,y,s*.35); o.scale=(s*1.7,s*1.7,s*.75)
        look(c,lerp((0,-26.5,2.0),(0,-23.5,2.5),1-math.exp(-t*1.6)),(0,0,4.9),0)
    return up
FN=dict(orbit=orbit,land=land_,sea=sea_,air=air_,poseidon=poseidon_,hwasong=hwasong_,railgun=railgun_,ironbeam=ironbeam_,hurricane=hurricane_,title=title)
def main(shot,out,step=1,start=0,w=1280,h=720,spp=14):
    os.makedirs(out,exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(1); sc=bpy.context.scene; n=dict(SHOTS)[shot]; up=FN[shot]()
    sc.render.fps=FPS; sc.frame_start,sc.frame_end=0,n; bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
    for f in range(-1,n+1):
        sc.frame_set(f); up(max(0,f)/FPS)
        for o in dict.fromkeys(dyn):
            for k in ('location','rotation_euler','scale'): o.keyframe_insert(k,frame=f)
    sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=spp; cy.use_denoising=True; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.08; cy.adaptive_min_samples=3; cy.max_bounces=3; cy.diffuse_bounces=1; cy.glossy_bounces=2; cy.transparent_max_bounces=12; cy.sample_clamp_indirect=4; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.35; sc.render.use_persistent_data=True
    sc.render.resolution_x,sc.render.resolution_y=w,h; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.compression=15
    for f in range(start,n,step):
        p=f'{out}/{shot}_{f:03d}.png'
        if os.path.exists(p): continue
        sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    a=sys.argv; main(a[1],a[2],int(a[3]) if len(a)>3 else 1,int(a[4]) if len(a)>4 else 0,*([int(x) for x in a[5:8]]))
