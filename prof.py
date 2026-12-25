import render as R,time,collections
sc=R.plan();d=collections.defaultdict(list)
for i,s in enumerate(sc[40:100],40):
    R.scene(s,s['f0']+30)
    a=time.time(); R.scene(s,s['f0']+40); d[str(s['k'])].append(time.time()-a)
    A=R.scene(s,s['f0']); a=time.time(); (R.T.tr if s['tr'] in R.TL else R.trans)(s['tr'],A,A,.4,1); d['T'+s['tr']].append(time.time()-a)
print({k:round(sum(v)/len(v)*1000) for k,v in d.items()})
