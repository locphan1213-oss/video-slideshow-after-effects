import render as R,cv2,sys
sc=R.plan();seen={};n=0
import os
# mid of each scene kind + mid of each transition
for i,s in enumerate(sc):
    for key,f in ((('k',str(s['k'])),s['f0']+int((s['f1']-s['f0'])*.7)),(('t',s['tr']),s['f0']+int(R.TL.get(s['tr'],20)*.45))):
        c=seen.get(key,0)
        if i and c<(2 if key[0]=='k' else 2): 
            seen[key]=c+1; cv2.imwrite(f"m/{key[0]}_{key[1]}_{c}.jpg",cv2.resize(R.frame(sc,i,f),(640,360),interpolation=cv2.INTER_AREA))
