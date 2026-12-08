#!/bin/bash
# Re-measure the 2+1 pair warm, cache-busted, to see whether yesterday's
# +89 s VAE penalty reproduces or was a cold-load artifact.
set -u
WF=/home/hunter/Documents/Codex/2026-12-04/hi/work/pi-h3/ComfyUI/custom_nodes/ComfyUI-DWD-UltraFrame/example_workflows/05_DWD_UltraFrame_RTX3090_24GB_Starter.json
log() { echo "[$(date +%H:%M:%S)] $*"; }

log "=== RUN A5 (warm): 2+1 Fast + DWD decode ==="
python3 /home/hunter/run-dwd.py "$WF" --label twone_dwd_warm \
  --set "8:mode=2+1 Fast (3 steps — Recommended)" \
  --set "13:noise_seed=4001" --set "17:noise_seed=4002" \
  --set "23:filename_prefix=dwd_ultraframe/twone_a" 2>&1 | grep -E 'wall_s|peak_mib|status|label'

log "=== RUN B5 (warm): 2+1 Fast latents + 5B VAE decode ==="
python3 /home/hunter/run-dwd.py "$WF" --label twone_vae_warm \
  --set "8:mode=2+1 Fast (3 steps — Recommended)" \
  --set "13:noise_seed=4001" --set "17:noise_seed=4002" \
  --set "23:filename_prefix=dwd_ultraframe/twone_b" \
  --vae-decode-from 20 2>&1 | grep -E 'wall_s|peak_mib|status|label'

log "done"
