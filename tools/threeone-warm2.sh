#!/bin/bash
# Warm, cache-busted timing pair: seeds changed so ComfyUI cannot serve cached
# latents. Both runs are warm (models resident after the previous pair).
#   A3: 4 steps + DWD zero-VAE decode
#   B3: 4 steps + 5B VAE decode      -> delta = decode cost difference
set -u
WF=/home/hunter/Documents/Codex/2026-12-04/hi/work/pi-h3/ComfyUI/custom_nodes/ComfyUI-DWD-UltraFrame/example_workflows/05_DWD_UltraFrame_RTX3090_24GB_Starter.json
MODE="3+1 Cinema (4 steps — Max Quality)"
log() { echo "[$(date +%H:%M:%S)] $*"; }

log "=== RUN A3 (warm, seed 2001/2002): 3+1 Cinema + DWD decode ==="
python3 /home/hunter/run-dwd.py "$WF" --label threepone_dwd_warm2 \
  --set "8:mode=$MODE" \
  --set "13:noise_seed=2001" --set "17:noise_seed=2002" \
  --set "23:filename_prefix=dwd_ultraframe/threepone_a3" 2>&1 | grep -E 'wall_s|peak_mib|status|label'

log "=== RUN B3 (warm, seed 2001/2002): 3+1 Cinema latents + 5B VAE decode ==="
python3 /home/hunter/run-dwd.py "$WF" --label threepone_vae_warm2 \
  --set "8:mode=$MODE" \
  --set "13:noise_seed=2001" --set "17:noise_seed=2002" \
  --set "23:filename_prefix=dwd_ultraframe/threepone_vae3" \
  --vae-decode-from 20 2>&1 | grep -E 'wall_s|peak_mib|status|label'

log "done"
