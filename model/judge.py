"""水質判定の計算（決定論的。AIは使わない）

判定基準は「水質判定表（ホリバ イオンメーター）」シート・水質判定ツール・入力ページと同じ。
空欄は「測っていない」として判定から外す。「Lo」は 0 として扱う。
"""

LABEL = ['要注意', 'やや注意', '普通', '良好']

ITEMS = [  # (CSVの列名, 表示名, 単位, 判定関数, めやす)
    ('pH', 'pH', '', lambda v: 3 if 6.5 <= v <= 8.5 else 2 if 5.8 <= v <= 8.6 else 0, '良好 6.5〜8.5／普通 5.8〜8.6'),
    ('EC(mS/cm)', 'EC', 'mS/cm', lambda v: 3 if v <= .2 else 2 if v <= .4 else 1 if v <= 1 else 0, '良好 0.2以下／普通 0.4以下／やや注意 1.0以下'),
    ('NO3(mg/L)', '硝酸イオン', 'mg/L', lambda v: 3 if v <= 10 else 2 if v <= 20 else 1 if v < 44 else 0, '良好 10以下／普通 20以下／要注意 44以上'),
    ('ORP(mV)', 'ORP', 'mV', lambda v: 3 if v >= 300 else 2 if v >= 100 else 1 if v >= 0 else 0, '良好 300以上／普通 100以上／マイナスは要注意'),
    ('Na(mg/L)', 'ナトリウム', 'mg/L', lambda v: 3 if v <= 20 else 2 if v <= 50 else 1 if v <= 200 else 0, '良好 20以下／普通 50以下／要注意 200超'),
    ('K(mg/L)', 'カリウム', 'mg/L', lambda v: 3 if v <= 3 else 2 if v <= 10 else 1 if v <= 20 else 0, '良好 3以下／普通 10以下／要注意 20超'),
]

ADVICE = {
    '硝酸イオン': '上流・周辺に畑、畜舎、浄化槽がないか確認。雨の後と晴れの日で測り比べる。',
    'EC': '溶けている物質が多い。Na・Kと合わせ、塩分由来か肥料・排水由来かを見分ける。',
    'ORP': '水が淀み酸素が足りない可能性。流れのある場所・汲み置きしない水で測り直す。',
    'pH': 'pH7・pH4の標準液で校正してから測り直す。藻が多い池は昼に高くなりやすい。',
    'カリウム': '肥料や生活排水の影響を受けやすい。硝酸イオンと合わせて見る。',
    'ナトリウム': '排水・融雪剤・海水の混入の可能性。',
}


def num(s):
    s = (s or '').strip()
    if s == '':
        return None
    if s.lower() == 'lo':
        return 0.0
    return float(s)


def judge(row):
    scores, res, bad, low = [], {}, [], []
    for col, name, unit, f, _ in ITEMS:
        v = num(row.get(col))
        if v is None:
            res[name] = None
            continue
        s = f(v)
        res[name] = (v, s)
        scores.append(s)
        if s == 0:
            bad.append(name)
        elif s == 1:
            low.append(name)
    avg = sum(scores) / len(scores) if scores else None
    if avg is None:
        lv, verdict = -1, '未測定'
    elif bad:
        lv, verdict = 0, '要注意'
    elif avg >= 2.5:
        lv, verdict = 3, '良好'
    elif avg >= 1.8:
        lv, verdict = 2, '普通'
    else:
        lv, verdict = 1, 'やや汚れの傾向'
    ca, no3 = num(row.get('Ca(mg/L)')), num(row.get('NO3(mg/L)'))
    temp = num(row.get('水温(℃)'))  # 点数には入れない（記録と比較のため）
    return dict(date=row.get('測定日', ''), place=row.get('採水場所', ''), temp=temp, res=res, avg=avg, lv=lv,
                verdict=verdict, bad=bad, low=low, n=len(scores),
                no3n=None if no3 is None else no3 * 14 / 62,
                hard=None if ca is None else ca * 2.497)


def hardness(h):
    return '軟水' if h < 60 else '中程度の軟水' if h < 120 else '硬水' if h < 180 else '非常に硬い水'



def analyze(rows):
    """CSVの行のリスト → レポートに必要な判定結果（数値と文）"""
    R = [judge(r) for r in rows]
    R = [r for r in R if r['n']]
    bad = [r for r in R if r['lv'] == 0]
    good = [r for r in R if r['lv'] == 3]
    worst = min(R, key=lambda r: r['avg'])
    best = max(R, key=lambda r: r['avg'])
    dates = sorted({r['date'] for r in R if r['date']})
    period = dates[0].replace('-', '/') if len(dates) == 1 else f"{dates[0].replace('-', '/')}〜{dates[-1].replace('-', '/')}" if dates else ''

    if bad:
        parts = [f"{r['place']}の{'・'.join(r['bad'])}" for r in bad]
        title = f"{len(R)}地点中{len(bad)}地点が要注意：{'、'.join(parts)}が基準を外れています"
    elif good and len(good) == len(R):
        title = f"{len(R)}地点すべて良好で、汚れの兆しは見られません"
    else:
        title = f"{len(R)}地点に基準外はなく、いちばん低いのは{worst['place']}（平均{worst['avg']:.1f}点）です"

    # 整合チェック（地点間の比較）
    chk = []
    no3 = {r['place']: r['res']['硝酸イオン'][0] for r in R if r['res']['硝酸イオン']}
    if no3:
        hi = max(no3, key=no3.get); lo = min(no3, key=no3.get)
        chk.append(('硝酸イオンの地点差', f'最大 {hi} {no3[hi]:.0f} / 最小 {lo} {no3[lo]:.0f} mg/L', no3[hi] >= 20,
                    '高い地点の周りに畑・排水がないか'))
    ec = {r['place']: r['res']['EC'][0] for r in R if r['res']['EC']}
    if ec:
        hi = max(ec, key=ec.get); lo = min(ec, key=ec.get)
        chk.append(('ECの地点差', f'最大 {hi} {ec[hi]:.2f} / 最小 {lo} {ec[lo]:.2f} mS/cm', ec[hi] / max(ec[lo], .001) >= 3,
                    '3倍以上の差。流れ込みの位置を絞り込む'))
    for r in R:
        x, k = r['res']['硝酸イオン'], r['res']['カリウム']
        if x and k and x[1] <= 1 and k[1] <= 2:
            chk.append((f'{r["place"]}：硝酸とカリウム', f'NO₃⁻ {x[0]:.0f} / K {k[0]:.1f} mg/L', True, 'どちらも高めで肥料由来の傾向'))
        o = r['res']['ORP']
        if o and o[1] <= 1:
            chk.append((f'{r["place"]}：ORP', f'{o[0]:.0f} mV', True, '酸素不足の傾向。採水時刻と水温も記録する'))
    chk.append(('測定項目の欠け', f'{sum(1 for r in R for v in r["res"].values() if v is None)}件の空欄',
                any(v is None for r in R for v in r['res'].values()), '空欄の項目は判定に入っていない'))
    # 次の一手
    nxt = []
    for key in ('bad', 'low'):  # 要注意の項目を先に、やや注意を後に
        for r in sorted(R, key=lambda r: r['avg']):
            for name in r[key]:
                nxt.append((f'{r["place"]}：{name}（{"要注意" if key == "bad" else "やや注意"}）', ADVICE.get(name, '日を変えて測り直す。')))
    nxt.append(('定点観測', '同じ地点・同じ時間帯で月1回測り、入力ページで追加して data/sokutei.csv にためる。'))
    return dict(R=R, bad=bad, best=best, worst=worst, period=period, title=title, chk=chk, nxt=nxt[:7])
