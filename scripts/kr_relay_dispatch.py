# -*- coding: utf-8 -*-
"""kr_relay_dispatch.py — PC 작업 스케줄러가 평일 16:15 KST에 「KR Close Relay (KIS)」 워크플로를 직접 실행시킨다.
2026-12-03 BT 승인. GitHub 예약 실행(cron)이 10~17시간씩 밀려 KIS 일자가 넘어간 뒤 돌거나(값 0),
다음 날 장중에 깨서 건너뛰는 일(12/1·12/2분 미생성)이 생겨, PC에서 바로 실행 요청을 보낸다.
GitHub 예약 실행은 PC가 꺼진 날을 위한 예비로 그대로 둔다.
토큰은 Scheduled/.github_token(로컬 push 작업과 같은 파일)을 읽고, 화면·로그에 절대 남기지 않는다."""
import os, sys, json, datetime, urllib.request, urllib.error

SCHED = r"C:\Users\ruzby\Documents\Claude\Scheduled"
TOKEN_FILE = os.path.join(SCHED, ".github_token")
LOG_DIR = os.path.join(SCHED, "deploy_logs")
URL = "https://api.github.com/repos/SJS9401/market-dashboard/actions/workflows/kr-close-relay.yml/dispatches"

os.makedirs(LOG_DIR, exist_ok=True)
LOG = os.path.join(LOG_DIR, f"kr_relay_dispatch_{datetime.datetime.now():%Y%m%d}.log")

def log(msg):
    line = f"[{datetime.datetime.now():%Y-%m-%d %H:%M:%S}] {msg}"
    print(line)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def main():
    if datetime.datetime.now().weekday() >= 5:
        log("주말 — 실행 요청 생략"); return 0
    try:
        token = open(TOKEN_FILE, encoding="utf-8").read().strip()
    except Exception:
        log("[ERROR] 토큰 파일 없음"); return 1
    req = urllib.request.Request(URL, data=json.dumps({"ref": "main"}).encode(), method="POST", headers={
        "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "kr-relay-dispatch"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            log(f"[OK] KR Close Relay 실행 요청 완료 (HTTP {r.status})"); return 0
    except urllib.error.HTTPError as e:
        hint = {401: "토큰 만료·무효", 403: "토큰에 Actions 쓰기 권한 없음", 404: "토큰에 이 저장소 Actions 권한 없음(또는 워크플로 이름 변경)"}.get(e.code, "")
        log(f"[ERROR] 실행 요청 실패 HTTP {e.code} {hint}"); return 1
    except Exception as e:
        log(f"[ERROR] 실행 요청 실패: {type(e).__name__}"); return 1

if __name__ == "__main__":
    sys.exit(main())
