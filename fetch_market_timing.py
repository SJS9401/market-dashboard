#!/usr/bin/env python3
"""마켓 타이밍 스터디(Market_timing.html) 데이터 갱신 — 2026-12-01 신설

yfinance 로 ^IXIC / ^GSPC / ^KS11 / ^KQ11 일봉 OHLCV(1999-06-01~)를 받아 data/market_timing_ohlc.json 에 저장한다.
형식: {"updated": "YYYY-MM-DD", "source": ..., "data": {"IXIC": [[date, o, h, l, c, vol], ...], ...}}

회귀 방어: 새로 받은 지수의 마지막 날짜가 기존보다 이르거나, 행 수가 기존보다 1% 이상 줄면 그 지수는 기존 값을 유지한다.
마지막 날 거래량이 0 이면(장중 미확정) 그 행은 버린다.
"""
import json
import os
import sys
from datetime import datetime, timezone

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "market_timing_ohlc.json")
TICKERS = {"IXIC": "^IXIC", "GSPC": "^GSPC", "KS11": "^KS11", "KQ11": "^KQ11"}
START = "1999-06-01"
# 야후가 시=고=저=종 · 거래량 0 으로 깨져 내려주는 날의 보정값 [o, h, l, c, vol]. 야후가 고치면(거래량 > 0) 자동으로 쓰지 않는다.
# KS11 2024-09-12: 종가는 야후와 동일. 시가 = 전일 종가 + 34.13(뉴시스 마감시황). 고가 · 저가 · 거래량은 BT HTS 차트에서 읽은 근사값
#   (저가 ±1.5pt, 거래량 = 9/11의 약 1.17배) — 전일비 +2.34% · 거래량 증가 → FTD (2026-12-22 BT 확인)
# 2026-06-29 (코스피 · 코스닥): BT HTS 수치 그대로
FIX = {"KS11": {"2024-09-12": [2547.50, 2572.09, 2537.3, 2572.09, 354000],
                "2026-06-29": [8334.28, 8525.53, 8127.99, 8394.65, 371223]},
       "KQ11": {"2026-06-29": [860.40, 923.11, 859.33, 920.57, 576404]}}


def patch(key, rows):
    fx = FIX.get(key, {})
    return [[r[0], *fx[r[0]]] if r[0] in fx and r[5] == 0 else r for r in rows]


def fetch(ticker):
    import yfinance as yf
    df = yf.download(ticker, start=START, progress=False, auto_adjust=False, threads=False)
    if df is None or df.empty:
        return []
    if hasattr(df.columns, "levels"):  # multi-index (yfinance >= 0.2.40)
        df.columns = [c[0] for c in df.columns]
    rows = []
    for idx, r in df.iterrows():
        c = r.get("Close")
        if c is None or c != c:
            continue
        o, h, l = (r.get(k) for k in ("Open", "High", "Low"))
        v = r.get("Volume")
        rows.append([
            idx.strftime("%Y-%m-%d"),
            round(float(o if o == o else c), 2), round(float(h if h == h else c), 2),
            round(float(l if l == l else c), 2), round(float(c), 2),
            int(v) if v == v and v is not None else 0,
        ])
    if rows and rows[-1][5] == 0:
        rows = rows[:-1]
    return rows


def main():
    old = {"data": {}}
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            old = json.load(f)
    data = dict(old.get("data", {}))
    changed = False
    for key, tk in TICKERS.items():
        try:
            rows = patch(key, fetch(tk))
        except Exception as e:  # noqa: BLE001
            print(f"::warning::{key} fetch 실패: {e}")
            continue
        prev = data.get(key, [])
        if not rows:
            print(f"::warning::{key} 빈 응답 — 기존 유지")
            continue
        if prev and (rows[-1][0] < prev[-1][0] or len(rows) < len(prev) * 0.99):
            print(f"::warning::{key} 회귀 의심(last {rows[-1][0]} vs {prev[-1][0]}, rows {len(rows)} vs {len(prev)}) — 기존 유지")
            continue
        if rows != prev:
            data[key] = rows
            changed = True
        print(f"{key}: {len(rows)} rows, last {rows[-1][0]}")
    if not changed:
        print("::notice::변경 없음")
        sys.exit(1)
    out = {"updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
           "source": "Yahoo Finance daily via yfinance (^IXIC, ^GSPC, ^KS11, ^KQ11)", "data": data}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"))
    print("::notice::market_timing_ohlc.json 갱신")


if __name__ == "__main__":
    main()
