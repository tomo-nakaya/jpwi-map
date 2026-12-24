"""Make en/index.html, the English page, from index.html.

Usage: python3 src/build_en.py   (from anywhere; run it again after every change to index.html)

Every Japanese text of index.html has its English here. The build stops when a text is not found
(it was changed in index.html) or when Japanese is left over (a new text has no English yet).
Romanised place names come from data/en/ (src/build_romaji.py) and are used by src/en_names.js.
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = 'https://tomo-nakaya.github.io/jpwi-map/'
JA_DESC = '全国の郵便番号ごとに、ウォーカビリティ（walkability、歩いて暮らせる度合い）を地図で見られます。郵便番号・市区町村名・町名で検索すると、JPWIの値と全国順位、人口密度、交差点密度、施設種類数、期待される歩行時間を確認できます。'
DESC = 'Map of walkability in Japan by postcode: how easily daily life can be done on foot. Search by postcode, municipality or town name to see the Japan Postcode-level Walkability Index (JPWI), its national rank, population density, intersection density, number of facility types and expected walking time.'

T = [
 # ---- head
 ('<html lang="ja">', '<html lang="en">'),
 ('<title>JPWIマップ｜全国のウォーカビリティ（walkability）を郵便番号でみる</title>', '<title>JPWI Map | Walkability in Japan by postcode</title>'),
 ('content="JPWIマップ｜全国のウォーカビリティ（walkability）を郵便番号でみる"', 'content="JPWI Map | Walkability in Japan by postcode"'),
 (JA_DESC, DESC),
 (f'rel="canonical" href="{URL}"', f'rel="canonical" href="{URL}en/"'),
 (f'og:url" content="{URL}"', f'og:url" content="{URL}en/"'), ('content="ja_JP"', 'content="en"'),
 ('og:site_name" content="JPWIマップ"', 'og:site_name" content="JPWI Map"'),
 (f'"name": "JPWIマップ", "alternateName": ["JPWI Map", "Japan Postcode-level Walkability Index (JPWI) Map"], "url": "{URL}"', f'"name": "JPWI Map", "alternateName": ["Japan Postcode-level Walkability Index (JPWI) Map"], "url": "{URL}en/"'),
 ('"inLanguage": "ja"', '"inLanguage": "en"'),
 ('"name": "中谷友樹", "alternateName": "Tomoki Nakaya"', '"name": "Tomoki Nakaya", "alternateName": "中谷友樹"'),
 ('"name": "東北大学大学院環境科学研究科"', '"name": "Graduate School of Environmental Studies, Tohoku University"'),
 # ---- title and search
 ('id="lang" href="en/" hreflang="en" lang="en">English<', 'id="lang" href="../" hreflang="ja" lang="ja">日本語<'),
 ('<h1>JPWIマップ</h1><p>歩いて暮らせる度合いを郵便番号でみる', '<h1>JPWI Map</h1><p>How easily daily life can be done on foot, by postcode'),
 ('JPWI：全国郵便番号界ウォーカビリティ指標（2020年版）', 'JPWI: Japan Postcode-level Walkability Index (2020)'),
 ('郵便番号・市区町村名・町名で検索</label>', 'Search by postcode, municipality or town</label>'),
 ('placeholder="例：980-0812、仙台市、片平"', 'placeholder="980-0812, Sendai, Katahira"'),
 ('<button>検索</button>', '<button>Search</button>'),
 # ---- how to read the index
 ('<summary>指標の読み方</summary><p>ここでいうウォーカビリティ（walkability）は、日常の用事を歩いて済ませやすい環境かどうかを表します。歩道の広さや坂道など、道の歩きやすさは含みません。</p>',
  '<summary>How to read the index</summary><p>Walkability here means whether daily errands can easily be done on foot. It does not include how pleasant or easy the streets themselves are to walk, such as pavement width or slopes.</p>'),
 ('<p>JPWI（全国郵便番号界ウォーカビリティ指標）は、代表点から道路網で1,000m以内の人口密度・交差点密度・施設種類数を、それぞれ平方根変換して標準化し、平均した値です。0が全国の郵便番号の平均で、大きいほど徒歩で生活しやすい環境を示します。</p>',
  '<p>The Japan Postcode-level Walkability Index (JPWI) is the mean of three standardised, square-root-transformed measures taken within 1,000 m along the road network from a representative point: population density, intersection density and number of facility types. Zero is the mean of all postcodes in Japan; higher values mean that daily life is easier on foot.</p>'),
 ('<p>代表点は、原則として区域内で人口が最大の250mメッシュの中心です。</p>', '<p>The representative point is, in principle, the centre of the most populated 250 m grid cell in the postcode area.</p>'),
 # ---- data and notes
 ('<summary>データと注意事項</summary>', '<summary>Data and notes</summary>'),
 ('<p>指標：谷本涼・埴淵知哉・中谷友樹（2023）「全国郵便番号界ウォーカビリティ指標の整備と有用性の検討」季刊地理学 75: 16–26、', '<p>Index: Tanimoto R, Hanibuchi T, Nakaya T (2023) “Development of Japan Postcode-level Walkability Index and Examination of its Usefulness” <i>Quarterly Journal of Geography</i> 75: 16–26 (in Japanese); '),
 ('全国郵便番号界ウォーカビリティ指標（JPWI）</a>、CC BY-NC 4.0（非商用利用に限る）。', 'Japan Postcode-level Walkability Index (JPWI)</a>, CC BY-NC 4.0 (non-commercial use only).'),
 ('<p>期待される総歩行時間：Amagasa', '<p>Expected walking time: Amagasa'),
 ('107339（<a href="https://doi.org/10.1016/j.cities.2026.107339" target="_blank" rel="noopener">論文</a>）の図1a（総歩行）と図1b（移動、余暇）の曲線を読み取り、5分単位に丸めました（CC BY 4.0）。2021年12月のWeb調査に答えた95都市の成人40,286人のデータに、性別と年齢を調整した曲線を当てはめたものです。歩行時間は自己申告で、余暇・通勤・買い物などの合計です。週150分以上、300分以上歩く人の割合は、同じ論文の図2から読み取った推定値です。150分と300分は論文で用いられた身体活動ガイドラインに基づく目安で、厚生労働省の推奨値ではありません。長く歩く人が平均を引き上げるため、平均は中央値（140分/週）より大きくなります。一時点の調査なので、JPWIを高めれば歩行が同じだけ増えることを示すものではありません。JPWIが0未満の地域は、全国の郵便番号の49%を占めますが、この調査の回答者では7.4%にとどまるため、推定値は参考値です。',
  '107339 (<a href="https://doi.org/10.1016/j.cities.2026.107339" target="_blank" rel="noopener">paper</a>), CC BY 4.0. The values were read from the curves in Fig. 1a (total walking) and Fig. 1b (transport and leisure) and rounded to 5 minutes. The curves, adjusted for sex and age, were fitted to 40,286 adults in 95 cities who answered a web survey in December 2021. Walking time is self-reported and adds up leisure, commuting, shopping and other walking. The shares walking at least 150 or 300 minutes a week are estimates read from Fig. 2 of the same paper; these two levels come from the physical activity guidelines used in the paper and are not the recommendation of the Japanese Ministry of Health, Labour and Welfare. The mean is higher than the median (140 min/week) because some people walk much longer. The survey was made at one point in time, so it does not show that raising JPWI would increase walking by the same amount. Areas with a JPWI below 0 make up 49% of postcodes in Japan but only 7.4% of the respondents, so estimates there are for reference only.'),
 ('<p>境界：jp-postal-polygons（Kuretan, CC BY 4.0, ', '<p>Boundaries: jp-postal-polygons (Kuretan, CC BY 4.0, '),
 ('postal-data.kuretan-lab.com</a>｜非公式・推定データ）をタイル化のため簡略化して使用。', 'postal-data.kuretan-lab.com</a>), unofficial estimated data, simplified for map tiles.'),
 ('<p>町名の検索：日本郵便の郵便番号データ（2026年12月、jp-postal-polygons の付属資料による）。</p>', '<p>Place names: Japan Post postcode data (December 2026, from the material supplied with jp-postal-polygons). The romanised names were made automatically from the Japanese readings, without marks for long vowels, so some differ from the official or usual spelling. The Japanese name is shown beside each address. Station and bus stop names are in Japanese only.</p>'),
 ('<p>交通：国土交通省「国土数値情報（鉄道データ、2024年）（バス停留所データ、2022年）」を加工して作成、CC BY 4.0（', '<p>Public transport: made from National Land Numerical Information (railways, 2024; bus stops, 2022), Ministry of Land, Infrastructure, Transport and Tourism (MLIT), CC BY 4.0 ('),
 ('国土数値情報ダウンロードサイト</a>）。', 'download site, in Japanese</a>).'),
 ('<p>市区町村の境界（2026年1月）と主要道路（2024年、高速道路・国道・都道府県道）：国土交通省「国土数値情報（行政区域データ、道路データ）」を加工して作成、CC BY 4.0。都道府県道は拡大すると表示されます。</p>', '<p>Municipal boundaries (January 2026) and main roads (2024; expressways, national and prefectural roads): made from National Land Numerical Information (administrative areas, roads), MLIT, CC BY 4.0. Prefectural roads appear when you zoom in.</p>'),
 ('<p>立地適正化計画：国土交通省「国土数値情報（都市計画決定情報データ、2024年度）」を加工して作成、CC BY 4.0（', '<p>Location Optimization Plans (municipal plans that guide housing and urban services into selected areas): made from National Land Numerical Information (city planning decisions, fiscal 2024), MLIT, CC BY 4.0 ('),
 ('データの説明</a>）。区域はおおよその位置を示すもので、最新・正確な範囲は各自治体にご確認ください。計画があってもデータが収録されていない市町村があります。', 'about the data, in Japanese</a>). The areas are approximate; ask each municipality for the current, exact extent. Some municipalities have a plan that is not in the data.'),
 ('<p>背景：国土地理院「地理院タイル（淡色地図、標準地図、白地図、全国最新写真、陰影起伏図）」。航空写真のデータソース：Landsat8画像（GSI,TSIC,GEO Grid/AIST）, Landsat8画像（courtesy of the U.S. Geological Survey）, 海底地形（GEBCO）、GRUS画像（© Axelspace）。', '<p>Base maps: Geospatial Information Authority of Japan (GSI) tiles (English map, pale map, standard map, blank map, seamless photo, hillshade). Sources of the aerial photo: Landsat8 image (GSI, TSIC, GEO Grid/AIST), Landsat8 image (courtesy of the U.S. Geological Survey), bathymetry (GEBCO), GRUS image (© Axelspace). '),
 ('<p>この地図の境界は、JPWIの計算に使われた2021年頃の郵便番号界とは別のデータです。形が異なる場合や、境界のない郵便番号があります。境界がないものは代表点を四角で示します。</p>', '<p>The boundaries on this map are not the postcode boundaries of around 2021 that were used to calculate JPWI. Some have a different shape, and some postcodes have no boundary; those are shown as squares at the representative point.</p>'),
 # ---- about
 ('<summary>このサイトについて</summary><p>作成・管理：<a href="https://nakaya-geolab.com/" target="_blank" rel="noopener">中谷友樹</a>（東北大学大学院環境科学研究科 環境地理学分野）</p><p>協力：<br>井上茂 ほか（東京医科大学公衆衛生学分野）<br>天笠志保（京都大学大学院医学研究科）<br>谷本涼（駒澤大学文学部）<br>埴淵知哉（京都大学大学院文学研究科）</p><p>公開：2026年12月</p><p>研究成果の紹介を目的としたサイトです。日本郵便や各自治体の公式な情報ではありません。表示される値には推定が含まれます。</p><p lang="en">JPWI Map shows the Japan Postcode-level Walkability Index (JPWI): how easily daily life can be done on foot in each postcode area of Japan.</p>',
  '<summary>About this site</summary><p>Created and maintained by <a href="https://nakaya-geolab.com/" target="_blank" rel="noopener">Tomoki Nakaya</a> (Graduate School of Environmental Studies, Tohoku University)</p><p>In collaboration with:<br>Shigeru Inoue and colleagues (Department of Preventive Medicine and Public Health, Tokyo Medical University)<br>Shiho Amagasa (Graduate School of Medicine, Kyoto University)<br>Ryo Tanimoto (Faculty of Letters, Komazawa University)<br>Tomoya Hanibuchi (Graduate School of Letters, Kyoto University)</p><p>Released: December 2026</p><p>This site introduces research results. It is not official information from Japan Post or any municipality. The values shown include estimates.</p>'),
 ('<footer>作成・管理：<a href="https://nakaya-geolab.com/" target="_blank" rel="noopener">中谷友樹</a>（東北大学大学院環境科学研究科）<br>2026年12月公開</footer>', '<footer><a href="https://nakaya-geolab.com/" target="_blank" rel="noopener">Tomoki Nakaya</a> (Graduate School of Environmental Studies, Tohoku University)<br>Released December 2026</footer>'),
 # ---- layers
 ('<summary>表示の切り替え</summary><label>背景 ', '<summary>Map layers</summary><label>Base map '),
 ('id="bh" hidden>拡大すると表示されます', 'id="bh" hidden>Zoom in to see it'), ('> 陰影起伏<', '> Hillshade<'),
 ('</svg>市区町村の境界・名前<', '</svg>Municipal boundaries, names<'), ('</svg>主要道路<', '</svg>Main roads<'), ('> 鉄道・駅<', '> Railways, stations<'),
 ('> バス停<span class="sub" id="bz" hidden>（拡大すると表示）<', '> Bus stops<span class="sub" id="bz" hidden>&nbsp;(zoom in)<'),
 ('<legend>立地適正化計画</legend>', '<legend>Location Optimization Plan</legend>'), ('<label>塗りの濃さ ', '<label>Opacity '),
 ("'−1.5未満','−1.5 〜 −1.0','−1.0 〜 −0.5','−0.5 〜 0.5','0.5 〜 1.0','1.0 〜 1.5','1.5以上'", "'Below −1.5','−1.5 to −1.0','−1.0 to −0.5','−0.5 to 0.5','0.5 to 1.0','1.0 to 1.5','1.5 or higher'"),
 ('</i>値なし</div>', '</i>No value</div>'), ('</i>境界なし（代表点）</div>', '</i>No boundary (point)</div>'), ('</i>バス停</div>', '</i>Bus stop</div>'),
 ("const BG=/*BG*/[['pale','淡色地図',18],['std','標準地図',18],['blank','白地図',14],['seamlessphoto','航空写真',18,'jpg'],['','なし']]", "const BG=[['english','English',11],['pale','Pale (Japanese)',18],['std','Standard (Japanese)',18],['blank','Blank',14],['seamlessphoto','Aerial photo',18,'jpg'],['','None']]"),
 ("'計画区域'", "'Plan area'"), ("'居住誘導区域'", "'Residence attraction area'"), ("'都市機能誘導区域'", "'Urban function attraction area'"),
 # ---- card
 ("['人口密度',1,'popdensity',v=>v.toLocaleString()+' 人/km²']", "['Population density',1,'popdensity',v=>v.toLocaleString()+'\u00a0people/km²']"),
 ("['交差点密度',2,'intdensity',v=>v.toFixed(1)+' 箇所/km²']", "['Intersection density',2,'intdensity',v=>v.toFixed(1)+'\u00a0/km²']"),
 ("['施設種類数',3,'dvariety',v=>v+' 種類']", "['Number of facility types',3,'dvariety',v=>v+'\u00a0types']"),
 ("lab='この地域'", "lab='This area'"), ('aria-label="全国のJPWIの分布。${lab}は${t}"', 'aria-label="Distribution of JPWI in Japan. ${lab}: ${t}"'),
 ('${a.toFixed(1)} 〜 ${(a+w).toFixed(1)}：${c.toLocaleString()} 件', '${a.toFixed(1)} to ${(a+w).toFixed(1)}: ${c.toLocaleString()} postcodes'),
 ('全国の郵便番号の分布（横軸：JPWI、縦軸：件数）', 'All postcodes in Japan (horizontal: JPWI, vertical: number of postcodes)'),
 ('W-lab.length*6-18,Math.max(lab.length*6+18', 'W-lab.length*3-20,Math.max(lab.length*3+20'),
 ('現行の郵便番号一覧にない番号です', 'This postcode is not in the current list'),
 ('「${esc(town)}」もこの郵便番号です。', '${esc(town)} also has this postcode.'),
 ('この郵便番号にはJPWIの値がありません。JPWIは2021年7月頃の郵便番号に基づいています。', 'This postcode has no JPWI value. JPWI is based on the postcodes of around July 2021.'),
 ('全国 ${d.r.toLocaleString()} 位<br>', 'Rank ${d.r.toLocaleString()} in Japan<br>'),
 ('${S.n.toLocaleString()} 件中、上位 ${top<1?top.toFixed(1):Math.round(top)}%', 'top ${top<1?top.toFixed(1):Math.round(top)}% of ${S.n.toLocaleString()} postcodes'),
 ('標準化得点 ${sg(z)}（全国の中央値 ${f(', 'Standardised score ${sg(z)} (median in Japan ${f('), (":S.median[k])}）</p>", ":S.median[k])})</p>"),
 ('中央の線が全国平均です。3つの標準化得点の平均がJPWIになります。地図の印は計算の基準となった代表点です。', 'The centre line is the mean of Japan. JPWI is the mean of the three standardised scores. The pin on the map is the representative point used in the calculation.'),
 ('境界データがないため、代表点の位置を表示しています。', 'There is no boundary data, so the representative point is shown.'),
 ('この区域の境界は推定を含みます。目安としてご覧ください。', 'The boundary of this area is partly estimated. Take it as a guide.'),
 # ---- walking
 ("['総歩行','#1c232b'", "['Total','#1c232b'"), ("['移動','#c9382b'", "['Transport','#c9382b'"), ("['余暇','#2c5a9e'", "['Leisure','#2c5a9e'"),
 ('T=8,H=130,L=26,R=38', 'T=8,H=130,L=26,R=56'),
 ('<h3>期待される総歩行時間</h3>', '<h3>Expected total walking time</h3>'), ('JPWIが中央値の郵便番号の場合', 'For a postcode with the median JPWI'),
 ('<b>約${r5(A.y)}</b> 分/週<span class="sub">1日あたり約${Math.round(r5(A.y)/7)}分</span>', '<b>${r5(A.y)}</b> min/week<span class="sub">about ${Math.round(r5(A.y)/7)} min a day</span>'),
 ('移動 約${r5(B.y)}分（${s}%）', 'Transport ${r5(B.y)} min (${s}%)'), ('余暇 約${r5(C.y)}分（${100-s}%）', 'Leisure ${r5(C.y)} min (${100-s}%)'),
 ('週150分以上歩く人の割合</span><strong>約', 'Walk 150 min/week or more</span><strong>about '), ('週300分以上歩く人の割合</span><strong>約', 'Walk 300 min/week or more</span><strong>about '),
 ('参考値です。もとの調査では、JPWIが0未満の地域に住む回答者が全体の7.4%と少なく、推定の根拠が限られます。', 'For reference only. In the original survey only 7.4% of respondents lived in areas with a JPWI below 0, so the evidence is limited.'),
 ('JPWIが同じくらいの地域に住む成人の平均を推定した値で、この地域の実測値ではありません。', 'Estimated mean of adults living in areas with a similar JPWI, not a measurement of this area.'),
 ('<summary>くわしく見る</summary>', '<summary>More detail</summary>'),
 ('<th>分/週</th><th>推定値</th><th>95%信頼区間</th>', '<th>min/week</th><th>Estimate</th><th>95% CI</th>'),
 ('<td>約${r5(k.y)}</td><td>${Math.floor((k.y-k.e)/5)*5}〜$', '<td>${r5(k.y)}</td><td>${Math.floor((k.y-k.e)/5)*5}–$'),
 ('JPWIと、総歩行・移動・余暇の歩行時間の関係', 'JPWI and total, transport and leisure walking time'),
 ('横軸：JPWI、縦軸：歩行時間（分/週）、点：この地域のJPWIでの値、薄い帯：95%信頼区間', 'Horizontal: JPWI. Vertical: walking time (min/week). Dots: values at the JPWI of this area. Pale bands: 95% confidence intervals'),
 ('「移動」は通勤や買い物など、余暇以外の目的の歩行です。5分単位に丸めているため、内訳の合計は総歩行と一致しないことがあります。信頼区間は外側に丸めています。同じ地域でも個人差は大きくあります。出典：', '“Transport” is walking for purposes other than leisure, such as commuting and shopping. Values are rounded to 5 minutes, so the parts may not add up to the total. Confidence intervals are rounded outwards. People in the same area differ widely. Source: '),
 # ---- search, municipality card, messages
 ("'地図に戻る'", "'Back to the map'"),
 ('<span>JPWIの中央値<br><span class="sub">郵便番号 ${k.toLocaleString()} 件</span></span>', '<span>Median JPWI<br><span class="sub">${k.toLocaleString()} postcodes</span></span>'),
 ("hist(m,'中央値')", "hist(m,'Median')"),
 ('郵便番号ごとの値を並べた中央の値です（人口による重みづけなし）。地図の区域を選ぶと、郵便番号ごとの内訳が出ます。', 'The middle value of all postcodes in the municipality (not weighted by population). Select an area on the map to see its own values.'),
 ('この市区町村にはJPWIの値がありません。', 'This municipality has no JPWI values.'),
 ('データを読み込めませんでした。通信状態を確認してください。', 'The data could not be loaded. Please check your connection.'),
 ('〒${fmt(pc)} は大口事業所の個別番号のため、区域とJPWIがありません。', '〒${fmt(pc)} belongs to a single large organisation, so it has no area and no JPWI.'),
 ("〒${fmt(pc)} は${S.pref?'試作版の収録範囲（宮城県）に':''}見つかりませんでした。", '〒${fmt(pc)} was not found.'),
 ('郵便番号は7桁の数字で入力してください。', 'Please enter all 7 digits of the postcode.'),
 ('郵便番号、市区町村名、町名のいずれかを入力してください。', 'Please enter a postcode, municipality or town name.'),
 ('町名の一覧を読み込んでいます。', 'Loading the list of town names.'),
 ('町名の一覧を読み込めませんでした。市区町村名だけで検索します。', 'The list of town names could not be loaded. Searching municipalities only.'),
 ('候補は${a.length.toLocaleString()}件あります。「仙台市 片平」のように市区町村名を付けると絞り込めます。', '${a.length.toLocaleString()} places match. Add the municipality to narrow them down, for example “Katahira, Sendai”.'),
 ("'候補から選んでください。'", "'Please choose from the list.'"),
 ('「${t.trim()}」に当てはまる市区町村や町名は見つかりませんでした。', 'No municipality or town matches “${t.trim()}”.'),
 ("'・宮城県の試作版'", "' (trial version)'"), ('地図を読み込めませんでした。', 'The map could not be loaded.'),
 ('JPWI（谷本・埴淵・中谷 2023）｜境界：jp-postal-polygons（推定）', 'JPWI (Tanimoto, Hanibuchi, Nakaya 2023) | Boundaries: jp-postal-polygons (estimated)'),
 ('rel="noopener">地理院タイル</a>', 'rel="noopener">GSI Tiles</a>'),
 ("'｜'+n", "' | '+n"),
 ('`${q.n}駅（${q.l}）`', '`${q.n} Station (${q.l})`'), ('`バス停 ${q.n}（${q.o}）`', '`Bus stop ${q.n} (${q.o})`'), (':`${q.n}（${q.o}）`)', ':`${q.n} (${q.o})`)'),
 ("　JPWI ${v==null?'値なし'", "  JPWI ${v==null?'no value'"),
 # ---- paths and type
 ('href="lib/', 'href="../lib/'), ('src="lib/', 'src="../lib/'), ("URL('lib/", "URL('../lib/"), ("URL('data/", "URL('../data/"), ("'data/", "'../data/"), ('`data/', '`../data/'),
 ('--hf:JPWIHead,"Hiragino Sans"', '--hf:JPWIHead,"Helvetica Neue",Arial,"Hiragino Sans"'), ('font:15px/1.6 "Hiragino Sans"', 'font:15px/1.55 "Helvetica Neue",Arial,"Hiragino Sans"'),
]
# Japanese that stays: the language link, the prefecture list and the rules for Japanese input
KEEP = [r'"alternateName": "中谷友樹"', r'lang="ja">日本語<', r"const PF='[^']*'", r"const find=.*", r"const nm=.*", r"const c=k\.replace\(.*", r"const isPc=.*", r"const X=.*", r"where:d=>.*", r"const jp=.*", r"T=l=>l\.map\(\(\[,x\]\).*", r"〒"]


def main():
    s = (ROOT / 'index.html').read_text(encoding='utf-8')
    assert s.count('/*EN*/') == 1
    s = s.replace('/*EN*/', (ROOT / 'src/en_names.js').read_text(encoding='utf-8').rstrip())
    font = ROOT / 'src/head_font_en.b64'
    s, n = re.subn(r'(font-family:JPWIHead;src:url\(data:font/woff2;base64,)[^)]*', lambda m: m[1] + font.read_text().strip(), s)
    assert n == 1
    s = s.replace('only the characters of the headings and figures', 'Latin letters and figures only')
    for a, b in T:
        assert a in s, f'not in index.html: {a[:90]}'
        s = s.replace(a, b)
    rest = s
    for k in KEEP:
        rest = re.sub(k, '', rest)
    left = re.findall(r'.{0,40}[\u3000-\u30ff\u3400-\u9fff\uff00-\uffef]+.{0,20}', rest)
    assert not left, 'Japanese left: ' + ' / '.join(left[:12])
    (ROOT / 'en').mkdir(exist_ok=True)
    (ROOT / 'en/index.html').write_text(s, encoding='utf-8')
    print('en/index.html', len(s))


if __name__ == '__main__':
    main()
