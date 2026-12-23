#!/usr/bin/env python3
"""경영권 분쟁 케이스 일봉 (yfinance · KRX 정규장 기준) — data/mna_req.json 의 종목들을 받아 data/mna_prices.json 저장."""
import json
from pathlib import Path
import yfinance as yf
req = json.loads(Path("data/mna_req.json").read_text(encoding="utf-8"))
out = {}
# 100 미만 가격(코인 · 환율 등)은 소수 4자리까지 (2026-12-09, 위믹스 $0.2~$25 구간용)
def rd(v): v = float(v); return round(v, 1) if abs(v) >= 100 else round(v, 4)
for it in req["items"]:
    sym = it["sym"]
    try:
        df = yf.Ticker(sym).history(start=it.get("start", "2026-01-01"), end=it.get("end"), auto_adjust=False)
    except Exception as e:
        print(sym, "ERR", e); continue
    rows = []
    for ts, r in df.iterrows():
        if r["Close"] != r["Close"]:
            continue
        rows.append([ts.strftime("%Y%m%d"), rd(r["Open"]), rd(r["High"]),
                     rd(r["Low"]), rd(r["Close"]), int(r["Volume"])])
    out[it.get("key", sym)] = {"name": it.get("name", sym), "rows": rows}
    print(sym, len(rows), rows[-1] if rows else None)
Path("data/mna_prices.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print("saved")
