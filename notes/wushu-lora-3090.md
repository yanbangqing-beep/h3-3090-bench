# Wushu Action LoRA v7 在 3090 上 fold 进 int8 基座（2026-12-08 实测）

## 结论
- 仓库 `Jojocodex/wushu-action-v7-minimax-h3-fl2va-ref2va-lora`，用 **r2v 版** `wushu_h3_r2v_v7_2000.safetensors`（310,167,928 B）配 **ref2va pruned int8** 基座，`:fold` 成功，**12 步 / 48 帧 / 544×960 / seed 1007 / euler / cfg 1.0 → 38.4 s，峰值 21,283 MiB**。
- 同一个 prompt+seed 去掉 LoRA：**38.4 s，峰值 21,283 MiB** —— fold 是加载期一次性合并，推理零开销（耗时差异在噪声内）。
- LoRA 作者虽有 "adaln full int8convrot" 的 fl2va 版本（596 MB），r2v 版在 pruned 基座上**没有** adaln shape 报错。

## 跑通过程踩的坑（tela 0.5.8）
1. `--text-encoder` 默认找 `qwen3vl_32b_minimax_h3_int8_convrot.safetensors`，本机没有 → 必须显式给 `--text-encoder`。
2. 本机 TE 只有 `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors`（ComfyUI 用），**tela 直接拒绝**：`NVFP4 text encoder requires Blackwell (sm_120+)`。要用 `models/tela/text_encoders/qwen3vl_32b_minimax_h3_int4.safetensors` + `--quant text=w4a8`。
3. VAE 找不到 `minimax_h3_video_vae_int8_convrot.safetensors`：tela 默认在 `$TELA_MODELS`（默认 `~/.tela/models`）下找 → 设 `TELA_MODELS=<模型根>` 即可。
4. `nohup` 起的 shell PATH 里没有 ffmpeg（本机在 `~/.local/bin/ffmpeg`）→ 最后一步报 `ffmpeg: posix_spawnp failed`，渲染其实已完成。带上 PATH 或 `TELA_FFMPEG`。

## 命令
```
TELA_MODELS=$PWD/models tela render \
  --checkpoint models/diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors \
  --lora models/loras/wushu_h3_r2v_v7_2000.safetensors:0.7:fold \
  --text-encoder models/tela/text_encoders/qwen3vl_32b_minimax_h3_int4.safetensors --quant text=w4a8 \
  --prompt "wushu_action, a martial artist in dark robes punches straight then turns, 实时爆发力, 无慢动作, indoor training hall, medium shot, stable camera" \
  --size 544x960 --frames 48 --steps 12 --seed 1007 --sampler euler --cfg 1.0 -o out.mp4
```

## 产物
- `wushu-lora-fold-12step.mp4` / `wushu-nolora-12step.mp4`
- 对比帧 `stills/wushu-lora-vs-base-f12.jpg`
