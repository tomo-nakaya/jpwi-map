"""Municipal borders, names, main roads -> base.pmtiles; search list with JPWI summary -> cities.json.
usage: build_admin.py DL_DIR OUT_DIR [PREF_CODE]"""
import sys,os,json,glob,subprocess,collections
import numpy as np,pandas as pd,shapely,pyarrow.parquet as pq
dl,out=sys.argv[1:3];pref=sys.argv[3] if len(sys.argv)>3 else None
G=collections.defaultdict(list);name={}
for f in sorted(glob.glob(f'{dl}/admin/*.geojson')):
    if pref and os.path.basename(f)[:2]!=pref:continue
    for q in json.load(open(f,encoding='utf-8'))['features']:
        p=q['properties'];c=p['N03_007']
        if not c or not p['N03_004'] or p['N03_004']=='所属未定地':continue
        g=q['geometry'];G[c]+=[[np.round(np.array(r)[:,:2],6) for r in poly] for poly in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']])]
        name[c]=(p['N03_001'],p['N03_004'],p['N03_005'] or '')
codes=sorted(G)
# borders = segments shared by two municipalities (the coast is left out)
A=[];O=[]
for i,c in enumerate(codes):
    for poly in G[c]:
        for r in poly:
            k=np.round(r*1e6).astype(np.int64);s=np.c_[k[:-1],k[1:]];sw=(s[:,0]>s[:,2])|((s[:,0]==s[:,2])&(s[:,1]>s[:,3]));s[sw]=s[sw][:,[2,3,0,1]];A.append(s);O.append(np.full(len(s),i))
A=np.concatenate(A);O=np.concatenate(O);o=np.lexsort(A.T[::-1]);A=A[o];O=O[o]
same=(A[1:]==A[:-1]).all(1)&(O[1:]!=O[:-1]);S=A[1:][same];a=O[1:][same];b=O[:-1][same]
def kind(x,y):
    p,q=name[codes[x]],name[codes[y]];return 1 if p[0]!=q[0] else 3 if p[1]==q[1] and p[2] else 2
pk=a.astype(np.int64)*10000+b;u,inv=np.unique(pk,return_inverse=True);n=0
with open(f'{out}/border.ndjson','w') as w:
    L=shapely.linestrings((S/1e6).reshape(-1,2,2))
    od=np.argsort(inv,kind='stable');cut=np.searchsorted(inv[od],np.arange(len(u)+1))
    for i,x in enumerate(u):
        m=shapely.line_merge(shapely.union_all(L[od[cut[i]:cut[i+1]]]));n+=1
        w.write(f'{{"type":"Feature","properties":{{"k":{kind(int(x//10000),int(x%10000))}}},"geometry":{shapely.to_geojson(m)}}}\n')
# postcode -> municipality
P=pq.read_table(f'{dl}/poly/japan_postal_areas.parquet',columns=['postal_code','municipality_code']).to_pandas().set_axis(['pc','m'],axis=1)
st=pd.read_parquet(f'{dl}/ex/postal_status.parquet',columns=['postcode','municipality']).set_axis(['pc','m'],axis=1)
X=pd.concat([P,st[~st.pc.isin(P.pc)]]).drop_duplicates();j=pd.read_csv(f'{dl}/jpwi/jpwi.csv',dtype={'postcode':str})
X=X.merge(j[['postcode','JPWI']],left_on='pc',right_on='postcode');v=X.groupby('m').JPWI.apply(list).to_dict()
if not pref:print('municipality codes without a boundary',sorted(set(v)-set(codes)),'boundary without JPWI',[name[c] for c in codes if c not in v])
C=[];poly=open(f'{out}/city.ndjson','w');lab=open(f'{out}/cityname.ndjson','w')
def add(code,pr,nm,geoms,vals,lv):
    g=shapely.make_valid(shapely.multipolygons(geoms)) if len(geoms)>1 else geoms[0]
    ar=shapely.area(geoms);big=[x for x,y in zip(geoms,ar) if y>=ar.max()*.05];bb=[round(float(x),4) for x in shapely.total_bounds(big)]
    C.append([code,pr,nm,bb,len(vals),round(float(np.median(vals)),3) if vals else None])
    poly.write(f'{{"type":"Feature","properties":{{"c":"{code}"}},"geometry":{shapely.to_geojson(g)}}}\n')
    pt=shapely.maximum_inscribed_circle(geoms[int(ar.argmax())],tolerance=.002);pt=shapely.get_point(pt,0)
    lab.write(json.dumps({'type':'Feature','properties':{'n':nm,'l':lv},'geometry':json.loads(shapely.to_geojson(pt))},ensure_ascii=False)+'\n')
des=collections.defaultdict(list)
for c in codes:
    g=[shapely.Polygon(x[0],x[1:]) for x in G[c]];pr,ci,wd=name[c]
    add(c,pr,ci+wd,g,v.get(c,[]),1 if wd else 0)
    if wd:des[(pr,ci)].append(c)
for (pr,ci),cs in des.items():
    u_=shapely.union_all(shapely.make_valid(np.array([shapely.Polygon(x[0],x[1:]) for c in cs for x in G[c]])))
    pcs=[x for c in cs for x in v.get(c,[])]
    add(cs[0][:3]+'x'+cs[0][3:4],pr,ci,list(shapely.get_parts(u_)),pcs,2)
poly.close();lab.close();C.sort(key=lambda r:(r[0][:3],'x' not in r[0],r[0]))
json.dump(C,open(f'{out}/cities.json','w'),ensure_ascii=False,separators=(',',':'))
B=json.load(open(f'{out}/stats.json'))['bounds'];mz={1:5,2:7,3:10}
with open(f'{out}/road.ndjson','w') as w:
    nr=0
    for f in sorted(glob.glob(f'{dl}/road/*.ndjson')):
        m=os.path.basename(f)[:4];y=int(m[:2])/1.5;x=int(m[2:])+100
        if pref and (y+.67<B[1]-.1 or y>B[3]+.1 or x+1<B[0]-.1 or x>B[2]+.1):continue
        for l in open(f):
            k=int(l[l.index('"k":')+4]);w.write(l.replace('"properties"',f'"tippecanoe":{{"minzoom":{mz[k]}}},"properties"',1));nr+=1
tc=os.path.join(os.path.dirname(sys.executable),'tippecanoe')
subprocess.run([tc,'-q','-f','-P','-o',f'{out}/base.pmtiles','-Z5','-z12','-r1','--no-feature-limit','--no-tile-size-limit','--simplification=4','--coalesce','--reorder','--no-tiny-polygon-reduction',
  *[z for k in('road','border','city','cityname') for z in('-L',f'{k}:{out}/{k}.ndjson')]],check=True)
print(len(codes),'municipalities',len(C),'in list',n,'borders',nr,'roads',os.path.getsize(f'{out}/base.pmtiles')/1e6,'MB')
