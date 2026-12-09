# H3 潜空间上采在 3090 上的实测（2026-12-09）

口径：ComfyUI（pi-h3 实例，`/home/hunter/Documents/Codex/2026-12-04/hi/work/pi-h3/ComfyUI`，端口 8188），
`minimax_h3_fl2va_pruned_int8_convrot.safetensors` + `pi_h3_1_5_2step_dwd_adapter_int8_convrot.safetensors`，
2 步、seed 2042、544×960×124 帧、提示词同 case50。

新增三个节点：
- `LatentUpscaleModelLoader` → `h3_upscaler_lms_v0.1.safetensors`（ComfyUI 自带 H3 上采权重，非 Steppe）
- `MiniMaxH3LatentUpscaleWithModel`（model / samples / width 1088 / height 1920）
- `VAEDecodeTiled`（tile 512、overlap 64、temporal 32 / 8）替代 DWD Decode

| 口径 | 墙钟 | 峰值显存 | 产物 |
|---|---|---|---|
| 上采 + 2 步采样 + 1088×1920 tiled 解码（冷） | 77.8 s | 23,592 MiB | 1088×1920×124f |
| 同上，采样缓存命中 | 43.3 s | 23,224 MiB | 同上 |
| 对照：不上采，仅 544×960 tiled 解码，采样缓存命中 | 13.2 s | 22,235 MiB | 544×960×124f |

结论：
1. 上采一档（2× 空间 + 4 倍像素解码）多花约 30 秒、多占 1.0–1.4 GB 峰值；24 GB 卡仍有余量，但只剩 ~1 GB。
2. 采样缓存命中前后差 34.5 秒，说明主要成本在 1088×1920 的 VAE 解码与上采本身，不在采样。
3. 画质侧只做了一个客观指标：边缘能量（FIND_EDGES 均值）16.09，双三次放大同尺寸为 5.06，约 3.2 倍；**是细节还是过锐必须看图判断**，见 `tmp/steppe-test/upscale-compare.png`（左双三次 / 右模型）。
4. 未测：Steppe-H3-Video（259M，官方称 5090 上 3.3 秒）；ComfyUI 里当前只有 lms_v0.1 权重，装 Steppe 要重启服务，暂不动生产实例。

工作流与脚本：`/tmp/wf-upscale.json`、`/tmp/run-upscale.py`（远端同名文件仍在 `/tmp`）。

## 发布（2026-12-09 17:17 +08）
- 回复 @CorreiaE34 的 Steppe 帖（法文），带对照图：https://x.com/qing392372/status/2130592565019975967
- 文本要点：77.8 / 43.3 / 13.2 秒、23.6 GB（原生 22.2）、边缘能量 3.2 倍、Steppe 未装。
