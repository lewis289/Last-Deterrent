"""Super weapon structures, one per faction (plus the Thor satellite as its own model)."""
from kit import Unit
from land import truck,jacks,bed
import math
C,S=lambda d:math.cos(math.radians(d)),lambda d:math.sin(math.radians(d))

def pad(u,r=20,n=8,h=1.2,ph=22.5,inner=.8):
    P=lambda q:[(q*C(360*i/n+ph),q*S(360*i/n+ph)) for i in range(n)]
    u.slab(P(r),0,h*.6,P(r*.985),'concrete2',.1,False); u.slab(P(r*.95),h*.6,h,P(r*.93),'concrete',.1,False)
    for i in range(n):
        a=360*(i+.5)/n+ph; e=r*.93*C(180/n)
        with u.at((0,0,h),rz=a):
            u.box((e-.75,0,.03),(.7,r*.42,.06),'team',0)
            for k in range(-3,4): u.box((e-1.7,k*r*.06,.03),(.5,r*.03,.05),'yellow' if k%2 else 'black',0)
        with u.at((0,0,0),rz=360*i/n+ph): u.cyl((r*.955,0,h*.5),(r*.955,0,h+.9),.28,.22,8,'dark'); u.cyl((r*.955,0,h+.9),(r*.955,0,h+1.15),.24,mat='lamp',n=8)
    return h
def bunker(u,x,y,z,l=6,w=4,h=2.6,rz=0,roof='team'):
    with u.at((x,y,z),rz=rz):
        u.box((0,0,h/2),(l,w,h),None,.12,top=(.92,.9)); u.box((0,0,h+.02),(l*.6,w*.5,.12),roof,.02); u.box((l/2-.08,0,h*.42),(.3,1.3,h*.75),'dark',.03); u.box((l/2-.2,0,h*.9),(.5,1.8,.16),'metal',.02)
        for i in range(3): u.box((-l*.28+l*.28*i,w/2-.08,h*.6),(l*.16,.25,.5),'glass',.02,m=True)
        u.grille((-l*.3,0,h+.06),(l*.18,w*.6,.1),4); u.cyl((l*.38,w*.3,h),(l*.38,w*.3,h+2.4),.05,mat='dark',n=6)
def container(u,x,y,z,rz=0,l=6,mat=None,glow=None):
    with u.at((x,y,z),rz=rz):
        u.box((0,0,1.45),(l,2.4,2.5),mat,.06); u.box((0,0,.12),(l*.96,2.1,.24),'dark',0)
        for i in range(int(l/.6)): u.box((-l/2+.5+.6*i,1.22,1.45),(.14,.08,2.1),mat,0,m=True)
        for i in (0,1): X=-l*.22+l*.44*i; u.cyl((X,0,2.7),(X,0,2.95),.85,mat='dark',n=16); u.cyl((X,0,2.95),(X,0,3.0),.68,mat='metal',n=12)
        if glow: u.box((l/2+.02,0,1.7),(.06,1.4,.35),glow,0)
def cable(u,pts,r=.16,mat='black'):
    for a,b in zip(pts,pts[1:]): u.cyl(a,b,r,mat=mat,n=7)
def dish(u,R,depth,mat='white',n=24,k=6):
    f=[(depth*(i/k)**2,R*i/k) for i in range(k+1)]; f[0]=(0,.02)
    u.lathe((0,0,0),(1,0,0),[(a-.18,b) for a,b in f]+[(a,b*.99) for a,b in f[::-1]],n,mat,rel=False)

def thor():
    u=Unit('US_Super_ThorUplink','US'); h=pad(u,20)
    u.lathe((0,0,h),(0,0,h+1),[(0,6.5),(1.6,5.8),(1.7,4.6),(4.2,3.8),(4.3,4.2),(4.9,4.2)],16,None,rel=False)
    for i in range(8):
        with u.at((0,0,h),rz=45*i): u.box((5.3,0,1.6),(1.6,.7,3.0),'concrete2',.08,top=(.3,.9),sh=(-.6,0)); u.box((4.05,0,3.2),(.3,1.2,.8),'plasma' if i%2 else 'glass',.02)
    with u.part('Azimuth',(0,0,h+4.9)):
        u.cyl((0,0,h+4.9),(0,0,h+5.7),3.7,mat='dark',n=24)
        for s in (1,-1): u.prof([(-1.9,h+5.6),(1.9,h+5.6),(.8,h+10.6),(-.8,h+10.6)],hw=.45,y=2.7*s); u.cyl((0,2.1*s,h+9.8),(0,3.5*s,h+9.8),.8,mat='metal',n=14)
        with u.part('Dish',(0,0,h+9.8),'Azimuth'), u.at((0,0,h+9.8),el=52):
            u.box((-1.2,0,0),(2.6,3.6,2.6),None,.2); u.cyl((-.2,0,0),(1.4,0,0),1.6,2.2,16,'dark')
            with u.at((1.4,0,0)):
                dish(u,9.2,3.2)
                for i in range(12):
                    a=30*i; u.cyl((-1.0,1.4*C(a),1.4*S(a)),(2.35,8.8*C(a),8.8*S(a)),.12,mat='grey',n=5)
                u.lathe((3.1,0,0),(3.45,0,0),[(0,9.3),(1,9.3)],24,'team') if False else None
                for i in range(24):
                    with u.at((3.12,0,0),rx=15*i): u.box((0,0,9.15),(.5,2.42,.3),'team' if i%3 else 'white',0)
                for i in range(3): a=120*i+90; u.cyl((2.2,6.8*C(a),6.8*S(a)),(7.6,.4*C(a),.4*S(a)),.13,mat='metal',n=6)
                u.cyl((7.2,0,0),(8.3,0,0),.75,.55,12,'dark'); u.cyl((7.0,0,0),(7.2,0,0),.4,.7,12,'plasma')
    for a,l in ((100,7),(-100,7)): bunker(u,12.6*C(a),12.6*S(a),h,l,4.4,2.8,a)
    for a in (180,150,-150): container(u,13*C(a),13*S(a),h,a+90,5,None,'plasma'); cable(u,[(11.5*C(a),11.5*S(a),h+.2),(5.5*C(a),5.5*S(a),h+.2)],.22)
    for s in (1,-1):   # small tracking dishes
        with u.at((12.5,8*s,h),rz=20*s): u.cyl((0,0,0),(0,0,2.2),.4,.3,10,None); 
        with u.at((12.5,8*s,h+2.4),el=40,rz=20*s): dish(u,1.9,.7,'white',16,4); u.cyl((0,0,0),(1.5,0,0),.07,mat='dark',n=6)
    u.disc((12.8,0,h),3.2,'dark',.05,24); u.star((12.8,0,h+.05),2.8,'white',h=.03)
    return u
def thorsat():
    u=Unit('US_Super_ThorSatellite','US','air')
    u.slab([(4,1.6),(3,2.4),(-3,2.4),(-4,1.6),(-4,.001)],-1.6,1.8,[(3.6,1.4),(2.7,2.1),(-2.7,2.1),(-3.6,1.4),(-3.6,.001)],'white',.12); u.box((0,0,1.85),(4.6,2.8,.3),'gold',.05); u.box((0,2.3,0),(4,.3,2.0),'team',.05,m=True); u.insignia((0,0,2.0),1.0)
    for x in (1,-1):   # rod magazine: 12 tungsten rods, pointing at the ground
        u.lathe((1.9*x,0,-1.4),(1.9*x,0,-3.0),[(0,1.75),(1,1.75)],6,'dark')
        for i in range(6): a=60*i; X,Y=1.9*x+1.05*C(a),1.05*S(a); u.cyl((X,Y,-1.5),(X,Y,-8.2),.3,mat='steel',n=10); u.cyl((X,Y,-8.2),(X,Y,-9.8),.3,.02,10,'steel'); u.cyl((X,Y,-3.05),(X,Y,-3.3),.38,mat='team',n=10)
    for s in (1,-1):
        with u.part('Solar'+('L' if s>0 else 'R'),(0,2.4*s,.6)):
            u.cyl((0,2.4*s,.6),(0,4.4*s,.6),.18,mat='metal',n=8)
            for i in range(4):
                y=(5.9+3.3*i)*s; u.box((0,y,.6),(5.4,3.1,.12),'metal',.02); 
                for a in range(4):
                    for b in range(2): u.box((-2+1.33*a,y-.75+1.5*b,.68),(1.22,1.38,.06),'solar',0)
    with u.at((4.2,0,.4),el=-35): dish(u,1.6,.6,'white',18,4); u.cyl((0,0,0),(1.3,0,0),.08,mat='dark',n=6)
    for s in (1,-1): u.lathe((-3.9,1.0*s,0),(-5.0,1.0*s,0),[(0,.3),(1,.65)],12,'metal'); u.cyl((-5.0,1.0*s,0),(-5.03,1.0*s,0),.5,mat='plasma',n=12)
    return u

def poseidon():
    u=Unit('Russia_Super_PoseidonPen','Russia'); h=2.4
    for s in (1,-1):
        u.box((0,10.2*s,h/2),(40,10,h),'concrete',.15); u.box((0,5.25*s,h-.25),(40,.5,.5),'yellow',.03); u.box((0,15.1*s,h+.03),(38,.6,.06),'team',0)
        for i in range(8): u.box((-17.5+5*i,5.1*s,h*.45),(.7,.35,1.6),'rubber',.06); u.cyl((-17.5+5*i,6.4*s,h),(-17.5+5*i,6.4*s,h+.55),.28,.36,8,'dark')
        u.box((0,8.4*s,h+.06),(38,.22,.14),'metal',0); u.box((0,12.4*s,h+.06),(38,.22,.14),'metal',0)
    u.box((-20.5,0,h/2),(5,30.4,h),'concrete',.15); u.box((-.2,0,.2),(36,10.4,.1),'water',0); u.box((-.2,0,-.15),(40,10.4,.3),'concrete2',0)
    # command blockhouse
    u.slab([(-18.6,9),(-23,9),(-23,.001)],h,h+7,[(-19.6,8),(-22.6,8),(-22.6,.001)],None,.15) ; u.slab([(-18.4,5),(-22.5,5),(-22.5,.001)],h+7,h+10.5,[(-19.4,4.2),(-22,4.2),(-22,.001)],None,.12)
    for i in range(7): u.box((-18.75,-4.0+1.33*i,h+8.8),(.3,1.1,1.0),'glass',.02)
    u.box((-18.6,0,h+2.6),(.5,7.5,4.6),'dark',.05); u.star((-21,0,h+10.5),2.0,'red',h=.12)
    for s in (1,-1): u.box((-19.0,6.8*s,h+4),(.25,1.8,4.5),'team',.03); u.cyl((-21,7*s,h+7),(-21,7*s,h+13),.12,.05,6,'dark')
    with u.part('Radar',(-21,0,h+11.4)): u.cyl((-21,0,h+10.5),(-21,0,h+11.4),.25,mat='dark',n=8); u.box((-21,0,h+12.1),(.5,6,1.5),'dark',.08)
    # gantry crane straddling the basin
    with u.part('Gantry',(4,0,h)):
        for x in (1.0,7.0):
            for s in (1,-1): u.cyl((x,8.4*s,h+.4),(x+(4-x)*.25,7.4*s,h+9.4),.42,.36,8,'yellow'); u.box((x,8.4*s,h+.4),(1.6,.7,.7),'dark',.06)
            u.box((x+(4-x)*.25,0,h+9.7),(.8,17,1.1),'yellow',.05)
        for s in (1,-1): u.box((4,8.1*s,h+3),(5.6,.3,.35),'yellow',.03); u.box((4,7.45*s,h+9.4),(5.4,.5,.5),'yellow',.03)
        u.box((4,0,h+10.5),(5.4,3.4,1.2),'dark',.08); u.box((4,3.4,h+10.6),(3,2,1.6),None,.08); u.box((4,0,h+11.15),(3.2,2.2,.1),'team',0)
        for x in (2.4,5.6): u.cyl((x,0,h+9.9),(x,0,4.6),.07,mat='dark',n=5); u.box((x,0,4.6),(.6,2.6,.4),'yellow',.05)
    with u.part('Torpedo',(2,0,2.5)):
        z=2.5; r=1.7; k=[(0,.35),(.05,.62),(.13,.92),(.2,1),(.8,1),(.86,.97),(.91,.86),(.955,.64),(.985,.36),(1,.02)]
        u.lathe((-11,0,z),(14.5,0,z),[(t,r*q) for t,q in k[:5]],20,'black'); u.lathe((-11,0,z),(14.5,0,z),[(t,r*q) for t,q in k[4:]],20,'red')
        for x in (-3,3,8): u.lathe((x,0,z),(x+.5,0,z),[(0,r*1.02),(1,r*1.02)],20,'team' if x==3 else 'metal')
        for a in (45,135,225,315): u.wing((-7.6,-10.4,r*.7*C(a),z+r*.7*S(a)),(-9.2,-10.8,r*1.75*C(a),z+r*1.75*S(a)),(.3,.14),'black',m=False)
        u.lathe((-10.6,0,z),(-12.2,0,z),[(0,1.35),(.5,1.4),(1,1.1)],18,'metal'); u.cyl((-12.2,0,z),(-12.24,0,z),.85,mat='heat',n=14)
        for s in (1,-1): u.prof([(-4,z+.35),(2,z+.35),(2.4,z),(2,z-.35),(-4,z-.35)],hw=.12,y=r*s,mat='grey',b=.02)
    for x in (-6,0,8): u.box((x,0,.7),(1.2,4.2,.9),'metal',.08); u.box((x,1.7,1.5),(1,.5,1.4),'metal',.05,m=True)
    for i in range(2): container(u,-9+8*i,13.2,h,0,6,None); bunker(u,-8+9*i,-13.2,h,6,3.6,2.6,90 if False else 0)
    u.cyl((14,12,h),(14,12,h+3.4),2,mat='grey',n=18); u.lathe((14,12,h+3.4),(14,12,h+4),[(0,2),(1,.2)],18,'grey'); cable(u,[(14,10,h+.6),(14,7,h+.6),(4,7,h+.6)],.18,'metal')
    u.box((15,-12.5,h+.05),(6,5,.08),'dark',0); u.star((15,-12.5,h+.09),2.2,'red',h=.04)
    for s in (1,-1): u.cyl((19.3,14.5*s,h),(19.3,14.5*s,h+6),.35,.2,8,None); u.box((19.3,14.5*s,h+6.2),(.6,1.8,.7),'lamp',.05)
    return u

def ironbeam():
    u=Unit('Israel_Super_IronBeamCitadel','Israel'); h=pad(u,19,6,ph=0)
    H=lambda q,ph=0:[(q*C(60*i+ph),q*S(60*i+ph)) for i in range(6)]
    u.slab(H(9),h,h+3.2,H(7.6),None,.15,False); u.slab(H(6.6),h+3.2,h+8.5,H(4.6),None,.12,False); u.slab(H(5.4),h+8.5,h+9.6,H(5.4),'dark',.08,False)
    for i in range(6):
        with u.at((0,0,h),rz=60*i+30): 
            u.box((6.0,0,4.9),(1.0,1.5,4.0),'dark',.08,top=(.8,.8),sh=(-.9,0)); u.box((6.15,0,4.9),(.9,.6,3.2),'laser',.02,top=(.9,.9),sh=(-.72,0)); u.box((7.3,0,2.0),(.7,4.2,1.0),'team',.04)
    with u.part('Azimuth',(0,0,h+9.6)):
        u.cyl((0,0,h+9.6),(0,0,h+10.5),4.2,mat='metal',n=24); u.box((0,0,h+10.9),(5.2,7.4,1.0),None,.15)
        for s in (1,-1): u.prof([(-2.3,h+11.2),(2.3,h+11.2),(1.4,h+15.8),(-1.4,h+15.8)],hw=.6,y=3.5*s,b=.1); u.cyl((0,2.8*s,h+14.6),(0,4.5*s,h+14.6),1.15,mat='dark',n=16); u.cyl((0,4.5*s,h+14.6),(0,4.6*s,h+14.6),.7,mat='team',n=16)
        with u.part('Director',(0,0,h+14.6),'Azimuth'), u.at((0,0,h+14.6),el=28):
            u.ball((0,0,0),2.9,None,20,k=10); u.lathe((1.2,0,0),(5.2,0,0),[(0,2.6),(.3,2.5),(.95,2.5),(1,2.7)],22,None); u.lathe((5.1,0,0),(5.4,0,0),[(0,2.75),(1,2.75)],22,'team'); u.cyl((5.4,0,0),(5.45,0,0),2.35,mat='black',n=22); u.cyl((5.45,0,0),(5.6,0,0),1.75,1.6,20,'laser'); u.cyl((5.6,0,0),(5.75,0,0),.5,mat='dark',n=12)
            for a in (60,180,300): u.cyl((1.4,2.9*C(a),2.9*S(a)),(5.0,2.9*C(a),2.9*S(a)),.55,mat='dark',n=12); u.cyl((5,2.9*C(a),2.9*S(a)),(5.05,2.9*C(a),2.9*S(a)),.42,mat='glass',n=12)
            u.box((-2.7,0,0),(2.0,3,2.8),'dark',.2)
    for i in range(3):   # three satellite beam directors
        a=120*i+60; x,y=12.6*C(a),12.6*S(a)
        with u.at((x,y,h),rz=a):
            u.box((0,0,1.3),(4.6,3.2,2.6),None,.12,top=(.85,.85)); u.cyl((0,0,2.6),(0,0,3.2),1.1,mat='dark',n=16); u.ball((0,0,4.0),1.1,None,14); 
            with u.at((0,0,4.0),el=30): u.cyl((.3,0,0),(1.7,0,0),.9,mat=None,n=16); u.cyl((1.7,0,0),(1.76,0,0),.7,mat='laser',n=16)
        cable(u,[(10.4*C(a),10.4*S(a),h+.25),(8*C(a),8*S(a),h+.25)],.3)
    for i in range(3): a=120*i; container(u,13.2*C(a),13.2*S(a),h,a+90,6,None,'laser'); cable(u,[(11.8*C(a),11.8*S(a),h+.25),(8*C(a),8*S(a),h+.25)],.3)
    u.star((15.9*C(30),15.9*S(30),h),1.0,'white',6,.577,.05)
    return u

def railgun():
    u=Unit('Japan_Super_RailgunBattery','Japan'); h=pad(u,20,8)
    u.lathe((0,0,h),(0,0,h+1),[(0,9.5),(1.4,8.8),(1.5,7.6),(3.0,7.2)],24,'concrete2',rel=False)
    for i in range(12): 
        with u.at((0,0,h),rz=30*i): u.box((8.3,0,1.6),(1.1,1.7,1.4),'dark',.08); u.box((8.88,0,1.7),(.08,1.1,.35),'plasma',0)
    with u.part('Turret',(0,0,h+3)):
        u.cyl((0,0,h+3),(0,0,h+3.8),6.4,mat='metal',n=28)
        u.slab([(6.2,1.8),(3.6,5.2),(-5.2,5.4),(-7.6,3.6),(-7.6,.001)],h+3.8,h+9.4,[(3.2,1.7),(1.8,3.4),(-4.6,3.6),(-6.6,2.6),(-6.6,.001)],None,.18)
        u.box((-1.6,4.75,h+6.2),(4.4,.6,2.4),'team',.08,m=True); u.grille((-4.6,0,h+9.45),(2.6,4.2,.12),7); u.disc((-1.2,0,h+9.4),1.8,'white',.08,24); u.disc((-1.2,0,h+9.4),1.4,'red',.12,24)
        for s in (1,-1): u.cyl((-6.2,2.0*s,h+9.2),(-6.2,2.0*s,h+12.5),.1,.04,6,'dark'); u.box((-6.3,4.6*s,h+5.6),(2.6,1.2,2.6),'dark',.1)
        with u.part('Barrel',(2.6,0,h+6.9),'Turret'), u.at((2.6,0,h+6.9),el=22):
            u.box((1.4,0,0),(5.2,3.0,3.2),None,.2,top=(.9,.85)); u.box((4.6,0,0),(3,2.4,2.5),'dark',.15)
            for s in (1,-1): u.box((14.5,0,.78*s),(24,1.5,.62),None,.08); u.box((14.6,0,.42*s),(23.8,.7,.12),'gold',0)
            u.box((14.0,0,0),(22,.34,.34),'plasma',0)
            for i in range(8): x=6.4+2.75*i; w=2.5-.09*i; u.box((x,0,0),(.75,w,w+.35),'grey' if i%3 else 'team',.1); u.box((x,w/2+.05,0),(.4,.16,.9),'plasma',0,m=True)
            u.box((26.3,.75,0),(1.3,.45,2.6),'dark',.08,m=True)
            u.cyl((3,1.4,-1.5),(12,.9,-1.0),.22,mat='black',n=8,m=True)
        for s in (1,-1): u.cyl((3.8,1.2*s,h+4.4),(7.6,1.0*s,h+7.6),.35,.28,10,'steel')
    for i in range(6):   # capacitor banks
        a=45+36*i+ (0 if i<3 else 90-18); a=[62,98,134,-62,-98,-134][i]; x,y=14*C(a),14*S(a)
        with u.at((x,y,h),rz=a):
            u.box((0,0,.3),(5,4.6,.6),'dark',.06)
            for p in range(3):
                for q in range(2): X,Y=-1.5+1.5*p,-1.1+2.2*q; u.cyl((X,Y,.6),(X,Y,3.6),.62,mat='white',n=12); u.cyl((X,Y,3.6),(X,Y,3.9),.4,mat='gold',n=10); u.lathe((X,Y,2.6),(X,Y,2.9),[(0,.65),(1,.65)],12,'team')
            u.box((0,-1.1,4.0),(3.6,.2,.16),'gold',0); u.box((0,1.1,4.0),(3.6,.2,.16),'gold',0)
        cable(u,[(11.6*C(a),11.6*S(a),h+.3),(8.6*C(a),8.6*S(a),h+.6)],.3)
    bunker(u,-14.2,0,h,6,4.6,3,180); 
    return u

def hwasong():
    u=Unit('NKorea_Super_Hwasong17','NKorea'); L=29; W=3.6; ax=[12.2-2.35*i for i in range(11)]; h=0
    u.slab([(17,9),(12,13),(-20,13),(-24,9),(-24,.001)],-.02,.5,[(16.6,8.8),(11.8,12.6),(-19.8,12.6),(-23.6,8.8),(-23.6,.001)],'concrete',.1)
    for s in (1,-1): u.box((-3,11.9*s,.53),(28,.6,.06),'team',0); [u.box((-15+3*i,10.9*s,.53),(1.5,.45,.05),'yellow' if i%2 else 'black',0) for i in range(10)]
    u.disc((-17.6,0,.5),4.6,'dark',.06,28); u.disc((-17.6,0,.52),3.4,'concrete2',.08,28)
    with u.at((0,0,.5)):
        yc=W/2-.3
        for x in ax: u.wheel((x,yc,.78),.78,.55,'olive'); u.cyl((x,-yc,.78),(x,yc,.78),.13,mat='dark',n=6)
        u.box((-.4,0,1.55),(28.4,1.7,.7),'dark',.05); u.box((-1.2,0,1.95),(25.6,W,.3),None,.05); u.box((-1.2,W/2-.1,1.62),(25.4,.12,.5),None,.02,m=True)
        for s in (1,-1): # split cab either side of the missile nose
            u.prof([(11.6,1.0),(14.9,1.0),(15.2,1.4),(15.05,2.2),(14.3,3.35),(11.6,3.35)],hw=.68,y=1.3*s,b=.06); u.add([(15.09,s*.75,2.25),(15.09,s*1.85,2.25),(14.42,s*1.85,3.2),(14.42,s*.75,3.2),(15.0,s*.75,2.25),(15.0,s*1.85,2.25),(14.3,s*1.85,3.2),(14.3,s*.75,3.2)],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'glass')
            u.box((13.4,1.98*s,2.7),(1.4,.06,.7),'glass',.02); u.box((15.2,1.3*s,1.55),(.1,.7,.25),'lamp',.02); u.box((12.9,1.3*s,3.38),(1.6,.9,.06),'team',0)
            for i in range(5): u.box((8.5-4*i,1.45*s,2.5),(3.2,.6,.8),'olive',.06)
        u.box((15.1,0,1.2),(.3,3.7,.45),'dark',.05)
        for x in (10.2,-13.6): u.cyl((x,W/2+.25,.05),(x,W/2+.25,1.9),.2,mat='steel',n=8,m=True); u.box((x,W/2+.25,.08),(.9,.8,.16),'dark',.03,m=True)
        with u.part('Erector',(-14.2,0,2.3)):   # raised cradle
            for s in (1,-1): u.box((-14.6,1.15*s,12.5),(.5,.35,20.5),None,.05)
            for i in range(8): u.box((-14.6,0,3.2+2.7*i),(.4,2.4,.35),None if i%3 else 'team',.04)
            for z in (7,15,21): 
                for i in range(7): a=90+30*i-0; a=-90+30*i; u.box((-17.4+1.6*C(a),1.6*S(a),z),(.35,.9,.5),'metal',.04) if C(a)>.2 else None
                u.box((-15.4,1.35,z),(2.0,.25,.5),'metal',.04,m=True)
        for s in (1,-1): u.cyl((-5.5,1.0*s,2.1),(-10.2,1.05*s,8.6),.42,mat='olive',n=10); u.cyl((-10.2,1.05*s,8.6),(-14.4,1.1*s,14.4),.27,mat='steel',n=10)
        # launch table
        u.box((-17.4,0,.75),(3.6,3.6,.4),'metal',.08); [u.cyl((-17.4+1.5*a,1.5*b,0),(-17.4+1.5*a,1.5*b,1.4),.22,mat='dark',n=8) for a in (1,-1) for b in (1,-1)]
        with u.part('Missile',(-17.4,0,1.4)):
            x=-17.4; r=1.35; z=1.6
            for a in (45,135,225,315): u.lathe((x+.6*C(a),.6*S(a),z+.5),(x+.6*C(a),.6*S(a),z-.35),[(0,.28),(1,.5)],10,'metal'); u.cyl((x+.6*C(a),.6*S(a),z-.33),(x+.6*C(a),.6*S(a),z-.36),.36,mat='heat',n=10)
            u.lathe((x,0,z),(x,0,z+1),[(.2,r),(15.4,r)],20,'missile',rel=False); u.lathe((x,0,z),(x,0,z+1),[(15.4,r*1.01),(15.9,r*1.01)],20,'dark',rel=False); u.lathe((x,0,z),(x,0,z+1),[(15.9,r),(21,r),(21.6,r*.88),(22.6,r*.86)],20,'missile',rel=False)
            u.lathe((x,0,z),(x,0,z+1),[(22.6,r*.86),(24,r*.7),(25.2,r*.42),(25.9,.05)],20,'team',rel=False)
            for q in (.3,8,20.2): u.lathe((x,0,z),(x,0,z+1),[(q,r*1.012),(q+.4,r*1.012)],20,'red' if q>1 else 'black',rel=False)
            for i in range(8): u.box((x+r*C(45*i),r*S(45*i),z+15.65),(.12,.12,1.3),'metal',0)
            u.box((x-r*.98,0,z+11),(.12,.35,17*.5),'grey',.02)
    bunker(u,8,-9,.5,6,3.6,2.4,0); container(u,-4,9.6,.5,0,6,'olive'); container(u,4,9.6,.5,0,6,'olive')
    u.disc((13.4,-9,.5),2,'dark',.05); u.star((13.4,-9,.55),1.7,'red',h=.04)
    return u

def hurricane():
    u=Unit('China_Super_HurricaneHPM','China'); h=pad(u,20,8)
    u.lathe((0,0,h),(0,0,h+1),[(0,7.5),(2.0,6.6),(2.1,5.6),(5.4,4.4),(5.5,4.9),(6.3,4.9)],8,None,rel=False,ph=.5)
    for i in range(8):
        with u.at((0,0,h),rz=45*i): u.box((5.35,0,3.6),(.8,.8,2.6),'plasma',.03,sh=(-.42,0)); u.box((6.9,0,1.0),(1.0,3.0,1.4),'dark' if i%2 else 'team',.08,top=(.5,.9))
    with u.part('Azimuth',(0,0,h+6.3)):
        u.cyl((0,0,h+6.3),(0,0,h+7.2),4.2,mat='metal',n=24); u.box((-.6,0,h+7.9),(5.2,8,1.6),None,.15)
        for s in (1,-1): u.prof([(-2.6,h+8),(1.4,h+8),(.6,h+14.2),(-1.2,h+14.2)],hw=.55,y=3.7*s,b=.1); u.cyl((-.3,3.0*s,h+13),(-.3,4.7*s,h+13),1.0,mat='dark',n=14)
        with u.part('Array',(-.3,0,h+13),'Azimuth'), u.at((-.3,0,h+13),el=18):
            u.box((-1.0,0,0),(2.4,5.4,5.0),'dark',.2); u.box((-2.7,0,0),(1.4,3.4,3.2),None,.15)
            def face(w,H,nx,ny):
                P=[(w/2-1.4,-H/2),(w/2,-H/2+1.4),(w/2,H/2-1.4),(w/2-1.4,H/2)]; Q=P+[(-a,b) for a,b in reversed(P)]; n=len(Q)
                for x0,x1,k,m in ((0,.9,1,None),(.9,1.0,.94,'dark')): u.add([(x0,a*k,b*k) for a,b in Q]+[(x1,a*k,b*k) for a,b in Q],[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,.05 if m is None else 0)
                for i in range(nx):
                    for j in range(ny):
                        y,z=(i-(nx-1)/2)*w*.86/nx,(j-(ny-1)/2)*H*.86/ny
                        if abs(y)>w/2-1.9 and abs(z)>H/2-1.7: continue
                        u.box((1.06,y,z),(.16,w*.7/nx,H*.7/ny),'plasma' if i%2==j%2==0 or (i%2 and j%2) else 'steel',0)
            with u.at((.4,0,0)): face(9,11,8,10); u.box((.5,0,5.75),(.8,5,.5),'team',.05); u.box((.5,0,-5.75),(.8,5,.5),'team',.05)
            for s,n in ((1,'L'),(-1,'R')):
                with u.at((.9,4.8*s,0),rz=-28*s), u.at((0,2.9*s,0)): face(5.2,8.6,4,8); u.box((-.4,0,0),(.8,3,.6),'metal',.05)
            for a in (-2.4,0,2.4): u.cyl((-1.2,a,2.6),(-1.2,a,5.6),.3,mat='steel',n=8)
    for a in (55,-55,125,-125): container(u,13.6*C(a),13.6*S(a),h,a+90,7,None,'plasma'); cable(u,[(12*C(a),12*S(a),h+.3),(7*C(a),7*S(a),h+.9)],.32,'gold')
    for s in (1,-1): u.lathe((-1,14.4*s,h),(-1,14.4*s,h+1),[(0,2.2),(2.5,1.6),(4.6,1.5),(5.6,1.8)],16,'concrete',rel=False); u.cyl((-1,14.4*s,h+5.6),(-1,14.4*s,h+5.65),1.5,mat='dark',n=16)
    bunker(u,-14.2,0,h,6.5,5,3,180); u.disc((13.8,0,h),2.9,'dark',.05,24); u.star((13.8,0,h+.05),2.5,'red',h=.04); 
    return u
ALL=[thor,thorsat,poseidon,ironbeam,railgun,hwasong,hurricane]
