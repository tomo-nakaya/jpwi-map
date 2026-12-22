"""Fetch only the *_ritteki.geojson files of A55-24 (city planning data) by HTTP range. usage: fetch_plan.py DL_DIR"""
import re,json,io,zipfile,urllib.request,sys,os
from concurrent.futures import ThreadPoolExecutor
H='https://nlftp.mlit.go.jp'
OUT=sys.argv[1]+'/a55/'
t=urllib.request.urlopen(H+'/ksj/js/tokei_data2024.js',timeout=60).read().decode('utf-8-sig')
rows=json.loads(re.sub(r',\s*\]','] ',t[t.index('['):t.rindex(']')+1]))
P=[r for r in rows if r['citycode'].endswith('000') and r['data'].startswith('GEOJSON')]
class R(io.RawIOBase):
    def __init__(s,u):
        s.u=u;s.p=0;s.n=int(urllib.request.urlopen(urllib.request.Request(u,method='HEAD'),timeout=60).headers['Content-Length']);s.got=0
    def seekable(s):return True
    def readable(s):return True
    def tell(s):return s.p
    def seek(s,o,w=0):s.p=o if w==0 else s.p+o if w==1 else s.n+o;return s.p
    def get(s,e):
        import time
        for i in range(5):
            try:
                r=urllib.request.urlopen(urllib.request.Request(s.u,headers={'Range':f'bytes={s.p}-{e}'}),timeout=60);assert r.status==206;return r.read()
            except Exception:
                if i==4: raise
                time.sleep(2*2**i)
    def readinto(s,b):
        if s.p>=s.n:return 0
        e=min(s.p+len(b),s.n)-1;d=s.get(e);b[:len(d)]=d;s.p+=len(d);s.got+=len(d);return len(d)
def go(r):
    f=R(H+r['dl']);z=zipfile.ZipFile(io.BufferedReader(f,1<<18));k=[]
    for n in z.namelist():
        if re.search(r'ritteki',n,re.I): 
            o=OUT+os.path.basename(n);d=z.read(n);open(o+'.t','wb').write(d);os.replace(o+'.t',o);k.append(o)
    return r['pref'],r['filecapacity'],len(z.namelist()),len(k),f.got/1e6
os.makedirs(OUT,exist_ok=True)
if __name__=='__main__':
    print(len(P)); Q=P
    with ThreadPoolExecutor(4) as ex:
        for x in ex.map(go,Q): print(*x,flush=True)
