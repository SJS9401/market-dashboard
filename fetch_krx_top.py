#!/usr/bin/env python3
"""지정 날짜의 코스피+코스닥 거래대금 상위 · 등락률 상위 종목 (KRX OpenAPI) — 2026-12-07, 테마 대장 재확인용.
입력 data/krx_top_req.json {"dates": [...], "n": 40}
출력 data/krx_top.json {date: {"val": [[code,name,mkt,등락률,대금억,시총억],...], "up": [...]}}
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
req = json.load(open(D / "krx_top_req.json")); n = req.get("n", 40); out = {}
for bas in sorted(set(req["dates"])):
    recs = []
    for mk, ep in EPS:
        try: rows = fetch(ep, bas)
        except Exception as e: print("fail", bas, mk, e); rows = []
        time.sleep(0.15)
        for r in rows:
            v, f, cap = num(r.get("ACC_TRDVAL")) or 0, num(r.get("FLUC_RT")), num(r.get("MKTCAP")) or 0
            recs.append([short(r.get("ISU_CD", "")), str(r.get("ISU_NM", "")).strip(), mk, f, round(v / 1e8, 1), round(cap / 1e8)])
    if not recs: continue
    out[bas] = {"val": sorted(recs, key=lambda x: -x[4])[:n], "up": sorted([x for x in recs if x[3] is not None], key=lambda x: -x[3])[:n]}
    print(bas, len(recs))
json.dump(out, open(D / "krx_top.json", "w"), ensure_ascii=False, separators=(",", ":"))
