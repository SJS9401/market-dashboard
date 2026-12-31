"""
yahoo_dashboard_backfill.py
---------------------------
dashboard.html 의 야후 의존 데이터를 자체 JSON 으로 cache.

배경 (2026-05-27):
  - 야후 query1.finance.yahoo.com 가 sjs9401.github.io origin 에 503 차단
  - corsproxy.io / api.allorigins.win 같은 무료 CORS proxy 들도 fragile (오늘 다운, 내일 부활)
  - 사이트 카드 로딩 멈춤 사고 재발 방지 위해 GitHub Actions 가 매일 yfinance 로 fetch + JSON commit
  - dashboard.html getData() 가 JSON cache 우선 사용 + CORS proxy 는 fallback

대상 symbol (dashboard.html Network 탭 기준):
  ^KS11      KOSPI Composite
  EWY        S Korea iShares ETF (KOSPI fallback)
  ^IXIC      Nasdaq Composite
  ^NDX       Nasdaq 100
  QQQ        Nasdaq 100 ETF (fallback)
  TLT        20+Y Treasury ETF (시장폭 카드)
  ^VIX       S&P VIX
  ^VIX9D     9-Day VIX
  HYG        High Yield Bond ETF (시장폭 카드)
  USDKRW=X   USD/KRW spot
  KRW=X      USD/KRW alt
  148070.KS  KOSEF 단기자금 (kr_breadth 보조 ?)

출력: data/yahoo_dashboard.json
  {
    "meta": {"updated": "YYYY-MM-DDTHH:MM:SSZ", "symbols": [...], "period": "10y"},
    "data": {
      "<symbol>": {
        "candles": [{"time":"YYYY-MM-DD", "open":N, "high":N, "low":N, "close":N}, ...],
        "price": N,    // 마지막 close
        "prev": N      // 마지막 직전 close
      },
      ...
    }
  }

CLI:
  py yahoo_dashboard_backfill.py
"""
import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(THIS_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)
OUT_PATH = os.path.join(DATA_DIR, "yahoo_dashboard.json")

# dashboard.html 의 yahoo symbol 전수 (Network 탭 + FALLBACKS dict 분석 결과)
SYMBOLS = [
    "^KS11",        # KOSPI
    "EWY",          # S Korea ETF (KOSPI fallback)
    "^IXIC",        # Nasdaq Composite
    "^NDX",         # Nasdaq 100
    "QQQ",          # Nasdaq ETF (fallback)
    "TLT",          # Long-term Treasury
    "^VIX",         # VIX
    "^VIX9D",       # 9-Day VIX
    "HYG",          # High Yield Bond
    "USDKRW=X",     # USD/KRW spot
    "KRW=X",        # USD/KRW alt
    "148070.KS",    # KOSEF (KOSPI 200 채권)
    "NVDA",         # AI 1차 주도주 (vs 닷컴 CSCO) — Current_cycle 카드
    "MU",           # AI 2차 주도주 (vs 닷컴 QCOM) — Current_cycle 카드
    "000660.KS",    # SK하이닉스 — 한국 AI 메모리 주도주, MU와 같은 anchor (2024-06-11)
    "005930.KS",    # 삼성전자 — 야간 실시간 추정가 카드 (Binance perp 대비 전일 종가, 2026-08-21)
    "005380.KS",    # 현대차
    "069500.KS",    # KODEX 200 — 야간 실시간 추정가 카드 (코스피 지수 프록시)
    "ZN=F",         # 미 10년 국채선물 연속물 — US F&G Oscillator (10y-5y spread)
    "ZF=F",         # 미 5년 국채선물 연속물 — US F&G Oscillator
    # ── 2026-09-13 추가 ──
    "^KQ11",        # 코스닥 종합 — 코스닥 컬럼 지수/MDD (기존 kr_index_ohlc.json 은 one-shot 이라 정지)
    "QQQE",         # 나스닥100 동일비중 (vs QQQ 시총가중) — 시장폭 쏠림
    "SPY",          # S&P500
    "RSP",          # S&P500 동일비중 (vs SPY) — 시장폭 쏠림
    "DIA",          # 다우존스
    "IWM",          # 러셀2000 (소형주)
    "ANT",          # Anthropic (2026-11-19 나스닥 상장) — 야간 실시간 추정가 카드 미국 정규장 종가 기준 (2026-11-23)
]


def _log(msg):
    print(f"[{datetime.now().isoformat(timespec='seconds')}] {msg}", flush=True)


def fetch_symbol(sym, period="10y", max_retry=2):
    """yfinance Ticker.history 로 OHLC 시계열 fetch.

    Returns {candles, price, prev} or None.
    """
    try:
        import yfinance as yf
        import pandas as pd
    except ImportError:
        _log("ERROR: yfinance/pandas 필요. `pip install yfinance pandas --break-system-packages`")
        sys.exit(2)

    for attempt in range(1, max_retry + 1):
        try:
            t = yf.Ticker(sym)
            h = t.history(period=period, interval="1d", auto_adjust=False)
            if h is None or len(h) == 0:
                _log(f"  {sym}: empty history (attempt {attempt}/{max_retry})")
                if attempt < max_retry:
                    time.sleep(2)
                    continue
                return None
            candles = []
            for ts, row in h.iterrows():
                # NaN skip
                if pd.isna(row.get("Open")) or pd.isna(row.get("Close")):
                    continue
                # 2026-09-13: float64 repr(714.8800048828125)을 그대로 직렬화하던 것을 4자리로 반올림.
                # 표시 정밀도(2자리)보다 여유 있고, 파일 크기는 약 31% 감소 (심볼 증설분 상쇄).
                c = {
                    "time": ts.strftime("%Y-%m-%d"),
                    "open": round(float(row["Open"]), 4),
                    "high": round(float(row["High"]), 4),
                    "low":  round(float(row["Low"]), 4),
                    "close": round(float(row["Close"]), 4),
                }
                # volume (2026-07-29 추가) — 주봉 거래량 패널용. 없으면 필드 생략 (하위호환)
                v = row.get("Volume")
                if v is not None and not pd.isna(v):
                    c["volume"] = int(v)
                candles.append(c)
            if not candles:
                return None
            price = candles[-1]["close"]
            prev = candles[-2]["close"] if len(candles) >= 2 else price
            return {"candles": candles, "price": price, "prev": prev}
        except Exception as e:
            _log(f"  {sym}: {e} (attempt {attempt}/{max_retry})")
            if attempt < max_retry:
                time.sleep(3)
                continue
            return None


KRX_HOST = "https://data-dbg.krx.co.kr"
KRX_KOSPI_EP = "/svc/apis/idx/kospi_dd_trd"


def _krx_auth_key():
    key = os.environ.get("KRX_AUTH_KEY") or ""
    if not key:
        kf = os.path.join(THIS_DIR, ".krx_auth_key")
        if os.path.exists(kf):
            key = open(kf, encoding="utf-8").read().strip()
    return key


def _krx_kospi_candle(bas_dd, auth_key):
    """KRX 유가증권 지수 시세에서 코스피 OHLC 1일 추출. 실패/휴장 시 None."""
    import urllib.request
    url = f"{KRX_HOST}{KRX_KOSPI_EP}?basDd={bas_dd}"
    req = urllib.request.Request(url, headers={"AUTH_KEY": auth_key, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            j = json.loads(r.read().decode("utf-8"))
    except Exception as e:
        _log(f"  KRX kospi fill {bas_dd}: {e}")
        return None
    for row in j.get("OutBlock_1") or []:
        if (row.get("IDX_NM", "") or "").strip() == "코스피":
            try:
                c = {
                    "time": f"{bas_dd[:4]}-{bas_dd[4:6]}-{bas_dd[6:]}",
                    "open": float(str(row["OPNPRC_IDX"]).replace(",", "")),
                    "high": float(str(row["HGPRC_IDX"]).replace(",", "")),
                    "low":  float(str(row["LWPRC_IDX"]).replace(",", "")),
                    "close": float(str(row["CLSPRC_IDX"]).replace(",", "")),
                }
                try:
                    c["volume"] = int(float(str(row.get("ACC_TRDVOL", 0)).replace(",", "")))
                except Exception:
                    pass
                return c
            except Exception:
                return None
    return None


def _krx_kospi_gapfill(ks11_result, scan_days=60, max_fill=12):
    """^KS11 시계열 '내부' 결측 거래일을 KRX 로 보충 (2026-07-29 신설).

    배경: 기존 _krx_kospi_fill 은 마지막 캔들 이후(trailing)만 채운다.
    야후가 시계열 중간에 구멍을 내는 경우(2026-07-17/24/28 실측)는 잡지 못해
    주봉 집계·보조지표가 어긋난다. 최근 scan_days 캘린더일 범위의 평일 중
    캔들이 없는 날을 KRX 에 조회 — 공휴일이면 KRX 도 빈 응답이라 자연 skip.
    """
    from datetime import timedelta
    if not ks11_result or not ks11_result.get("candles"):
        return ks11_result
    auth_key = _krx_auth_key()
    if not auth_key:
        return ks11_result

    candles = ks11_result["candles"]
    have = {c["time"] for c in candles}
    last = datetime.strptime(candles[-1]["time"], "%Y-%m-%d").date()
    start = last - timedelta(days=scan_days)

    holes = []
    cur = start
    while cur < last:
        if cur.weekday() < 5 and cur.strftime("%Y-%m-%d") not in have:
            holes.append(cur)
        cur += timedelta(days=1)
    if not holes:
        return ks11_result

    _log(f"  ^KS11 내부 결측 {len(holes)}일 후보 — KRX 조회 (공휴일은 빈 응답)")
    added = 0
    for d in holes[:max_fill]:
        c = _krx_kospi_candle(d.strftime("%Y%m%d"), auth_key)
        if c:
            candles.append(c)
            added += 1
            _log(f"  gapfill: {c['time']} close={c['close']}")
    if added:
        candles.sort(key=lambda x: x["time"])
        ks11_result["price"] = candles[-1]["close"]
        ks11_result["prev"] = candles[-2]["close"] if len(candles) >= 2 else candles[-1]["close"]
        _log(f"  ✓ 내부 결측 {added}일 보충 완료")
    return ks11_result


def _krx_kospi_fill(ks11_result):
    """^KS11 캔들이 최신 한국 거래일보다 낡았으면 KRX 로 누락일 보충 (v2, 2026-07-24).

    야후 ^KS11 이 종종 1-2일 지연되는 문제 대응. 한국 장 마감 (15:30 KST) +
    KRX 일배치 후면 KRX 가 항상 더 빠름. 최대 7 캘린더일 보충.
    """
    from datetime import timedelta
    if not ks11_result or not ks11_result.get("candles"):
        return ks11_result
    auth_key = _krx_auth_key()
    if not auth_key:
        _log("  KRX kospi fill: AUTH_KEY 없음 — skip")
        return ks11_result

    now_kst = datetime.now(timezone.utc) + timedelta(hours=9)
    expected = now_kst.date()
    if now_kst.hour < 17:   # 장 마감 + KRX 배치 (16-17시) 전이면 전일까지만 기대
        expected -= timedelta(days=1)
    while expected.weekday() >= 5:
        expected -= timedelta(days=1)

    candles = ks11_result["candles"]
    last = datetime.strptime(candles[-1]["time"], "%Y-%m-%d").date()
    if last >= expected:
        return ks11_result

    _log(f"  ^KS11 stale ({last} < expected {expected}) — KRX 보충 시도")
    cur = last + timedelta(days=1)
    added = 0
    while cur <= expected and added < 7:
        if cur.weekday() < 5:
            c = _krx_kospi_candle(cur.strftime("%Y%m%d"), auth_key)
            if c:
                candles.append(c)
                added += 1
                _log(f"  KRX fill: {c['time']} close={c['close']}")
        cur += timedelta(days=1)
    if added:
        ks11_result["price"] = candles[-1]["close"]
        ks11_result["prev"] = candles[-2]["close"] if len(candles) >= 2 else candles[-1]["close"]
        _log(f"  ✓ KRX 보충 {added}일 완료 (^KS11 last={candles[-1]['time']})")
    return ks11_result


KR_CLOSE_PATH = os.path.join(THIS_DIR, "data", "kr_close_latest.json")
KIS_FILL_MAP = {"^KS11": "코스피", "^KQ11": "코스닥"}
KIS_PROOF_SYMS = ("069500.KS", "005930.KS")


def _kis_num(v):
    try:
        f = float(str(v).replace(",", ""))
        return f if f > 0 else None
    except Exception:
        return None


def _kis_close_fill(data):
    """^KS11/^KQ11 마지막 캔들이 KIS 종가 릴레이(kr_close_latest.json)보다 낡았으면 1일 보충 (2026-10-02).

    배경: 야후 ^KS11/^KQ11 은 자주 1일 지연되고, KRX OpenAPI 는 익영업일 아침에야
    공개되어 당일 저녁~새벽 런에서는 채워지지 않는다 (10/1 종가가 10/2 아침까지 누락).
    KIS 릴레이는 당일 밤 도착하므로 이를 보충원으로 사용. ^KQ11 은 기존 보충 경로가 없었음.
    안전장치: 릴레이 base_date 는 휴장일 미반영이므로, 같은 파일의 한국 개별종목
    (069500.KS / 005930.KS) 캔들에 그 날짜가 있을 때만(= 실제 거래일 확인) 보충.
    야후가 따라잡으면 다음 런(풀 재수집)에서 자연 대체된다.
    """
    if not os.path.exists(KR_CLOSE_PATH):
        _log("  KIS fill: kr_close_latest.json 없음 — skip")
        return
    try:
        with open(KR_CLOSE_PATH, encoding="utf-8") as f:
            kc = json.load(f)
    except Exception as e:
        _log(f"  KIS fill: kr_close_latest 읽기 실패 {e}")
        return
    bd = kc.get("base_date") or ""
    traded = False
    for s in KIS_PROOF_SYMS:
        cs = (data.get(s) or {}).get("candles") or []
        if any(c.get("time") == bd for c in cs[-5:]):
            traded = True
            break
    if not bd or not traded:
        _log(f"  KIS fill: base_date {bd} 거래일 확인 불가 — skip")
        return
    for sym, name in KIS_FILL_MAP.items():
        res = data.get(sym)
        row = (kc.get("indices") or {}).get(name) or {}
        close = _kis_num(row.get("close"))
        if not res or not res.get("candles") or close is None:
            continue
        candles = res["candles"]
        last = candles[-1]["time"]
        if last >= bd:
            continue
        o, h, l = _kis_num(row.get("open")), _kis_num(row.get("high")), _kis_num(row.get("low"))
        o = o or close
        c = {"time": bd, "open": o, "high": h or max(o, close), "low": l or min(o, close), "close": close}
        vol, pv = _kis_num(row.get("volume")), candles[-1].get("volume")
        if vol and pv and 0.2 <= vol / pv <= 5:
            c["volume"] = int(vol)
        candles.append(c)
        res["price"] = close
        res["prev"] = candles[-2]["close"]
        _log(f"  ✓ KIS fill: {sym} {bd} close={close} (야후 last={last})")


def _session_close_utc(sym, day):
    """해당 일봉이 확정되는 UTC 시각. 24시간 거래(환율·선물)는 None (보존 대상 아님)."""
    from datetime import timedelta
    if sym.endswith("=X") or sym.endswith("=F"):
        return None
    d = datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    if sym.endswith(".KS") or sym in ("^KS11", "^KQ11"):
        return d + timedelta(hours=6, minutes=40)    # 15:30 KST + 여유
    return d + timedelta(hours=21, minutes=10)       # 16:00 ET (겨울 21:00 UTC) + 여유


def _keep_confirmed_tail(data, prev_output):
    """직전 파일에 있던 확정 종가 봉이 새 수집분에서 사라졌으면 되살린다 (2026-12-31).

    배경: 야후가 KST 10~11시대에 ETF·개별종목의 마지막 거래일을 빼고 준다 (지수는 정상).
    12/30·12/31 이틀 연속, 아침 런이 받은 QQQ/SPY 등의 전일 봉을 이 시간대 런이 지웠다.
    안전장치: ① 직전 파일이 그 봉의 장 마감 이후에 만들어졌을 때만 (장중 값은 보존 안 함)
             ② 직전·신규의 마지막 공통일 종가가 1% 이내로 같을 때만 (액면분할 등 기준 변경 방지).
    야후가 다시 주면 새 값이 그대로 쓰인다.
    """
    prev_data = (prev_output or {}).get("data") or {}
    try:
        prev_at = datetime.strptime(prev_output["meta"]["updated"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except Exception:
        return []
    kept = []
    for sym, res in data.items():
        old = (prev_data.get(sym) or {}).get("candles") or []
        new = res.get("candles") or []
        if not old or not new:
            continue
        last = new[-1]["time"]
        tail = [c for c in old if c["time"] > last]
        base = next((c for c in reversed(old) if c["time"] == last), None)
        if not tail or not base or abs(base["close"] / new[-1]["close"] - 1) > 0.01:
            continue
        for c in tail:
            close_at = _session_close_utc(sym, c["time"])
            if close_at is None or prev_at < close_at:
                break
            new.append(c)
            kept.append(f"{sym} {c['time']}")
        res["price"] = new[-1]["close"]
        res["prev"] = new[-2]["close"] if len(new) >= 2 else new[-1]["close"]
    if kept:
        _log(f"  ✓ 야후 누락 봉 보존 {len(kept)}건: {kept}")
    return kept


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--period", default="10y", help="yfinance period (default 10y)")
    ap.add_argument("--symbols", default=None, help="콤마 구분, 특정 symbol 만 fetch")
    ap.add_argument("--dry-run", action="store_true", help="JSON 저장 안 함")
    args = ap.parse_args()

    symbols = args.symbols.split(",") if args.symbols else SYMBOLS
    _log(f"=== yahoo_dashboard_backfill ({len(symbols)} symbols, period={args.period}) ===")

    data = {}
    ok_count = 0
    fail_list = []
    for sym in symbols:
        _log(f"fetching {sym}...")
        result = fetch_symbol(sym, period=args.period)
        if result and sym == "^KS11":
            result = _krx_kospi_fill(result)      # trailing 지연 보충
            result = _krx_kospi_gapfill(result)   # 내부 결측일 보충 (2026-07-29)
        if result:
            data[sym] = result
            ok_count += 1
            _log(f"  OK: {len(result['candles'])} candles, price={result['price']:.2f}")
        else:
            fail_list.append(sym)
            _log(f"  FAIL")
        # Rate limit politeness
        time.sleep(0.5)

    try:
        with open(OUT_PATH, encoding="utf-8") as f:
            kept = _keep_confirmed_tail(data, json.load(f))   # 야후가 뺀 확정 봉 보존 (2026-12-31)
    except Exception as e:
        kept = []
        _log(f"  직전 파일 비교 생략: {e}")

    _kis_close_fill(data)   # ^KS11/^KQ11 당일 지연 보충 (KIS 릴레이, 2026-10-02)

    output = {
        "meta": {
            "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "symbols": symbols,
            "period": args.period,
            "ok": ok_count,
            "fail": fail_list,
            "kept": kept,
        },
        "data": data,
    }

    _log(f"=== summary: {ok_count}/{len(symbols)} symbols ok ===")
    if fail_list:
        _log(f"  FAIL: {fail_list}")

    if args.dry_run:
        _log(f"[dry-run] skipping write to {OUT_PATH}")
        return

    # Atomic write
    tmp = OUT_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, OUT_PATH)
    size_kb = os.path.getsize(OUT_PATH) / 1024
    _log(f"wrote {OUT_PATH} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
