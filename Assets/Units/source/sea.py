"""Naval units. Waterline is z=0."""
from kit import Unit
import math

def hull(u,L,B,F,D,flare=1.12,bow=.24,stern=.8,rake=.05,sheer=1.35,deck='deck',n=17,wl_bow=0,chine=False):
    """returns deck height function. F freeboard, D draught"""
    R=[]; a=L/2
    def hw(t):   # t 0 stern .. 1 bow
        if t<.22: return stern+(1-stern)*math.sin(t/.22*math.pi/2)
        if t>1-bow*1.9: q=(t-(1-bow*1.9))/(bow*1.9); return max(.012,(1-q**2.1))
        return 1
    dz=lambda x:F*(1+(sheer-1)*max(0,((x+a)/L-.55)/.45)**2)
    ts=[i/(n-1) for i in range(n)]; ts=ts[:-1]+[.965,1.0]
    for t in ts:
        x=-a+L*t; w=hw(t)*B/2; wd=min(B/2,w*flare+ (B*.05*(t>.6)*(1-t)*2.5)) if t<.999 else .1; wl=max(w*.94,.05); xb=x-(L*rake*max(0,(t-.75)/.25)**1.5)
        dd=D*(1 if t<.86 else max(.25,1-(t-.86)*4.5)) if t>.12 else D*(.45+.55*t/.12); z=dz(x)
        xm=x-(L*rake*.45*max(0,(t-.75)/.25)**1.5)
        half=[(x,0,z),(x,wd,z),(xm,(wd*.45+wl*.55) if not chine else max(wd,wl)*1.0,z*.45),(xb,wl,.0),(xb,wl*.97,-.12*D),(xb,wl*.78,-dd*.75),(xb,wl*.12,-dd)]
        R.append(half+[(p[0],-p[1],p[2]) for p in half[:0:-1]])
    def mats(j,i): return deck if i in(0,12) else ('black' if i in(3,9) else 'antifoul' if 3<i<9 else u.skin)
    u.loft(R,None,0,mats=mats)
    # bulwark edge
    return dz,lambda x:min(B/2,hw((x+a)/L)*B/2*flare)
def blk(u,x0,x1,w,z0,z1,fs=.0,rs=.0,ws=.12,mat=None,b=.08,w1=None):
    """tumblehome superstructure block; fs/rs = front/rear rake in m, ws width lost per metre of height"""
    h=z1-z0; wt=max(.3,(w1 if w1 is not None else w-2*ws*h))
    u.slab([(x1,w/2*.86),(x1-min(1.6,(x1-x0)*.2),w/2),(x0,w/2),(x0,.001)],z0,z1,[(x1-fs,wt/2*.84),(x1-fs-min(1.6,(x1-x0)*.2),wt/2),(x0+rs,wt/2),(x0+rs,.001)],mat,b)
    n=int((x1-x0)/3.2)          # doors, vents and lockers on the side walls
    if h>2.5 and x1-x0>6:
        for i in range(n):
            f=(.3,.62,.3,.45)[i%4]; y=w/2+(wt/2-w/2)*f; X=x0+rs*f+1.6+(x1-x0-3.2-(fs+rs)*f)*(i+.5)/n
            u.box((X,y,z0+h*f),((.9,1.7,.8,1.3)[i%4],.16,(1.8,.7,1.8,1.0)[i%4]),('grey','dark','grey','metal')[i%4],.03,m=True)
def tower(u,x0,x1,w,z0,z1,fs,rs,ws,c,ps,pf=.5,rear=True,k=8):
    """octagonal mast block with radar arrays on its corner faces"""
    h=z1-z0; wt=w-2*ws*h; ct=c*wt/w
    P=lambda a,b,q,e:[(b,q/2-e),(b-e,q/2),(a+e,q/2),(a,q/2-e)]
    B,T=P(x0,x1,w,c),P(x0+rs,x1-fs,wt,ct); u.slab(B,z0,z1,T,b=.1)
    for i in ((0,2) if rear else (0,)):
        mb=[(B[i][k_]+B[i+1][k_])/2 for k_ in (0,1)]; mt=[(T[i][k_]+T[i+1][k_])/2 for k_ in (0,1)]
        x,y=[mb[k_]+(mt[k_]-mb[k_])*pf for k_ in (0,1)]; el=math.degrees(math.atan2(math.hypot(mb[0]-mt[0],mb[1]-mt[1]),h)); rz=45 if i==0 else 135
        for q in (1,-1): panel(u,(x,y*q,z0+h*pf),ps,rz*q,el,k)
def windows(u,x,w,z,h=.9): u.box((x,0,z),(.3,w,h),'glass',.02); [u.box((x+.05,-w/2+w*i/7,z),(.3,.18,h),None,0) for i in range(1,7)]
def gun(u,x,z,s=1,L=8,style='round',i=1,el=12):
    with u.part(f'Gun{i}',(x,0,z)):
        u.cyl((x,0,z-.4*s),(x,0,z+.25*s),2.0*s,mat='dark',n=20)
        if style=='stealth': u.slab([(x+2.7*s,.5*s),(x+1.4*s,1.8*s),(x-1.9*s,1.8*s),(x-2.4*s,.001)],z+.2*s,z+3*s,[(x+.6*s,.4*s),(x+.3*s,.9*s),(x-1.3*s,.9*s),(x-1.6*s,.001)],b=.08)
        else: u.slab([(x+2.4*s,1.0*s),(x+1.5*s,1.75*s),(x-1.8*s,1.75*s),(x-2.3*s,.001)],z+.2*s,z+3*s,[(x+1.0*s,.9*s),(x+.4*s,1.35*s),(x-1.4*s,1.35*s),(x-1.8*s,.001)],b=.2*s)
        with u.part(f'Barrel{i}',(x+1.0*s,0,z+1.5*s),f'Gun{i}'), u.at((x+1.0*s,0,z+1.5*s),el=el): u.cyl((0,0,0),(L*.4,0,0),.3*s,.24*s,12,None); u.cyl((L*.3,0,0),(L,0,0),.17*s,.14*s,10,'metal'); u.cyl((L-.5*s,0,0),(L,0,0),.2*s,mat='dark',n=10)
def vls(u,x,z,nx,ny,c=1.0,gap=.25,mat='grey'):
    w=nx*(c+gap)+gap; h=ny*(c+gap)+gap; u.box((x,0,z+.1),(w,h,.35),mat,.05)
    for i in range(nx):
        for j in range(ny): u.box((x-w/2+gap+c/2+i*(c+gap),-h/2+gap+c/2+j*(c+gap),z+.31),(c,c,.12),'dark' if (i+j)%2 else 'metal',.05)
def panel(u,p,s,rz,el=12,k=8,mat='dark'):
    with u.at(p,rz=rz,el=el): u.lathe((-.1,0,0),(.16,0,0),[(0,s*1.12),(1,s*1.05)],k,None,ph=.5); u.lathe((.1,0,0),(.24,0,0),[(0,s*.95),(1,s*.9)],k,mat,ph=.5)
def ciws(u,x,y,z,s=1,i=1,kind='phalanx',rz=0):
    with u.part(f'CIWS{i}',(x,y,z)), u.at((x,y,z),rz=rz,sc=s):
        u.cyl((0,0,0),(0,0,.5),.95,mat=None,n=14)
        if kind=='phalanx': u.box((0,0,1.1),(1.1,1.3,1.3),b=.08); u.lathe((-.1,0,1.6),(-.1,0,3.3),[(0,.6),(.7,.6),(.9,.42),(1,.1)],14,'white')
        elif kind=='searam': u.box((0,0,1.1),(1.0,1.3,1.2),b=.08); u.box((.2,0,2.1),(1.9,1.2,1.0),b=.06); [u.cyl((1.15,(i-1)*.36,1.8+.32*j),(1.18,(i-1)*.36,1.8+.32*j),.13,mat='black',n=8) for i in range(3) for j in range(3)]; u.lathe((-.6,0,2.6),(-.6,0,3.7),[(0,.45),(.7,.45),(1,.1)],12,'white')
        else: u.box((0,0,1.2),(1.7,1.7,1.5),b=.15,top=(.7,.75)); u.cyl((-.3,0,1.9),(-.3,0,2.8),.12,mat='dark',n=8); u.box((-.2,0,2.7),(.3,1.4,.7),'dark',.05)
        if kind!='searam': u.cyl((.4,0,1.15),(2.5,0,1.35),.16,mat='dark',n=10); u.cyl((2.2,0,1.32),(2.35,0,1.335),.24,mat='metal',n=10)
        if kind=='kashtan': [u.cyl((-1,1.15*q,1.2+.4*k),(1.1,1.15*q,1.4+.4*k),.17,mat='olive',n=8) for q in (1,-1) for k in (0,1)]
def launcher(u,x,y,z,n=4,L=5,r=.36,rz=90,el=15):
    with u.at((x,y,z),rz=rz,el=el):
        for i in range(n): u.cyl((-L/2,(i%2-.5)*r*2.3,(i//2)*r*2.2+r),(L/2,(i%2-.5)*r*2.3,(i//2)*r*2.2+r),r,mat='grey',n=10); u.cyl((L/2,(i%2-.5)*r*2.3,(i//2)*r*2.2+r),(L/2+.05,(i%2-.5)*r*2.3,(i//2)*r*2.2+r),r*.8,mat='red',n=10)
        for q in (-L*.3,L*.3): u.box((q,0,r*(n//2)*1.1),(.2,r*5,r*(n//2)*2.4),'metal',.02)
def funnel(u,x,z0,z1,l,w,n=2,rake=1.0):
    blk(u,x-l/2,x+l/2,w,z0,z1,fs=rake,rs=.2,ws=.1)
    for i in range(n): xx=x-rake*.35-l*.22*(n-1)+l*.44*i; u.cyl((xx,0,z1-.1),(xx,0,z1+.9),min(l/n,w)*.3,mat='black',n=12)
    u.box((x-rake/2,0,(z0*.35+z1*.65)),(l*.8,w-.2*(z1-z0)*.65+.12,(z1-z0)*.22),'team',.05)
    u.grille((x-.1,w/2-.6-.1*(z1-z0),z1-.2),(l*.4,.1,.1),4)
def helideck(u,x,z,l,w):
    u.box((x,0,z+.03),(l,w,.06),'dark',0)
    N=28; r=min(l,w)*.36
    for i in range(N):
        t=2*math.pi*(i+.5)/N; 
        with u.at((x+r*math.cos(t),r*math.sin(t),z+.08),rz=math.degrees(t)+90): u.box((0,0,0),(r*.2,.28,.03),'white',0)
    for y in (-r*.35,r*.35): u.box((x,y,z+.08),(r*.95,.35,.03),'white',0)
    u.box((x,0,z+.08),(.35,r*.7,.03),'white',0)
    u.box((x,w/2,z+.08),(l,.25,.03),'team',0,m=True)
def mast(u,x,z,h,r=.5,arms=3,lattice=False):
    if lattice:
        for sx in (1,-1):
            for sy in (1,-1): u.cyl((x+sx*r*2,sy*r*2,z),(x+sx*r*.5,sy*r*.5,z+h),.14,mat='grey',n=6)
        for i in range(5): t=i/5; q=r*(2-1.5*t); u.box((x,0,z+h*t+.1),(q*2,q*2,.14),'grey',0)
    else: u.cyl((x,0,z),(x-h*.08,0,z+h),r,r*.35,10)
    for i in range(arms): t=.4+.2*i; xx=x-h*.08*t*(not lattice); w=h*(.65-.17*i); u.box((xx,0,z+h*t),(.25,w,.2),b=.02); u.cyl((xx,w/2,z+h*t),(xx,w/2,z+h*t+1.1),.08,mat='dark',n=6,m=True)
    u.ball((x-h*.08*(not lattice),0,z+h),r*.8,'white',10,k=6)
def radarbar(u,x,z,w=5,i=1):
    with u.part(f'Radar{i}',(x,0,z)): u.cyl((x,0,z-.6),(x,0,z),.2,mat='dark',n=8); u.box((x,0,z+.5),(.35,w,1.1),'dark',.06); u.box((x-.3,0,z+.2),(.4,w*.4,.3),b=.03)
def rhib(u,x,y,z): u.fus([(x-2.6,.75,.45,.35,z),(x,.95,.45,.45,z),(x+2,.7,.45,.35,z+.1),(x+3,.08,.2,.1,z+.4)],'black',10,y=y); u.box((x-.4,y,z+.4),(3,.9,.3),'grey',.05); u.box((x-.3,y,z+.9),(.7,.6,.8),'dark',.05)
def rails(u,dz,hw,x0,x1,n=14):
    for i in range(n):
        x=x0+(x1-x0)*i/(n-1); u.box((x,hw(x)-.12,dz(x)+.5),(.09,.09,1.0),'grey',0,m=True)
    for i in range(n-1):
        x,y=x0+(x1-x0)*i/(n-1),x0+(x1-x0)*(i+1)/(n-1)
        for s in (1,-1): u.cyl((x,s*(hw(x)-.12),dz(x)+1.0),(y,s*(hw(y)-.12),dz(y)+1.0),.05,mat='grey',n=4)
def anchor(u,L,F): u.box((L*.40,0,F*1.27),(2.0,1.2,.6),'dark',.1); u.cyl((L*.385,1.1,F*1.24),(L*.385,1.1,F*1.24+.8),.35,mat='dark',n=8,m=True)
def props(u,x,y,z,r=1.8,n=5):
    for s in (1,-1):
        u.cyl((x+.6,s*y,z),(x+14,s*y*.8,z+.6),.25,mat='metal',n=8)
        with u.part(f'Prop{"L" if s>0 else "R"}',(x,s*y,z)):
            u.lathe((x+.6,s*y,z),(x-.8,s*y,z),[(0,.5),(1,.12)],10,'gold')
            for i in range(n):
                with u.at((x,s*y,z),rx=360/n*i): 
                    with u.at((0,0,r*.6),rz=35): u.box((0,0,0),(.12,r*.55,r),'gold',.04)
        u.box((x-2.4,s*y,z+.4),(1.8,.25,3.2),'antifoul',.05)

def burke():
    u=Unit('US_Sea_ArleighBurke','US','sea'); L=155; dz,hw=hull(u,L,20,6.2,6.3); F=6.2; rails(u,dz,hw,22,72); anchor(u,L,F); props(u,-66,4,-5)
    gun(u,53,dz(53),1.25,9,'round',1); vls(u,42,dz(42),4,8,.95); u.box((60,0,dz(60)+.05),(6,4,.1),'team',0)
    blk(u,-30,36,18.6,F-.2,F+3.4,ws=.05); tower(u,10,33,17.4,F+3.2,F+11,2.2,.6,.13,4.2,2.2); blk(u,14,29.5,13,F+10.9,F+14.2,fs=.9,rs=.5,ws=.12); windows(u,29.5,10,F+12.9,1.1)
    mast(u,18,F+14,15,.6,3); funnel(u,2,F+3.2,F+13,9,8,2,2.0); funnel(u,-17,F+3.2,F+12,9,8,2,2.0)
    u.box((-8,0,F+4.6),(6,8,2.6),b=.1); launcher(u,-7,0,F+6.0); 
    for x,z in ((25,F+14.2),(-24,F+6)): u.cyl((x,0,z),(x,0,z+1),.4,mat='dark',n=8); u.cyl((x-.3,0,z+1.6),(x+.2,0,z+1.9),1.1,mat='grey',n=14)
    ciws(u,34,0,F+3.4,1.1,1); ciws(u,-29,0,F+8,1.1,2,rz=180); blk(u,-44,-22,17,F-.2,F+7.8,ws=.08); u.box((-44,3.8,F+3.2),(.3,5.6,5.6),'dark',.05,m=True); vls(u,-36,F+7.7,6,8,.95)
    helideck(u,-59,F,26,15); rhib(u,-4,7.4,F+4.2); rhib(u,-12,-7.4,F+4.2)
    return u

def carrier_air(u,pts,z,col='grey',s=1.0):
    for x,y,r in pts:
        with u.at((x,y,z),rz=r,sc=s):
            u.fus([(-7,.8,.5,.4,1.8),(0,1.4,.8,.6,1.8),(5,.8,.8,.5,1.9),(9,.05,.05,.05,1.8)],col,8); u.wing((2,-4,1,1.8),(-3,-5,6,1.8),(.4,.15),col); u.wing((-5,-8.4,1,1.8),(-7.6,-9,3.6,1.8),(.3,.1),col); u.wing((-3.5,-6.5,1,2.2),(-6,-7.4,2,4.8),(.25,.1),col); u.fus([(2.4,.05,.1,.05,2.5),(4,.45,.55,.2,2.5),(5.8,.05,.1,.05,2.4)],'glass',8)
            for q in ((4.5,0),(-3,1.5),(-3,-1.5)): u.cyl((q[0],q[1],0),(q[0],q[1],1.5),.15,mat='dark',n=6)

def flight(u,out,z,th=2.2):
    u.slab(out,z-th,z,mat=None,b=0,half=False); cx=sum(p[0] for p in out)/len(out); cy=sum(p[1] for p in out)/len(out)
    u.slab([(cx+(x-cx)*.995,cy+(y-cy)*.985) for x,y in out],z-.02,z+.12,mat='deck',b=0,half=False)
def dash(u,a,b,z,w,n,mat='white',f=.6):
    dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); r=math.degrees(math.atan2(dy,dx))
    for i in range(n):
        t=(i+.5)/n
        with u.at((a[0]+dx*t,a[1]+dy*t,z),rz=r): u.box((0,0,0),(L/n*f,w,.06),mat,0)

def ford():
    u=Unit('US_Sea_FordCarrier','US','sea'); L=317; dz,hw=hull(u,L,42,15,11,flare=1.0,bow=.2,sheer=1.12,rake=.05,deck='grey'); z=19.5; props(u,-142,8,-8,3.2)
    flight(u,[(165,-9),(165,12),(120,17),(70,24),(40,38),(-120,39),(-150,26),(-165,24),(-165,-22),(-140,-24),(-125,-36),(-60,-38),(20,-37),(60,-30),(110,-20)],z,2.6)
    u.slab([(150,.5),(110,13),(30,20),(-150,20),(-160,.001)],13,17.2,[(158,.5),(115,16),(40,24),(-150,22),(-160,.001)],b=0)
    dash(u,(-155,2),(62,32),z+.16,.8,1,'white',1); dash(u,(-150,14),(35,39.5),z+.16,.8,1,'white',1); dash(u,(-152,8),(50,36),z+.16,.9,18,'yellow')
    for y in (-3,9): dash(u,(68,y),(163,y),z+.16,.5,1,'black',1); dash(u,(68,y+1.6),(163,y+1.6),z+.16,.25,1,'white',1)
    for i in range(4): dash(u,(-118+12*i,-7+1.6*i),(-122+12*i,24+1.6*i),z+.17,.35,1,'black',1)
    for x in (72,): u.box((x-6,-3,z+.7),(.4,9,3),'metal',.05); u.box((x-6,9,z+.7),(.4,9,3),'metal',.05)
    for x,y in ((40,-30),(-70,-31),(-20,-31)): u.box((x,y,z+.1),(24,13,.12),'dark',0); dash(u,(x-12,y+6.6),(x+12,y+6.6),z+.2,.4,1,'yellow',1)
    # island
    with u.at((-68,-26,0)): 
        blk(u,-9,9,10,z,z+9,fs=1,rs=.6,ws=.05); blk(u,-8,8,11,z+9,z+15,fs=1.2,rs=1,ws=.1); windows(u,7.7,7.5,z+11,1.2); tower(u,-5,6,10,z+15,z+22,1.5,1.5,.13,3.1,2.0)
        mast(u,0,z+22,14,.6,3); u.box((0,5.2,z+5),(6,.3,4),'team',.02); u.box((0,-5.2,z+5),(6,.3,4),'team',.02)
    u.box((148,2,z+.15),(8,8,.06),'team',0); u.star((148,2,z+.17),3.6,'white',h=.05)
    carrier_air(u,[(20,-29,115),(4,-29,115),(-36,-30,115),(-95,-29,110),(-108,-29,110),(120,-12,150),(104,-13,150),(88,-14,150),(100,12,0)],z+.12,s=1.15)
    ciws(u,-155,-18,z,1.3,1,rz=180); ciws(u,120,17,z-2,1.2,2); ciws(u,-150,27,z-1,1.3,3,'searam',180)
    return u

def kirov():
    u=Unit('Russia_Sea_KirovBattlecruiser','Russia','sea'); L=252; F=8.5; dz,hw=hull(u,L,28.5,F,9.1,sheer=1.5,rake=.075); rails(u,dz,hw,50,118); anchor(u,L,F*1.1); props(u,-108,6,-7,2.8)
    # P-700 hatches, S-300 rings
    d=dz(66); u.box((66,0,d+.1),(26,13,.5),'grey',.1)
    for i in range(5):
        for j in range(4): u.lathe((55.5+5.2*i,-4.6+3.05*j,d+.3),(55.5+5.2*i,-4.6+3.05*j,d+.62),[(0,1.3),(1,1.1)],12,'team' if (i+j)%4==0 else 'metal')
    for i in range(6): u.cyl((84+4.3*(i//2),(i%2-.5)*5,dz(86)),(84+4.3*(i//2),(i%2-.5)*5,dz(86)+.8),1.7,mat='dark',n=14)
    ciws(u,99,0,dz(99),1.5,1,'kashtan')
    blk(u,-62,51,24,F-.3,F+5,ws=.04); blk(u,15,49,20,F+5,F+11,fs=3,rs=1,ws=.1); blk(u,20,43,16,F+11,F+17,fs=2,rs=1,ws=.12); windows(u,41.4,11,F+15.2,1.2); blk(u,22,36,11,F+17,F+25,fs=2.5,rs=2,ws=.14); mast(u,29,F+25,14,.9,2); radarbar(u,29,F+40,8,1)
    for s in (1,-1): u.ball((40,6.5*s,F+13),1.7,'white',10); u.ball((33,7*s,F+19),1.4,'white',10); ciws(u,46,9*s,F+5,1.4,3+s,'kashtan',20*s)
    blk(u,30,38,8,F+17,F+21,fs=1,ws=.1); u.cyl((36,0,F+21),(37.6,0,F+21.6),2.2,mat='grey',n=16) # Top Dome
    u.cyl((37.5,0,F+21.6),(37.9,0,F+21.75),1.9,mat='dark',n=16)
    funnel(u,-4,F+5,F+23,18,13,2,4); blk(u,-9,1,9,F+23,F+27,fs=2,rs=1,ws=.1); mast(u,-6,F+27,10,.8,2); radarbar(u,-6,F+38,11,2)
    blk(u,-46,-20,18,F+5,F+11,fs=2,rs=2,ws=.12); blk(u,-38,-26,10,F+11,F+18,fs=1.5,rs=1.5,ws=.13); u.cyl((-38,0,F+15.5),(-40,0,F+16.3),2.2,mat='grey',n=16); u.cyl((-40,0,F+16.3),(-40.4,0,F+16.4),1.9,mat='dark',n=16)
    for s in (1,-1): ciws(u,-50,9*s,F+5,1.4,6+s,'kashtan',180-20*s); rhib(u,8,10*s,F+6)
    gun(u,-72,F,1.7,12,'round',1,8)
    # aft gun faces astern, so its geometry is turned in place
    P=u.parts; 
    for n in ('Gun1','Barrel1'):
        for v in P[n]['v']+[P[n]['pivot']]: v.x=-144-v.x; v.y=-v.y
    helideck(u,-104,F,30,19); u.box((-86,0,F+.1),(5,8,.3),'grey',.05)
    for s in (1,-1): u.star((24,0,F+25.05),2.2,'red',h=.1)
    return u

def saar6():
    u=Unit('Israel_Sea_Saar6','Israel','sea'); L=90; F=4.8; dz,hw=hull(u,L,13.2,F,4,sheer=1.4,chine=True); rails(u,dz,hw,20,41,8); anchor(u,L,F); props(u,-38,2.8,-3,1.4)
    gun(u,29,dz(29),.95,6,'stealth',1); vls(u,20.5,dz(20)+.1,4,6,.7,.2); u.box((35,0,dz(35)+.05),(3.5,2.5,.08),'team',0)
    blk(u,-18,16.5,13,F-.2,F+4.2,fs=1.4,ws=.1); blk(u,2,14.5,11.4,F+4.1,F+7.6,fs=1.6,rs=.5,ws=.16); windows(u,13.4,7.8,F+6.4,.9)
    tower(u,2.0,10,8,F+7.5,F+16.5,1.6,1.4,.17,2.1,1.35,.55,k=4)   # MF-STAR tower
    mast(u,5.8,F+16.4,6.5,.35,2); launcher(u,-2,0,F+5.4,8,5,.33); u.box((-2,0,F+4.6),(5,7,1.2),b=.1)
    funnel(u,-9,F+4.1,F+8.6,5.5,5.5,2,1.0); vls(u,-15,F+4.2,5,8,.7,.2)
    ciws(u,16,3.6,F+4.0,.7,1,'kashtan'); ciws(u,-17,-4.6,F+4.0,.7,2,'kashtan',180)
    blk(u,-26,-17.5,12.2,F-.2,F+4.6,ws=.1); u.box((-26,0,F+2.0),(.2,6,3.8),'dark',.03); helideck(u,-35,F,17,10.5); rhib(u,-6,4.6,F+4.7)
    u.star((-22,0,F+4.62),1.5,'white',6,.577,.05); u.box((-22,0,F+4.6),(5,5,.04),'team',0)
    return u

def mogami():
    u=Unit('Japan_Sea_Mogami','Japan','sea'); L=133; F=6; dz,hw=hull(u,L,16.4,F,4.7,sheer=1.35,chine=True); props(u,-57,3.6,-3.6,1.7)
    gun(u,43,dz(43),1.2,8.5,'stealth',1); vls(u,32,dz(32),4,4,1.0); u.box((52,0,dz(52)+.05),(6,3.6,.1),'team',0); anchor(u,L,F)
    blk(u,-32,27,16.2,F-.2,F+6,fs=4,ws=.13); blk(u,-2,22,14.2,F+5.9,F+10.5,fs=3.2,rs=1.5,ws=.2); windows(u,20.0,8.8,F+8.7,1.1)
    tower(u,1,14.5,10.5,F+10.4,F+18,2.6,1.8,.2,2.9,1.55,k=4)
    u.lathe((7.5,0,F+17.9),(7.5,0,F+31),[(0,1.5),(.12,1.25),(.2,.9),(.26,1.3),(.4,1.3),(.44,.8),(.52,1.15),(.68,1.1),(.72,.6),(1,.2)],12)   # UNICORN mast
    blk(u,-22,-6,9.5,F+5.9,F+11,fs=2.5,rs=1,ws=.18); funnel(u,-12,F+10.6,F+14,6,5.4,2,1.2); launcher(u,-3.5,0,F+6.4,8,6,.36)
    ciws(u,-26,0,F+6,1.15,1,'searam',180); u.box((-32,0,F+2.8),(.25,8,5),'dark',.05); helideck(u,-48,F,28,13.5)
    for s in (1,-1): u.box((1,7.75*s,F+2.2),(9,.12,2.8),'dark',.02)
    for y in (2,-2): u.cyl((17,y,F+10.4),(17,y,F+11.3),.4,mat='dark',n=8)
    u.disc((-29.5,0,F+6),2,'white',.05); u.disc((-29.5,0,F+6),1.6,'red',.08)
    return u

def izumo():
    u=Unit('Japan_Sea_IzumoCarrier','Japan','sea'); L=248; dz,hw=hull(u,L,33,13.5,7.3,flare=1.0,bow=.19,sheer=1.1,deck='grey',rake=.045); z=17; props(u,-108,6,-5.5,2.6)
    flight(u,[(124,-10),(124,10),(112,16),(80,18.6),(-122,18.6),(-124,17),(-124,-17),(-60,-19.4),(60,-19.4),(105,-16.5)],z,2.2)
    u.slab([(112,.5),(85,12),(30,16),(-118,16),(-121,.001)],12,14.9,[(119,3),(90,15.6),(35,17.6),(-118,17.4),(-121,.001)],b=0)
    dash(u,(-120,4),(120,4),z+.16,.8,24,'yellow'); dash(u,(-120,14.5),(110,14.5),z+.16,.4,1,'white',1); dash(u,(-120,-6.5),(118,-6.5),z+.16,.4,1,'white',1)
    for i in range(5): u.lathe((-95+42*i,4,z+.12),(-95+42*i,4,z+.17),[(0,6.5),(1,6.5)],24,'white'); u.lathe((-95+42*i,4,z+.13),(-95+42*i,4,z+.19),[(0,5.7),(1,5.7)],24,'deck'); u.box((-95+42*i,4,z+.21),(5,.6,.04),'white',0)
    u.box((-75,-22,z-.1),(15,14,.6),'dark',.05); u.box((55,4,z+.17),(20,13,.05),'dark',0)
    with u.at((10,-13,0)):
        blk(u,-34,34,9,z,z+7,fs=2,rs=1,ws=.04); blk(u,8,32,9,z+7,z+13,fs=2,rs=1,ws=.08); windows(u,31.2,6,z+11,1.2); blk(u,-24,-6,8,z+7,z+12,fs=2,rs=1,ws=.08)
        for p,r in (((30.2,2.6,z+8.7),30),((30.2,-2.6,z+8.7),-30),((-23.6,2.4,z+9.6),150),((-23.6,-2.4,z+9.6),-150)): panel(u,p,1.5,r,8,4)
        mast(u,18,z+13,17,.8,3); radarbar(u,12,z+15,6,1); funnel(u,0,z+7,z+15,11,6.4,3,1.5); funnel(u,-15,z+12,z+16,8,5,2,1)
        u.box((-28,0,z+7.1),(8,6,.1),'team',0)
    carrier_air(u,[(-45,-12,125),(-60,-12,125),(-100,-10,125),(75,-12,140),(92,-11,140),(66,4,0)],z+.12,s=1.0)
    ciws(u,117,-7,z,1.2,1); ciws(u,-119,-13,z,1.2,2,rz=180); ciws(u,-119,13,z,1.2,3,'searam',180); u.disc((104,4,z+.12),5,'white',.07); u.disc((104,4,z+.12),4,'red',.1)
    return u

def choehyon():
    u=Unit('NKorea_Sea_ChoeHyon','NKorea','sea'); L=145; F=6; dz,hw=hull(u,L,17,F,5,sheer=1.45); rails(u,dz,hw,26,68); anchor(u,L,F); props(u,-61,3.8,-4,1.8)
    gun(u,50,dz(50),1.25,9,'stealth',1); vls(u,38,dz(38),4,8,.9); vls(u,31.5,dz(32)+.2,2,6,1.2,.3); u.box((59,0,dz(59)+.05),(6,3.6,.1),'team',0)
    blk(u,-36,27,15.8,F-.2,F+4,ws=.06); blk(u,5,25,14.6,F+3.9,F+10.5,fs=2.5,rs=.6,ws=.14); blk(u,8,22,11,F+10.4,F+14,fs=1.2,rs=.6,ws=.12); windows(u,21.5,8.4,F+12.6,1.1); tower(u,8.5,18.5,9.5,F+13.9,F+20,1.6,1,.16,2.7,1.5,k=4)
    mast(u,13,F+20,11,.5,3,True); funnel(u,-3,F+3.9,F+12,9,7.5,2,1.8); launcher(u,-12,2,F+4.4,4,6.5,.42,90); launcher(u,-15.5,-2,F+4.4,4,6.5,.42,-90)
    blk(u,-29,-19,10,F+3.9,F+9.5,fs=1.2,rs=1,ws=.12); radarbar(u,-24,F+11,6,1); ciws(u,-32,0,F+4,1.4,1,'kashtan',180); 
    for s in (1,-1): ciws(u,3,6.2*s,F+4,1.0,3+s,'phalanx',30*s); u.ball((21,4.6*s,F+11.5),1.1,'white',10)
    vls(u,-41.5,F,5,8,.9); helideck(u,-58,F,20,13.5); u.star((-24,0,F+9.52),2,'red',h=.05); rhib(u,-20,-6.4,F+4.6)
    return u

def type055():
    u=Unit('China_Sea_Type055','China','sea'); L=180; F=7; dz,hw=hull(u,L,21,F,6.6,sheer=1.35,chine=True); anchor(u,L,F); props(u,-77,4.6,-5,2.1)
    gun(u,63,dz(63),1.4,10,'stealth',1); vls(u,49,dz(49),8,8,1.05,.2); u.box((72,0,dz(72)+.05),(6,4,.1),'team',0); ciws(u,39.5,0,F+4.2,1.3,1)
    blk(u,-46,42,20,F-.2,F+4.2,fs=2.5,ws=.07); tower(u,12,37,18.6,F+4.1,F+12.5,3.0,1,.14,4.6,2.5); blk(u,14,32.5,13.5,F+12.4,F+15.8,fs=1.4,rs=.6,ws=.12); windows(u,31.8,10,F+14.5,1.2)
    tower(u,14.5,27.5,10.5,F+15.7,F+27,2.8,2.2,.2,2.8,1.4,.45,k=4)
    mast(u,21,F+26.9,7,.5,2); funnel(u,-3,F+4.1,F+14.5,12,9.5,2,2.4); blk(u,-32,-14,13,F+4.1,F+11.5,fs=2,rs=1.5,ws=.13); radarbar(u,-22,F+13.5,7,1); vls(u,-10.5-.8,F+4.2,2,8,.8,.2)
    blk(u,-54,-31,18.4,F-.2,F+8.4,ws=.08); vls(u,-40,F+8.3,8,6,1.05,.2); ciws(u,-50.5,0,F+8.3,1.3,2,'searam',180); u.box((-54,4,F+3.4),(.3,6,6),'dark',.05,m=True); helideck(u,-71,F,30,17)
    u.star((-24,0,F+11.52),2.2,'red',h=.06); 
    return u

def fujian():
    u=Unit('China_Sea_FujianCarrier','China','sea'); L=300; dz,hw=hull(u,L,40,14.5,10.5,flare=1.0,bow=.21,sheer=1.15,deck='grey'); z=19; props(u,-134,8,-8,3.2)
    flight(u,[(158,-8),(158,14),(110,19),(60,26),(35,36),(-105,38),(-135,26),(-156,24),(-156,-20),(-120,-26),(-100,-37),(40,-37),(65,-28),(110,-18)],z,2.6)
    u.slab([(142,.5),(105,13),(30,19),(-145,19),(-152,.001)],13,16.8,[(151,.5),(110,16),(40,23),(-145,21),(-152,.001)],b=0)
    dash(u,(-148,0),(55,31),z+.16,.8,1,'white',1); dash(u,(-145,14),(30,39-2),z+.16,.8,1,'white',1); dash(u,(-147,7),(42,34),z+.16,.9,17,'red')
    for a,b in (((62,-6),(155,-1)),((62,9),(155,8)),((10,24),(58,28))): dash(u,a,b,z+.17,.6,1,'black',1)
    for i in range(4): dash(u,(-110+12*i,-9+1.7*i),(-114+12*i,23+1.7*i),z+.17,.35,1,'black',1)
    for x in (30,-65): u.box((x,-31,z+.1),(26,11,.12),'dark',0); dash(u,(x-13,-25.4),(x+13,-25.4),z+.2,.4,1,'yellow',1)
    with u.at((-22,-28,0)):
        blk(u,-11,12,10,z,z+8,fs=1.5,rs=1,ws=.05); blk(u,-9,11,11.5,z+8,z+14,fs=1.4,rs=1,ws=.1); windows(u,10.6,8,z+10.5,1.2); tower(u,-6,8.5,11,z+14,z+22,2,1.6,.14,3.3,2.1)
        mast(u,1,z+22,13,.8,3); radarbar(u,-3,z+24,6,1); u.box((0,5.2,z+4.5),(7,.25,4),'team',.02); u.box((0,-5.2,z+4.5),(7,.25,4),'team',.02)
    u.box((140,3,z+.15),(9,9,.06),'team',0); u.star((140,3,z+.17),4,'red',h=.06)
    carrier_air(u,[(60,-24,115),(5,-30,115),(-45,-30,115),(-90,-29,115),(-104,-26,115),(118,-10,150),(100,-12,150),(84,-13,150),(90,8,3)],z+.12,s=1.15)
    ciws(u,-148,-15,z,1.3,1,rz=180); ciws(u,112,18,z-2,1.2,2); ciws(u,-146,20,z-1,1.3,3,'searam',180)
    return u

# ---------------------------------------------------------------- submarines (surfaced trim)
def sub(u,L,r,sail,tail='cross',z=None,plane='bow',blunt=.09,mat='black',jet=True):
    a=L/2; z=-r*.35 if z is None else z
    pr=[(0,.12),(.04,.3),(.1,.56),(.18,.83),(.26,.97),(.34,1),(.9,1)]+[(1-blunt+blunt*math.sin(t*math.pi/2/5),max(.01,math.cos(t*math.pi/2/5))) for t in range(1,6)]
    n=24; R=[]
    for t,q in pr: R.append([(-a+L*t,r*q*math.cos(2*math.pi*i/n),z+r*q*math.sin(2*math.pi*i/n)) for i in range(n)])
    u.loft(R,None,0,mats=lambda j,i:'antifoul' if 13<=i<=22 else mat)
    x0,x1,w,h,fs,rs=sail
    def ring(zz,k,xa,xb): return [(xb-(xb-xa)*q,k*w/2*y,zz) for q,y in ((0,.05),(.06,.55),(.2,.95),(.4,1),(.7,.75),(1,.06),(1,-.06),(.7,-.75),(.4,-1),(.2,-.95),(.06,-.55),(0,-.05))]
    top=z+r*.97
    u.loft([ring(top-1,1.15,x0-1.0,x1+1.4),ring(top+.5,1,x0,x1),ring(top+h-.4,.92,x0+rs*.9,x1-fs*.9),ring(top+h,.78,x0+rs+.4,x1-fs-.5)],mat)
    u.box(((x0+x1)/2,0,top+h*.62),((x1-x0)*.35,w*1.0+.06,h*.28),'team',.02)
    for i,(dx,hh) in enumerate(((.25,.9),(.42,.6),(.55,.75),(.68,.5))): X=x0+(x1-x0)*dx+.3; u.cyl((X,0,top+h-.1),(X,0,top+h+hh*h*.4),.16+.05*(i%2),mat='metal' if i%2 else 'dark',n=8)
    xm=(x0+x1)/2; windowsz=top+h-.8; 
    for s in (1,-1): u.box((x1-fs*.95-1.1,s*w*.24,windowsz),(.6,.5,.35),'glass',.03)
    if plane=='sail': u.wing((xm+2.2,xm-.6,w*.35,top+h*.55),(xm+1.4,xm-.6,w*.5+r*.85,top+h*.55),(.4,.2),mat)
    else: u.wing((a-L*.13,a-L*.13-2.4,r*.7,z+r*.45),(a-L*.13-.6,a-L*.13-2.4,r*1.75,z+r*.5),(.4,.2),mat)
    xt=-a+L*.11
    for an in ((45,135,225,315) if tail=='x' else (0,90,180,270)):
        c,s=math.cos(math.radians(an)),math.sin(math.radians(an)); u.wing((xt+2,xt-3,r*.45*c,z+r*.45*s),(xt-.6,xt-3.2,r*1.45*c,z+r*1.45*s),(.6,.25),mat,m=False)
    if tail!='x': u.box((xt-3,r*1.45,z),(3.2,.2,1.4),mat,.05,m=True)
    with u.part('Prop',(-a,0,z)):
        N=7; q=r*.33
        for i in range(N):
            with u.at((-a+.3,0,z),rx=360/N*i):
                with u.at((0,0,q*.55),rz=40): u.box((0,0,0),(.1,q*.45,q),'gold',.03)
        u.lathe((-a+.8,0,z),(-a-1.0,0,z),[(0,.5),(1,.08)],10,'gold')
    if jet: u.lathe((-a+1.8,0,z),(-a-1.3,0,z),[(0,r*.7),(.4,r*.68),(1,r*.52)],20,mat) if False else [u.cyl((-a+1.4,0,z+0),(-a+1.4,0,z),.01,mat='dark',n=3)]
    for i in range(9): X=-a+L*(.28+.066*i); u.box((X,r*.0,z+r+.0),(1.2,.9,.12),'dark',.02) if not x0-2<X<x1+2 else None
    for x in (a-L*.18,-a+L*.33): u.lathe((x,0,z+r-.03),(x,0,z+r+.09),[(0,.75),(1,.65)],12,'metal')
    return z,top
def yasen():
    u=Unit('Russia_Sea_YasenM','Russia','sea'); L=130; r=6.5; z,t=sub(u,L,r,(8,27,5,6.2,4,2),'cross',plane='bow')
    for i in range(4):
        for s in (1,-1): u.lathe((3-5.2*i,1.75*s,z+r*.93),(3-5.2*i,1.75*s,z+r*.99),[(0,1.55),(1,1.35)],14,'grey' if i%2 else 'team')
    u.star((17,2.75,t+3),1,'red') if False else None
    for s in (1,-1): u.box((36,s*r*.93,z+1.5),(16,.7,1.6),'dark',.1)
    return u
def dolphin():
    u=Unit('Israel_Sea_Dolphin2','Israel','sea'); L=68.6; r=3.5; z,t=sub(u,L,r,(3,14.5,2.6,4.4,1.6,1.4),'x',plane='bow')
    for s in (1,-1): u.box((14,s*r*.96,z+.8),(10,.4,1.0),'dark',.08)
    u.lathe((26,0,z+r*.93),(26,0,z+r+1.1),[(0,.9),(.6,.85),(1,.4)],12,'dark'); u.box((-8,0,z+r+.05),(5,1.4,.1),'team',.02)
    return u
def herokim():
    u=Unit('NKorea_Sea_HeroKimKunOk','NKorea','sea'); L=76.6; r=3.7; u.parts['Body']; z,t=sub(u,L,r,(-6,15,3.4,6.0,1.0,.6),'cross',plane='sail',mat='olive',blunt=.06)
    # missile-hatch hump: 4 large, 6 small doors
    zz=t+6.0
    for i in range(2):
        for s in (1,-1): u.lathe((8.6-2.3*i,.62*s,zz-.15),(8.6-2.3*i,.62*s,zz+.2),[(0,.6),(1,.55)],12,'red' if i==0 else 'grey')
    for i in range(3):
        for s in (1,-1): u.lathe((3.6-1.5*i,.5*s,zz-.15),(3.6-1.5*i,.5*s,zz+.15),[(0,.45),(1,.4)],10,'grey')
    u.box((-4,0,z+r+.2),(44,2.6,.5),'olive',.1); u.box((-20,0,z+r+.5),(5,1.5,.1),'team',.02)
    u.lathe((31,0,z+r*.8),(31,0,z+r+.9),[(0,1),(.6,.9),(1,.4)],12,'dark')
    return u
ALL=[burke,ford,kirov,yasen,saar6,dolphin,mogami,izumo,choehyon,herokim,type055,fujian]
