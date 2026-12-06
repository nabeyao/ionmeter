"""β版の実行：測定値CSV → 判定 → 結果をMarkdownとJSONに出力"""
import csv
import json
import pathlib

from model import judge as J

ROOT = pathlib.Path(__file__).parent
with open(ROOT / "data/sokutei.csv", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
a = J.analyze(rows)
R = a["R"]

L = ["# 水質判定 β版 判定結果\n", f"測定日：{a['period']}　地点数：{len(R)}\n", f"**結論**：{a['title']}\n"]
L.append("## 1. 地点別の判定\n")
L.append("| 採水場所 | 水温℃ | " + " | ".join(n for _, n, *_ in J.ITEMS) + " | 平均点 | 総合判定 |")
L.append("|---" * (len(J.ITEMS) + 4) + "|")
for r in R:
    cells = ["—" if r["res"][n] is None else f"{r['res'][n][0]:g}（{J.LABEL[r['res'][n][1]]}）" for _, n, *_ in J.ITEMS]
    tp = "—" if r["temp"] is None else f"{r['temp']:.1f}"
    L.append(f"| {r['place']} | {tp} | " + " | ".join(cells) + f" | {r['avg']:.1f} | {r['verdict']} |")
L.append("\n## 2. 換算値\n")
L.append("| 採水場所 | 硝酸態窒素 mg/L | カルシウム硬度 mg/L |\n|---|---|---|")
for r in R:
    n3 = "—" if r["no3n"] is None else f"{r['no3n']:.2f}"
    hd = "—" if r["hard"] is None else f"{r['hard']:.0f}（{J.hardness(r['hard'])}）"
    L.append(f"| {r['place']} | {n3} | {hd} |")
L.append("\n## 3. 整合チェック\n")
L.append("| 項目 | 内容 | 判定 |\n|---|---|---|")
L += [f"| {x} | {y} | {'要確認：' + c if w else 'OK'} |" for x, y, w, c in a["chk"]]
L.append("\n## 4. 次の一手\n")
L += [f"- **{x}**：{y}" for x, y in a["nxt"]]

out = ROOT / "output"
out.mkdir(exist_ok=True)
(out / "result.md").write_text("\n".join(L) + "\n", encoding="utf-8")
(out / "report.json").write_text(json.dumps(a, ensure_ascii=False, indent=1), encoding="utf-8")
print("\n".join(L))
