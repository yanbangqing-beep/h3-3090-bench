#!/bin/sh
# 发一条排队好的推文：tools/x-send.sh notes/x-queue/01-0905.json
# 全量日志写 notes/x-queue/last-send.log，失败也要看得到。
set -e
f="$1"
[ -f "$f" ] || { echo "no such queue file: $f"; exit 1; }
cp "$f" /tmp/x-post.json
LOG="$(dirname "$0")/../notes/x-queue/last-send.log"
~/.local/bin/ego-browser nodejs < "$(dirname "$0")/x-post.js" > "$LOG" 2>&1 || true
grep -E "^weight|^matches|^button|POSTED|already posted|abort|DRY RUN|Error" "$LOG" | tail -6 || true
if ! grep -qE "POSTED|already posted|DRY RUN" "$LOG"; then
  echo "SEND FAILED — tail of $LOG:"; tail -5 "$LOG"; exit 1
fi
