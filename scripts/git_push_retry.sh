#!/usr/bin/env bash
# 자동 갱신 워크플로 공용 push (2026-12-31)
# 여러 작업이 같은 순간에 커밋하면 push 가 거절된다. 최신을 받아 다시 올리기를 최대 8회 반복.
# 충돌이 나면: 이번 커밋이 data/ 파일만 건드린 경우에 한해 방금 만든 데이터를 채택한다.
#   (화면 HTML 이 섞인 커밋은 사람이 고친 내용을 덮을 수 있으므로 자동 해결하지 않고 실패시킨다)
set -u
BR="${1:-main}"
N=8
for i in $(seq 1 $N); do
  if git push origin "HEAD:$BR"; then echo "pushed (attempt $i)"; exit 0; fi
  [ "$i" = "$N" ] && break
  echo "push rejected - rebase & retry ($i/$N)"
  sleep $((i * 2 + RANDOM % 4))
  git fetch origin "$BR" || continue
  if ! git rebase --autostash FETCH_HEAD; then
    git rebase --abort || true
    if git diff --name-only FETCH_HEAD...HEAD | grep -qv '^data/'; then
      echo "::error::data/ 밖의 파일이 충돌 - 자동 해결하지 않음"; exit 1
    fi
    # 줄 단위로 섞이면 JSON 이 깨질 수 있어 파일을 통째로 채택한다
    MINE=$(git rev-parse HEAD)
    FILES=$(git diff --name-only --diff-filter=d FETCH_HEAD...HEAD)
    git reset -q --hard FETCH_HEAD
    git checkout -q "$MINE" -- $FILES
    if git diff --cached --quiet; then echo "원격과 동일 - 올릴 것 없음"; exit 0; fi
    git commit -q -C "$MINE"
  fi
done
echo "::error::push ${N}회 실패"; exit 1
