# ionmeter（水質判定 β版）

ホリバ LAQUAtwin（イオンメーター）の測定値から、採水地点ごとの水質を判定するレポートです。

- `public/index.html` … 判定レポート（結論・地点別の点数・地点×項目の表・換算値・整合チェック・次の一手）
- `public/input.html` … 測定値の入力ページ（メーターと同じ色分け。CSVを出力）
- `public/tool.html`  … 1地点をその場で判定するツール

## 使い方
1. 入力ページで地点を追加し、「CSVをコピー」で `data/sokutei.csv` に貼る
2. `python run.py && python build_site.py`
3. `public/` を開く（Vercel ではこの2つが自動で実行されます）

## 公開（Vercel）
- `vercel.json` のとおり、ビルド時に run.py → build_site.py を実行し `public/` を公開
- `middleware.js` がパスワードを聞く。パスワードは Vercel の環境変数 `SITE_PASSWORD` に設定する（リポジトリに書かない）

`data/sokutei.csv` の地点名と数値は動作確認用の例です。列は 測定日,採水場所,水温(℃),pH,EC(mS/cm),NO3(mg/L),ORP(mV),Ca(mg/L),Na(mg/L),K(mg/L)。

