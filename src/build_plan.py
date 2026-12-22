"""Location optimization plan areas (A55-24 *_ritteki.geojson) to plan.pmtiles. usage: build_plan.py DL_DIR OUT_DIR [PREF_CODE]"""
import sys,os,json,glob,subprocess,collections
import shapely
from concurrent.futures import ProcessPoolExecutor
T={'立地適正化計画区域':0,'居住誘導区域':1,'都市機能誘導区域':2}
def one(f):
    g=collections.defaultdict(list); bad=collections.Counter()
    for q in json.load(open(f,encoding='utf-8-sig'))['features']:
        p=q['properties']; t=T.get((p.get('AreaType') or '').strip())
        if t is None or not q['geometry']: bad[str(p.get('AreaType'))]+=1; continue
        s=shapely.make_valid(shapely.from_geojson(json.dumps(q['geometry'])))
        g[(t,(p.get('Cityname') or '').strip())]+= [x for x in shapely.get_parts(s) if x.geom_type in('Polygon','MultiPolygon')]
    out=[]
    for (t,c),v in g.items():
        u=shapely.union_all(v,grid_size=1e-7)
        out.append(json.dumps({'type':'Feature','properties':{'t':t,'c':c},'geometry':json.loads(shapely.to_geojson(u))},ensure_ascii=False))
    return os.path.basename(f)[:5],sorted({k[0] for k in g}),bad,out,[shapely.from_geojson(json.dumps(json.loads(o)['geometry'])).bounds for o in out]
if __name__=='__main__':
    dl,out=sys.argv[1:3]; pref=sys.argv[3] if len(sys.argv)>3 else ''
    n=collections.Counter(); bad=collections.Counter(); B=[]
    with ProcessPoolExecutor(3) as ex, open(f'{out}/plan.ndjson','w') as w:
        for code,ts,b,o,bb in ex.map(one,sorted(glob.glob(f'{dl}/a55/{pref}*_ritteki.geojson'))):
            n['cities']+=1; n.update(ts); bad+=b; w.write(''.join(x+'\n' for x in o)); B+=[(code,x) for x in bb]
    odd=[(c,b) for c,b in B if not(122<b[0]<146 and 24<b[1]<46 and b[2]<149)]
    subprocess.run([os.path.join(os.path.dirname(sys.executable),'tippecanoe'),'-q','-f','-P','-o',f'{out}/plan.pmtiles','-Z6','-z12','-r1','--no-feature-limit','--no-tile-size-limit','--simplification=6','-L',f'plan:{out}/plan.ndjson'],check=True)
    print(dict(n),'skipped',dict(bad),'odd bounds',odd[:5],os.path.getsize(f'{out}/plan.pmtiles')/1e6,'MB')
