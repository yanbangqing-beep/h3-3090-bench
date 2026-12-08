#!/bin/bash
# Wait for ComfyUI to be idle, then run the 3+1 Cinema fidelity test:
#   A: 3+1 Cinema, DWD zero-VAE decode
#   B: 3+1 Cinema latents, 5B VAE (fp16) decode  -> PSNR/Laplacian reference
set -u
WF=/home/hunter/Documents/Codex/2026-12-04/hi/work/pi-h3/ComfyUI/custom_nodes/ComfyUI-DWD-UltraFrame/example_workflows/05_DWD_UltraFrame_RTX3090_24GB_Starter.json
MODE="3+1 Cinema (4 steps — Max Quality)"
log() { echo "[$(date +%H:%M:%S)] $*"; }

idle() {
  python3 - <<'EOF'
import json, urllib.request
try:
    q = json.load(urllib.request.urlopen("http://127.0.0.1:8188/queue", timeout=10))
    print("running", len(q.get("queue_running", [])), "pending", len(q.get("queue_pending", [])))
except Exception as e:
    print("queue-error", e)
EOF
}

log "waiting for idle queue"
while true; do
  st=$(idle)
  log "queue: $st"
  case "$st" in
    "running 0 pending 0") break ;;
  esac
  sleep 60
done
log "idle confirmed, settling 15s"
sleep 15

log "=== RUN A: 3+1 Cinema + DWD decode ==="
python3 /home/hunter/run-dwd.py "$WF" --label threepone_dwd \
  --set "8:mode=$MODE" \
  --set "23:filename_prefix=dwd_ultraframe/threepone_a" 2>&1

log "=== RUN B: 3+1 Cinema latents + 5B VAE decode ==="
python3 /home/hunter/run-dwd.py "$WF" --label threepone_vae \
  --set "8:mode=$MODE" \
  --set "23:filename_prefix=dwd_ultraframe/threepone_vae" \
  --vae-decode-from 20 2>&1

log "done"
