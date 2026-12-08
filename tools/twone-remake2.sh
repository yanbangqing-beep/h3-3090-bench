#!/bin/bash
# Repeat the 2+1 pair a second time (fresh seeds) so the timing claim rests on
# two observations per decoder, not one run each.
set -u
WF=/home/hunter/Documents/Codex/2026-12-04/hi/work/pi-h3/ComfyUI/custom_nodes/ComfyUI-DWD-UltraFrame/example_workflows/05_DWD_UltraFrame_RTX3090_24GB_Starter.json
log() { echo "[$(date +%H:%M:%S)] $*"; }

log "=== RUN A6: 2+1 Fast + DWD decode, seeds 5001/5002 ==="
python3 /home/hunter/run-dwd.py "$WF" --label twone_dwd_b \
  --set "8:mode=2+1 Fast (3 steps — Recommended)" \
  --set "13:noise_seed=5001" --set "17:noise_seed=5002" \
  --set "23:filename_prefix=dwd_ultraframe/twone_a6" 2>&1 | grep -E 'wall_s|peak_mib|status|label'

log "=== RUN B6: 2+1 Fast latents + 5B VAE, seeds 5001/5002 ==="
python3 /home/hunter/run-dwd.py "$WF" --label twone_vae_b \
  --set "8:mode=2+1 Fast (3 steps — Recommended)" \
  --set "13:noise_seed=5001" --set "17:noise_seed=5002" \
  --set "23:filename_prefix=dwd_ultraframe/twone_b6" \
  --vae-decode-from 20 2>&1 | grep -E 'wall_s|peak_mib|status|label'

log "done"
