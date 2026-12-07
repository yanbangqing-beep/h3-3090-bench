# MiniMax H3 on a single RTX 3090 (24 GB)

Measured wall-clock times and VRAM peaks for MiniMax H3 video generation with the
pi-H3 1.5 step-distilled adapters, run in ComfyUI on one RTX 3090.

Everything here was produced on the same machine with the same prompt and seed.

**Two timings, not one.** "Restart ComfyUI" does not clear the OS file cache, so the same
run costs very different wall-clock time depending on whether the weights are already in
memory:

- **warm / resident** — weights already in VRAM or page cache: 18.0 s for 544x960, 5 s
- **cold start** — first run after a restart with the disks not cached: 36.0 s

Every table below reports the **run time as measured**, and where it matters the text
says which. If you compare against a number from a fresh machine, expect the cold-start
figure. See *The cache trap* below for the other way timings lie.

## Hardware

| | |
|---|---|
| GPU | RTX 3090, 24 GB |
| RAM | 32 GB DDR4 |
| Driver / stack | CUDA 12.x, ComfyUI 0.46, PyTorch 2.x |
| Sampling | `nvidia-smi` polled at 1 Hz for VRAM / power / temp |

## Models

| Role | File |
|---|---|
| Text/vision encoder | `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` |
| Video UNet (fl2va) | `minimax_h3_fl2va_pruned_int8_convrot.safetensors` |
| Video UNet (ref2va) | `minimax_h3_ref2va_pruned_int8_convrot.safetensors` |
| Step adapter (2 / 4 step) | `pi_h3_1_5_{2,4}step_dwd_adapter_int8_convrot.safetensors` |
| Video VAE | `minimax_h3_video_vae_int8_convrot.safetensors` |
| Audio VAE | `minimax_h3_audio_vae_fp32.safetensors` |
| Sparse attention | `MiniMaxH3SparkAttentionSM86`, `topk_ratio=0.2`, `topk_blocks=228`, `min_tokens=12288`, video side only |

`dense` = no sparse attention. `spark` = the sparse attention node above.

## Results

### 544×960, 124 frames (5 s), seed 42

| Family | Steps | Attention | Time | VRAM peak |
|---|---|---|---|---|
| fl2va | 2 | dense | 48.0 s | 23.31 GB |
| fl2va | 2 | spark | **18.0 s** (warm) | 23.33 GB |
| fl2va | 4 | dense | 66.0 s | 23.29 GB |
| fl2va | 4 | spark | **30.0 s** | 23.33 GB |
| ref2va | 4 | dense | 64.0 s | 23.47 GB |
| ref2va | 4 | spark | 36.0 s | 23.37 GB |
| ref2va | 8 | dense | 132.1 s | 23.35 GB |
| ref2va | 8 | spark | 62.0 s | 23.37 GB |

Sparse attention is worth **2.1×** at 8 steps and 1.7–2.7× at 2–4 steps. It saves time,
not memory: VRAM is flat at ~23 GB either way.

Timings in this table are the flat **warm** case (weights resident). Add about 18 s the
first time you run after a restart; the ratio between the rows does not change.

### Resolution trade-off (ref2va, 8 steps, dense, 124 frames)

| Resolution | Time | VRAM peak |
|---|---|---|
| 480×832 | 92.1 s | 23.44 GB |
| 544×960 | 132.1 s | 23.35 GB |
| 720×1280 | 313.0 s | 23.30 GB |

### Longer clips (fl2va, spark)

| Length | Frames | 2 steps | 4 steps | 4-step cost |
|---|---|---|---|---|
| 5 s | 124 | 18.0 s (warm) | 30.0 s (warm) | 1.67× |
| 10 s | 243 | 54.9 s | 94.1 s | 1.71× |
| 15 s | 362 | 94.1 s | 136.1 s | **1.45×** |

Longer clips amortise the extra steps: going 10 s → 15 s adds 42 s of render but
5 s of footage. Rendering long and cutting beats assembling many 5 s clips.

### 768p (768×1344, 124 frames, fl2va, spark)

| Steps | Time | VRAM peak |
|---|---|---|
| 2 | **58.0 s** | 23.19 GB |
| 4 | **70.0 s** | 22.63 GB |

A single 3090 does 768p 5 s in 58 s — **not** in "under 40 s". Claims in that range are
usually a shorter clip, a smaller resolution, or a warm cache.

### What happens on 16 GB

ComfyUI started with `--reserve-vram 8` (8 GB held back, ~16 GB usable), same graph,
cold cache:

| Setting | Time | VRAM peak |
|---|---|---|
| 544x960, 2-step + sparse, 24 GB, first run after restart | 36.0 s | 23.33 GB |
| 544x960, 2-step + sparse, 24 GB, weights already resident | **18.0 s** | 23.20 GB |
| 544x960, 2-step + sparse, ~16 GB, first run after restart | **38.0 s** | 17.42 GB |

It runs, and the cost is small: **about 1.06x** against the same cold-start baseline —
GPU utilisation drops to 54% while weights stream from system RAM, but the wall clock
barely moves. This is a software cap, not a real 16 GB card, so treat it as a lower
bound on what 16 GB allows.

### Residency (can an LLM live next to H3?)

Measured with models loaded and the card idle for 20 s after a render:

- **15.4 GB resident**, 25 W idle → 8.6 GB still free, enough for an 8B Q4 LLM
- **23.2 GB peak during a render** → ~0.8 GB left

So on 24 GB the two models are **time-shared, not co-resident**: the LLM must be swapped
out before a shot starts. A 32 GB 5090 is what makes true co-residency possible — the
difference between the cards is headroom, not speed.

## The cache trap

ComfyUI reuses node results when the graph and inputs are byte-identical. A re-run then
finishes in seconds and the number is meaningless — one of our own rows recorded
**8.0 s for a 15 s clip** that way, with VRAM at 13.7 GB, i.e. nothing was actually rendered.
Interrupted jobs poison the next measurement too.

Rules learned the hard way:

1. Restart ComfyUI between runs (`systemctl --user restart pi-h3-comfyui`) and let
   `/system_stats` answer before submitting.
2. Change the seed or the output prefix when re-running the same graph.
3. Treat any result that is faster than a shorter clip at the same settings as suspect.

`16-fl2va-4step-spark-15s` in `results.jsonl` is kept as `ok=false`-adjacent evidence:
its label says 4 steps but the run used 2, and the timing was a cache hit. Use
`18-fl2va-4step-spark-15s` instead.

## Other limits worth knowing

- **The 8-step adapter does not exist for fl2va.** `17-fl2va-8step-dense-10s-firstframe`
  fails with `value_not_in_list: pi_h3_1_5_8step_dwd_adapter_int8_convrot.safetensors`.
  Only ref2va has an 8-step adapter in this setup.
- **Video-reference generation caps output at 258 048 pixels** (448×576). Attempting
  544×960 is rejected: `Maximum pixel area for a video reference is 258048`. The
  keyframe/text path has no such cap and reaches 544×960 with audio.
- Text encoder + UNet + two VAEs on 24 GB leaves no room for a second model while
  rendering.

## Files

- `results.jsonl` — every run, one JSON object per line, fields explained above
- `workflow-544x960-124f-2step-spark.json` — the exact ComfyUI graph, importable
- `post-length-cost.png` / `post-length-cost-en.png`, `post-coresidency.png` — summary cards

## Reproducing

Load the workflow JSON, check the model filenames against your install, restart ComfyUI,
then submit once. Times are wall-clock from submit to the last frame written, including
model load; a warm run is much faster and not comparable.

Measured 2026-12-07. Hardware and numbers only — no cherry-picking of seeds; seed 42 throughout.

## Notes

- [claims-and-evidence.md](notes/claims-and-evidence.md) — every number quoted here and on X, mapped to the run label it came from. Rows marked *author* are someone else's measurement, not ours.
- [helio-h3-ultra.md](notes/helio-h3-ultra.md) — the Helio sub-3-bit H3 release, its real VRAM caps, and the 7.80 GB emulation trick.
