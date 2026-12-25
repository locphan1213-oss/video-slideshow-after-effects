import os,glob
from PIL import Image,ImageOps
from multiprocessing import Pool
def f(p):
    im=Image.open(p); im.draft('RGB',(2600,2600)); im=ImageOps.exif_transpose(im).convert('RGB'); o=im.size
    im.thumbnail((2400,2400),Image.LANCZOS); q=p.replace('src/','img/'); os.makedirs(os.path.dirname(q),exist_ok=True); im.save(q,quality=93)
    im.thumbnail((300,200)); return q,o,im
if __name__=='__main__':
    ps=[p for i in '1234' for p in sorted(glob.glob(f'src/{i}/*.jpg'))]
    with Pool(4) as pool: r=pool.map(f,ps)
    from collections import Counter; print(Counter((a.split('/')[1],'P' if o[1]>o[0] else 'L') for a,o,_ in r)); print(Counter(o for _,o,_ in r).most_common(8))
    from PIL import ImageDraw
    for k in range(0,len(r),60):
        s=Image.new('RGB',(2000,1320))
        d=ImageDraw.Draw(s)
        for j,(a,o,t) in enumerate(r[k:k+60]):
            t.thumbnail((198,205)); x,y=j%10*200,j//10*220; s.paste(t,(x,y)); d.text((x,y+206),a[4:20],fill='white')
        s.save(f'prev/c{k//60}.jpg',quality=80)
