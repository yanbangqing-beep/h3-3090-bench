# Claims and evidence

Every number the account quotes, with the run it came from. If a row says *author*, we did not measure it.

| Claim | Number | Source | Date |
|---|---|---|---|
| 3090, 544×960, 5.17 s (124f), 2-step FL2VA + sparse, weights resident | **18.0 s** | `24-fl2va-2step-spark-5s-warm-seed43` | 2026-12-07 |
| same, cold start (weights not yet in page cache) | **36.0 s** | `23-fl2va-2step-spark-5s-coldctl` | 2026-12-07 |
| same, capped to 16 GB via `--reserve-vram 8` | **38.0 s**, peak **17.42 GB** | `21-fl2va-2step-spark-16g-emul` | 2026-12-07 |
| 768×1344, 5 s, 2-step / 4-step | **58.0 / 70.0 s** | `10-…-720x1280` family | 2026-11 |
| 768×1344, 15.08 s (362f) | **94.1 s** | `15s-362f` run | 2026-11 |
| `--vram-headroom 1`, same clip | **18.0 s / 22912 MiB** (warm); 38.0 s / 22996 MiB (new process) | `26-…-headroom1-seed43`, `25-…-headroom1-seed42` | 2026-12-07 |
| `--reserve-vram 8` | **17.4 GB peak, 38.0 s** vs 36.0 s | `21-fl2va-2step-spark-16g-emul` | 2026-12-07 |
| prompt length 1466 chars vs 2 lines | **+2.1 s** (38.1 vs 36.0 cold) | `22-…-longprompt-5s` | 2026-12-07 |
| idle weights residency | **15.4 GB** | `/system_stats` after load | 2026-11 |
| peak during render | **23.19 GB** | same | 2026-11 |
| sparse attention, 5 s: 132.1 s → 62.0 s, VRAM 23.35 → 23.37 GB | 2.13× time, ~0 VRAM | `sparse counterfactual` run | 2026-11 |
| reference-video pixel cap | **258048 px** | provider schema + rejection test | 2026-12 |
| CodecOPSD vs standard, 3 s 448×576, same ref/prompt/seed | **58.3 s (6 steps) vs 56.9 s (8 steps)** | `ab-codecopsd-*` | 2026-12-07 |
| Helio sub-3-bit, 4080 laptop capped 7.80 GB, 5.88 s 1280×704 | **2.73 min**, 6.16 GB | *author* (HF model card) | 2026-12-07 |
| Helio flash4, 960×544, 5.88 s, 4 steps | **47 s**, ~5.6 GB | *author* | 2026-12-07 |
| ncnn Vulkan streaming, 3060, 3 GB VRAM | **138.9 s per DiT step** | *author* (@bebuu_ai) | 2026-12 |
| Gemma4-12B prompt extender, int8 | **13.0 GB** | *author* (HF model card) | 2026-12 |
| prompt rewriter needs | `TextGenerateV2` + `gemma4` clip type; absent in ComfyUI `a277b5b` | local node check | 2026-12-07 |

## Rules the account follows
1. Warm and cold are never mixed in one comparison.
2. Anything marked *author* is quoted with the source, never presented as our measurement.
3. A claim that turns out wrong gets a public correction, not a silent edit.
