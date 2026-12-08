#!/bin/bash
# Isolate decode cost: 1+1 Draft (2 steps) makes sampling cheap, so the
# difference between the two runs is essentially the decoder.
set -u
WF=/home/hunter/Documents/Codex/2026-12-04/hi/work/pi-h3/ComfyUI/custom_nodes/ComfyUI-DWD-UltraFrame/example_workflows/05_DWD_UltraFrame_RTX3090_24GB_Starter.json
log() { echo "[$(date +%H:%M:%S)] $*"; }

log "=== RUN A4: 1+1 Draft + DWD decode (decode floor) ==="
python3 /home/hunter/run-dwd.py "$WF" --label draft_dwd \
  --set "8:mode=1+1 Draft (2 steps — Ultra-Fast)" \
  --set "13:noise_seed=3001" --set "17:noise_seed=3002" \
  --set "23:filename_prefix=dwd_ultraframe/draft_a" 2>&1 | grep -E 'wall_s|peak_mib|status|label'

log "=== RUN B4: 1+1 Draft latents + 5B VAE decode ==="
python3 /home/hunter/run-dwd.py "$WF" --label draft_vae \
  --set "8:mode=1+1 Draft (2 steps — Ultra-Fast)" \
  --set "13:noise_seed=3001" --set "17:noise_seed=3002" \
  --set "23:filename_prefix=dwd_ultraframe/draft_b" \
  --vae-decode-from 20 2>&1 | grep -E 'wall_s|peak_mib|status|label'

log "done"
