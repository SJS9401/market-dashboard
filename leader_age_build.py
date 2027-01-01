#!/usr/bin/env python3
"""leader_age_build.py — 주도주의 나이와 업종 순위 (2027-01-01 신설)

주도주 사이클 탭 '주도주의 나이' 화면(Leader_age.html)용 data/leader_age.json 을 만든다.
  1) 업종 지수(월말): 한국 = kr_sector_history(78업종 시총가중), 미국 = S&P500 현재 구성종목의 GICS 세부 업종 동일가중
     → 화면에서 12개월 누적 수익률 순위표로 바꾼다.
  2) 정배열 전수 조사: 주봉 4>13>26>52주선이 (직전 26주 동안 없다가) 완성된 주부터, 52주선 아래 2주 연속 마감까지를 한 에피소드로 본다.
     고점 = 에피소드 안 최고 주봉 종가. 한국은 신호 주 시총 200위 안, 미국은 현재 S&P500 전체(살아남은 종목이라 성공률이 부풀려짐).
  3) 지금 살아 있는 정배열 목록(나이, 상승률, 경고).
규칙은 2027-01-01 계산 전에 고정했다. 바꾸면 stats 의 의미가 달라진다.
미국 수집이 실패하면 지난 값을 유지한다. 실행: leader_age_update.yml
"""
import gzip, json, os, re, sys, io, urllib.request
import numpy as np, pandas as pd

H = os.path.dirname(os.path.abspath(__file__)); DD = os.path.join(H, 'data'); OUT = os.path.join(DD, 'leader_age.json')
J = lambda f: json.load(open(os.path.join(DD, f), encoding='utf-8'))
n1 = lambda x, d=1: None if x is None or not np.isfinite(x) else round(float(x), d)


def scan(W, K, name, sec, secrk, rank=None, top=200):
    """W: 주봉 종가표, K: 지수 주봉"""
    W = W.ffill(limit=3); M = {n: W.rolling(n, min_periods=int(n * .8)).mean() for n in (4, 13, 26, 52)}
    al = (M[4] > M[13]) & (M[13] > M[26]) & (M[26] > M[52]); E, alive = [], []; idx = W.index
    for c in W.columns:
        v, A, m52, m4, m13, m26 = W[c].values, al[c].values, M[52][c].values, M[4][c].values, M[13][c].values, M[26][c].values
        n, i, last = len(v), 52, -999
        while i < n:
            if A[i]:
                if i - last > 26 and (rank is None or rank[c].values[i] <= top):
                    j, below, lost = i, 0, False
                    while j < n - 1:
                        j += 1
                        if np.isnan(v[j]): j -= 1; lost = True; break
                        below = below + 1 if v[j] < m52[j] else 0
                        if below == 2: break
                    done = below == 2 or lost; seg = v[i:j + 1]; p = i + int(np.nanargmax(seg))
                    f = np.where(v[i:min(j, i + 52) + 1] >= 2 * v[i])[0]; s = sec.get(c); r = secrk[s].asof(idx[i]) if s in secrk else np.nan; r6 = secrk[s].asof(idx[i] - pd.Timedelta(weeks=26)) if s in secrk else np.nan
                    E.append((done, p - i, j - i, (v[p] / v[i] - 1) * 100, (v[j] / v[i] - 1) * 100, (K.iloc[j] / K.iloc[i] - 1) * 100, r, r6, len(f) > 0))
                    if not done:
                        alive.append([c, name.get(c, c), s, idx[i].strftime('%Y-%m-%d'), j - i, n1((v[j] / v[i] - 1) * 100), n1((v[j] / v[p] - 1) * 100), j - p,
                                      int(m4[j] < m13[j]), int(m4[j] < m26[j]), n1(secrk[s].iloc[-1], 0) if s in secrk else None])
                    last = max(k for k in range(i, j + 1) if A[k]); i = j
                else: last = i
            i += 1
    D = pd.DataFrame(E, columns=['done', 'wk', 'ewk', 'up', 'ret', 'ks', 'r', 'r6', 'fast']); D = D[D.done]
    grp = {}
    for k, q in (('all', D), ('u50', D[D.up >= 50]), ('u100', D[D.up >= 100]), ('u200', D[D.up >= 200]), ('fast', D[D.fast])):
        grp[k] = dict(n=len(q), med=n1(q.wk.median()), w52=n1((q.wk <= 52).mean() * 100), w104=n1((q.wk <= 104).mean() * 100), w130=n1((q.wk <= 130).mean() * 100), max=int(q.wk.max()) if len(q) else None, up=n1(q.up.median()))
    hz = [[a, int((q.wk >= a).sum()), int(((q.wk >= a) & (q.wk < a + 13)).sum())] for q in [D[D.up >= 100]] for a in range(0, 131, 13)]
    N = secrk.shape[1]; lo = N * .5
    cond = []
    for lab, m in (('모든 정배열', D.up > -999), ('업종 순위 10위 안', D.r <= 10), ('업종 순위 중간', (D.r > 10) & (D.r < lo)), ('업종 순위 아래쪽 절반', D.r >= lo), ('아래 절반에서 6개월 만에 20위 안으로', (D.r <= 20) & (D.r6 >= lo))):
        q = D[m]; cond.append([lab, len(q), n1((q.up >= 50).mean() * 100), n1((q.up >= 100).mean() * 100), n1(q.ret.mean()), n1(q.ret.median()), n1(q.ks.mean())])
    return dict(start=idx[52].strftime('%Y-%m'), end=idx[-1].strftime('%Y-%m-%d'), grp=grp, hz=hz, cond=cond), sorted(alive, key=lambda x: -(x[5] or 0))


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
    W = (1 + r.fillna(0)).cumprod().where(X.notna()).resample('W-FRI').last(); RK = X.resample('W-FRI').last().rank(axis=1, ascending=False)
    k = pd.Series({pd.Timestamp(d): c for d, c in J('kospi_historical.json')['data']})
    y = pd.Series({pd.Timestamp(c['time']): c['close'] for c in J('yahoo_dashboard.json')['data']['^KS11']['candles']})
    K = pd.concat([k[k.index < y.index[0]], y]).sort_index().resample('W-FRI').last().reindex(W.index).ffill()
    m = J('kr_marketmap.json'); S = {x[0]: m['sectors'][x[3]] for x in m['stocks'] if x[3] is not None and 0 <= x[3] < len(m['sectors'])}
    st, al = scan(W, K, C, S, rk, RK); return dict(sec=lv, stats=st, alive=al)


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
    lv, rk = sector(R); lv['cnt'] = [sum(S[c] == s for c in P) for s in lv['names']]; W = P.resample('W-FRI').last(); K = g.resample('W-FRI').last().reindex(W.index).ffill()
    st, al = scan(W, K, NM, S, rk); return dict(sec=lv, stats=st, alive=al)


def main():
    out = J('leader_age.json') if os.path.exists(OUT) else {}
    out['kr'] = kr()
    try: out['us'] = us()
    except Exception as e: print(f'::warning::미국 수집 실패, 지난 값 유지: {e!r}')
    out['updated'] = pd.Timestamp.now('UTC').strftime('%Y-%m-%dT%H:%MZ')
    t = OUT + '.tmp'; json.dump(out, open(t, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); os.replace(t, OUT)
    for k in ('us', 'kr'):
        if k in out: print(k, json.dumps(out[k]['stats'], ensure_ascii=False), out[k]['sec']['stay'], len(out[k]['alive']), out[k]['alive'][:12])
    print(os.path.getsize(OUT))


if __name__ == '__main__': sys.exit(main())
