"""Join JPWI to the postcode polygons; write tiles (PMTiles) and lookup shards.
usage: build_data.py DL_DIR OUT_DIR [PREF_CODE]   (no PREF_CODE = nationwide)
DL_DIR holds jpwi/jpwi.csv, poly/japan_postal_areas.parquet, ex/ and sp/ (unzipped extras / special_postcodes)."""
import sys, os, json, subprocess, collections
import numpy as np, pandas as pd, shapely, pyarrow.parquet as pq
dl, out = sys.argv[1:3]; pref = sys.argv[3] if len(sys.argv) > 3 else None
os.makedirs(f'{out}/lookup', exist_ok=True)

j = pd.read_csv(f'{dl}/jpwi/jpwi.csv', dtype={'postcode': str}).rename(columns={'postcode': 'pc'})
V = ['JPWI', 'popdensity', 'intdensity', 'dvariety']
j['rank'] = j.JPWI.rank(ascending=False, method='min').astype(int)
stats = {'n': len(j), 'median': {v: float(j[v].median()) for v in V},
         # JPWI = mean of the three z-scores of sqrt(x)
         'z': {v: [float(np.sqrt(j[v]).mean()), float(np.sqrt(j[v]).std(ddof=0))] for v in V[1:]},
         'hist': {'x0': -1.9, 'w': 0.1, 'n': np.bincount(np.floor((j.JPWI + 1.9) * 10 + 1e-9).astype(int), minlength=45).tolist()},
         'pct': {v: [round(float(q), 4) for q in np.percentile(j[v], range(101))] for v in V}}

cols = ['postal_code', 'pref_code', 'ward_name', 'postal_town', 'confidence_level', 'is_partial', 'geometry']
flt = [('pref_code', '==', pref)] if pref else None
P = pq.read_table(f'{dl}/poly/japan_postal_areas.parquet', columns=cols, filters=flt).to_pandas()
P['geom'] = shapely.from_wkb(P.pop('geometry').values)
P = P.rename(columns={'postal_code': 'pc'}).merge(j, on='pc', how='left')

st = pd.read_parquet(f'{dl}/ex/postal_status.parquet').drop_duplicates('postcode').set_index('postcode')
no = j[~j.pc.isin(set(pq.read_table(f'{dl}/poly/japan_postal_areas.parquet', columns=['postal_code'])['postal_code'].to_pylist()))].copy()
no['ward_name'] = no.pc.map(st.ward_name); no['postal_town'] = no.pc.map(st.town_raw)
no['pref_code'] = no.pc.map(st.municipality).str[:2]
miss = no.pref_code.isna()
if miss.any():
    A = pq.read_table(f'{dl}/poly/japan_postal_areas.parquet', columns=['pref_code', 'repr_lon', 'repr_lat']).to_pandas()
    t = shapely.STRtree(shapely.points(A.repr_lon, A.repr_lat))
    no.loc[miss, 'pref_code'] = A.pref_code.values[t.nearest(shapely.points(no.lon[miss], no.lat[miss]))]
if pref: no = no[no.pref_code == pref]

r = lambda x, n: None if pd.isna(x) else round(float(x), n)
s = lambda x: None if pd.isna(x) else str(x)
shards = collections.defaultdict(dict)
def row(d, bbox, kind):
    shards[d.pc[:3]][d.pc] = {'v': None if pd.isna(d.JPWI) else [r(d.JPWI, 3), r(d.popdensity, 0), r(d.intdensity, 1), int(d.dvariety)],
        'r': None if pd.isna(d.JPWI) else int(d['rank']), 'p': None if pd.isna(d.JPWI) else [r(d.lon, 5), r(d.lat, 5)],
        'b': bbox, 'a': [s(d.pref_code), s(d.ward_name), s(d.postal_town)], 'k': kind}
for pc, g in P.groupby('pc'):
    b = [round(float(x), 5) for x in shapely.total_bounds(g.geom.values)]
    row(g.iloc[0], b, 'e' if (g.confidence_level != 'high').any() or g.is_partial.any() else 'h')
for _, d in no.iterrows(): row(d, None, 'n')
sp = pd.read_parquet(f'{dl}/sp/special_postcode_summary.parquet', columns=['postcode', 'municipality_codes'])
for pc, m in zip(sp.postcode, sp.municipality_codes):
    if (pref is None or any(x[:2] == pref for x in m)) and pc not in shards[pc[:3]]: shards[pc[:3]][pc] = {'k': 's'}
for k, v in shards.items():
    if v: json.dump(v, open(f'{out}/lookup/{k}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
tot = [float(x) for x in shapely.total_bounds(np.r_[P.geom.values, shapely.points(no.lon, no.lat)])]
json.dump({**stats, 'bounds': tot, 'pref': pref}, open(f'{out}/stats.json', 'w'))

def feats(df, geoms, path):
    with open(path, 'w') as f:
        for pc, v, g in zip(df.pc, df.JPWI, shapely.to_geojson(geoms)):
            pr = {'pc': pc} if pd.isna(v) else {'pc': pc, 'v': round(float(v), 3)}
            f.write(f'{{"type":"Feature","properties":{json.dumps(pr)},"geometry":{g}}}\n')
feats(P, P.geom.values, f'{out}/area.ndjson'); feats(no, shapely.points(no.lon, no.lat), f'{out}/point.ndjson')
tc = os.path.join(os.path.dirname(sys.executable), 'tippecanoe')
subprocess.run([tc, '-q', '-f', '-P', '-o', f'{out}/jpwi.pmtiles', '-Z4', '-z12', '-r1', '--no-feature-limit', '--no-tile-size-limit',
    '--no-simplification-of-shared-nodes', '--simplification=6', '-L', f'area:{out}/area.ndjson', '-L', f'point:{out}/point.ndjson'], check=True)
print(len(P), 'polygons', len(no), 'points', len(shards), 'shards', os.path.getsize(f'{out}/jpwi.pmtiles') / 1e6, 'MB')
