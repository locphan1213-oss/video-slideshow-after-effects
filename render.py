import cv2,glob,random,subprocess,sys,json,math,functools
import numpy as np
import travel as T
cv2.setNumThreads(1)
W,H,FPS=1920,1080,30
P=(184.01814-0.39474)/356; T0=0.195            # beat period / offset
rnd=random.Random(7)
size={}
def dims(p):
    if p not in size:
        import PIL.Image; size[p]=PIL.Image.open(p).size
    return size[p]
port=lambda p: dims(p)[1]>dims(p)[0]
# ---------- plan ----------
K0=[0,0,0]
def group(ps):
    out=[];i=0;k,q0,c1=K0
    pat=[1,'duo',1,'film','pol',1,'L3',1,'str','duo',1,'g4','pol',1,'film',1]; ppat=['str','P2','pol','P3','P1','str','P2']; q=q0
    while i<len(ps):
        run=1
        while i+run<len(ps) and port(ps[i+run])==port(ps[i]): run+=1
        if port(ps[i]):
            if run==1 and i+2<len(ps): out.append(('PLL',ps[i:i+3])); i+=3; continue
            m=ppat[q%len(ppat)]; q+=1; n={'P3':3,'P2':2,'P1':1,'pol':3,'str':3}[m]
            if run<n or run-n==1: n=run if run<=3 else 2; m=f'P{n}'
        else:
            m=pat[k%len(pat)]; k+=1; n={1:1,'duo':2,'L3':3,'pol':3,'g4':4,'film':4,'str':3}[m]
            if run<n: n=run if run<=2 else 3; m={1:1,2:'duo',3:'L3'}[n]
        if m==1:
            c1+=1
            if '308690'<ps[i][-10:-4]<'308840' or c1%3==0: m='C1'
        out.append((m,ps[i:i+n])); i+=n
    K0[:]=[k,q,c1]
    return out
BE={1:5,'C1':5,'duo':8,'L3':10,'pol':9,'g4':11,'P1':6,'P2':8,'P3':10,'PLL':10,'str':9,'film':12,'ch':6}
VID='01 02 03 04 05 07 08 09 10 12 13 15 16 17 18 19 20 21 23'.split()
def plan():
    sc=[];K0[:]=[0,0,0]; ci=0
    im=lambda d:sorted(glob.glob(f'img/{d}/*.jpg'))
    CH=[('1',0,'Vietnam Trip','DA NANG  •  HOI AN  •  BA NA HILLS','DA NANG'),('1',308640,'Linh Ung Pagoda','SON TRA, DA NANG','DA NANG'),('1',308917,'Beach Time','DA NANG','DA NANG'),
        ('1',309072,'Marble Mountains','NGU HANH SON, DA NANG','DA NANG'),('1',309170,'Coconut Forest','BASKET BOAT TOUR, HOI AN','HOI AN'),('1',309558,'Hoi An Ancient Town','LANTERNS  &  OLD STREETS','HOI AN'),('1',309735,'Lantern Boat','HOI AN BY NIGHT','HOI AN'),
        ('2',0,'Golden Bridge','BA NA HILLS, DA NANG','BA NA HILLS'),('2',300136,'French Village','BA NA HILLS, DA NANG','BA NA HILLS'),('3',0,'Night Cruise','DA NANG','DA NANG'),('4',0,'Seafood Dinner','LANG CHAI RESTAURANT','DA NANG')]
    num=lambda p:int(p[-10:-4]) if p[-12:-10]=='MQ' else 1
    for j,(d,lo,ti,su,mk) in enumerate(CH):
        hi=CH[j+1][1] if j+1<len(CH) and CH[j+1][0]==d else 10**9
        sc.append(dict(k='ch',p=[],b=9 if j==0 else 6,d=d,title=ti,sub=su,mark=mk,ci=ci,fs=200 if j==0 else 170)); ci+=1
        sc+=[dict(k=m,p=ps,b=BE[m],d=d) for m,ps in group([p for p in im(d) if lo<=num(p)<hi])]
        if d=='3':
            for c in [x for x in sorted(glob.glob('clips/*')) if x[-2:] in VID]:
                n=len(glob.glob(c+'/*.jpg')); sc.append(dict(k='vid',p=[c],n=n,b=int((n/FPS-1.0)/P),d=d))
    TR=['plane','page','wave','shutter','whip','clouds','torn','flip','pin','spin','zoom','push']
    mk=None
    for s in sc: mk=s.setdefault('mark',mk)
    last=None;t=0
    for i,s in enumerate(sc):
        s['seed']=i; s['f0']=0 if i==0 else round((T0+t*P)*FPS)
        s['tr']=TR[(i*5+i//12)%12]; s['tr']=TR[(TR.index(s['tr'])+1)%12] if s['tr']==last else s['tr']
        if s['k']=='ch': s['tr']='clouds'
        elif i and sc[i-1]['k']=='ch': s['tr']=['plane','pin','wave'][s['seed']%3]
        last=s['tr']; s['dir']=rnd.choice([-1,1]); t+=s['b']
        s['f1']=round((T0+t*P)*FPS)
    return sc
# ---------- drawing ----------
@functools.lru_cache(24)
def load(p): return cv2.imread(p)
@functools.lru_cache(80)
def fit(p,w,h):  # area-resample source near display size
    im=load(p); s=max(w/im.shape[1],h/im.shape[0])
    return im if s>=1 else cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
@functools.lru_cache(8)
def bg(p):
    im=cv2.resize(load(p),(480,270),interpolation=cv2.INTER_AREA).astype(np.float32)
    im=cv2.GaussianBlur(im,(0,0),22); g=im.mean(2,keepdims=True); im=np.clip(g+(im-g)*1.7,0,255); im=cv2.resize(im,(int(W*1.15),int(H*1.15)),interpolation=cv2.INTER_CUBIC)
    return np.clip(im*.66+np.random.default_rng(1).uniform(-.8,.8,im.shape[:2]+(1,)),0,255).astype(np.uint8)
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def io(x): x=min(max(x,0),1); return x*x*(3-2*x)
def card_src(p,w,h,z,oy=.5,border=0):
    "crop to w:h with zoom z>=1"
    im=fit(p,int(w*1.12),int(h*1.12)); s=max(w/im.shape[1],h/im.shape[0])*z
    iw,ih=im.shape[1]*s,im.shape[0]*s
    M=np.float32([[s,0,-(iw-w)/2],[0,s,-(ih-h)*oy]])
    o=cv2.warpAffine(im,M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if border: o=cv2.copyMakeBorder(o,*[border]*4,cv2.BORDER_CONSTANT,value=(250,250,250))
    return o
@functools.lru_cache(40)
def shadow(w,h):
    m=np.zeros((h+80,w+80),np.float32); m[40:-40,40:-40]=.55
    return cv2.GaussianBlur(m,(0,0),14)
def paste(fr,c,cx,cy,ang=0,sc=1.):
    h,w=c.shape[:2]; sh=shadow(w,h); 
    a=math.radians(ang); ca,sa=math.cos(a)*sc,math.sin(a)*sc
    R=(abs(w*ca)+abs(h*sa))/2+45; Q=(abs(w*sa)+abs(h*ca))/2+45
    x0,x1=max(0,int(cx-R)),min(W,int(cx+R)+1); y0,y1=max(0,int(cy-Q)),min(H,int(cy+Q)+1)
    if x1<=x0 or y1<=y0: return
    def M(ox,oy,dy=0): return np.float32([[ca,-sa,cx-x0-ca*ox+sa*oy],[sa,ca,cy+dy-y0-sa*ox-ca*oy]])
    sz=(x1-x0,y1-y0); roi=fr[y0:y1,x0:x1].copy()
    sm=cv2.warpAffine(sh,M(w/2+40,h/2+40,10),sz); roi=cv2.blendLinear(roi,np.zeros_like(roi),1-sm,sm)
    pad=cv2.copyMakeBorder(c,1,1,1,1,cv2.BORDER_REPLICATE); al=np.zeros((h+2,w+2),np.float32); al[1:-1,1:-1]=1
    m=M(w/2+1,h/2+1); im=cv2.warpAffine(pad,m,sz,borderMode=cv2.BORDER_REPLICATE); al=cv2.warpAffine(al,m,sz)
    fr[y0:y1,x0:x1]=cv2.blendLinear(roi,im,1-al,al)
def layout(k,ps):
    B=10
    if k=='duo': return [(505,400,900,600,-1.2),(1415,680,900,600,1.2)]
    if k=='L3': return [(660,540,1170,780,0),(1580,338,560,373,0),(1580,742,560,373,0)]
    if k=='pol': return [(450,325,800,0,-5),(1470,335,800,0,4),(960,765,800,0,-1.5)]
    if k=='C1': return [(960,540,1290,860,-1.5)]
    if k=='P1': return [(960,540,680,1020,0)]
    if k=='P2': return [(570,540,670,1000,-1.5),(1350,540,670,1000,1.5)]
    if k=='P3': return [(340,540,590,885,0),(960,540,590,885,0),(1580,540,590,885,0)]
    if k=='PLL': return [(480,540,660,990,0),(1330,282,735,490,0),(1330,798,735,490,0)]
def back(s,ps,u):
    kind=['map','photo','kraft','map2','photo','sky','map3'][s['seed']%7]
    b=bg(ps[0]) if kind=='photo' else T.paper(kind); ox=int((b.shape[1]-W)*(u if s['seed']%2 else 1-u)); ox=min(max(ox,0),b.shape[1]-W); oy=(b.shape[0]-H)//2
    return b[oy:oy+H,ox:ox+W].copy()
def polaroid(c,bot): return cv2.copyMakeBorder(c,20,bot,20,20,cv2.BORDER_CONSTANT,value=(246,249,250))
def scene(s,f):
    if s['k']=='ch': return T.chapter(s,(f-s['f0'])/FPS,(s['f1']-s['f0'])/FPS)
    n=s['f1']-s['f0']; t=(f-s['f0'])/FPS; u=(f-s['f0'])/(n+24); r=random.Random(s['seed']); k=s['k']; ps=s['p']
    if k=='vid':
        i=min(max(f-s['f0'],0)+1,s['n']); return cv2.imread(f"{ps[0]}/{i:04d}.jpg")
    if k==1:
        im=fit(ps[0],2200,1240); h,w=im.shape[:2]; m=r.randrange(5); b=max(W/w,H/h)
        z=[1+.07*u,1.07-.07*u,1.06,1.06,1.01][m]; S=b*z; v=io((t-.2)/(n/FPS-.4))
        fx=[.5,.5,u,1-u,.5][m]; fy=v if r.random()<.5 else 1-v
        return cv2.warpAffine(im,np.float32([[S,0,-(w*S-W)*fx],[0,S,-(h*S-H)*fy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if k=='g4':
        fr=np.full((H,W,3),250,np.uint8); cw,ch=948,528
        for j,p in enumerate(ps):
            e=ease((t-.12*j)/.7); x=6+(j%2)*(cw+12); y=6+(j//2)*(ch+12)
            c=card_src(p,cw,ch,1.02+(.07*u if j%2 else .07*(1-u)),.4); dx=int((1-e)*(W/2+20)*(-1 if j%2==0 else 1))
            a0,a1=max(0,x+dx),min(W,x+dx+cw)
            if a1>a0: fr[y:y+ch,a0:a1]=c[:,a0-x-dx:a1-x-dx]
        return fr
    fr=back(s,ps,u)
    if k=='film':
        h=700; y0=(H-h)//2; cv2.rectangle(fr,(0,y0-92),(W,y0+h+92),(26,24,24),-1); ws=[round(h*min(dims(p)[0]/dims(p)[1],1.5)) for p in ps]; tot=sum(ws)+30*(len(ps)+1)
        x=30-int((tot-W)*io((t-.3)/(n/FPS-.3))); o=x%64-64
        for q in range(o,W,64):
            for yy in (y0-66,y0+h+28): cv2.rectangle(fr,(q,yy),(q+34,yy+38),(235,240,242),-1)
        for p,w in zip(ps,ws):
            a0,a1=max(0,x),min(W,x+w)
            if a1>a0: fr[y0:y0+h,a0:a1]=card_src(p,w,h,1.02,.35)[:,a0-x:a1-x]
            x+=w+30
        return fr
    if k=='str':
        n3=len(ps); rope=lambda x:150+95*math.sin(math.pi*x/W); pts=np.int32([(x,rope(x)) for x in range(0,W+1,24)]); 
        for j,p in enumerate(ps):
            dw,dh=dims(p); h=760 if port(p) else 0; w=round(h*dw/dh) if h else 560; h=h or round(w*dh/dw)
            cx=W*(j+.5)/n3; e=ease((t-.1-.16*j)/.7); a=(math.sin(t*2.3+j*1.4)*2.2+(1-e)*24*math.cos(t*9))*(1 if j%2 else -1); c=polaroid(card_src(p,w,h,1.01+.03*u,.35),20 if port(p) else 60)
            ay=rope(cx)-(1-e)*1000; hh=c.shape[0]/2-14; ar=math.radians(a); paste(fr,c,cx-hh*math.sin(ar),ay+hh*math.cos(ar),a); T.sprite(fr,T.PEG,cx,ay+6,a)
        cv2.polylines(fr,[pts],False,(70,105,140),7,cv2.LINE_AA)
        return fr
    st=r.randrange(4)
    for j,(p,(cx,cy,w,h,a)) in enumerate(zip(ps,layout(k,ps))):
        dw,dh=dims(p)
        if k=='pol':
            if port(p): cx,cy=[(350,520),(1570,520),(960,550)][j]; h=800; w=round(h*dw/dh)
            else: h=round(w*dh/dw)
        elif k in('P1','P2','P3'): w=round(min(w,h*dw/dh)) if dw/dh<w/h else w
        e=ease((t-.05-(.45 if k=='pol' else .18)*j)/.75); d=1-e
        c=card_src(p,w,h,1.0+.06*(u if j%2==0 else 1-u),.35,0 if k in('pol','C1') else 12)
        if k=='pol': c=polaroid(c,74)
        if k=='C1': c=T.airmail(c)
        g=(-1 if j%2 else 1)
        if k=='pol': paste(fr,c,cx,cy-d*900,a+d*18*g+math.sin(t*.9+j)*.5,1+.25*d)
        elif st==0: paste(fr,c,cx,cy+d*1100*g,a+(u-.5)*1.2*g)
        elif st==1: paste(fr,c,cx+d*1500*(-1 if cx<W/2 else 1),cy,a+(u-.5)*1.2*g)
        elif st==2:
            if e>.02: paste(fr,c,cx,cy,a+d*-14*g,max(.05,e))
        else: paste(fr,c,cx,cy+d*1000,a+d*6*g,1+.02*u)
        if k in('pol','duo','P2','P3') and e>.97:
            top=cy-c.shape[0]/2; al=min(1,(e-.97)*60); T.sprite(fr,T.tape(s['seed']+j),cx+math.sin(math.radians(a))*c.shape[0]/2,top+8,a+(-4 if j%2 else 5),1,al)
    if k in('C1','P1'):
        q=min(max((t-.75)/.18,0),1); mk=s.get('mark')
        if q>0: T.sprite(fr,T.postmark(mk),1600,190 if k=='C1' else 300,-10,.68*(1.8-.8*q),q)
    return fr
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def mask(A,B,m): m=np.clip(m,0,1)[...,None]; return (A*(1-m)+B*m).astype(np.uint8)
def shift(im,dx,dy): return cv2.warpAffine(im,np.float32([[1,0,dx],[0,1,dy]]),(W,H))
def zoom(im,z): return cv2.warpAffine(im,np.float32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
def trans(k,A,B,x,d):
    e=io(x)
    if k=='push': return cv2.add(shift(A,-d*W*e,0),shift(B,d*W*(1-e),0))
    if k=='slideup': return cv2.add(shift(A,0,-d*H*e),shift(B,0,d*H*(1-e)))
    if k=='cover':
        o=cv2.convertScaleAbs(shift(A,-d*W*.25*e,0),alpha=1-.4*e); q=int(W*(1-e))
        if q<W:
            if d>0: o[:,q:]=B[:,:W-q]
            else: o[:,:W-q]=B[:,q:]
        return o
    if k=='whip':
        o=cv2.add(shift(A,-d*W*e,0),shift(B,d*W*(1-e),0)); b=int(160*math.sin(math.pi*x)); return cv2.blur(o,(b,1)) if b>1 else o
    if k=='zoom': return cv2.addWeighted(zoom(A,1+.6*e),1-e,zoom(B,1.35-.35*e),e,0)
    if k=='flash':
        o=A if x<.4 else B; v=x/.4 if x<.4 else (1-x)/.6; return cv2.addWeighted(o,1-.85*v,np.full_like(o,255),.85*v,0)
    if k=='wipe': return mask(A,B,((xx if d>0 else W-xx)/-250)+e*(W+250)/250)
    if k=='diag': return mask(A,B,((xx if d>0 else W-xx)+yy)/-120+e*(W+H+120)/120)
    if k=='circle': return mask(A,B,(e*1160-np.hypot(xx-W/2,yy-H/2))/60)
    if k=='doors': return mask(A,B,(e*(W/2+60)-np.abs(xx-W/2))/60)
    if k=='blinds': return mask(A,B,(e*200-np.mod(xx,160))/40)
    return cv2.addWeighted(A,1-e,B,e,0)
TL={'plane':32,'clouds':32,'page':26,'wave':32,'shutter':22,'torn':26,'flip':26,'pin':26,'spin':20}
def frame(sc,i,f):
    fr=scene(sc[i],f)
    if i and f-sc[i]['f0']<TL.get(sc[i]['tr'],20): x=(f-sc[i]['f0']+1)/(TL.get(sc[i]['tr'],20)+1); A=scene(sc[i-1],f); g=T.tr if sc[i]['tr'] in TL else trans; fr=g(sc[i]['tr'],A,fr,x,sc[i]['dir'])
    if f<20: fr=cv2.convertScaleAbs(fr,alpha=f/20)
    e=sc[-1]['f1']-f
    if e<60: fr=cv2.convertScaleAbs(fr,alpha=e/60)
    return fr
if __name__=='__main__':
    sc=plan(); N=sc[-1]['f1']
    if sys.argv[1]=='info':
        from collections import Counter
        used=[p for s in sc if s['k']!='vid' for p in s['p']]
        print('dur',N/FPS/60,'scenes',len(sc),Counter(str(s['k']) for s in sc),'photos',len(used),len(set(used)),'order ok',used==[p for d in '1234' for p in sorted(glob.glob(f'img/{d}/*.jpg'))])
        for d in '1234': q=[s for s in sc if s['d']==d]; print(d,round(q[0]['f0']/30),round(q[-1]['f1']/30))
        print(Counter(s['tr'] for s in sc))
    elif sys.argv[1]=='still':
        for a in sys.argv[2:]:
            f=int(float(a)*FPS); i=max(j for j,s in enumerate(sc) if s['f0']<=f); cv2.imwrite(f'stills/{f:06d}.jpg',cv2.resize(frame(sc,i,f),(640,360),interpolation=cv2.INTER_AREA))
    else:
        k,K=int(sys.argv[2]),int(sys.argv[3]); a,b=N*k//K,N*(k+1)//K
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','2','-preset','veryfast','-crf','21','-maxrate','9M','-bufsize','18M','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','30000',f'parts/{k:03d}.mp4'],stdin=subprocess.PIPE)
        i=max(j for j,s in enumerate(sc) if s['f0']<=a)
        for f in range(a,b):
            while i+1<len(sc) and sc[i+1]['f0']<=f: i+=1
            ff.stdin.write(frame(sc,i,f).tobytes())
        ff.stdin.close(); assert ff.wait()==0
