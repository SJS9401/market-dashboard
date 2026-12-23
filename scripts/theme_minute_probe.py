# -*- coding: utf-8 -*-
"""theme_minute_probe.py — 테마주 사이클 케이스별 '당시 분봉'을 구할 수 있는지 점검 (2026-12-09)
- KIS 주식일별분봉조회(FHKST03010230): 케이스 대장 D0 날짜의 1분봉 개수 + 보관 한도(오늘부터 며칠 전까지)
- yfinance: 대장 D0 전후 60분 · 15분 · 5분 · 1분봉 개수
결과: data/theme_minute_probe.json (저장만 · 다른 파일 안 건드림)
"""
import json, os, sys, time
from datetime import datetime, timedelta
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("MODE", "none")
import kr_minute_fetch as K   # token · kis_get · day_minutes 재사용 (main 은 실행 안 됨)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASES = [("PQC 2026", "356680", "KQ", "20261203"), ("스테이블 2파 2026", "377300", "KS", "20260123"),
         ("스테이블 1파 2025", "377300", "KS", "20250609"), ("초전도체 2023", "065350", "KQ", "20230801"),
         ("P2E 2021", "112040", "KQ", "20210830"), ("코로나 진단 2020", "096530", "KQ", "20200218"),
         ("코로나 진단 3/6", "096530", "KQ", "20200306"), ("코로나 치료제 2020", "019170", "KS", "20200403"),
         ("5G 2019", "032500", "KQ", "20190515"), ("포켓몬고 2016", "047080", "KQ", "20160713")]
out = {"run": datetime.now(K.KST).strftime("%Y-%m-%d %H:%M"), "kis": {}, "kis_limit": {}, "yf": {}}
tk = K.token()
for nm, code, mk, d0 in CASES:
    bars = K.day_minutes(tk, code, d0)
    out["kis"][nm] = {"code": code, "d0": d0, "n_1m": len(bars), "first": min(bars) if bars else None, "last": max(bars) if bars else None}
    K.log(nm, code, d0, "KIS 1m", len(bars)); time.sleep(0.2)
today = datetime.now(K.KST)
for days in (300, 330, 350, 360, 365, 370, 380, 400, 450, 550, 730):
    dt = today - timedelta(days=days)
    while dt.weekday() >= 5: dt -= timedelta(days=1)
    ymd = dt.strftime("%Y%m%d"); n = len(K.day_minutes(tk, "000660", ymd))
    out["kis_limit"][str(days)] = {"date": ymd, "n_1m": n}; K.log("limit", days, ymd, n); time.sleep(0.2)
try:
    import yfinance as yf
    for nm, code, mk, d0 in CASES:
        s = datetime.strptime(d0, "%Y%m%d"); r = {}
        for itv in ("60m", "15m", "5m", "1m"):
            try:
                df = yf.Ticker(code + "." + mk).history(start=(s - timedelta(days=5)).strftime("%Y-%m-%d"), end=(s + timedelta(days=15)).strftime("%Y-%m-%d"), interval=itv)
                r[itv] = int(len(df))
            except Exception as e:
                r[itv] = "err: " + str(e)[:80]
        out["yf"][nm] = r; K.log(nm, "yf", r)
except Exception as e:
    out["yf_error"] = str(e)[:200]
json.dump(out, open(os.path.join(ROOT, "data", "theme_minute_probe.json"), "w"), ensure_ascii=False, indent=1)
K.log("saved")
