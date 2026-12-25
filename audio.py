import numpy as np,subprocess
S=48000;P=(184.01814-0.39474)/356;D=float(__import__('subprocess').check_output("head -1 info.txt | cut -d' ' -f2",shell=True))*60
y=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i','song.mp3','-f','f32le','-ac','2','-ar',str(S),'-']),np.float32).reshape(-1,2)
L=int(360*P*S);X=int(.04*S);N=round(D*S);o=np.zeros((N+L*2,2),np.float32);k=0
s0=int(.2*S)
while k*L<N:
    seg=y[s0:s0+L+X].copy(); r=np.linspace(0,1,X)[:,None]; seg[-X:]*=r[::-1]
    if k: seg[:X]*=r
    a=k*L+(s0 if True else 0); o[a:a+len(seg)]+=seg; k+=1
o=o[:N]; f=int(4*S); o[-f:]*=np.linspace(1,0,f)[:,None]**1.5
print('loops',k,'dur',N/S,'peak',abs(o).max(),'loop pts',[round(i*L/S+.2,1) for i in range(k)])
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(S),'-i','-','-af','alimiter=limit=0.95:level=false','-c:a','aac','-b:a','192k','audio.m4a'],input=o.tobytes(),check=True)
