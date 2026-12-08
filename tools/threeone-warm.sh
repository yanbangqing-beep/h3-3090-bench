#!/bin/bash
# Warm rerun of the 3+1 pair (models already resident) to separate load time
# from decode time, then check run-to-run determinism.
set -u
WF=/home/hunter/Documents/Codex/2026-12-04/hi/work/pi-h3/ComfyUI/custom_nodes/ComfyUI-DWD-UltraFrame/example_workflows/05_DWD_UltraFrame_RTX3090_24GB_Starter.json
MODE="3+1 Cinema (4 steps — Max Quality)"
log() { echo "[$(date +%H:%M:%S)] $*"; }

log "=== RUN A2 (warm): 3+1 Cinema + DWD decode ==="
python3 /home/hunter/run-dwd.py "$WF" --label threepone_dwd_warm \
  --set "8:mode=$MODE" \
  --set "23:filename_prefix=dwd_ultraframe/threepone_a2" 2>&1 | grep -E 'wall_s|peak_mib|status|label'

log "=== RUN B2 (warm): 3+1 Cinema latents + 5B VAE decode ==="
python3 /home/hunter/run-dwd.py "$WF" --label threepone_vae_warm \
  --set "8:mode=$MODE" \
  --set "23:filename_prefix=dwd_ultraframe/threepone_vae2" \
  --vae-decode-from 20 2>&1 | grep -E 'wall_s|peak_mib|status|label'

log "done"
