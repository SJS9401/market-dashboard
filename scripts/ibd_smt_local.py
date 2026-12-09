#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IBD Stock Market Today — 로컬 PC 실행 래퍼 (2026-10-09 신설)
----------------------------------------------------------
GitHub 서버(클라우드 IP)는 YouTube 가 봇으로 차단한다(2026-10-09 프로브 2회 확인).
그래서 BT PC 의 작업 스케줄러가 KST 화~토 06:40 에 이 파일을 실행한다.

  1) 로컬 리포 git pull (최신 스크립트 반영)
  2) scripts/ibd_smt_relay.py 실행 — 5분 간격 재시도, 마지막 확인 08:45 KST (2026-11-05 BT 지시, 계절 무관)
     (2026-10-10 BT 지시: 15분 → 07:20까지 연장. 10/9 방송(65분)은 06:15 종료 후
      35분이 지나도 자동자막이 안 나와 06:55 마감에 걸렸다. 데일리가 IBD를 맨 마지막에 읽는다)
  3) data/ibd_smt_*.json 변경분만 commit → push (토큰은 Scheduled/.github_token)
  4) 로그: Scheduled/deploy_logs/ibd_smt_YYYYMMDD.log

(2026-10-16 BT 지시: 07:20 → 08:00. 10/15 회차는 06:48 업로드. 서머타임이 끝나면 방송이 1시간
늦어져 자막이 07:40~07:55 예상 → 그 기간은 08:15로 자동 전환(10-17 BT: 08:30 → 08:15, 사후 채우기 08:20보다 앞서 끝나게). 데일리가 못 읽은 날은 08:20 클라우드
예약 작업 「ibd-backfill-cloud」가 아카이브 ⑤-3을 채운다)

데일리 프리뷰(07:01 시작)는 수집 묶음이 끝난 뒤 맨 마지막(07:18~07:22 전후)에
GitHub Pages 의 data/ibd_smt_latest.json 을 읽는다. 07:20까지 못 받으면 데일리에는 「IBD 자막 미수신」, 08:20 사후 채우기가 보완한다.
※ 작업 스케줄러 「IBD-SMT-Relay」의 실행 시간 제한은 3시간이어야 한다(06:40 시작 → 08:45 마감 + 여유. 2시간이면 08:40에 강제 종료).
"""
import os, subprocess, sys, datetime, time, glob, json, shutil

# 2026-12-07 E드라이브 이전 대비 — 이 파일이 들어 있는 저장소를 그대로 쓴다(C·E 어디에 있어도 동작)
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHED = r"C:\Users\ruzby\Documents\Claude\Scheduled"
TOKEN_FILE = os.path.join(SCHED, ".github_token")
LOG_DIR = os.path.join(SCHED, "deploy_logs")
REMOTE = "github.com/SJS9401/market-dashboard.git"

DEADLINE_DST = (8, 47)   # 2026-11-05 BT 지시: 계절 무관 08:45 전후 마지막 확인 (5분 간격 오차 흡수)
DEADLINE_STD = (8, 47)   # 서머타임 해제 기간도 동일 08:45 (11/4분 자막이 08:11까지 안 나와 놓침 → 연장)

def us_dst(d):
    """미국 서머타임 여부 — 3월 둘째 일요일 ~ 11월 첫 일요일 (tz 데이터 없이 계산)"""
    mar = datetime.date(d.year, 3, 8)
    nov = datetime.date(d.year, 11, 1)
    start = mar + datetime.timedelta((6 - mar.weekday()) % 7)
    end = nov + datetime.timedelta((6 - nov.weekday()) % 7)
    return start < d <= end

os.makedirs(LOG_DIR, exist_ok=True)
LOG = os.path.join(LOG_DIR, f"ibd_smt_{datetime.datetime.now():%Y%m%d}.log")


def log(msg):
    line = f"[{datetime.datetime.now():%H:%M:%S}] {msg}"
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def run(cmd, env=None, secret=None, timeout=None):
    shown = " ".join(cmd)
    if secret:
        shown = shown.replace(secret, "***")
    r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=env, timeout=timeout)
    out = (r.stdout + r.stderr).strip()
    if secret:
        out = out.replace(secret, "***")
    log(f"$ {shown} -> rc={r.returncode}")
    # 2026-11-05: yt-dlp 의 JS 런타임 경고가 수십 줄 반복돼 마지막 3000자를 다 차지하고
    # 정작 시도별 진행 기록(회차 없음/자막 없음/GIVE UP)이 잘려 나갔다 → 경고 줄은 개수만 남긴다
    lines = out.splitlines()
    noise = [l for l in lines if "JavaScript runtime" in l or "JS runtime" in l]
    keep = [l for l in lines if l not in noise]
    if noise:
        log(f"(yt-dlp JS 런타임 경고 {len(noise)}줄 생략)")
    if keep:
        log("\n".join(keep)[-6000:])
    return r.returncode

def sync_latest():
    """2026-12-10: 배포의 보호 파일 복원이 relay 저장 직후 latest 를 GitHub(직전 회차)로 되돌린 사례 →
    커밋 직전에 latest 가 가장 최근 날짜 파일보다 뒤처져 있으면 다시 맞춘다."""
    data = os.path.join(REPO, "data")
    dated = sorted(glob.glob(os.path.join(data, "ibd_smt_20??-??-??.json")))
    latest = os.path.join(data, "ibd_smt_latest.json")
    if not dated:
        return
    try:
        cur = json.load(open(latest, encoding="utf-8")).get("base_date", "") if os.path.exists(latest) else ""
        new = json.load(open(dated[-1], encoding="utf-8")).get("base_date", "")
    except Exception as e:
        log(f"[WARN] latest 점검 실패: {type(e).__name__}"); return
    if new and cur < new:
        shutil.copyfile(dated[-1], latest)
        log(f"[FIX] latest {cur or '없음'} → {new} 로 재동기화 (다른 작업이 되돌린 것으로 추정)")


def main():
    log("===== start =====")
    if not os.path.isdir(os.path.join(REPO, ".git")):
        log("[ERROR] local repo not found"); return 1
    if run(["git", "pull", "--rebase", "--autostash"], timeout=120) != 0:
        # 2026-12-10: PC 늦게 켜진 날 놓친 작업이 동시에 돌아 배포와 ref 잠금 충돌 → 잠시 뒤 1회 재시도
        time.sleep(30)
        run(["git", "pull", "--rebase", "--autostash"], timeout=120)

    now = datetime.datetime.now()   # PC 시계 = KST
    DEADLINE = DEADLINE_DST if us_dst(now.date()) else DEADLINE_STD
    dl = now.replace(hour=DEADLINE[0], minute=DEADLINE[1], second=0, microsecond=0)
    wait_min = max(1, int((dl - now).total_seconds() // 60))   # 마감이 지났으면 1회만 확인
    log(f"마감 {DEADLINE[0]:02d}:{DEADLINE[1]:02d} KST — 최대 {wait_min}분 재시도")
    env = dict(os.environ, PYTHONIOENCODING="utf-8", MAX_WAIT_MIN=str(wait_min), PROBE="0")
    run([sys.executable, os.path.join("scripts", "ibd_smt_relay.py")], env=env, timeout=(wait_min + 10) * 60)

    # ibd 파일만 커밋한다 — 다른 작업(대시보드 배포 등) 파일은 건드리지 않는다
    subprocess.run(["git", "reset", "-q"], cwd=REPO)
    sync_latest()
    run(["git", "add", "--", "data/ibd_smt_*.json"])
    staged = subprocess.run(["git", "diff", "--cached", "--name-only"], cwd=REPO,
                            capture_output=True, text=True).stdout.split()
    if not staged:
        log("no ibd changes — skip push"); return 0
    run(["git", "-c", "user.name=ibd-smt-local", "-c", "user.email=actions@users.noreply.github.com",
         "commit", "-m", "ibd_smt local [skip ci]"])

    try:
        token = open(TOKEN_FILE, encoding="utf-8").read().strip()
    except Exception:
        log("[ERROR] token file missing"); return 1
    url = f"https://x-access-token:{token}@{REMOTE}"
    for i in range(1, 6):
        if run(["git", "push", url, "HEAD:main"], secret=token, timeout=120) == 0:
            log(f"pushed (attempt {i})"); return 0
        # 2026-12-09 token fix: pull without token (public repo) so the token never lands in .git\logs
        run(["git", "pull", "--rebase", "--autostash", f"https://{REMOTE}", "main"], timeout=120)
    log("[ERROR] push failed 5x"); return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        log(f"[FATAL] {type(e).__name__}: {e}")
        sys.exit(1)
