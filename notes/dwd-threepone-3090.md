# 3+1 Cinema on a 3090: does the 0.70 final step close the zero-VAE gap?

Date: 2026-12-08 14:30 CST
Question from the node author: `3+1 Cinema` raises `final_step_size_scale` from 0.45 to 0.70. Does that narrow the Laplacian / PSNR gap between the DWD zero-VAE head and the 5B video VAE?

Short answer: **no.** The fidelity gap is set by the decoder, not by the step schedule. 3+1 does not move PSNR, sharpness ratio or the brightness offset relative to 2+1. Along the way the earlier "the zero-VAE saves 89 s" reading also failed to reproduce.

## Method

Workflow `05_DWD_UltraFrame_RTX3090_24GB_Starter.json`, 1920×1088, 124 frames, 24 fps, euler, `DWD_Ultraframe` strength 1.0, shift 12/6, sparse on, `Fast Sparse` preset. Exactly one node differs between the two runs of a pair:

- A: `DWDUltraFrameDecode` (zero-VAE head)
- B: that node replaced with `VAEDecode(vae=minimax_h3_video_vae_fp16)`

Both runs in a pair use the same seeds, so the latents are the same and the delta is the decoder. Frames 10 / 60 / 110 were pulled from each mp4 (all four files are 1920×1088, 124 frames) and compared: PSNR, MAE, Laplacian-variance sharpness (std on luma), mean luma.

Wall time is the prompt round trip from the HTTP API (`/prompt` → `/history`), with VRAM sampled every 0.5 s. Runs are sequential on an idle 3090.

## PSNR: mode does not matter

DWD vs 5B VAE, same latents:

| mode | frames 10 / 60 / 110 | MAE | sharpness std A / B | mean luma A / B |
|---|---|---|---|---|
| 1+1 Draft (2 steps) | 27.33 / 27.32 / 27.29 dB | 9.3 | 4.03/10.96, 3.87/9.79, 3.19/9.97 | +6.7 / +7.3 / +7.2 |
| 2+1 Fast (3 steps) | 29.37 / 29.25 / 29.41 dB | 7.3 | 4.29/8.01, 4.15/7.23, 3.33/6.04 | +5.8 / +6.3 / +6.2 |
| 3+1 Cinema (4 steps) | 29.08 / 29.01 / 29.18 dB | 7.4 | 4.17/7.94, 4.05/7.48, 3.13/5.98 | +5.5 / +6.1 / +6.0 |
| 3+1 Cinema, second seed pair | 29.48 / 29.46 / 29.67 dB | 7.1 | 3.95/6.97, 3.78/6.27, 2.99/5.46 | +5.7 / +6.2 / +6.1 |

Every run behind these numbers (wall = `/prompt` → `/history` round trip, VRAM sampled at 0.5 s):

| # | mode | decoder | seeds | wall | peak |
|---|---|---|---|---|---|
| A | 3+1 | head | 1007/1008 | 114.1 s (first after idle) | 23855 MiB |
| B | 3+1 | 5B VAE | 1007/1008 | 84.0 s | 21845 MiB |
| A2 | 3+1 | head | 1007/1008 | 6.0 s (cache hit) | 20082 MiB |
| B2 | 3+1 | 5B VAE | 1007/1008 | 81.0 s | 21810 MiB |
| A3 | 3+1 | head | 2001/2002 | 87.0 s | 23890 MiB |
| B3 | 3+1 | 5B VAE | 2001/2002 | 86.5 s | 22258 MiB |
| A4 | 1+1 | head | 3001/3002 | 93.1 s | 23858 MiB |
| B4 | 1+1 | 5B VAE | 3001/3002 | 87.0 s | 21748 MiB |
| A5 | 2+1 | head | 4001/4002 | 126.1 s (first after switch) | 23860 MiB |
| B5 | 2+1 | 5B VAE | 4001/4002 | 87.5 s | 21810 MiB |
| A6 | 2+1 | head | 5001/5002 | 78.0 s | 23890 MiB |
| B6 | 2+1 | 5B VAE | 5001/5002 | 84.6 s | 22292 MiB |
| B7 | 2+1 | 5B VAE | 6001/6002 | 156.1 s | 23892 MiB |

## Environment

| item | value |
|---|---|
| OS / kernel | Ubuntu 24.04.5, 7.0.0-44-generic |
| GPU / driver | RTX 3090 24576 MiB, 620.73.04 |
| ComfyUI | v0.46.0 (`a277b5b`) |
| DWD node pack | v1.1.3 (`c47ed7c`) |
| Python / torch | 3.12.3 / 2.12.1+cu130 (CUDA 13.0, cuDNN 9.2) |
| diffusion | `minimax_h3_ref2va_pruned_int8_convrot.safetensors` (20,970,379,616 B) |
| text encoder | `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` (15,687,142,551 B) |
| video / audio VAE | `minimax_h3_video_vae_fp16.safetensors` (5,207,808,496 B) / `minimax_h3_audio_vae_fp32.safetensors` (605,254,808 B) |
| upscaler / adapter | `h3_upscaler_lms_v0.1.safetensors` (690,593,048 B) / `DWD_Ultraframe.safetensors` (2,736,748,824 B) |
| prompt | stock workflow 05 text, unmodified (rain-soaked detective, "Tell me the truth…") |

2+1 and 3+1 land in the same place: ~29.2–29.5 dB, sharpness ratio 0.52–0.54, brightness +6. The 0.70 final step changes the picture but not the relationship to the VAE.

1+1 is the only mode that clearly regresses: 27.3 dB and a sharpness ratio of 0.33–0.37.

## Wall time and VRAM: bimodal, and not in the head's favour

Warm runs, same graph, only the decoder swapped:

| mode | DWD | 5B VAE | peak DWD | peak VAE |
|---|---|---|---|---|
| 1+1 Draft | 93.1 s | 87.0 s | 23858 MiB | 21748 MiB |
| 2+1 Fast | 78.0 s (repeat) | 84.6 / 87.5 / **156.1** s | 23890 MiB | 22292 / 23892 MiB |
| 3+1 Cinema | 87.0 s | 86.5 s | 23890 MiB | 22258 MiB |

The first run after a mode switch pays ~40 s of recompile/reload (2+1 measured 126.1 s once, 78.0 s on the repeat), so only same-condition repeats are comparable.

- The VAE path is **bimodal on 24 GB**: 84.6 s and 87.5 s when the decode stays resident, **156.1 s** when it does not (that run peaked at 23892 MiB, i.e. the slow tiled path). The DWD head measured 78–93 s in every warm run, with no such cliff.
- Peak VRAM is **~1.6 GB higher** on the zero-VAE path, not lower: in this workflow the 5B VAE is loaded anyway (nodes 10/11 encode the reference image with it), so the head is added on top rather than replacing it.
- So "zero-VAE saves ~90 s" is true *when the VAE decode falls off the cliff*, and false when it does not. It is a memory-residency effect, not a decoder cost.

## Correction to the earlier numbers

`notes/dwd-vs-vae-fidelity.md` reported 26.24/26.36/26.62 dB and DWD 106.6 s vs VAE 195.6 s at 2+1. Re-running the same 2+1 pair today with the same "swap node 20 only" protocol gives 29.3 dB and 78.0 / 84.6 s.

I cannot reproduce either earlier figure, and the node code has not changed (`c47ed7c`, v1.1.3, `final_step_size_scale` still 0.45 / 0.70 / 0.85). The time gap is explained by the bimodality above — that run peaked at 23.8 GB, the same signature as the 156 s decode. The 26 dB still has no explanation I can verify; today the same 2+1 comparison reads 29.3 dB. On today's evidence:

- the PSNR to quote is **~29 dB**, not 26 dB;
- the "saves 89 s" figure is **the slow-path penalty**, not the decoder — warmed 2+1 VAE runs measured 87.5 / 84.6 / 156.1 s against 78.0 s for the head.

Timing on a 24 GB card is load-order dependent, so neither 89 s nor 5 s should be read as a fixed constant. The stable findings are the fidelity ones.

## What it means

- Switching from 2+1 to 3+1 costs time and changes motion, but does not buy decoder fidelity. If the goal is "closer to the 5B VAE", the lever is the head, not `final_step_size_scale`.
- The head is consistently softer (≈53 % of the VAE's high-frequency energy) and ~6 levels brighter at every mode. That is a property of the decode, not of the sampling schedule.
- On a 24 GB card the zero-VAE path is not cheaper in this workflow: same wall time, slightly higher peak. Its value is elsewhere (no separate decode pass, single-pass 1080p), not "saves 89 s / saves VRAM".

## Caveats

- One prompt, two seed pairs, one machine (RTX 3090, 24 GB) — the absolute dB will move with content.
- Wall times include HTTP polling and, on the first run of a configuration, torch recompilation; ±10 s of run-to-run spread is normal here.
- Both outputs are h264 mp4s at the same settings, so codec noise affects both similarly, but the Laplacian ratio is far too large to be codec noise.
- "PSNR against the VAE" is a similarity score, not a quality score: neither decode is ground truth.

## Files

- `tools/run-dwd.py` — UI workflow → API prompt converter and runner (`--set NODE:KEY=VALUE`, `--vae-decode-from N`).
- `tools/fidelity.py` — PSNR / MAE / Laplacian / luma comparison of two videos.
- `tools/threeone.sh`, `threeone-warm2.sh`, `draft-decode.sh`, `twone-remake.sh` — the run scripts.
- Outputs on the 3090: `dwd_ultraframe/threepone_{a,vae,a3,vae3}_00001_.mp4`, `twone_{a,b,a6,b6}_00001_.mp4`, `draft_{a,b}_00001_.mp4`.
