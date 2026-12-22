"""Railways (N02-24) and bus stops (P11-22) to transit.pmtiles. usage: build_transit.py DL_DIR OUT_DIR [PREF_CODE]"""
import sys,os,json,glob,zipfile,subprocess,collections
from concurrent.futures import ProcessPoolExecutor
def bus(z):
    with zipfile.ZipFile(z) as f:
        n=[x for x in f.namelist() if x.endswith('.geojson')][0]; o=[]
        for q in json.loads(f.read(n))['features']:
            p=q['properties']; o.append(json.dumps({'type':'Feature','tippecanoe':{'minzoom':11},'properties':{'n':p['P11_001'],'o':p['P11_002']},'geometry':q['geometry']},ensure_ascii=False))
    return o
if __name__=='__main__':
    dl,out=sys.argv[1:3]; pref=sys.argv[3] if len(sys.argv)>3 else None
    B=json.load(open(f'{out}/stats.json'))['bounds']; m=.3
    near=lambda c:not pref or any(B[0]-m<x<B[2]+m and B[1]-m<y<B[3]+m for x,y in c)
    w={k:open(f'{out}/{k}.ndjson','w') for k in('rail','station','bus')}; nr=0
    for q in json.load(open(glob.glob(f'{dl}/rail/x/*Section.geojson')[0]))['features']:
        p=q['properties']
        if near(q['geometry']['coordinates']): nr+=1; w['rail'].write(json.dumps({'type':'Feature','properties':{'n':p['N02_003'],'o':p['N02_004'],'s':int(p['N02_002']=='1')},'geometry':q['geometry']},ensure_ascii=False)+'\n')
    st=collections.OrderedDict()
    for q in json.load(open(glob.glob(f'{dl}/rail/x/*Station.geojson')[0]))['features']:
        p=q['properties'];c=q['geometry']['coordinates']
        if near(c):
            s=st.setdefault((p['N02_005g'],p['N02_005']),{'c':c[len(c)//2] if len(c)>2 else [sum(x)/2 for x in zip(c[0],c[-1])],'l':[]})
            if p['N02_003'] not in s['l']: s['l'].append(p['N02_003'])
    for (_,n),s in st.items(): w['station'].write(json.dumps({'type':'Feature','properties':{'n':n,'l':'・'.join(s['l'])},'geometry':{'type':'Point','coordinates':s['c']}},ensure_ascii=False)+'\n')
    nb=0
    with ProcessPoolExecutor(3) as ex:
        for o in ex.map(bus,sorted(glob.glob(f'{dl}/bus/x/P11-22_{pref or "*"}_GML.zip'))): nb+=len(o); w['bus'].write('\n'.join(o)+'\n')
    [f.close() for f in w.values()]
    tc=os.path.join(os.path.dirname(sys.executable),'tippecanoe')
    subprocess.run([tc,'-q','-f','-P','-r1','--no-feature-limit','--no-tile-size-limit','-Z5','-z12','-o',f'{out}/transit.pmtiles',
        *[x for k in w for x in('-L',f'{k}:{out}/{k}.ndjson')]],check=True)
    print(nr,'rail',len(st),'stations',nb,'bus stops',os.path.getsize(f'{out}/transit.pmtiles')/1e6,'MB')
