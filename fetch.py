import re,html,os,subprocess
from concurrent.futures import ThreadPoolExecutor
jobs=[]
for i in '1234':
    s=open(f'list/{i}.html').read()
    e=re.findall(r'id="entry-([^"]+)".*?flip-entry-title">([^<]*)<',s,re.S)
    print(i,len(e),e[0][1],e[-1][1])
    os.makedirs(f'src/{i}',exist_ok=True)
    jobs+=[(i,a,html.unescape(t).replace('/','_')) for a,t in e]
def g(j):
    i,a,t=j;p=f'src/{i}/{t}'
    for _ in range(4):
        r=subprocess.run(['curl','-sfL','-m','150','-o',p,'-w','%{content_type}',f'https://drive.usercontent.google.com/download?id={a}&export=download&confirm=t'],capture_output=True,text=True)
        if r.returncode==0 and 'html' not in r.stdout: return
    return (j,r.stdout,r.returncode)
with ThreadPoolExecutor(12) as ex: print('fail',[x for x in ex.map(g,jobs) if x])
