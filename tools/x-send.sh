#!/bin/sh
# 发一条排队好的推文：tools/x-send.sh notes/x-queue/01-0905.json
set -e
f="$1"
[ -f "$f" ] || { echo "no such queue file: $f"; exit 1; }
cp "$f" /tmp/x-post.json
~/.local/bin/ego-browser nodejs < "$(dirname "$0")/x-post.js" 2>&1 |
  grep -E "^weight|^matches|^button|POSTED|already posted|abort|DRY RUN" | tail -5
