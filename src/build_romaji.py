"""Romanised place names for the English page, made from the kana readings in Japan Post's postcode list.
usage: build_romaji.py UTF_KEN_ALL.csv DATA_DIR CITYNAME.ndjson   (run after build_towns.py)
DATA_DIR/en/cities.json = {municipality code used in cities.json: "Aoba-ku, Sendai-shi"}
DATA_DIR/en/towns.json  = same rows as towns.json, romanised, for the search box
DATA_DIR/en/lookup/NNN.json = {postcode: "Katahira, Aoba-ku, Sendai-shi"}, for the area shown
DATA_DIR/en/labels.geojson = the municipality labels of build_admin.py (cityname.ndjson), romanised"""
import sys, csv, json, os, re, collections, unicodedata
src, out, lab = sys.argv[1:4]
BASE = dict(zip('アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヰヱヲンガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポヴ',
  'a i u e o ka ki ku ke ko sa shi su se so ta chi tsu te to na ni nu ne no ha hi fu he ho ma mi mu me mo ya yu yo ra ri ru re ro wa i e o n ga gi gu ge go za ji zu ze zo da ji zu de do ba bi bu be bo pa pi pu pe po vu'.split()))
SM = {'ャ': 'a', 'ュ': 'u', 'ョ': 'o'}
FOR = {'ティ': 'ti', 'ディ': 'di', 'ファ': 'fa', 'フィ': 'fi', 'フェ': 'fe', 'フォ': 'fo', 'シェ': 'she', 'ジェ': 'je', 'チェ': 'che', 'ウィ': 'wi', 'ウェ': 'we', 'ウォ': 'wo', 'デュ': 'dyu', 'トゥ': 'tu', 'ドゥ': 'du', 'ヴァ': 'va', 'ヴィ': 'vi', 'ヴェ': 've', 'ヴォ': 'vo', 'ツァ': 'tsa', 'テュ': 'tyu'}
# Readings that start with ウ: after an o or u sound they open a new word (Katsu-ura), so ウ is not a long vowel there
HEAD = {'浦': 'ウラ', '裏': 'ウラ', '上': 'ウエ', '植': 'ウエ', '内': 'ウチ', '打': 'ウチ', '海': 'ウミ', '梅': 'ウメ', '牛': 'ウシ', '丑': 'ウシ', '後': 'ウシロ', '臼': 'ウス', '碓': 'ウス', '薄': 'ウス', '歌': 'ウタ', '魚': 'ウオ', '鵜': 'ウ', '受': 'ウケ', '売': 'ウリ', '瓜': 'ウリ', '漆': 'ウルシ', '潤': 'ウル', '畝': 'ウネ', '運': 'ウン', '雲': 'ウン', '氏': 'ウジ', '宇治': 'ウジ', '宇': 'ウ', '兎': 'ウサ', '請': 'ウケ', '江': None,
  '岡': 'オカ', '丘': 'オカ', '尾': 'オ', '於': 'オ', '折': 'オリ', '沖': 'オキ', '奥': 'オク', '織': 'オリ', '起': 'オコシ', '落': 'オチ', '帯': 'オビ', '面': 'オモテ', '鬼': 'オニ', '押': 'オシ', '小': 'オ', '男': 'オ', '緒': 'オ', '雄': 'オ'}
def marks(kana, kanji):
    keep = set()
    for k, r in HEAD.items():
        if not r or k not in kanji or (k == '内' and '河内' in kanji and 'コウチ' in kana) or (r == 'ウ' and len(kana) < 3) or (k == '小' and kanji[0] == '小'): continue
        for m in re.finditer(r, kana):
            if m.start() and r not in 'ウオ':
                if kana[m.start()-1] not in 'ョュ' and '青梅' not in kanji: keep.add(m.start())
            elif m.start():
                i = kanji.index(k)  # only when the character is not the first one and the reading before it could end here
                if i and m.start() >= i: keep.add(m.start())
    return keep
def roma(kana, kanji=''):
    s = unicodedata.normalize('NFKC', kana); keep = marks(s, kanji); r = []; i = 0; dbl = False; last = ''
    while i < len(s):
        c, two = s[i], s[i:i+2]
        if two in FOR: t = FOR[two]; n = 2
        elif len(two) == 2 and two[1] in SM and c in BASE and BASE[c].endswith('i') and c != 'イ':
            b = BASE[c][:-1]; t = b + ('' if b in ('sh', 'ch', 'j') else 'y') + SM[two[1]]; n = 2
        elif c == 'ッ': dbl = True; i += 1; continue
        elif c in 'ーー‐': i += 1; continue
        elif c in BASE: t = BASE[c]; n = 1
        elif c in 'ャュョァィゥェォヮ': t = {'ャ': 'ya', 'ュ': 'yu', 'ョ': 'yo', 'ヮ': 'wa'}.get(c) or BASE[chr(ord(c)+1)]; n = 1
        else: t = c; n = 1
        long = i not in keep and ((c == 'ウ' and n == 1 and last and (last.endswith('o') or last in ('kyu', 'shu', 'chu', 'nyu', 'hyu', 'myu', 'ryu', 'gyu', 'ju', 'byu', 'yu', 'ku', 'gu', 'fu', 'su', 'tsu') and not (last in ('ku', 'gu', 'fu', 'su', 'tsu') and not re.search('[空宮数枢風通封夫富]', kanji)))) or (c == 'オ' and n == 1 and last.endswith('o') and s[i-1] in 'オコソトノホモヨロゴゾドボ'))
        if long: last = '-'; i += n; continue
        if dbl: t = ('t' if t.startswith('ch') else t[0]) + t; dbl = False
        if last == 'n' and t[0] in 'aiueoy': t = "'" + t
        r.append(t); last = t.lstrip("'"); i += n
    return ''.join(r)
cap = lambda s: re.sub(r"^[a-z]", lambda m: m[0].upper(), s)
SUF = [('市', 'シ'), ('区', 'ク'), ('町', 'チョウ'), ('町', 'マチ'), ('村', 'ムラ'), ('村', 'ソン')]
def suffixed(kanji, kana):
    for a, b in SUF:
        if kanji.endswith(a) and kana.endswith(b) and len(kana) > len(b): return cap(roma(kana[:-len(b)], kanji[:-1])) + '-' + roma(b)
    return cap(roma(kana, kanji))
rows = list(csv.reader(open(src, encoding='utf-8')))
city = {}  # (prefecture number, name without the county) -> kana
GUN = re.compile('^(?!郡山市|郡上市|蒲郡市|小郡市|大和郡山市).+?郡(?=.+[町村]$)')
wards = collections.defaultdict(list)
for r in rows:
    p, kn, kj = int(r[0][:2]), r[4], r[7]
    for a, b in (('三宅島', 'ミヤケジマ'), ('八丈島', 'ハチジョウジマ')):  # the list writes the island before the name
        if kj.startswith(a) and kn.startswith(b): city[p, kj[len(a):]] = kn[len(b):]
    m = GUN.match(kj)
    if m:
        kj = kj[m.end():]; g = [x.end() for x in re.finditer('グン', kn) if len(kn) - x.end() >= 3]; kn = kn[g[-1]:]
    city[p, kj] = kn
    w = re.match('(.+?市)(.+区)$', kj)
    if w: wards[p, w[1]].append((kj, kn))
name = {}; parent = {}
for (p, c), l in wards.items():
    pre = os.path.commonprefix([k for _, k in l]); pre = pre[:pre.rindex('シ')+1]
    parent[p, c] = suffixed(c, pre)
    for kj, kn in l: name[p, kj] = suffixed(kj[len(c):], kn[len(pre):]) + ', ' + parent[p, c]
for (p, kj), kn in city.items(): name.setdefault((p, kj), suffixed(kj, kn))
name.update(parent)
# Spellings the rules cannot give; most are the municipality's own
for (p, n), e in {(27, '箕面市'): 'Minoh-shi', (35, '周防大島町'): 'Suo-Oshima-cho', (35, '山陽小野田市'): "San'yo-Onoda-shi", (44, '豊後大野市'): 'Bungo-Ono-shi'}.items(): assert (p, n) in name; name[p, n] = e
# Northern Territories: on the map, but without postcodes
name.update({(1, '色丹村'): 'Shikotan-mura', (1, '留夜別村'): 'Ruyabetsu-mura', (1, '留別村'): 'Rubetsu-mura', (1, '紗那村'): 'Shana-mura', (1, '蘂取村'): 'Shibetoro-mura'})
PF = '北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県'.split()
short = lambda c: re.sub('^(三宅島(?=三宅村)|八丈島(?=八丈町))', '', GUN.sub('', c))
strip = lambda s: re.sub('[（(].*', '', s)
town = collections.defaultdict(dict)
for r in rows:
    if r[8] != '以下に掲載がない場合': town[r[2]][strip(r[8])] = cap(roma(strip(r[5]), strip(r[8])))
os.makedirs(f'{out}/en/lookup', exist_ok=True)
dump = lambda f, d: json.dump(d, open(f'{out}/en/{f}', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
C = {}; miss = []
for c, pf, n, *_ in json.load(open(f'{out}/cities.json', encoding='utf-8')):
    k = (PF.index(pf) + 1, n)
    if k in name: C[c] = name[k]
    else: miss.append((c, pf, n))
print(len(C), 'municipalities; without a reading:', miss)
T = []; nt = 0; bad = []
sh = collections.defaultdict(dict)
for p, m, s in json.load(open(f'{out}/towns.json', encoding='utf-8')):
    v = []
    for x in s.split('|'):
        pc, t = x[:7], strip(x[7:]); e = town[pc].get(t); nt += 1
        if not e: bad.append((pc, x[7:])); continue
        if pc + e not in v: v.append(pc + e)
    T.append([p, name[p, short(m)], '|'.join(v)])
print(nt, 'names; without a reading:', len(bad), bad[:8])
dump('cities.json', C); dump('towns.json', T)
for r in rows:
    a = sh[r[2][:3]].setdefault(r[2], [name[int(r[0][:2]), short(r[7])], []]); t = town[r[2]].get(strip(r[8]))
    if t and t not in a[1]: a[1].append(t)
for k, d in sh.items(): dump(f'lookup/{k}.json', {pc: '; '.join(t[:6]) + (' and others' if len(t) > 6 else '') + ', ' * bool(t) + c for pc, (c, t) in d.items()})
# Labels: several municipalities share a name, so take the one whose box holds the point
box = collections.defaultdict(list); F = []
for c, pf, n, b, *_ in json.load(open(f'{out}/cities.json', encoding='utf-8')): box[n].append((b, C[c]))
for l in open(lab, encoding='utf-8'):
    f = json.loads(l); q = f['properties']; x, y = (round(v, 4) for v in f['geometry']['coordinates'])
    e = {e for b, e in box[q['n']] if b[0] <= x <= b[2] and b[1] <= y <= b[3]}
    assert len(e) == 1, (q, x, y, e)
    F.append({'type': 'Feature', 'properties': {'n': e.pop().split(', ')[0], 'l': q['l']}, 'geometry': {'type': 'Point', 'coordinates': [x, y]}})
dump('labels.geojson', {'type': 'FeatureCollection', 'features': F})
