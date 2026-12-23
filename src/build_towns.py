"""Make the place-name list for the search box from Japan Post's postcode list.
usage: build_towns.py DL_DIR OUT_DIR   (run after build_data.py; keeps only postcodes in OUT_DIR/lookup)
towns.json = [[prefecture code, municipality, "7-digit postcode + place name|..."], ...]"""
import sys, json, glob, collections
import pandas as pd
dl, out = sys.argv[1:3]
have = {pc for f in glob.glob(f'{out}/lookup/*.json') for pc, d in json.load(open(f)).items() if d['k'] != 's'}
s = pd.read_parquet(f'{dl}/ex/postal_status.parquet', columns=['municipality', 'ward_name', 'postcode', 'town_raw'])
s = s[s.postcode.isin(have) & (s.town_raw != '以下に掲載がない場合')].drop_duplicates()
assert not s.town_raw.str.contains('|', regex=False).any()
g = collections.OrderedDict()
for m, w, pc, t in s.sort_values(['municipality', 'postcode'], kind='stable').itertuples(index=False):
    g.setdefault((int(m[:2]), w), []).append(pc + t)
with open(f'{out}/towns.json', 'w', encoding='utf-8') as f:
    json.dump([[p, w, '|'.join(v)] for (p, w), v in g.items()], f, ensure_ascii=False, separators=(',', ':'))
print(len(s), 'names', len(g), 'municipalities')
