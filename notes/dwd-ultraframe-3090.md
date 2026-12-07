# DWD UltraFrame 1.1 on RTX 3090 (24 GB) — first measured run

Date: 2026-12-07 16:45 CST
Model: [Relic-Studios/DWD-UltraFrame](https://huggingface.co/Relic-Studios/DWD-UltraFrame) 2.55 GiB adapter, sha256 `037677e5c852617980ff188f781745bac0bd95de836ab8dd8884032451167bda` (verified)
Node pack: [Relic-Studios/ComfyUI-DWD-UltraFrame](https://github.com/Relic-Studios/ComfyUI-DWD-UltraFrame) (git clone, `--depth 1`), standalone, no piFlow dependency

## Result (workflow `05_DWD_UltraFrame_RTX3090_24GB_Starter.json`)

| metric | value |
|---|---|
| resolution / frames | 1920×1088, 124 frames (5.17 s @ 24 fps) |
| mode | `2+1 Fast` (3 steps), seeds 1007 / 1008 |
| wall time, cold start | **106.6 s** end-to-end, including mp4 encode |
| peak VRAM (nvidia-smi, 0.5 s poll) | **23864 MiB / 23.3 GB** of 24122 MiB |
| GPU state before run | 710 MiB (freshly restarted ComfyUI) |
| output | 2.8 MB h264 mp4, 1920×1088 |

## What this says about the "~10 GB saved" claim

The adapter replaces the 5B video VAE decode with a `SolH3DWDHead` that decodes pixels straight from DiT hidden states. On a 96 GB card that shows up as a much lower decode-time peak. On a 3090 it does **not** show up as a lower peak, because:

- int8 UNet 19.5 GiB + nvfp4_awq text encoder 14.6 GiB + fp16 video VAE (encode only) fill the card during load/encode;
- peak 23.3 GB sits at 98.8% of 24 GB, effectively the same ceiling as the stock 8-step ref2va path (23.19 GB at 544×960).

So on 24 GB the win is **time and resolution**, not headroom: 1080p in 106.6 s, where our stock ref2va 8-step needed 313.0 s for 720×1280 (both cold, both ~23.3–23.9 GB peak — different step settings, not a like-for-like A/B).

## Install gotchas (cost us two failed submissions)

1. `model-paths.yaml` must list `latent_upscale_models: latent_upscale_models`, otherwise `LatentUpscaleModelLoader` returns an empty combo and the prompt fails validation.
2. The upscaler file lives at `latent_upscaler/h3_upscaler_lms_v0.1.safetensors` in the HF repo, not at the repo root — the README's one-click link points to the right place but a hand-built URL 404s silently to a 0-byte file.
3. `SaveVideo` / `CreateVideo` use `COMFY_DYNAMICCOMBO_V3` inputs. In API-format prompts these are ordinary string widgets (`format: "mp4"`, `codec: "h264"`), but the node's `execute()` still requires them explicitly — omitting them raises `SaveVideo.execute() missing 1 required positional argument: 'format'`.
4. Converting the UI workflow JSON to API format by hand: widget inputs whose type is `COMBO` or starts with `COMFY_` still occupy a slot in `widgets_values`, and a widget that also has a link still consumes its value. Getting that wrong shifts every later widget by one (we shipped `images: 24.0` once).

## Reproduce

```bash
# on the 3090 box, ComfyUI already carrying the node pack + adapter
python3 run-dwd.py <workflow.json> <label>   # converter + submitter + peak sampler
```

The converter is generic: it reads `/object_info`, maps widget values positionally, resolves links, submits `/prompt`, polls `/history`, and samples `nvidia-smi` every 0.5 s.
