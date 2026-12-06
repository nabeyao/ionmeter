# 水質判定 β版（ホリバ LAQUAtwin イオンメーターの測定値で水質を判定する試作）

手元のイオンメーター（pH・COND・NO₃⁻・ORP、必要なら Ca²⁺・Na⁺・K⁺）で測った値を入れ、
地点ごとの水質を判定してレポートにする。水道ビジョン β版とは別のプロジェクト。

## フォルダ構成
- data/       測定値（sokutei.csv）。1行1地点。列：測定日,採水場所,水温(℃),pH,EC(mS/cm),NO3(mg/L),ORP(mV),Ca(mg/L),Na(mg/L),K(mg/L)
- model/      判定の計算（judge.py）。決定論的。AIは使わない
- output/     run.py の出力（result.md と report.json）
- template/   レポートページのひな形（report.html）。`{{名前}}` に build_site.py が値を入れる
- site/       そのまま公開するページ。input.html（測定値の入力）、tool.html（1地点をその場で判定）
  - tool.html に入れた数値（水温も）は、ブラウザの保存領域（waterq_input_draft）を通して input.html の入力欄に自動で入る
- run.py      実行：`python run.py`
- build_site.py  Webページを public/ に作る：`python build_site.py`

## 絶対ルール
- 判定・換算は必ず model/judge.py で行う。文章中で暗算・推測した数字を書かない
- 判定基準を変えるときは model/judge.py、site/input.html、site/tool.html の3か所をそろえる
- COND の ppm（TDS）表示は TDS係数（初期値 0.5）で mS/cm に換算してから CSV に入れる（ppm ÷ 500）
- 「Lo」表示は 0 として入れる。測っていない項目は空欄（0 と書かない）
- 採水場所に個人の住所・氏名を書かない（「自宅の蛇口」「川の上流」程度にする）
- 変更したら必ず `python run.py` を実行し、前回の output/result.md との差分を説明する

## 判定のしくみ
- 各項目を 良好3点・普通2点・やや注意1点・要注意0点 で採点し、平均で総合判定
- 1項目でも要注意があれば総合も要注意。平均2.5以上で良好、1.8以上で普通、それ未満はやや汚れの傾向
- Ca²⁺ は汚れの指標ではないので点数なし（硬度に換算して表示）
- 水温は点数に入れない（記録と地点の比較のため）。列がない古いCSVも読める
- BOD・COD・大腸菌などイオンメーターで測れない汚れは反映されない

## メーターの色（入力ページの色分け）
pH 青 #0b56b3 / COND 赤 #d81e4f / NO₃⁻ 黄緑 #6fb53a / ORP 紫 #8740b8（手元の実機に合わせた）

## よく使う指示の例
- 「入力ページのCSVを data/sokutei.csv に入れて、run.py を実行して」
- 「前回との差分を説明して」
- 「硝酸イオンの判定基準を変えて（3か所そろえて）」
