"""Download municipal boundaries (N03, 2026-01-01) and main roads (N13-24: national, prefectural, expressway).
usage: fetch_admin_road.py DL_DIR   -> DL_DIR/road/*.ndjson, DL_DIR/admin/*.geojson"""
import re,sys,os,json,zipfile,time,urllib.request
from concurrent.futures import ProcessPoolExecutor
H='https://nlftp.mlit.go.jp';DL=sys.argv[1]
def get(u):
    for i in range(5):
        try:
            with urllib.request.urlopen(u,timeout=120) as r:return r.read()
        except Exception:
            if i==4:raise
            time.sleep(3*2**i)
def save(o,b):
    open(o+'.t','wb').write(b);os.replace(o+'.t',o)
def road(m):
    o=f'{DL}/road/{m}.ndjson'
    if os.path.exists(o):return m,-1
    p=f'{DL}/road/{m}.zip';save(p,get(f'{H}/ksj/gml/data/N13/N13-24/N13-24_{m}_GEOJSON.zip'));out=[]
    with zipfile.ZipFile(p) as z,z.open([n for n in z.namelist() if n.endswith('.geojson')][0]) as f:
        for l in f:
            if not re.search(rb'"N13_003": "[124]"',l) or b'"N13_004": "5"' in l:continue
            q=json.loads(l.strip().rstrip(b','));c=q['properties']['N13_003']
            g=q['geometry'];
            if not g:continue
            r=lambda x:[round(x[0],6),round(x[1],6)] if isinstance(x[0],(int,float)) else [r(y) for y in x]
            out.append(json.dumps({'type':'Feature','properties':{'k':{'4':1,'1':2,'2':3}[c]},'geometry':{'type':g['type'],'coordinates':r(g['coordinates'])}},separators=(',',':'))+'\n')
    save(o,''.join(out).encode());os.remove(p);return m,len(out)
def admin(p):
    o=f'{DL}/admin/{p}.geojson'
    if os.path.exists(o):return p,-1
    t=f'{DL}/admin/{p}.zip';save(t,get(f'{H}/ksj/gml/data/N03/N03-2026/N03-20260101_{p}_GML.zip'))
    with zipfile.ZipFile(t) as z:
        n=[x for x in z.namelist() if x.endswith('.geojson')];b=z.read(n[0])
    save(o,b);os.remove(t);return p,n
if __name__=='__main__':
    for d in('road','admin'):os.makedirs(f'{DL}/{d}',exist_ok=True)
    M=sorted(set(re.findall(r'N13-24_(\d{4})_GEOJSON',get(f'{H}/ksj/gml/datalist/KsjTmplt-N13-2024.html').decode())))
    with ProcessPoolExecutor(4) as ex:
        a=[ex.submit(admin,f'{i:02}') for i in range(1,48)]+[ex.submit(road,m) for m in M]
        for f in a:print(*f.result(),flush=True)
    print('done',len(M))
