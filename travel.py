import cv2,math,random,functools
import numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=1920,1080
rng=np.random.default_rng(5)
def noise(h,w,s,seed=0):
    r=np.random.default_rng(seed); o=np.zeros((h,w),np.float32); a=1
    for k in range(4):
        g=r.random((max(3,int(h/s)+3),max(3,int(w/s)+3)),dtype=np.float32); o+=a*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC); a*=.5; s=max(s/2,3)
    return (o-o.min())/(o.max()-o.min())
BW,BH=2200,1240
@functools.lru_cache(8)
def paper(kind):
    "BGR backgrounds"
    if kind.startswith('map'):
        n=noise(BH,BW,520,{'map':11,'map2':23,'map3':42}[kind]); land=np.array([196,226,240],np.float32); sea=np.array([205,188,140],np.float32)
        m=np.clip((n-.5)*160,0,1)[...,None]; im=sea*(1-m)+land*m
        for lv in (.58,.66,.74,.82): im[np.abs(n-lv)<.0016]=(150,190,215)
        for lv in (.44,.38,.32): im[np.abs(n-lv)<.0014]=(225,212,175)
        im[np.abs(n-.5)<.003]=(110,140,160)
        for x in range(0,BW,220): im[:,x:x+2]=im[:,x:x+2]*.88
        for y in range(0,BH,220): im[y:y+2]=im[y:y+2]*.88
    elif kind=='kraft':
        im=np.full((BH,BW,3),(120,165,200),np.float32); im*=(.9+.16*noise(BH,BW,300,3))[...,None]; im+=cv2.GaussianBlur(rng.normal(0,34,(BH,BW)).astype(np.float32),(0,0),1.1)[...,None]
    elif kind=='sky':
        g=np.linspace(0,1,BH)[:,None,None]; im=np.array([225,160,70],np.float32)*(1-g)+np.array([245,225,185],np.float32)*g; im=np.repeat(im,BW,1)
        c=np.clip((noise(BH,BW,420,9)-.52)*4,0,1)[...,None]; im=im*(1-c*.8)+255*c*.8
    im=im+rng.normal(0,2.2,(BH,BW,1)); yy,xx=np.mgrid[0:BH,0:BW]; v=1-.28*(((xx/BW-.5)**2+(yy/BH-.5)**2)*2)
    return np.clip(im*v[...,None],0,255).astype(np.uint8)
def sprite(fr,s,cx,cy,ang=0,sc=1.,al=1.):
    h,w=s.shape[:2]; R=math.hypot(w,h)*sc/2+2
    x0,x1,y0,y1=max(0,int(cx-R)),min(W,int(cx+R)+1),max(0,int(cy-R)),min(H,int(cy+R)+1)
    if x1<=x0 or y1<=y0 or al<=0: return
    a=math.radians(ang); c,q=math.cos(a)*sc,math.sin(a)*sc
    M=np.float32([[c,-q,cx-x0-c*w/2+q*h/2],[q,c,cy-y0-q*w/2-c*h/2]])
    o=cv2.warpAffine(s,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR); m=o[...,3].astype(np.float32)*(al/255); r=fr[y0:y1,x0:x1]
    r[:]=cv2.blendLinear(r.copy(),cv2.cvtColor(o,cv2.COLOR_BGRA2BGR),1-m,m)
def rgba(im): return np.array(im)[...,[2,1,0,3]].copy()
def plane(col=(255,255,255)):
    S=4; im=Image.new('RGBA',(400*S//2,400*S//2)); d=ImageDraw.Draw(im); k=S/2
    P=lambda pts:[(x*k,y*k) for x,y in pts]
    up=[(392,200),(372,186),(330,180),(250,178),(150,40),(118,40),(168,178),(80,182),(48,140),(26,140),(44,200)]
    d.polygon(P(up+[(x,400-y) for x,y in up[::-1]]),fill=col+(255,)); d.polygon(P([(360,192),(374,197),(374,203),(360,208)]),fill=(60,90,130,255))
    d.line(P([(70,200),(330,200)]),fill=(200,210,220,255),width=int(3*k))
    return rgba(im.resize((400,400),Image.LANCZOS))
def shadowed(s,off=14,op=.35):
    h,w=s.shape[:2]; o=np.zeros((h+60,w+60,4),np.float32); a=np.zeros((h+60,w+60),np.float32); a[30+off:30+off+h,30:30+w]=s[...,3]; a=cv2.GaussianBlur(a,(0,0),9)*op
    o[30:30+h,30:30+w]=s; sa=o[...,3]; o[...,:3]*=(sa/255)[...,None]; o[...,3]=np.maximum(sa,a); o[...,:3]/=np.maximum(o[...,3:]/255,1e-3); return np.clip(o,0,255).astype(np.uint8)
PLANE=shadowed(plane()); RED=shadowed(plane((214,54,44)))
def F(n,s): return ImageFont.truetype(f'fonts/{n}',s)
SCR,CAP='Pacifico-Regular.ttf','BebasNeue-Regular.ttf'
@functools.lru_cache(64)
def text(t,font,size,col,stroke=0,scol=(255,255,255)):
    f=F(font,size); b=f.getbbox(t,stroke_width=stroke); im=Image.new('RGBA',(b[2]-b[0]+20,b[3]-b[1]+20),col+(0,)); ImageDraw.Draw(im).text((10-b[0],10-b[1]),t,font=f,fill=col+(255,),stroke_width=stroke,stroke_fill=scol+(255,)); return rgba(im)
@functools.lru_cache(32)
def postmark(t,col=(170,40,40)):
    S=460; im=Image.new('RGBA',(S+240,S),col+(0,)); d=ImageDraw.Draw(im); c=S/2
    for r,w in((222,7),(150,4)): d.ellipse([c-r,c-r,c+r,c+r],outline=col+(255,),width=w)
    f=F(CAP,52); s=f'{t} • VIETNAM • '; n=len(s)
    for i,ch in enumerate(s):
        a=i/n*360; g=Image.new('RGBA',(70,70),col+(0,)); ImageDraw.Draw(g).text((35,35),ch,font=f,fill=col+(255,),anchor='mm'); g=g.rotate(-a,resample=Image.BICUBIC)
        x=c+186*math.sin(math.radians(a)); y=c-186*math.cos(math.radians(a)); im.alpha_composite(g,(int(x-35),int(y-35)))
    for k in range(5):
        pts=[(S-6+x,120+k*55+12*math.sin(x/22)) for x in range(0,230,4)]; d.line(pts,fill=col+(255,),width=6)
    p=Image.fromarray(plane(col)[...,[2,1,0,3]]).resize((200,200)).rotate(35,resample=Image.BICUBIC); im.alpha_composite(p,(int(c-100),int(c-100)))
    o=rgba(im); g=noise(S,S+240,14,1); o[...,3]=(o[...,3]*np.clip((g-.2)*4,.35,1)*.85).astype(np.uint8); return o
@functools.lru_cache(8)
def tape(i):
    c=[(150,205,240),(190,215,150),(170,160,240),(230,200,140)][i%4]; o=np.zeros((58,210,4),np.uint8); o[...,:3]=c; o[...,3]=205
    for x in range(0,210,26): cv2.line(o,(x,58),(x+26,0),tuple(int(v*.88+30) for v in c)+(205,),7)
    for y in range(58): e=int(abs((y%10)-5)); o[y,:e,3]=0; o[y,210-e:,3]=0
    return o
def pin(sz=150,col=(214,54,44)):
    im=Image.new('RGBA',(300,420)); d=ImageDraw.Draw(im); d.polygon([(28,190),(272,190),(150,410)],fill=col+(255,)); d.ellipse([10,10,290,290],fill=col+(255,)); d.ellipse([92,92,208,208],fill=(255,255,255,255)); return shadowed(rgba(im.resize((sz,int(sz*1.4)),Image.LANCZOS)),6)
PIN=pin()
def peg():
    im=Image.new('RGBA',(44,120)); d=ImageDraw.Draw(im); d.rounded_rectangle([6,2,38,118],7,fill=(205,160,100,255),outline=(130,95,55,255),width=3); d.line([22,4,22,116],fill=(130,95,55,255),width=3); d.rectangle([2,44,42,54],fill=(150,150,155,255)); return rgba(im)
PEG=peg()
@functools.lru_cache(4)
def _air(h,w,b):
    o=np.full((h+2*b+24,w+2*b+24,3),248,np.uint8); hh,ww=o.shape[:2]; y,x=np.mgrid[0:hh,0:ww]; k=((x+y)//38)%4
    m=(x<b-6)|(y<b-6)|(x>=ww-b+6)|(y>=hh-b+6); o[m&(k==0)]=(60,60,215); o[m&(k==2)]=(170,95,40); return o
def airmail(c,b=34):
    h,w=c.shape[:2]; o=_air(h,w,b).copy(); o[b+12:b+12+h,b+12:b+12+w]=c; return o
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def io(x): x=min(max(x,0),1); return x*x*(3-2*x)
def mix(A,B,m):
    m=np.clip(m,0,1).astype(np.float32); m=np.broadcast_to(m,A.shape[:2]).copy()
    if B.dtype!=np.uint8: B=np.clip(B,0,255).astype(np.uint8)
    return cv2.blendLinear(A,np.ascontiguousarray(B),1-m,m)
# --- clouds ---
def cloudbank():
    w=int(W*2.3); r=random.Random(3); a=np.zeros((H,w),np.float32); sh=np.zeros((H,w),np.float32)
    for _ in range(420):
        x=r.gauss(.5,.17)*w; x=min(max(x,260),w-260); edge=1-abs(x/w-.5)*2; R=int(r.uniform(70,250)*(.4+edge)); y=r.uniform(-60,H+60)
        cv2.circle(a,(int(x),int(y)),R,1,-1); v=r.uniform(.8,1); cv2.circle(sh,(int(x),int(y)),R,v,-1); cv2.circle(sh,(int(x-R*.2),int(y-R*.25)),int(R*.7),min(1,v+.08),-1)
    a[:,int(w*.24):int(w*.76)]=1.4; sh[(a>0)&(sh==0)]=.92
    n=noise(H,w,330,21); g=cv2.GaussianBlur(n,(0,0),3); gy=cv2.GaussianBlur(cv2.Sobel(g,cv2.CV_32F,0,1,ksize=5)+.5*cv2.Sobel(g,cv2.CV_32F,1,0,ksize=5),(0,0),4)
    a=np.clip((cv2.GaussianBlur(a,(0,0),45)*1.7+(n-.5)*1.3-.35)*1.8,0,1); a=cv2.GaussianBlur(a,(0,0),5); sh=np.clip(.86+.3*(n-.45)+gy/(np.abs(gy).max())*.22,.7,1)
    c=np.zeros((H,w,3),np.float32); c[...,0]=255*np.clip(sh+.05,0,1); c[...,1]=252*np.clip(sh+.02,0,1); c[...,2]=250*sh; return c,a
CLOUD=cloudbank()
TORN=cv2.GaussianBlur(noise(H,64,90,8)[:,:1],(1,1),0)*150+noise(H,64,9,2)[:,:1]*26
def tr(k,A,B,x,d):
    e=io(x)
    if k=='plane':
        ex=(-500+e*(W+1000)); X=xx if d>0 else W-xx; path=H*.5-math.sin(e*math.pi)*90
        o=mix(A,B,(ex-X)/60); band=np.exp(-((X-ex+90)/150)**2)*.95+.75*np.exp(-((yy-path)/(26+np.clip(ex-X,0,900)*.05))**2)*(X<ex)*np.clip(1-(ex-X)/1100,0,1)
        o=mix(o,np.full_like(o,255),band); ang=-math.cos(e*math.pi)*9*d; p=PLANE if d>0 else PLANE[:,::-1]
        sprite(o,p,ex if d>0 else W-ex,path,ang,1.7); return o
    if k=='clouds':
        c,a=CLOUD; w=c.shape[1]; q=int(-w+x*(W+w)); q=q if d>0 else W-w-q; a0,a1=max(0,q),min(W,q+w); o=(A if x<.5 else B).copy()
        if a1>a0: m=a[:,a0-q:a1-q,None]; o[:,a0:a1]=(o[:,a0:a1]*(1-m)+c[:,a0-q:a1-q]*m).astype(np.uint8)
        return o
    if k=='shutter':
        r=abs(1-2*x)**1.3*1250; o=(A if x<.5 else B).copy(); m=np.zeros((H,W),np.uint8); t=x*1.5
        cv2.fillPoly(m,[np.int32([(W/2+r*math.cos(t+i*math.pi/4),H/2+r*math.sin(t+i*math.pi/4)) for i in range(8)])],255,cv2.LINE_AA); o=(o*(m[...,None]/255.)+np.array([32,30,28])*(1-m[...,None]/255.)).astype(np.uint8)
        for i in range(8):
            a=t+i*math.pi/4; p=(W/2+r*math.cos(a),H/2+r*math.sin(a)); a2=a+2.0; cv2.line(o,(int(p[0]),int(p[1])),(int(p[0]+1600*math.cos(a2-1.2)),int(p[1]+1600*math.sin(a2-1.2))),(75,72,70),3,cv2.LINE_AA)
        for sx in(0,1):
            for sy in(0,1):
                px,py=(90,90) if not sx else (W-90,90),0; X=90 if not sx else W-90; Y=80 if not sy else H-80; cv2.line(o,(X,Y),(X+(110 if not sx else -110),Y),(255,255,255),6); cv2.line(o,(X,Y),(X,Y+(110 if not sy else -110)),(255,255,255),6)
        cv2.circle(o,(W-130,H//2),14,(50,50,230),-1,cv2.LINE_AA); return o
    if k=='page':
        c=math.cos(e*math.pi/2); w=max(2,int(W*c)); o=B.copy(); s=int(140*math.sin(e*math.pi))
        if s>2: g=np.linspace(.45,1,s)[None,:,None]; q=min(W-w,s); o[:,w:w+q]=(o[:,w:w+q]*g[:,:q]).astype(np.uint8) if q>0 else o[:,w:w+q]
        l=math.sin(e*math.pi/2)*150; M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),np.float32([[0,0],[w,-l],[w,H+l],[0,H]]))
        pg=cv2.warpPerspective(A,M,(W,H)); o[:,:w]=(pg[:,:w]*(np.linspace(1,1-.55*e,w)[None,:,None])).astype(np.uint8); o[:,max(0,w-5):w]=245; return o if d>0 else o
    if k=='flip':
        im=A if x<.5 else B; a=e*math.pi; c=abs(math.cos(a)); z=1-.22*math.sin(a); g=math.sin(a)*150*(1 if x<.5 else -1)*d; hw=max(W/2*c*z,2); hh=H/2*z; bgk=cv2.resize(paper('sky'),(W,H))
        M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),np.float32([[W/2-hw,H/2-hh-g],[W/2+hw,H/2-hh+g],[W/2+hw,H/2+hh-g],[W/2-hw,H/2+hh+g]])); return cv2.warpPerspective(im,M,(W,H),bgk,borderMode=cv2.BORDER_TRANSPARENT)
    if k=='wave':
        L=H+260-e*(H+620); w=26*np.sin(xx/150+x*9)+14*np.sin(xx/61-x*13); t=yy-(L+w)   # >0 below crest
        o=mix(A,B,(t-300)/30); s=np.clip(t/18,0,1)*np.clip((330-t)/50,0,1); g=np.clip(t/330,0,1)[...,None]; sea=np.array([215,190,70])*(1-g)+np.array([190,130,20])*g
        o=mix(o,sea,s*.93); f=np.exp(-((t-10)/16)**2)+.7*np.exp(-((t-75-12*np.sin(xx/47+x*8))/7)**2)+.5*np.exp(-((t-165-15*np.sin(xx/83))/6)**2)+np.exp(-((t-312)/20)**2); return mix(o,np.full_like(o,255),f)
    if k=='torn':
        X=xx if d>0 else W-xx; E=-260+e*(W+320)+TORN; o=mix(A,B,E-X); s=np.clip(1-(X-E-44)/60,0,1)*(X>E+44)*.45; o=(o*(1-s[...,None])).astype(np.uint8); m=np.clip(E+44+TORN[::-1]*.12-X,0,1)*np.clip(X-E,0,1); return mix(o,np.full_like(o,246),m)
    if k=='spin':
        im,z,a=(A,1+e*1.6,e*50*d) if x<.5 else (B,1+(1-e)*1.6,-(1-e)*50*d); M=cv2.getRotationMatrix2D((W/2,H/2),a,z); o=cv2.warpAffine(im,M,(W,H),borderMode=cv2.BORDER_REFLECT).astype(np.float32); v=math.sin(x*math.pi)
        for i in(1,2,3): o+=cv2.warpAffine(im,cv2.getRotationMatrix2D((W/2,H/2),a+i*3.2*v*d,z*(1+.02*i*v)),(W,H),borderMode=cv2.BORDER_REFLECT)
        return (o/4).astype(np.uint8)
    if k=='pin':
        s=.12+e**2.2*9; cx,cy=W/2,H/2-60; m=np.zeros((H,W),np.uint8); R=int(190*s); cv2.circle(m,(int(cx),int(cy)),R,255,-1,cv2.LINE_AA); cv2.fillPoly(m,[np.int32([(cx-R*.88,cy+R*.45),(cx+R*.88,cy+R*.45),(cx,cy+R*2.0)])],255,cv2.LINE_AA)
        b=int(16+R*.09); rim=cv2.dilate(m,np.ones((3,3),np.uint8),iterations=min(b,40)); o=(A*(1-.35*e)).astype(np.uint8); o[rim>127]=(44,54,214); return mix(o,B,m/255.)
# --- chapter card ---
def bez(p0,p1,p2,t): return tuple((1-t)**2*a+2*t*(1-t)*b+t*t*c for a,b,c in zip(p0,p1,p2))
def chapter(s,t,D):
    t0=t; t=t-.5
    i=s['seed']; r=random.Random(i); im=paper(['map','map2','map3'][s['ci']%3]); u=t0/D; ox=int(200*u); fr=im[60:60+H,ox:ox+W].copy(); fl=s['ci']%2
    X=lambda x:W-x if fl else x
    p0,p1,p2=(X(170),900),(X(700),60 if s['ci']%3 else 560),(X(1640),330); e=io((t-.1)/1.35); n=46
    for k in range(n):
        if k/n<e: a,b=bez(p0,p1,p2,k/n),bez(p0,p1,p2,(k+.55)/n); cv2.line(fr,tuple(map(int,a)),tuple(map(int,b)),(44,54,214),8,cv2.LINE_AA)
    cv2.circle(fr,tuple(map(int,p0)),18,(44,54,214),-1,cv2.LINE_AA); cv2.circle(fr,tuple(map(int,p0)),8,(255,255,255),-1,cv2.LINE_AA)
    q=io((t-1.25)/.3)
    if q>0: sprite(fr,PIN,p2[0],p2[1]-95-(1-q)*160,0,1.0,q)
    ti=text(s['title'],SCR,s.get('fs',170),(28,52,92),9); su=text(s['sub'],CAP,74,(200,50,42),7); k=io((t-.25)/.5)
    z=min(1,1660/ti.shape[1]); sprite(fr,ti,W/2,640+(1-k)*60,0,z*(.9+.1*k),k); k=io((t-.55)/.45); sprite(fr,su,W/2,825+(1-k)*40,0,1,k)
    k=min(max((t-1.0)/.2,0),1)
    if k>0: sprite(fr,postmark(s['mark']),X(330),235,-12,.8*(1.9-.9*k),k)
    a,b=bez(p0,p1,p2,e),bez(p0,p1,p2,min(1,e+.01)) if e<.99 else p2
    if e>=.99: a0=bez(p0,p1,p2,.98); ang=math.degrees(math.atan2(p2[1]-a0[1],p2[0]-a0[0]))
    else: ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
    if u<1.2 and q<1: sprite(fr,RED,a[0],a[1],ang,.62,1-q)
    return fr
