import librosa,numpy as np
y,s=librosa.load('song.mp3',sr=22050); print(len(y)/s)
t,b=librosa.beat.beat_track(y=y,sr=s,units='time'); print(t,len(b),b[:6],b[-4:],np.percentile(np.diff(b),[1,50,99]))
r=librosa.feature.rms(y=y)[0]; print([round(float(x),3) for x in r[::215]])
np.save('beats.npy',b)
