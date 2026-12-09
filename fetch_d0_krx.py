#!/usr/bin/env python3
"""산업 테마 점화일(D0) 전후 종목 시총 · 거래대금 (KRX OpenAPI 일별 전종목 시세) — 2026-12-07, 테마주 사이클 스터디용.
입력 data/d0_req.json {"dates": [...YYYYMMDD], "codes": [...6자리]}
출력 data/d0_krx.json {"rows": {date: {code: [시총억, 거래대금억, 종가, 등락률, 상장주식수, 시장, 시가, 고가, 저가]}}, "tot": {date: [코스피시총억, 코스닥시총억, 코스피대금억, 코스닥대금억]}}
"""
import json, os, time, urllib.request
from pathlib import Path
D = Path(__file__).resolve().parent / "data"
HOST = "https://data-dbg.krx.co.kr"
EPS = (("K", "/svc/apis/sto/stk_bydd_trd"), ("Q", "/svc/apis/sto/ksq_bydd_trd"))
KEY = os.environ.get("KRX_AUTH_KEY") or ""
def num(v):
    try: return float(str(v).replace(",", ""))
    except Exception: return None
def short(s):
    s = str(s).strip(); return s if len(s) == 6 else (s[3:9] if len(s) == 12 else s)
def fetch(ep, bas):
    req = urllib.request.Request(f"{HOST}{ep}?basDd={bas}", headers={"AUTH_KEY": KEY, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8")).get("OutBlock_1") or []
req = json.load(open(D / "d0_req.json"))
codes = set(req["codes"]); out = {"rows": {}, "tot": {}, "lim": {}}
# lim = 그날 시장 전체 상한가 종목 [코드, 종목명, 시장, 등락률, 거래대금억, 시총억] (2026-12-09, 테마 종목폭 고점 신호 점검용) — 가격제한폭 2015-06-15 전 15%, 이후 30%
for bas in sorted(set(req["dates"])):
    day, tot, lim = {}, [0, 0, 0, 0], []
    th = 14.5 if bas < "20150615" else 29.5
    for i, (mk, ep) in enumerate(EPS):
        try: rows = fetch(ep, bas)
        except Exception as e: print("fail", bas, mk, e); rows = []
        time.sleep(0.15)
        for r in rows:
            cap, val = num(r.get("MKTCAP")) or 0, num(r.get("ACC_TRDVAL")) or 0
            tot[i] += cap; tot[2 + i] += val
            c = short(r.get("ISU_CD", ""))
            fr = num(r.get("FLUC_RT"))
            if fr is not None and fr >= th: lim.append([c, r.get("ISU_NM", ""), mk, fr, round(val / 1e8, 1), round(cap / 1e8)])
            if c in codes:
                day[c] = [round(cap / 1e8), round(val / 1e8, 1), num(r.get("TDD_CLSPRC")), num(r.get("FLUC_RT")), num(r.get("LIST_SHRS")), mk, num(r.get("TDD_OPNPRC")), num(r.get("TDD_HGPRC")), num(r.get("TDD_LWPRC"))]
    out["rows"][bas] = day; out["tot"][bas] = [round(t / 1e8) for t in tot]; out["lim"][bas] = lim
    print(bas, len(day), out["tot"][bas])
json.dump(out, open(D / "d0_krx.json", "w"), ensure_ascii=False, separators=(",", ":"))
