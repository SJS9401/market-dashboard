#!/usr/bin/env python3
"""macro_regime_build.py — 경제지표 탭 '국면판'용 시장 가격 묶음 (2027-01-01 신설)

이미 수집된 파일(multiasset·macro_history·yahoo_dashboard·kospi_historical·kr_export_items·Leading_stocks)을
월말 시계열 + 최신값(6개월 변화)으로 줄여 data/macro_regime.json 에 저장한다.
새로 받는 것은 유로/달러(EURUSD=X)·구리 선물(HG=F)·미국 업종 ETF(SOXX 반도체, IGV 소프트웨어)뿐이고, 실패하면 지난 값을 유지한다.
실행: multiasset_update.yml 의 멀티에셋 갱신 직후. 판정(색)은 Macro.html 이 계산한다.
"""
import json, os, re, sys
from datetime import datetime, timedelta, timezone

H = os.path.dirname(os.path.abspath(__file__)); DD = os.path.join(H, 'data'); OUT = os.path.join(DD, 'macro_regime.json')
J = lambda *p: json.load(open(os.path.join(H, *p), encoding='utf-8'))
iso = lambda s: s if '-' in str(s) else f'{str(s)[:4]}-{str(s)[4:6]}-{str(s)[6:8]}'


def main():
    old = J('data', 'macro_regime.json') if os.path.exists(OUT) else {'m': {}, 'now': {}}
    base, live, mh = J('data', 'multiasset_data_v1.json'), J('data', 'multiasset_live_v1.json'), J('data', 'macro_history.json')
    yh, seed = J('data', 'yahoo_dashboard.json')['data'], J('scripts', 'macro_regime_fx_seed.json')

    def ma(sec, k):
        d = {}
        for src in (base, live):
            for r in src[sec].get(k, []):
                if r[4]: d[iso(r[0])] = r[4]
        return d
    hist = lambda k: {d: v for d, v in mh['series'][k]['data'] if v is not None}

    def yf_daily(tk, period='2y'):
        try:
            import yfinance as yf
            h = yf.Ticker(tk).history(period=period, interval='1d', auto_adjust=False)['Close'].dropna()
            return {i.strftime('%Y-%m-%d'): round(float(v), 5) for i, v in h.items()}
        except Exception as e:
            print(f'::warning::{tk} 수집 실패 — 지난 값 유지: {e}'); return {}

    def fx_fix(rows):
        # 야후 환율 일봉은 '종가' 칸에 그날 시작 값이 들어 있다 (FRED 엔 환율과 대조: 그대로 상관 0.2, 하루 당기면 0.8, 2016~2026).
        # → 그날 시가 = 전 영업일 마감으로 옮기고, 마지막 봉은 지금 값(시가와 다름)일 때만 그날로 둔다 (2027-01-02)
        def prev(t):
            x = datetime.fromisoformat(t) - timedelta(days=1)
            while x.weekday() > 4: x -= timedelta(days=1)
            return x.strftime('%Y-%m-%d')
        rows = [r for r in sorted(rows) if r[1] and r[2] and datetime.fromisoformat(r[0]).weekday() < 5]
        out = {prev(t): op for t, op, cl in rows}
        if rows and abs(rows[-1][2] / rows[-1][1] - 1) > 5e-4: out[rows[-1][0]] = rows[-1][2]
        return out

    def yf_fx(tk):
        try:
            import yfinance as yf
            h = yf.Ticker(tk).history(period='2y', interval='1d', auto_adjust=False)[['Open', 'Close']].dropna()
            return fx_fix([(i.strftime('%Y-%m-%d'), round(float(r.Open), 5), round(float(r.Close), 5)) for i, r in h.iterrows()])
        except Exception as e:
            print(f'::warning::{tk} 수집 실패 — 지난 값 유지: {e}'); return {}

    def fred_daily(sid):
        # 주 1회만 받는 macro_history 로는 며칠씩 늦어서, 최근 1년은 FRED 에서 직접 받는다 (2027-01-02)
        key = os.environ.get('FRED_API_KEY', '').strip()
        if not key: return {}
        try:
            import urllib.request
            st = (datetime.now(timezone.utc) - timedelta(days=400)).strftime('%Y-%m-%d')
            u = f'https://api.stlouisfed.org/fred/series/observations?series_id={sid}&api_key={key}&file_type=json&observation_start={st}'
            r = json.loads(urllib.request.urlopen(u, timeout=40).read())
            return {o['date']: float(o['value']) for o in r['observations'] if o['value'] not in ('.', '')}
        except Exception as e:
            print(f'::warning::{sid} 수집 실패 — 주간 값 사용: {type(e).__name__}'); return {}

    kospi = {d: c for d, c in J('data', 'kospi_historical.json')['data']}
    for c in yh['^KS11']['candles']: kospi[c['time']] = c['close']
    kospi.update(ma('assets', 'KOSPI') if not kospi else {})
    D = {  # 일간(또는 주간) 원자료
        'y2': ma('macros', 'DGS2'), 'y10': ma('macros', 'DGS10'), 'real': ma('macros', 'DFII10'), 'ff': {**hist('DFF'), **fred_daily('DFF')},
        'baa': {**hist('BAA10Y'), **fred_daily('BAA10Y')}, 'hy': ma('macros', 'BAMLH0A0HYM2'),
        'dxy': ma('assets', 'DXY'), 'jpy': {**ma('assets', 'USDJPY_LONG'), **yf_fx('JPY=X')}, 'krw': fx_fix([(c['time'], c['open'], c['close']) for c in yh['USDKRW=X']['candles']]), 'eur': yf_fx('EURUSD=X'),
        'gold': ma('assets', 'GLD'), 'wti': ma('assets', 'WTI'), 'btc': ma('assets', 'BTC'), 'cuf': yf_daily('HG=F'),
        'spx': ma('assets', 'SPX'), 'nas': ma('assets', 'NASDAQ'), 'soxx': yf_daily('SOXX', 'max'), 'igv': yf_daily('IGV', 'max'), 'kospi': kospi}
    M, now = {}, {}
    for k, d in D.items():
        o = {}
        for t in sorted(d):
            if t >= '1985': o[t[:7]] = round(d[t], 4)
        M[k] = {**(old['m'].get(k, {}) if k in ('eur', 'cuf', 'soxx', 'igv') else {}), **o}
        if not d:
            if k in old['now']: now[k] = old['now'][k]
            continue
        ts = sorted(d); last = ts[-1]
        def asof(days):
            lim = (datetime.fromisoformat(last) - timedelta(days=days)).strftime('%Y-%m-%d')
            c = [t for t in ts if t <= lim]; return d[c[-1]] if c else None
        now[k] = {'d': last, 'v': round(d[last], 4), 'm3': asof(91), 'm6': asof(182), 'y1': asof(365)}
    M['eur'] = {**seed['eurusd'], **M['eur']}; M['krw'] = {**seed['krw'], **M['krw']}
    if 'eur' not in now:
        ks = sorted(M['eur']); g = lambda n: M['eur'][ks[-1 - n]]
        now['eur'] = {'d': ks[-1], 'v': g(0), 'm3': g(3), 'm6': g(6), 'y1': g(12)}
    M['wti'] = {**{k: v for k, v in ((t[:7], v) for t, v in sorted(hist('DCOILWTICO').items()))}, **M['wti']}
    M['cu'] = {t[:7]: round(v, 1) for t, v in mh['series']['PCOPPUSDM']['data']}
    M['bei'] = {t: round(M['y10'][t] - M['real'][t], 3) for t in M['real'] if t in M['y10']}

    # 수출: 선박 제외 3개월 평균 YoY, 반도체 판가(금액/중량) YoY
    e = J('data', 'kr_export_items.json'); mo = e['months']; S = e['series']
    x = [a - b for a, b in zip(S['total']['exp'], S['ship']['exp'])]
    M['xs'] = {mo[i]: round((sum(x[i - 2:i + 1]) / sum(x[i - 14:i - 11]) - 1) * 100, 1) for i in range(14, len(mo))}
    up = [(a / b if a and b else None) for a, b in zip(S['semi'].get('wexp') or [], S['semi'].get('wgt') or [])]
    M['semip'] = {mo[i]: round((up[i] / up[i - 12] - 1) * 100, 1) for i in range(12, len(up)) if up[i] and up[i - 12]}

    # 주도주 공백: 마지막 Tier 1 매매 구간의 끝
    html = open(os.path.join(H, 'Leading_stocks.html'), encoding='utf-8').read()
    dec = lambda n: json.JSONDecoder().raw_decode(html[re.search(r'(?:const|let|var)\s+%s\s*=\s*' % n, html).end():])[0]
    tz = [t for t in dec('TRADE_ZONES') if t['stockId'] + '|' + t['cycleId'] not in ('hanmi_semi|kr_battery_2023',)]
    lz = max(tz, key=lambda t: t['end']); nm = {u['id']: u['name'] for u in dec('UNIQUE_STOCKS')}
    ks = sorted(kospi); v = [kospi[t] for t in ks]
    lead = {'end': lz['end'], 'name': nm.get(lz['stockId'], lz['stockId']), 'k120': round(sum(v[-120:]) / 120, 2)}

    # 미국: 120일선, 200일선 위 종목 비율(S&P500)
    k120 = lambda d: round(sum(d[t] for t in sorted(d)[-120:]) / 120, 2)
    b = J('data', 'us_breadth.json'); bd, bv = b['dates'], b['pct_above_200ma']
    br = [(t, x) for t, x in zip(bd, bv) if x]  # 2015년 초 0 은 계산 전
    M['br'] = {t[:7]: round(x, 1) for t, x in br}
    k200 = lambda d: round(sum(d[t] for t in sorted(d)[-200:]) / 200, 2)
    us = {'nas200': k200(D['nas']), 'spx200': k200(D['spx']), 'nas120': k120(D['nas']), 'spx120': k120(D['spx']), 'brd': br[-1][0], 'br': round(br[-1][1], 1), 'br3': round(br[-64][1], 1)}
    M['rs'] = {t: round(M['kospi'][t] / M['spx'][t], 4) for t in M['kospi'] if t in M['spx']}
    M['swhw'] = {t: round(M['igv'][t] / M['soxx'][t], 4) for t in M['igv'] if t in M['soxx']}

    out = {'updated': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), 'now': now, 'lead': lead, 'us': us, 'm': M}
    for k in ('y10', 'real', 'dxy', 'jpy', 'gold', 'wti', 'kospi', 'spx', 'nas', 'rs', 'br', 'xs'): assert len(M[k]) > 100, k
    tmp = OUT + '.tmp'; json.dump(out, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); os.replace(tmp, OUT)
    for k, n in now.items(): print(f'{k:6s}', n)
    print(lead, {k: (len(x), max(x) if x else None) for k, x in M.items()}, os.path.getsize(OUT))


if __name__ == '__main__': sys.exit(main())
