"""output/report.json をレポートページ（public/index.html）に変換し、
入力ページ（site/input.html）と1地点の判定ツール（site/tool.html）を public/ にコピーする。
Vercel のビルドで run.py の後に実行される。外部ライブラリは使わない。
"""
import html
import json
import pathlib
import shutil

from model.judge import ITEMS

ROOT = pathlib.Path(__file__).parent
a = json.loads((ROOT / "output/report.json").read_text(encoding="utf-8"))
e = html.escape
R = a["R"]


def fmt(v, unit):
    d = 3 if unit == "mS/cm" else 0 if unit == "mV" else 1
    return f"{v:.{d}f}"


def hardness(h):
    return "軟水" if h < 60 else "中程度の軟水" if h < 120 else "硬水" if h < 180 else "非常に硬い水"


bars = "".join(
    f'<div class="bar"><div class="lab"><span>{e(r["place"])}</span><b>{e(r["verdict"])}　{r["avg"]:.1f}点</b></div>'
    f'<div class="track"><i style="left:33.3%"></i><i style="left:66.6%"></i>'
    f'<div class="fill c{r["lv"]}" style="width:{max(r["avg"] / 3 * 100, 2):.1f}%"></div></div></div>'
    for r in sorted(R, key=lambda r: r["avg"]))

head = "".join(f'<th style="text-align:right">{e(n)}<br><small>{e(u)}</small></th>' for _, n, u, _, _ in ITEMS)
body = ""
for r in R:
    cells = ""
    for _, name, unit, _, _ in ITEMS:
        x = r["res"][name]
        cells += '<td class="n">—</td>' if x is None else f'<td class="n v{x[1]}">{fmt(x[0], unit)}</td>'
    tp = "—" if r.get("temp") is None else f'{r["temp"]:.1f}'
    body += (f'<tr{" class=hl" if r["lv"] == 0 else ""}><td>{e(r["place"])}</td><td class="n">{tp}</td>{cells}'
             f'<td class="n"><b>{r["avg"]:.1f}</b></td><td><span class="tag c{r["lv"]}">{e(r["verdict"])}</span></td></tr>')

calc = ""
for r in R:
    n3 = "—" if r["no3n"] is None else f'{r["no3n"]:.2f}'
    n3t = "" if r["no3n"] is None else ('<span class="tag c3">基準内</span>' if r["no3n"] <= 10 else '<span class="tag c0">基準超え</span>')
    hd = "—" if r["hard"] is None else f'{r["hard"]:.0f}'
    calc += (f'<tr><td>{e(r["place"])}</td><td class="n">{n3}</td><td>{n3t}</td><td class="n">{hd}</td>'
             f'<td>{"" if r["hard"] is None else e(hardness(r["hard"]))}</td></tr>')

chk = "".join(f'<tr><td>{e(x)}</td><td>{e(y)}</td><td><span class="tag {"w" if w else "o"}">{"要確認" if w else "OK"}</span> {e(c) if w else ""}</td></tr>'
              for x, y, w, c in a["chk"])
values = dict(
    title=e(a["title"]), period=e(a["period"]), n=len(R), nbad=len(a["bad"]),
    best=e(a["best"]["place"]), worst=e(a["worst"]["place"]),
    bars=bars, head=head, body=body, calc=calc, chk=chk,
    nchk=sum(1 for c in a["chk"] if c[2]), nall=len(a["chk"]),
    nxt="".join(f"<li><b>{e(x)}</b><br>{e(y)}</li>" for x, y in a["nxt"]),
    crit="".join(f"<li><b>{e(n)}</b>：{e(c)}</li>" for _, n, _, _, c in ITEMS))

page = (ROOT / "template/report.html").read_text(encoding="utf-8")
for k, v in values.items():
    page = page.replace("{{" + k + "}}", str(v))
assert "{{" not in page, "テンプレートに埋まっていない項目があります"

out = ROOT / "public"
out.mkdir(exist_ok=True)
(out / "index.html").write_text(page, encoding="utf-8")
print("wrote public/index.html")
for name in ("input.html", "tool.html"):
    shutil.copy(ROOT / "site" / name, out / name)
    print(f"wrote public/{name}")
