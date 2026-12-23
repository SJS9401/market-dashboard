# -*- coding: utf-8 -*-
"""us_relay_dispatch.py — PC 작업 스케줄러가 화~토 06:15 KST에 「US Close Relay (KIS)」 워크플로를 직접 실행시킨다.
2026-12-08 BT 승인. GitHub 예약 실행(cron)이 7~10시간 이상 밀려 12/4분이 다음 날 07:25에야 들어오고
12/7분은 9개 예약이 10시간 넘게 한 번도 실행되지 않아 12/8 데일리가 미국장 데이터 없이 나갔다. kr_relay_dispatch.py와 같은 방식.
GitHub 예약 실행은 PC가 꺼진 날을 위한 예비로 그대로 둔다.
토큰은 Scheduled/.github_token(로컬 push 작업과 같은 파일)을 읽고, 화면·로그에 절대 남기지 않는다."""
import os, sys, json, datetime, urllib.request, urllib.error

SCHED = r"C:\Users\ruzby\Documents\Claude\Scheduled"
TOKEN_FILE = os.path.join(SCHED, ".github_token")
LOG_DIR = os.path.join(SCHED, "deploy_logs")
URL = "https://api.github.com/repos/SJS9401/market-dashboard/actions/workflows/us-close-relay.yml/dispatches"

os.makedirs(LOG_DIR, exist_ok=True)
LOG = os.path.join(LOG_DIR, f"us_relay_dispatch_{datetime.datetime.now():%Y%m%d}.log")

def log(msg):
    line = f"[{datetime.datetime.now():%Y-%m-%d %H:%M:%S}] {msg}"
    print(line)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def main():
    # 한국 시간 화~토 아침 = 미국 월~금 세션 직후. 일·월 아침은 새 미국 세션이 없다
    if datetime.datetime.now().weekday() in (0, 6) and os.environ.get("FORCE_DISPATCH", "0") != "1":
        log("일·월요일 아침 — 새 미국 세션 없음, 실행 요청 생략"); return 0
    try:
        token = open(TOKEN_FILE, encoding="utf-8").read().strip()
    except Exception:
        log("[ERROR] 토큰 파일 없음"); return 1
    req = urllib.request.Request(URL, data=json.dumps({"ref": "main"}).encode(), method="POST", headers={
        "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "us-relay-dispatch"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            log(f"[OK] US Close Relay 실행 요청 완료 (HTTP {r.status})"); return 0
    except urllib.error.HTTPError as e:
        hint = {401: "토큰 만료·무효", 403: "토큰에 Actions 쓰기 권한 없음", 404: "토큰에 이 저장소 Actions 권한 없음(또는 워크플로 이름 변경)"}.get(e.code, "")
        log(f"[ERROR] 실행 요청 실패 HTTP {e.code} {hint}"); return 1
    except Exception as e:
        log(f"[ERROR] 실행 요청 실패: {type(e).__name__}"); return 1

if __name__ == "__main__":
    sys.exit(main())
