"""Grade, caption, score and encode the intro.  python finish_intro.py <frames dir> <fonts dir> <out.mp4>"""
import sys,os,subprocess,wave; sys.dont_write_bytecode=True; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
W,H,FPS=1280,720,24
SHOTS=[('orbit',26),('land',36),('sea',34),('air',28),('poseidon',12),('hwasong',20),('railgun',14),('ironbeam',14),('hurricane',14),('title',42)]
CAP={'orbit':('UNITED STATES','THOR','#3B7BFF'),'poseidon':('RUSSIA','POSEIDON','#FF3A30'),'hwasong':('NORTH KOREA','HWASONG-17','#FF8A20'),'railgun':('JAPAN','RAILGUN','#A66BFF'),'ironbeam':('ISRAEL','IRON BEAM','#38D0F5'),'hurricane':('CHINA','HURRICANE','#FFD21F')}
fr,fonts,out=sys.argv[1:4]; T0={}; t=0
for n,k in SHOTS: T0[n]=t/FPS; t+=k
TOT=t/FPS
# ------------------------------------------------ sound
SR=48000; N=int(SR*TOT); L=np.zeros((N,2)); rng=np.random.default_rng(1)
def put(x,at,g=1,pan=0):
    i=int(at*SR); 
    if i<0: x=x[-i:]; i=0
    x=x[:N-i]; L[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.414; L[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.414
tm=lambda d:np.arange(int(d*SR))/SR
def band(x,lo,hi): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(f/hi)**4)*(1/(1+(lo/np.maximum(f,1))**4)),len(x))
nz=lambda d:rng.normal(size=int(d*SR))
def kick(d=.32,f=48,s=160): a=tm(d); return np.tanh(2.2*np.sin(2*np.pi*(f*a+s/38*(1-np.exp(-38*a)))))*np.exp(-a*11)
def snare(): a=tm(.24); return (band(nz(.24),700,7500)*1.1*np.exp(-a*19)+.6*np.sin(2*np.pi*190*a)*np.exp(-a*26))
def boom(d=1.6,f=36): a=tm(d); return np.tanh(3*np.sin(2*np.pi*(f*a+110/9*(1-np.exp(-9*a)))))*np.exp(-a*3.0)+band(nz(d),40,1400)*1.5*np.exp(-a*5)
def saw(f,d,det=(0,)): a=tm(d); return sum(2*((f*(1+q)*a+i*.37)%1)-1 for i,q in enumerate(det))/len(det)
def whoosh(d,lo,hi,peak=.6): a=tm(d)/d; return band(nz(d),lo,hi)*np.where(a<peak,(a/peak)**3,((1-a)/(1-peak))**1.6)
B=60/144; E=41.203; riff=[0,0,3,0,0,5,3,-2, 0,0,3,0,7,6,5,3]
end=T0['title']+.3
for i in range(int(end/(B/2))):   # driving bass riff in eighth notes with a gated guitar-like layer
    f=E*2**(riff[i%16]/12); a=tm(B/2*.92); env=np.minimum(1,a*200)*np.exp(-a*4)
    g=band(np.tanh(5*(saw(f*2,B/2*.92,(0,.004,-.004))+saw(f*3,B/2*.92,(0,.005)))),90,3400); put(g*env,i*B/2,.17); put(np.tanh(2*saw(f,B/2*.92))*env,i*B/2,.17)
for i in range(int(end/B)+1):
    if i*B<end: put(kick(),i*B,.62)
    if i%2 and i*B<end: put(snare(),i*B,.42)
    for k in (.5,.75):
        if (i+k)*B<end: put(snare()*.5,(i+k)*B,.22,.2)
for s,ch in ((0,(0,7,12,15)),(T0['sea'],(-4,3,8,12)),(T0['poseidon'],(-2,5,10,14)),(T0['railgun'],(0,7,12,15))):   # minor-key brass/choir pad
    nx=min([v for v in (T0['sea'],T0['poseidon'],T0['railgun'],end) if v>s+.01]); d=nx-s; a=tm(d); e=np.minimum(1,a*5)*np.minimum(1,(d-a)*14)
    for q,c in enumerate(ch): put(band(saw(E*4*2**(c/12),d,(0,.006,-.006,.011)),120,1900+700*s/8)*e*(.7+.3*a/d),s,.12,(-.6,.5,-.2,.4)[q])
for n,_ in SHOTS[1:-1]: put(boom(1.1),T0[n],.42); put(whoosh(.34,900,9000,.9),T0[n]-.31,.13)
for i in range(3): put(whoosh(.55,300,6000,.25),.38+.17*i,.3,-.3+.3*i)
a=tm(.9); put(np.sin(2*np.pi*(900*a-430*a*a))*np.exp(-a*3),.4,.07)
l=T0['land']; 
for at,g,p in ((.12,.3,-.8),(.36,.35,-.5),(.52,.85,.1),(.62,.6,-.2),(.8,.3,.7),(1.02,.6,.4)): put(boom(.9,44),l+at,g*.75,p)
s=T0['sea']
for i in range(3): put(whoosh(1.0,180,3800,.12),s+.18+.3*i,.42,-.2)
put(whoosh(1.5,120,5200,.78),s-.05,.55,.3)
r=T0['air']; put(whoosh(1.25,140,4200,.45),r,.5,-.2); put(whoosh(.7,900,8000,.2),r+.38,.35,.4)
put(whoosh(.7,60,900,.4),T0['poseidon'],.9); a=tm(.32); put(np.sin(2*np.pi*620*a)*np.exp(-a*7),T0['poseidon']+.04,.16)
a=tm(1.1); put(band(nz(1.1),30,1100)*np.minimum(1,a*7)*np.minimum(1,(1.1-a)*3)*(1+.5*np.sin(2*np.pi*23*a)),T0['hwasong'],.95)
g=T0['railgun']; a=tm(.2); put(np.sin(2*np.pi*(180*a+4200*a*a))*(a/.2)**2,g,.22); a=tm(.5); put(np.sign(np.sin(2*np.pi*(2600*a-2300*a*a)))*np.exp(-a*13),g+.2,.13); put(boom(.8,52),g+.2,.8)
b=T0['ironbeam']+.1; a=tm(.48); put(np.tanh(2*np.sin(2*np.pi*440*a+4*np.sin(2*np.pi*110*a)))*np.minimum(1,a*60)*np.minimum(1,(.48-a)*20),b,.13)
for i in range(4): put(boom(.4,70),b+.04+.095*i,.25,-.5+.33*i)
c=T0['hurricane']; 
for i in range(6): a=tm(.3); put(np.sin(2*np.pi*(150*a+60*np.sin(2*np.pi*6*a)/9))*np.exp(-a*9),c+.12+.055*i,.3,(-1)**i*.5)
a=tm(.5); put(np.sin(2*np.pi*(1500*a-1350*a*a))*np.exp(-a*5),c+.28,.09)
e=T0['title']; put(boom(1.7,31),e,.7); put(whoosh(.5,500,8000,.95),e-.2,.3); put(boom(1.5,30),e+.3,1.0); put(whoosh(.7,150,4000,.4),e+.02,.35)
d=TOT-end; a=tm(d); 
for q,cc in enumerate((0,7,12,15,19)): put(band(saw(E*4*2**(cc/12),d,(0,.005,-.006,.01)),90,2600)*np.exp(-a*1.0)*np.minimum(1,(d-a)*4),end,.17,(-.5,.5,0,-.3,.3)[q])
dl=int(.087*SR); L[dl:]+=.16*L[:-dl,::-1]; dl=int(.19*SR); L[dl:]+=.09*L[:-dl,::-1]
L=np.tanh(L*1.05); L*=.89/np.abs(L).max(); L[-int(.12*SR):]*=np.linspace(1,0,int(.12*SR))[:,None]
wav=out[:-4]+'.wav'; w=wave.open(wav,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((L*32767).astype('<i2').tobytes()); w.close()
# ------------------------------------------------ picture
bo=lambda s:ImageFont.truetype(f'{fonts}/bo.ttf',s)
def sf(s,wt=600): f=ImageFont.truetype(f'{fonts}/st.ttf',s); f.set_variation_by_axes([wt if 'eight' in str(a['name']) else 100 for a in f.get_variation_axes()]); return f
yy,xx=np.mgrid[0:H,0:W]; v=1-.42*np.clip(((xx/W-.5)**2*2.2+(yy/H-.5)**2*2.0)-.12,0,1)**1.0; VIG=Image.fromarray((v*255).astype('uint8')).convert('RGB')
ease=lambda x:1-(1-min(1,max(0,x)))**3
def text_glow(im,xy,s,f,fill,glow,anchor='mm'):
    m=Image.new('RGB',(W//4,H//4)); ImageDraw.Draw(m).text((xy[0]/4,xy[1]/4),s,font=bo(max(8,f.size//4)),fill=glow,anchor=anchor); im=ImageChops.screen(im,m.filter(ImageFilter.GaussianBlur(5)).resize((W,H),Image.BICUBIC)); d=ImageDraw.Draw(im)
    d.text((xy[0]+3,xy[1]+4),s,font=f,fill='#100806',anchor=anchor); d.text(xy,s,font=f,fill=fill,anchor=anchor); return im
only=os.environ.get('ONLY'); only=[int(x) for x in only.split(',')] if only else None
ff=None if only else subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',wav,'-c:v','libx264','-crf','16','-preset','slow','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
g=0
for n,k in SHOTS:
    for i in range(k):
        g+=1
        if only and g-1 not in only: continue
        im=Image.open(f'{fr}/{n}_{i:03d}.png').convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.4,45,2))
        sm=im.resize((W//4,H//4),Image.BILINEAR).point(lambda p:max(0,int((p-170)*2.4))); bl=ImageChops.add(sm.filter(ImageFilter.GaussianBlur(3)),sm.filter(ImageFilter.GaussianBlur(14))); im=ImageChops.screen(im,bl.point(lambda p:int(p*.55)).resize((W,H),Image.BICUBIC))
        im=ImageChops.multiply(im,VIG); s=i/FPS
        if n in CAP:
            a,bn,c=CAP[n]; q=ease((s-.02)/.14); x=int(-500+556*q); d=ImageDraw.Draw(im); d.rectangle((x,590,x+9,672),fill=c); d.text((x+26,603),a,font=sf(25,700),fill=c,anchor='lm',stroke_width=2,stroke_fill='#101010'); im=text_glow(im,(x+24,646),bn,bo(52),'#F6F1E6','#5a4a38','lm')
        if n=='title':
            for j,(tx,sz,y,t0) in enumerate((('SIX NATIONS',104,168,.3),('ONE BATTLEFIELD',64,268,.55))):
                q=(s-t0)/.12
                if q>=0: im=text_glow(im,(W//2,y),tx,bo(int(sz*(1+.9*(1-ease(q))))),'#FFF3E0' if j==0 else '#FF9A5A','#C23A14')
            if .3<=s<.42: im=Image.blend(im,Image.new('RGB',(W,H),'#FFE8D0'),.5*(1-(s-.3)/.12))
        fl=.5 if i==0 and n!='orbit' else .2 if i==1 and n!='orbit' else 0
        if fl: im=Image.blend(im,Image.new('RGB',(W,H),'#FFF2E0'),fl)
        if g<=5: im=Image.blend(Image.new('RGB',(W,H)),im,g/5)
        if n=='title' and k-i<=5: im=Image.blend(Image.new('RGB',(W,H)),im,(k-i-1)/5)
        if only: im.save(f'/home/user/pp_{g-1:03d}.png')
        else: ff.stdin.write(im.tobytes())
if ff: ff.stdin.close(); print('exit',ff.wait())
os.remove(wav) if ff else None
