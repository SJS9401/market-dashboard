#!/usr/bin/env python3
"""leader_age_build.py — 주도주의 나이와 업종 순위 (2027-01-01 신설)

주도주 사이클 탭 '주도주의 나이' 화면(Leader_age.html)용 data/leader_age.json 을 만든다.
  1) 업종 지수(월말): 한국 = kr_sector_history(78업종 시총가중), 미국 = S&P500 현재 구성종목의 GICS 세부 업종 동일가중
     → 화면에서 12개월 누적 수익률 순위표로 바꾼다.
  2) 정배열 전수 조사(v2, BT 지정 일봉 이평): 한국 5>10>20>60>120 SMA, 미국 5>10>21EMA>50>100>200 SMA 가 완성된 날부터
     한국 120일선·미국 200일선 아래 10거래일 연속 마감까지를 한 번으로 본다. 고점 = 그 사이 최고 종가.
     한국은 시총 기준(없음/1조/2조/5조/10조)별로 따로 낸다. 미국은 현재 S&P500 전체(살아남은 종목이라 성공률이 부풀려짐).
  3) 지금 살아 있는 정배열(한국은 시총 2조 이상)과 정배열 직전 종목.
규칙은 2027-01-01 계산 전에 고정했다. 바꾸면 stats 의 의미가 달라진다.
미국 수집이 실패하면 지난 값을 유지한다. 실행: leader_age_update.yml
"""
import gzip, json, os, re, sys, io, urllib.request
import numpy as np, pandas as pd

H = os.path.dirname(os.path.abspath(__file__)); DD = os.path.join(H, 'data'); OUT = os.path.join(DD, 'leader_age.json')
J = lambda f: json.load(open(os.path.join(DD, f), encoding='utf-8'))
n1 = lambda x, d=1: None if x is None or not np.isfinite(x) else round(float(x), d)


def scan(P, K, name, sec, secrk, mas, endma, conv, mc=None, top=200):
    """P: 일봉 종가표, K: 지수 일봉, mas: 정배열 이평(위→아래, 'E21'=지수이평), endma: 끝을 정하는 이평, mc: 일별 시총(억원)"""
    P = P.ffill(limit=15); ix = P.index; n = len(ix); days = ix.values.astype('datetime64[D]').astype(int)
    M = {m: (P.ewm(span=int(m[1:]), adjust=False, min_periods=int(m[1:])).mean() if isinstance(m, str) else P.rolling(m, min_periods=int(m * .9)).mean()) for m in mas}
    al = pd.DataFrame(True, index=ix, columns=P.columns)
    for x, y in zip(mas, mas[1:]): al &= M[x] > M[y]
    Kv = K.values; E, alive, near, XT = [], [], [], {k: [] for k in 'ABCDEF'}; X0 = 20000 if mc is not None else 0
    rk = mc.rank(axis=1, ascending=False) if mc is not None else None
    sp = (np.maximum.reduce([M[m].values for m in conv]) - np.minimum.reduce([M[m].values for m in conv])) / P.values * 100
    for ci, c in enumerate(P.columns):
        v, A, me = P[c].values, al[c].values, M[endma][c].values
        cap = mc[c].ffill(limit=15).values if mc is not None else None; rr = rk[c].values if mc is not None else None
        ok = np.where(~np.isnan(me))[0]
        if len(ok) < 130: continue
        i = ok[0]; last = i  # 자료 시작 직후 60거래일은 이미 진행 중이던 추세일 수 있다
        if A[i:i + 60].any():
            while i < n and not (v[i] < me[i]): i += 1
        ended = True; s = sec.get(c)
        while i < n:
            if A[i] and not np.isnan(v[i]):
                j, below, lost = i, 0, False
                while j < n - 1:
                    j += 1
                    if np.isnan(v[j]): j -= 1; lost = True; break
                    below = below + 1 if v[j] < me[j] else 0
                    if below == 10: break
                done = below == 10 or lost
                starts = {}
                for X in ((0, 10000, 20000, 50000, 100000) if cap is not None else (0,)):
                    if X == 0: st = i if (rr is None or rr[i] <= top) else None
                    else:
                        z = np.where(A[i:j + 1] & (cap[i:j + 1] >= X))[0]; st = i + int(z[0]) if len(z) else None
                    if st is None: continue
                    p = st + int(np.nanargmax(v[st:j + 1])); r = secrk[s].asof(ix[st]) if s in secrk else np.nan; r6 = secrk[s].asof(ix[st] - pd.Timedelta(weeks=26)) if s in secrk else np.nan
                    y1 = np.searchsorted(days, days[st] + 365); fast = np.nanmax(v[st:min(j, y1) + 1]) >= 2 * v[st]
                    E.append((X, c, ix[st], done, (days[p] - days[st]) / 7, (days[j] - days[st]) / 7, (v[p] / v[st] - 1) * 100, (v[j] / v[st] - 1) * 100, (Kv[j] / Kv[st] - 1) * 100, r, r6, fast, cap[st] if cap is not None else np.nan, sp[st, ci]))
                    starts[X] = (st, p)
                    if X == X0:  # 매도 신호 시험: +50% 첫 도달일부터
                        h = np.where(v[st:j + 1] >= 1.5 * v[st])[0]
                        if len(h):
                            h = st + int(h[0]); pk = np.nanmax(v[st:j + 1]); rng = np.arange(h + 1, j + 1); m3, m4 = M[mas[2] if isinstance(mas[2], str) else 20][c].values, M[mas[3]][c].values
                            three = lambda b: b[rng] & b[rng - 1] & b[rng - 2]; top_ = np.maximum.accumulate(v[st:j + 1])
                            sig = {'A': three(v < m3), 'B': three(v < m4), 'C': (m3 < m4)[rng], 'D': v[rng] <= .8 * top_[rng - st], 'F': days[rng] - days[st] >= 364}
                            for k in 'ABCDEF':
                                z = np.where(sig[k])[0] if k != 'E' else []; e = int(rng[z[0]]) if len(z) else (j if done else None)
                                if e is None: continue
                                fu = v[e + 1:e + 253]
                                XT[k].append(((v[e] / v[h] - 1) * 100, (v[e] / pk - 1) * 100, (days[e] - days[h]) / 7, float(np.nanmax(fu) >= 1.2 * v[e]) if np.isfinite(fu).sum() > 120 else np.nan, (Kv[e] / Kv[h] - 1) * 100, (v[p] / v[st] - 1) * 100 >= 100))
                if not done:
                    X = 20000 if cap is not None else 0
                    if X in starts:
                        st, p = starts[X]; k = lambda m: M[m][c].values[j]
                        alive.append([c, name.get(c, c), s, ix[st].strftime('%Y-%m-%d'), int((days[j] - days[st]) // 7), n1((v[j] / v[st] - 1) * 100), n1((v[j] / v[p] - 1) * 100), int((days[j] - days[p]) // 7),
                                      int(k(mas[2]) < k(mas[3])), int(v[j] < me[j]), n1(secrk[s].iloc[-1], 0) if s in secrk else None, None if cap is None else int(round(cap[j])), None if cap is None else int(round(cap[st])), int(A[j]), j - st])
                i = j + 1
            else: i += 1
        # 정배열 직전: 추세 밖, 장중단기 이평이 모여 있고(5% 안) 종가가 모두 위
        j = n - 1
        if not np.isnan(v[j]) and (cap is None or cap[j] >= 20000) and not any(a[0] == c for a in alive[-1:]) and sp[j, ci] <= 5 and all(v[j] > M[m][c].values[j] for m in conv) and not A[j]:
            near.append([c, name.get(c, c), s, n1(sp[j, ci]), n1((v[j] / v[max(0, j - 120)] - 1) * 100), n1((v[j] / np.nanmax(v[max(0, j - 250):]) - 1) * 100), n1(secrk[s].iloc[-1], 0) if s in secrk else None, None if cap is None else int(round(cap[j]))])
    F = pd.DataFrame(E, columns=['X', 'c', 's', 'done', 'wk', 'ewk', 'up', 'ret', 'ks', 'r', 'r6', 'fast', 'cap', 'sp']); D = F[F.done]; out = {}
    N = secrk.shape[1]; lo = N * .5
    for X, D1 in D.groupby('X'):
        grp = {}
        for k, q in (('all', D1), ('u50', D1[D1.up >= 50]), ('u100', D1[D1.up >= 100]), ('u200', D1[D1.up >= 200]), ('fast', D1[D1.fast])):
            if not len(q): continue
            grp[k] = dict(n=len(q), med=n1(q.wk.median()), q=[n1(q.wk.quantile(z)) for z in (.1, .25, .5, .75, .9)], w52=n1((q.wk <= 52).mean() * 100), w104=n1((q.wk <= 104.5).mean() * 100), max=n1(q.wk.max(), 0), up=n1(q.up.median()), ret=n1(q.ret.mean()), retm=n1(q.ret.median()), ks=n1(q.ks.mean()), win=n1((q.ret > q.ks).mean() * 100))
        cond = []
        for lab, m in (('모든 정배열', D1.up > -999), ('업종 순위 10위 안', D1.r <= 10), ('업종 순위 중간', (D1.r > 10) & (D1.r < lo)), ('업종 순위 아래쪽 절반', D1.r >= lo), ('아래 절반에서 6개월 만에 20위 안으로', (D1.r <= 20) & (D1.r6 >= lo)), ('이평선이 모인 곳에서 출발 (5% 안)', D1.sp <= 5), ('이평선 간격 5~10%', (D1.sp > 5) & (D1.sp <= 10)), ('이평선이 벌어진 채 출발 (10% 넘음)', D1.sp > 10)):
            q = D1[m]
            if len(q): cond.append([lab, len(q), n1((q.up >= 50).mean() * 100), n1((q.up >= 100).mean() * 100), n1(q.ret.mean()), n1(q.ret.median()), n1(q.ks.mean())])
        b = D1[D1.up >= 50]
        out[str(int(X))] = dict(grp=grp, cond=cond, open=int((~F[F.X == X].done).sum()), pts=[[n1(w), int(np.floor(u)), int(f)] for w, u, f in zip(b.wk, b.up, b.fast)])
    ex = {}
    for k, r in XT.items():
        r = pd.DataFrame(r, columns=['ret', 'pk', 'hold', 'again', 'ks', 'big'], dtype=float); b = r[r.big == 1]
        ex[k] = [len(r), n1(r.ret.mean()), n1(r.ret.median()), n1(r.hold.median()), n1(r.pk.median()), n1(r.again.mean() * 100), n1(r.ks.mean()), n1(b.ret.mean())]
    F.to_pickle('/tmp/leader_ep_%s.pkl' % ('kr' if mc is not None else 'us'))
    return dict(start=D.s.min().strftime('%Y-%m'), end=ix[-1].strftime('%Y-%m-%d'), by=out, exit=ex, grp=out[str(X0)]['grp'], cond=out[str(X0)]['cond'], hz=[]), sorted(alive, key=lambda x: -(x[5] or 0)), sorted(near, key=lambda x: (x[6] is None, x[6] or 999))


def sector(R):
    """R: 일별(또는 주별) 업종 수익률표 → 월말 지수와 주별 12개월 순위"""
    L = (1 + R.fillna(0)).cumprod(); m = L.resample('ME').last(); w = L.resample('W-FRI').last()
    rk = (w / w.shift(52) - 1).rank(axis=1, ascending=False)
    # 체류: 월말 12개월 순위가 5위·10위 안에 이어진 개월 수
    r = (m / m.shift(12) - 1).rank(axis=1, ascending=False).dropna(how='all'); st = {}
    for top in (5, 10):
        runs = []
        for c in r:
            k = 0
            for x in list(r[c] <= top) + [False]:
                if x: k += 1
                elif k: runs.append(k); k = 0
        z = np.array(runs); st[str(top)] = [len(z), float(np.median(z)), int((z >= 12).sum()), int((z >= 18).sum()), int((z >= 24).sum()), int(z.max())]
    lv = {'names': list(m.columns), 'months': [t.strftime('%Y-%m') for t in m.index], 'asof': R.index[-1].strftime('%Y-%m-%d'),
          'lv': [[float(f'{x:.4g}') for x in m[c]] for c in m], 'stay': st}
    return lv, rk


def kr():
    o = J('kr_sector_history.json'); ix = pd.to_datetime(o['dates'])
    R = pd.DataFrame({s: pd.Series(r, index=ix, dtype=float) / 100 for s, r in zip(o['sectors'], o['ret']) if not s.startswith('_')})
    lv, rk = sector(R)
    o = json.load(gzip.open(os.path.join(DD, 'kr_mcap_history.json.gz'))); C = o['codes']; dt = pd.to_datetime(o['dates'])
    X = pd.DataFrame(o['days'], index=dt).astype(float)
    X = X[[c for c in X.columns if c.endswith('0') and not re.search('스팩|리츠|ETF|우$|우B$|KODEX|TIGER|인프라투융자|맥쿼리인프라', C[c])]]
    # 시가총액으로 수익률을 잇는다. 가격제한폭을 넘는 하루 변화는 증자·합병이므로 0
    r = X.pct_change(fill_method=None); cap = pd.Series(np.where(dt < '2015-06-15', .16, .31), index=dt); r = r.mask(r.gt(cap, axis=0) | r.lt(-cap, axis=0), 0)
    gap = X.ffill().pct_change(fill_method=None); r = r.where(r.notna(), gap.where(X.notna())).clip(-.9, 3)
    P = (1 + r.fillna(0)).cumprod().where(X.notna())
    k = pd.Series({pd.Timestamp(d): c for d, c in J('kospi_historical.json')['data']})
    y = pd.Series({pd.Timestamp(c['time']): c['close'] for c in J('yahoo_dashboard.json')['data']['^KS11']['candles']})
    K = pd.concat([k[k.index < y.index[0]], y]).sort_index(); K = K[~K.index.duplicated()].reindex(P.index, method='ffill')
    m = J('kr_marketmap.json'); S = {x[0]: m['sectors'][x[3]] for x in m['stocks'] if x[3] is not None and 0 <= x[3] < len(m['sectors'])}
    st, al, nr = scan(P, K, C, S, rk, [5, 10, 20, 60, 120], 120, [20, 60, 120], X); return dict(sec=lv, stats=st, alive=al, near=nr)


def us():
    import yfinance as yf
    req = urllib.request.Request('https://en.wikipedia.org/wiki/List_of_S%26P_500_companies', headers={'User-Agent': 'Mozilla/5.0 (market-dashboard)'})
    t = pd.read_html(io.StringIO(urllib.request.urlopen(req, timeout=60).read().decode('utf-8')))[0]
    t['Symbol'] = t['Symbol'].str.replace('.', '-', regex=False); S = dict(zip(t['Symbol'], t['GICS Sub-Industry'])); NM = dict(zip(t['Symbol'], t['Security']))
    tk = list(S); P = []
    for i in range(0, len(tk), 60):
        d = yf.download(tk[i:i + 60], start='2003-01-01', interval='1d', auto_adjust=True, progress=False, threads=True)['Close']; P.append(d)
    P = pd.concat(P, axis=1); P.index = pd.to_datetime(P.index).tz_localize(None); P = P.loc[:, P.notna().sum() > 300]; print('US', P.shape, P.index[-1])
    assert P.shape[1] > 400
    g = yf.download('^GSPC', start='2003-01-01', interval='1d', auto_adjust=False, progress=False)['Close']; g = g.iloc[:, 0] if hasattr(g, 'columns') else g; g.index = pd.to_datetime(g.index).tz_localize(None)
    r = P.pct_change(fill_method=None); R = pd.DataFrame({s: r[[c for c in P if S[c] == s]].mean(axis=1) for s in sorted({S[c] for c in P})})
    lv, rk = sector(R); lv['cnt'] = [sum(S[c] == s for c in P) for s in lv['names']]; K = g.reindex(P.index, method='ffill')
    st, al, nr = scan(P, K, NM, S, rk, [5, 10, 'E21', 50, 100, 200], 200, [50, 100, 200]); return dict(sec=lv, stats=st, alive=al, near=nr)


def main():
    out = J('leader_age.json') if os.path.exists(OUT) else {}
    out['kr'] = kr()
    try: out['us'] = us()
    except Exception as e: print(f'::warning::미국 수집 실패, 지난 값 유지: {e!r}')
    out['updated'] = pd.Timestamp.now('UTC').strftime('%Y-%m-%dT%H:%MZ')
    t = OUT + '.tmp'; json.dump(out, open(t, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'), default=lambda v: v.item()); os.replace(t, OUT)
    for k in ('us', 'kr'):
        if k in out: print(k, json.dumps({x: {a: b for a, b in y.items() if a != 'pts'} for x, y in out[k]['stats'].get('by', {}).items()}, ensure_ascii=False), out[k]['stats'].get('exit'), len(out[k]['alive']), out[k]['alive'][:8], len(out[k].get('near', [])))
    print(os.path.getsize(OUT))


if __name__ == '__main__': sys.exit(main())
