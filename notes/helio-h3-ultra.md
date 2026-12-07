# Helio-MiniMax-H3-Ultra（第三方压缩版）要点

来源：https://huggingface.co/HelioAI/Helio-MiniMax-H3-Ultra （实验性、非官方；基座 MiniMax H3 FL2VA pruned 20.1B DiT；许可证沿用 MiniMax H3 Community License）

## 它是什么
- 混合位宽 4D D4-lattice + 1D scalar 量化权重：**2.680 bpw，6.74 GB**（Q5_0 为 13.92 GB，BF16 约 40.2 GB，即 6.0× 小于 BF16、2.07× 小于 Q5_0）
- 自带 CUDA 流式 runtime、NVRTC 解包 kernel、稀疏 SOL-Attention 调度、音视频后处理；**不修改上游 ComfyUI**，在其旁边跑（tag 里有 comfyui）
- 原生 1280×704 @24 fps + 48 kHz 立体声，最长 15.08 s（362 帧），硬上限 7.80 GB

## 作者公布的实测（RTX 4080 Laptop 12 GB，`torch.cuda.set_per_process_memory_fraction` 封到 7.80 GB）
| 预设 | 输出 | 步数 | DiT 耗时 | 峰值显存 |
|---|---|---|---|---|
| studio_10s | 1280×704 / 10.13 s | 11 | 9.1–10.4 min | 7.27 GB |
| studio_hd | 1280×704 / 5.88 s | 11 | ~4.5 min | ≤6.8 GB |
| studio_15s | 1280×704 / 15.08 s | 11 | ~14–16 min | ≤7.80 GB |
| ultra_hd | 1280×704 / 5.88 s | 9 | 2.73 min | 6.16 GB |
| ultra_hd_15s | 1280×704 / 15.08 s | 9 | ~10.2 min | ≤7.80 GB |
| flash6 / flash4 | 960×544 / 5.88 s | 6 / 4 | 69 s / **47 s** | ~5.6 GB |

对照：同卡 Q5_0 跑 10.13 s HD 要 39.4 min，5.88 s HD 约 39.8 min（1344×768）；Q5_0 在 12 GB 上做 243 帧直接 OOM。

## 可信度判断
- 有 `benchmarks/verified_benchmarks.json`、OOD 单步余弦（Vid 0.975–0.994 / Aud 0.967–0.999）、532 张量 0 NaN/Inf、20 步全密集对照跑
- 评测场景 combat_a/combat_b/03_anime 被排除在量化校准外（声称）
- 未在 3090 上验证；速度数字是 laptop 4080，不能直接与我们的 3090 时间对比

## 对我们结论的影响
- "24 GB 卡 H3 峰值 23.2 GB"仍成立：这是**全精度权重整装驻留**的路线
- 但 8 GB 级别的路线已不是理论：sub-3-bit + 自带流式 runtime 能到 6–8 GB，代价是分辨率/步数与自建 runtime
- 与 ncnn Vulkan 流式（3 GB 显存、138.9 s/步）属于同一策略的两个实现：**权重不进显存，只进流**
