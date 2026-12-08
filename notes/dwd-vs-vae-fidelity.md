# UltraFrame decode vs the 5B video VAE: sharper or softer?

> **Partially superseded 2026-12-08** — see `notes/dwd-threepone-3090.md`. Re-running the 2+1 pair today gives 29.3 dB, not 26.3 dB, and the 89 s gap reproduces only when the VAE decode falls into its slow tiled path. The sharpness ratio (~0.53) and the ~6-level lift do hold.

Date: 2026-12-07 17:10 CST
Question: does the zero-VAE decode cost picture quality, and what does it cost in wall time / VRAM at 1080p on a 3090?

## Method

Same workflow `05_DWD_UltraFrame_RTX3090_24GB_Starter.json`, same prompt, same seeds (1007 / 1008), same 2+1 sampler. Exactly one node differs:

- run A: `DWDUltraFrameDecode` (zero-VAE head) → 106.6 s, peak 23864 MiB
- run B: that node replaced by `VAEDecode(vae=minimax_h3_video_vae_fp16.safetensors)` → 195.6 s, peak 23852 MiB

Euler with fixed seeds is deterministic, so both runs sample the same latents; anything that differs comes from the decoder. Both write h264 mp4 at 1920×1088 / 124 frames.

Frames 10, 60 and 110 were extracted from each mp4 and compared: PSNR, mean absolute error, Laplacian-variance sharpness (std of the 4-neighbour Laplacian on luma), and mean brightness.

## Readings

| frame | PSNR | MAE | sharpness (zero-VAE) | sharpness (5B VAE) | mean luma (zero-VAE / VAE) |
|---|---|---|---|---|---|
| 10 | 26.24 dB | 8.64 | 4.18 | 8.11 | 51.5 / 46.1 |
| 60 | 26.36 dB | 8.76 | 4.05 | 7.62 | 48.4 / 42.3 |
| 110 | 26.62 dB | 8.32 | 3.18 | 5.81 | 45.1 / 39.4 |

## What it means

- 26.3 dB is a **visible** difference, not codec noise: below ~30 dB the two frames no longer read as the same image at detail level.
- High-frequency energy is **roughly half** in the zero-VAE output at every sampled frame. The head smooths.
- The zero-VAE frame is consistently ~5–6 levels brighter, consistent with a softer, slightly lifted decode rather than a colour shift.
- Peak VRAM is **identical** (23852–23864 MiB). On 24 GB the int8 UNet sets the floor, so skipping the 5B decoder buys no headroom.
- The 89.0 s saved is the 5B decode itself: 195.6 − 106.6.

## Caveats

- PSNR here compares two legitimate decodes of the same latent; neither is ground truth. A high number would only have meant "these look alike", and it is low.
- h264 at default quality is applied to both outputs, so part of the delta is codec, but codec noise cannot halve a Laplacian-variance reading.
- Grayscale-free content, single prompt, one seed pair. A sharper-softer verdict should hold, the exact dB will move.

## Practical call

Use UltraFrame for drafts, prompt and camera experiments — 106.6 s a take and the softness does not hide composition errors. Switch to the 5B VAE (or another exact decoder) for the take you intend to publish, and budget the extra ~90 s at 1080p.
