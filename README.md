# JPWIマップ

全国郵便番号界ウォーカビリティ指標（JPWI、2020年版）を郵便番号ごとに表示するWebマップです。郵便番号・市区町村名・町名で検索するか、地図をクリックすると、区域、JPWI、全国順位、3要素の値を確認できます。

サーバー側の処理はなく、`index.html`・`lib/`・`data/` を置くだけで動きます（HTTP Rangeに対応したサーバーが必要です）。

## データの出典とライセンス

| データ | 出典 | ライセンス |
|---|---|---|
| JPWI | 谷本涼・埴淵知哉・中谷友樹（2023）全国郵便番号界ウォーカビリティ指標の整備と有用性の検討. 季刊地理学 75: 16–26. [doi:10.51022/data.tga.22597090.v2](https://doi.org/10.51022/data.tga.22597090.v2) | CC BY-NC 4.0（非商用） |
| 郵便番号の境界 | [jp-postal-polygons](https://postal-data.kuretan-lab.com/) v2026.12.3（Kuretan、非公式・推定データ）を簡略化 | CC BY 4.0 |
| 鉄道・駅（2024年）、バス停（2022年） | 国土交通省 [国土数値情報](https://nlftp.mlit.go.jp/ksj/) を加工 | CC BY 4.0 |
| 立地適正化計画（2024年度） | 国土交通省 [国土数値情報（都市計画決定情報）](https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-A55-2024.html) を加工。491市町村を収録 | CC BY 4.0 |
| 期待される総歩行時間、週150分以上歩く人の割合 | Amagasa et al. (2026) Cities 178: 107339 の図1と図2の曲線を読み取った値（`src/walk_curve.csv`、`src/walk_curve_purpose.csv`）。[doi:10.1016/j.cities.2026.107339](https://doi.org/10.1016/j.cities.2026.107339) | CC BY 4.0 |
| 市区町村の境界（2026年1月）、主要道路（2024年） | 国土交通省 [国土数値情報（行政区域、道路）](https://nlftp.mlit.go.jp/ksj/) を加工 | CC BY 4.0 |
| 背景地図 | 国土地理院 [地理院タイル](https://maps.gsi.go.jp/development/ichiran.html) | 閲覧時に読み込み（出典明示） |

`data/` はJPWIの値を含むため、非商用の目的に限り利用できます。`lib/` には MapLibre GL JS（BSD-3-Clause、`lib/maplibre-gl.LICENSE.txt`）と [PMTiles](https://github.com/protomaps/PMTiles)（BSD-3-Clause）を同梱しています。

## 注意

境界はJPWIの計算に使われた2021年頃の郵便番号界とは別のデータです。JPWIの113,156件のうち4,374件は境界がなく、代表点で示しています。

## データの作り直し

`src/build_data.py`、`src/build_towns.py`、`src/build_transit.py`、`src/fetch_plan.py`、`src/build_plan.py`、`src/fetch_admin_road.py`、`src/build_admin.py` の順に実行します。必要なPythonパッケージは pandas、pyarrow、shapely、tippecanoe です。入力の置き方は各ファイルの冒頭を参照してください。

## 英語版 / English version

英語版は `en/index.html` です。`index.html` を直したら `python3 src/build_en.py` を実行して作り直します（英訳の対応表は `src/build_en.py` にあり、訳のない日本語が残ると止まります）。地名のローマ字（`data/en/`）は、日本郵便の郵便番号データの読みから `src/build_romaji.py` で自動的に作ったもので、公式な表記と異なる場合があります。

The English page shows the Japan Postcode-level Walkability Index (JPWI) at https://tomo-nakaya.github.io/jpwi-map/en/ .
