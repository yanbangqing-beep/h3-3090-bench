# DMAD 四步学生 LoRA 在 3090 上跑通（2026-12-11）

来源：ModelScope `ZhengmingYu-Community/DMAD`（ByteDance + TAMU，arXiv 2610.02188）。
下载 `minimax_h3/dmad_minimax_h3_4step_full_critic_comfyui.safetensors`（1,956,195,976 B），落在 `/media/hunter/文档/pi-H3/models/loras/`。

## 官方要点（README）

- rank-128 LoRA，ComfyUI 版把 q/k/v 融成 rank-384 适配器，scale 1.0，2.0 GB。
- 用法：`LoraLoaderModelOnly` strength 1.0；shift 视频 12、音频 2；采样器 `lcm` + `simple`，4 步（`8step_full_critic` 用 8 步）；ODE 采样器不是它的工作点。
- 自称 `--low-vram` 下 8 GB 跑 5 秒、12 GB 跑 15 秒（这是官方 python 代码，不是 ComfyUI 图）。

## 本栈接法

`/home/hunter/bench-h3/dmad_run.py <label> [dmad|lcm] [steps] [w] [h]`：

```
UNETLoader(fl2va int8) → LoraLoaderModelOnly(dmad …comfyui, 1.0)
  → MiniMaxH3SigmaShift(shift_video=12, shift_audio=2) → spark
  → MiniMaxH3ImageToVideo
  → BasicScheduler(scheduler=simple, steps=4)
  → MiniMaxH3DMADSampler  （pi-H3 自带的 DMAD 采样器，无输入）
  → SamplerCustomAdvanced → LTXVSeparateAVLatent → VAEDecode + VAEDecodeAudio
```

坑：直接用 `DWD Decode` 会报 `No DWD pixels for this latent: connect the sampler's output from a model patched with a LakonLab DWD adapter` —— DMAD 出的是普通 latent，必须走 VAE 解码。

## 数据（544×960×124，seed 42）

| 方案 | 峰值显存 | 边缘强度 | 文件 |
|---|---|---|---|
| 现用 4 步适配器（pi_h3_1_5_4step） | 23894 MiB | 19.7 | `08-fl2va-4step-spark.mp4` |
| DMAD 4 步 | **22913 MiB** | **16.8** | `dmad-4step.mp4`（md5 `2a2d7aa0e35afc2823ae75f59b4bd531`） |

时间不可比：DMAD 三次 12.0 / 39.4 / 2.0 秒，基线两次 36.2 / 38.0 秒；当天机器上有别的客户端任务在跑（`queue_running` 常为 1），要等空闲重测。

## 结论

- 能跑通，显存与现用 4 步方案持平（低约 1 G），画面更软（边缘强度 -15%）。
- 官方「8 G 能跑」是官方代码的 low-vram 路线；ComfyUI 这条仍然要 24 G 级，瓶颈还是编码器。
- 待做：GPU 空闲时重测时间；`8step_full_critic` 版本对比（官方称质量明显更好）。
