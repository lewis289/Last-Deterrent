"""Shared modelling kit. Units are built in metres, +X forward, +Y left, +Z up,
then turned to Blender's -Y forward (glTF +Z forward) by Unit.finish()."""
import bpy, bmesh, math, contextlib
import numpy as np
from mathutils import Matrix, Vector

FACTIONS = {
 'US':     dict(name='United States', team='#1F62E0', camo=['#B49B72','#A58B62','#C2AC85'], air='#7F8B95', sea='#8C979F', deck='#4E565C'),
 'Russia': dict(name='Russia',        team='#D0201A', camo=['#56633A','#37402A','#7A6A46'], air='#6E8799', sea='#76838C', deck='#7A4A38'),
 'Israel': dict(name='Israel',        team='#2FC4EA', camo=['#A39C80','#958D70','#B0AA90'], air='#8D9296', sea='#95A1A9', deck='#565F66'),
 'Japan':  dict(name='Japan',         team='#8A45DD', camo=['#5B6B3E','#6E5438','#5B6B3E'], air='#4F7599', sea='#7D8890', deck='#50565A'),
 'NKorea': dict(name='North Korea',   team='#F27A10', camo=['#7D7A4A','#4F5B34','#A6935F'], air='#8A9A8E', sea='#8E9CA3', deck='#5C6B5A'),
 'China':  dict(name='China',         team='#F0C010', camo=['#7D8A5A','#4C5F45','#B5AC84'], air='#5F6B73', sea='#98A5AD', deck='#5B6163'),
}
PLAIN = {  # base colour, roughness, metallic, emission
 'dark':('#1C1F22',.7,.1,0),'metal':('#5E6468',.42,.75,0),'steel':('#9AA1A6',.35,.8,0),'rubber':('#17171A',.9,0,0),
 'track':('#34312D',.75,.45,0),'glass':('#0D2A3A',.08,.3,0),'gold':('#B98A2C',.15,.7,0),'white':('#E4E6E4',.5,0,0),
 'red':('#B3221C',.5,0,0),'blue':('#1C4AA8',.5,0,0),'yellow':('#E0AE1C',.55,0,0),'antifoul':('#6E211D',.7,0,0),
 'black':('#0C0D0F',.55,0,0),'concrete':('#8B8983',.9,0,0),'concrete2':('#66655F',.92,0,0),'lamp':('#FFF1C8',.3,0,3),
 'heat':('#FF6A10',.4,0,3),'water':('#12455A',.08,0,0),'missile':('#C9CCC4',.45,0,0),'solar':('#132A66',.2,.4,0),
 'plasma':('#1FB4F0',.3,0,1.6),'laser':('#2BE07A',.3,0,1.8),
 'olive':('#4B5233',.75,0,0),'grey':('#7C858B',.6,.1,0),'tan':('#AD9468',.8,0,0),
}
TILE = {'camo':5.0,'air':7.0,'sea':18.0,'deck':18.0}

def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    return [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]
def rgb(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],float)/255

def noise(n,seed,beta,lo=1):
    r=np.random.default_rng(seed); f=np.fft.fftfreq(n)*n
    k=np.hypot(*np.meshgrid(f,f)); k[0,0]=1; a=k**-beta; a[k<lo]=0; a[0,0]=0
    x=np.fft.ifft2(np.fft.fft2(r.normal(size=(n,n)))*a).real
    return (x-x.mean())/x.std()

def texture(kind,fac):
    name=f'T_{fac}_{kind}'
    if name in bpy.data.images: return bpy.data.images[name]
    n=512; F=FACTIONS[fac]; sd=sum(map(ord,fac+kind))
    if kind=='camo':
        c=[rgb(x) for x in F['camo']]; img=np.ones((n,n,3))*c[0]
        if fac=='China':
            up=lambda a:np.kron(a,np.ones((8,8)))
            a,b=up(noise(64,sd,1.5,2)),up(noise(64,sd+1,1.5,2))
        else: a,b=noise(n,sd,2.3,2),noise(n,sd+1,2.3,2)
        t1,t2={'US':(.6,.9),'Israel':(.7,.8)}.get(fac,(.35,.75))
        img[a>t1]=c[1]; img[(b>t2)&(a<=t1)]=c[2]
        if fac=='NKorea': img[(np.abs(a-t1)<.07)]=rgb('#2E3420')
    else:
        img=np.ones((n,n,3))*rgb(F[kind if kind!='deck' else 'deck'])
        if kind=='air':
            a=noise(n,sd,2.5,1); img[a>.5]*=.84
            if fac=='Japan': img[a>.5]=rgb('#33506F')
            if fac=='NKorea': img[a>.5]=rgb('#5F7A62')
        r=np.random.default_rng(sd); step=128 if kind!='deck' else 64
        for i in range(0,n,step):
            img[i:i+2]*=.78
            for j in range(0,n,step):
                o=int(r.integers(0,step)); img[i:i+step,(j+o)%n:(j+o)%n+2]*=.8
                img[i:i+step,j:j+step]*=r.uniform(.95,1.05)
    img*=(1+.045*noise(n,sd+5,1.2))[...,None]
    img=np.clip(img,0,1); px=np.ones((n,n,4),np.float32); px[...,:3]=img
    im=bpy.data.images.new(name,n,n); im.pixels.foreach_set(px.ravel()); im.update(); im.pack()
    return im

def material(key,fac):
    name=f'M_{fac}_{key}' if key in TILE or key=='team' else f'M_{key}'
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name)
    if m.node_tree is None: m.use_nodes=True
    b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    if key in TILE:
        t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=texture(key,fac)
        m.node_tree.links.new(t.outputs[0],b.inputs['Base Color']); col=rgb(FACTIONS[fac].get(key) if key!='camo' else FACTIONS[fac]['camo'][0]); col=list(col)
        b.inputs['Roughness'].default_value={'air':.45,'sea':.55}.get(key,.8)
        b.inputs['Metallic'].default_value=.15 if key=='air' else 0
    else:
        h,ro,me,em=(FACTIONS[fac]['team'],.45,.05,0) if key=='team' else PLAIN[key]
        col=lin(h); b.inputs['Base Color'].default_value=(*col,1)
        b.inputs['Roughness'].default_value=ro; b.inputs['Metallic'].default_value=me
        if em: b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=em
    m.diffuse_color=(*col,1)
    return m

class Unit:
    def __init__(s,name,fac,skin='camo'):
        s.name,s.fac,s.skin=name,fac,skin; s.parts={}; s.M=Matrix(); s.cur=None
        s._mk('Body',(0,0,0),None)
    def _mk(s,n,p,par): s.parts[n]=dict(v=[],f=[],m=[],pivot=Vector(p),parent=par); s.cur=n
    @contextlib.contextmanager
    def part(s,n,pivot,parent='Body'):
        old=s.cur; s._mk(n,s.M@Vector(pivot),parent); yield; s.cur=old
    @contextlib.contextmanager
    def at(s,loc=(0,0,0),el=0,rz=0,rx=0,sc=1):
        old=s.M; R=math.radians
        s.M=old@Matrix.Translation(loc)@Matrix.Rotation(R(rz),4,'Z')@Matrix.Rotation(-R(el),4,'Y')@Matrix.Rotation(R(rx),4,'X')@Matrix.Scale(sc,4)
        yield; s.M=old
    # ---- core
    def add(s,vs,fs,mat=None,b=0,m=False):
        mat=mat or s.skin
        if m: s.add([(x,-y,z) for x,y,z in vs],fs,mat,b)
        bm=bmesh.new(); bv=[bm.verts.new(v) for v in vs]
        fm=mat if isinstance(mat,(list,tuple)) else None; names=[]
        for i,f in enumerate(fs):
            if len(set(f))<3: continue
            try: F=bm.faces.new([bv[k] for k in f])
            except ValueError: continue
            if fm: 
                if fm[i] not in names: names.append(fm[i])
                F.material_index=names.index(fm[i])
        if not fm: names=[mat]
        bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-5)
        bmesh.ops.dissolve_degenerate(bm,edges=bm.edges[:],dist=1e-5)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        if b:
            es=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.45]
            if es: bmesh.ops.bevel(bm,geom=es,offset=b,segments=1,affect='EDGES',clamp_overlap=True)
        P=s.parts[s.cur]; o=len(P['v']); bm.verts.index_update()
        P['v']+=[s.M@v.co for v in bm.verts]
        for f in bm.faces: P['f'].append([o+v.index for v in f.verts]); P['m'].append(names[min(f.material_index,len(names)-1)])
        bm.free()
    # ---- primitives
    def box(s,c,d,mat=None,b=.03,top=(1,1),sh=(0,0),m=False):
        x,y,z=c; a,e,h=[i/2 for i in d]
        v=[(x-a,y-e,z-h),(x+a,y-e,z-h),(x+a,y+e,z-h),(x-a,y+e,z-h)]
        a*=top[0]; e*=top[1]; x+=sh[0]; y+=sh[1]
        v+=[(x-a,y-e,z+h),(x+a,y-e,z+h),(x+a,y+e,z+h),(x-a,y+e,z+h)]
        s.add(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,min(b,min(d)*.3),m)
    def prof(s,pts,mat=None,b=.04,y=0,m=False,hw=None):
        """side profile [(x,z,halfwidth)] around centre plane y"""
        pts=[(p[0],p[1],p[2] if len(p)>2 else hw) for p in pts]; n=len(pts)
        v=[(x,y-w,z) for x,z,w in pts]+[(x,y+w,z) for x,z,w in pts]
        s.add(v,[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat,b,m)
    def slab(s,bot,z0,z1,top=None,mat=None,b=.04,half=True,m=False):
        """plan polygon; half=True mirrors the outline over y"""
        top=top or bot
        if half: bot,top=[p+[(x,-y) for x,y in reversed(p) if abs(y)>1e-6] for p in (list(bot),list(top))]
        n=len(bot); z=lambda q,i:q[i] if isinstance(q,(list,tuple)) else q
        v=[(x,y,z0) for x,y in bot]+[(x,y,z1) for x,y in top]
        s.add(v,[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat,b,m)
    def cyl(s,p,q,r,r2=None,n=14,mat=None,b=0,m=False,cap=None):
        s.lathe(p,q,[(0,r),(1,r if r2 is None else r2)],n,mat,b,m)
    def lathe(s,p,q,pr,n=14,mat=None,b=0,m=False,rel=True,ph=0):
        p,q=Vector(p),Vector(q); d=q-p; L=d.length; d.normalize()
        a=d.cross((0,0,1)) if abs(d.z)<.9 else d.cross((1,0,0)); a.normalize(); c=d.cross(a)
        rings=[[tuple(p+d*(t*(L if rel else 1))+(a*math.cos(2*math.pi*(i+ph)/n)+c*math.sin(2*math.pi*(i+ph)/n))*max(r,1e-4)) for i in range(n)] for t,r in pr]
        s.loft(rings,mat,b,m)
    def loft(s,rings,mat=None,b=0,m=False,mats=None):
        n=len(rings[0]); v=[p for r in rings for p in r]; k=len(rings)
        f=[tuple(range(n)),tuple(range((k-1)*n,k*n))]; ms=[mat or s.skin]*2
        for j in range(k-1):
            for i in range(n):
                f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)); ms.append(mats(j,i) if mats else (mat or s.skin))
        s.add(v,f,ms if mats else mat,b,m)
    def ball(s,c,r,mat=None,n=14,sc=(1,1,1),m=False,k=7):
        R=[[(c[0]+r*sc[0]*math.sin(t)*math.cos(2*math.pi*i/n),c[1]+r*sc[1]*math.sin(t)*math.sin(2*math.pi*i/n),c[2]+r*sc[2]*math.cos(t)) for i in range(n)] for t in [max(.001,min(math.pi-.001,math.pi*j/k)) for j in range(k+1)]]
        s.loft(R,mat,0,m)
    def fus(s,st,mat=None,n=20,m=False,y=0,mats=None):
        """fuselage stations (x, halfwidth, top, bottom, zc[, exponent])"""
        R=[]
        for t in st:
            x,w,u,d,z=t[:5]; e=2/(t[5] if len(t)>5 else 2.2); ring=[]
            for i in range(n):
                a=2*math.pi*i/n; ca,sa=math.cos(a),math.sin(a)
                ring.append((x,y+w*math.copysign(abs(ca)**e,ca),z+(u if sa>0 else d)*math.copysign(abs(sa)**e,sa)))
            R.append(ring)
        s.loft(R,mat,0,m,mats)
    def wing(s,root,tip,t=(.12,.05),mat=None,m=True,band=None):
        """root/tip = (x_le,x_te,y,z). Works for fins too."""
        if band:   # team-colour band between two span fractions
            f=lambda k:tuple(a+(b-a)*k for a,b in zip(root,tip)); h=lambda k:t[0]+(t[1]-t[0])*k+.035
            e=lambda p:(p[0]+.03,p[1]-.03,p[2],p[3])
            s.wing(e(f(band[0])),e(f(band[1])),(h(band[0]),h(band[1])),'team',m)
        rings=[]
        r,q=Vector((0,root[2],root[3])),Vector((0,tip[2],tip[3])); d=(q-r).normalized(); nrm=Vector((0,-d.z,d.y))
        for (l,e,y,z),h in ((root,t[0]),(tip,t[1])):
            c=l-e; ring=[]
            for u,k in ((0,0),(.12,.7),(.4,1),(.75,.6),(1,.08),(1,-.08),(.75,-.6),(.4,-1),(.12,-.7)):
                p=Vector((l-c*u,y,z))+nrm*(h*k/2); ring.append(tuple(p))
            rings.append(ring)
        s.loft(rings,mat,0,m)
    # ---- shared details
    def disc(s,c,r,mat,z=.02,n=20): s.cyl((c[0],c[1],c[2]),(c[0],c[1],c[2]+z),r,n=n,mat=mat)
    def star(s,c,r,mat,k=5,ri=.4,h=.02,rot=0):
        p=[(c[0]+(r if i%2==0 else r*ri)*math.cos(math.pi*i/k+rot),c[1]+(r if i%2==0 else r*ri)*math.sin(math.pi*i/k+rot)) for i in range(2*k)]
        s.slab(p,c[2],c[2]+h,mat=mat,b=0,half=False)
    def insignia(s,c,r,m=False):
        for q in ([1,-1] if m else [1]):
            x,y,z=c; y*=q; h=.015
            f=s.fac
            if f=='US':
                s.box((x,y,z),(r*.62,r*3.6,h),'white',0); s.disc((x,y,z),r,'blue',h*1.5); s.star((x,y,z),r*.95,'white',h=h*3)
            elif f=='Russia': s.star((x,y,z),r*1.2,'white',h=h); s.star((x,y,z),r*.98,'red',h=h*2)
            elif f=='Japan': s.disc((x,y,z),r*1.1,'white',h); s.disc((x,y,z),r,'red',h*2)
            elif f=='Israel': s.disc((x,y,z),r*1.1,'white',h); s.star((x,y,z),r*.95,'blue',6,.577,h*2)
            elif f=='NKorea': s.disc((x,y,z),r*1.1,'blue',h); s.disc((x,y,z),r*.9,'white',h*2); s.star((x,y,z),r*.85,'red',h=h*3)
            elif f=='China': s.box((x,y,z),(r*.55,r*3.4,h),'red',0); s.star((x,y,z),r*1.15,'red',h=h*2); s.star((x,y,z),r*.6,'yellow',h=h*3)
    def wheel(s,c,r,w,hub='camo',m=True,n=18):
        x,y,z=c
        s.lathe((x,y-w/2,z),(x,y+w/2,z),[(0,r*.9),(.12,r),(.88,r),(1,r*.9)],n,'rubber',m=m)
        s.lathe((x,y+w/2-.04,z),(x,y+w/2+.05,z),[(0,r*.62),(.5,r*.6),(.55,r*.35),(1,r*.28)],n//2+3,hub,m=m)
    def track(s,wheels,yc,w,pad=.16,mat='track'):
        """belt around circles [(x,z,r)] plus grouser pads, both sides"""
        P=[]
        for x,z,r in wheels:
            for i in range(24): P.append((x+r*math.cos(i*math.pi/12),z+r*math.sin(i*math.pi/12)))
        P=sorted(set(P)); H=[]
        for seq in (P,P[::-1]):
            h=[]
            for p in seq:
                while len(h)>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])<=1e-9: h.pop()
                h.append(p)
            H+=h[:-1]
        n=len(H); cx=sum(p[0] for p in H)/n; t=.06
        nr=[]
        for i in range(n):
            a,b=H[i-1],H[(i+1)%n]; d=Vector((b[1]-a[1],-(b[0]-a[0]))).normalized(); nr.append(d)
        v=[];f=[]
        for i,(x,z) in enumerate(H):
            d=nr[i]; o=(x+d.x*t,z+d.y*t)
            v+=[(x,yc-w/2,z),(x,yc+w/2,z),(o[0],yc+w/2,o[1]),(o[0],yc-w/2,o[1])]
        for i in range(n):
            j=(i+1)%n
            for k in range(4): f.append((4*i+k,4*i+(k+1)%4,4*j+(k+1)%4,4*j+k))
        s.add(v,f,mat,0,True)
        seg=[(Vector(H[i]),Vector(H[(i+1)%n])) for i in range(n)]; tot=sum((b-a).length for a,b in seg); N=int(tot/(pad*1.9)); step=tot/N; pos=0; k=0
        for a,b in seg:
            L=(b-a).length
            while k*step<pos+L-1e-6:
                p=a+(b-a)*((k*step-pos)/L); d=(b-a).normalized(); o=Vector((d.y,-d.x))
                q=[p+o*t-d*pad/2,p+o*t+d*pad/2,p+o*(t+.05)+d*pad/2,p+o*(t+.05)-d*pad/2]
                vv=[(c.x,yc-w/2-.02,c.y) for c in q]+[(c.x,yc+w/2+.02,c.y) for c in q]
                s.add(vv,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,0,True); k+=1
            pos+=L
    def missile(s,p,q,r,mat='missile',fins=4,tip='white',fin=2.2,m=False,nose=3):
        p,q=Vector(p),Vector(q); L=(q-p).length; nl=min(r*nose*1.6,L*.35)/L
        s.lathe(p,q,[(0,r*.75),(.01,r),(1-nl,r)],10,mat,m=m)
        s.lathe(p,q,[(1-nl,r),(1-nl*.45,r*.72),(1-nl*.1,r*.25),(1,.005)],10,tip,m=m)
        d=(q-p).normalized(); a=d.cross((0,0,1)) if abs(d.z)<.9 else d.cross((1,0,0)); a.normalize(); c=d.cross(a)
        for i in range(fins):
            t=math.pi*(2*i/fins+.25); o=a*math.cos(t)+c*math.sin(t); w=d.cross(o)*r*.08
            b0=p+d*.02*L; pts=[b0,b0+d*r*3,b0+d*r*1.4+o*r*fin,b0+o*r*fin]
            s.add([tuple(k-w) for k in pts]+[tuple(k+w) for k in pts],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,0,m)
    def grille(s,c,d,n=6,mat='dark'):
        s.box(c,d,mat,0)
        for i in range(n): s.box((c[0]-d[0]/2+d[0]*(i+.5)/n,c[1],c[2]+d[2]/2+.01),(d[0]/n*.45,d[1]*.94,.05),'metal',0)
    def hatch(s,c,r=.33,mat=None): s.lathe(c,(c[0],c[1],c[2]+.1),[(0,r*1.12),(.4,r*1.12),(.45,r),(1,r*.85)],12,mat)
    def mg(s,c,L=1.2):
        x,y,z=c; s.cyl((x,y,z-.3),(x,y,z),.05,mat='dark',n=6); s.box((x,y,z+.05),(.55,.13,.17),'dark',.01); s.cyl((x+.2,y,z+.07),(x+L,y,z+.07),.035,mat='dark',n=6); s.box((x,y+.17,z+.02),(.22,.18,.2),'olive',.01)
    # ---- output
    def finish(s,col=None):
        R=Matrix.Rotation(-math.pi/2,4,'Z'); col=col or bpy.context.scene.collection
        root=bpy.data.objects.new(s.name,None); root.empty_display_size=1; col.objects.link(root); obs={}
        root['faction']=FACTIONS[s.fac]['name']
        for n,P in s.parts.items():
            pv=P['pivot']; me=bpy.data.meshes.new(f'{s.name}_{n}')
            me.from_pydata([R@(v-pv) for v in P['v']],[],P['f'])
            keys=list(dict.fromkeys(P['m']))
            for k in keys: me.materials.append(material(k,s.fac))
            if P['f']:
                me.polygons.foreach_set('material_index',[keys.index(k) for k in P['m']])
                uv=me.uv_layers.new(name='UVMap'); co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)+np.array(R@pv)
                nr=np.zeros(len(me.polygons)*3); me.polygons.foreach_get('normal',nr); nr=np.abs(nr.reshape(-1,3))
                lt=np.zeros(len(me.polygons),int); me.polygons.foreach_get('loop_total',lt)
                vi=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',vi)
                ax=np.repeat(np.argmax(nr*np.array([1,1,1.15]),1),lt); tl=np.repeat([TILE.get(k,5.) for k in P['m']],lt)
                p=co[vi]; u=np.where(ax==0,p[:,1],p[:,0]); w=np.where(ax==2,p[:,1],p[:,2])
                uv.data.foreach_set('uv',(np.stack([u,w],1)/tl[:,None]).ravel())
                me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(32))
            me.validate(); ob=bpy.data.objects.new(f'{s.name}_{n}',me); col.objects.link(ob); obs[n]=(ob,pv)
        for n,P in s.parts.items():
            ob,pv=obs[n]; par=P['parent']
            if par is None: ob.parent=root; ob.location=R@pv
            else: ob.parent=obs[par][0]; ob.location=R@(pv-obs[par][1])
        return root
