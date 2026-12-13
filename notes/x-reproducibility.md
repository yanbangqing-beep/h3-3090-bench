# 同 seed 复现性（2026-12-13 实测）

问的问题：换配置/重跑，画面到底动不动？这决定「同 seed 比两种采样器」这类对比能不能成立。

## 同配置重跑：像素完全一致，文件不一致
- 同一条 spec 跑两遍（720×1280、124 帧、ref2va、dense 4 步、seed 42）：
  - `30-ref2va-4step-dense-720x1280.mp4` md5 `c36c63350009c7028dc6d44e795e935d`，142.1 秒
  - `41-ref2va-4step-dense-repeat.mp4` md5 `821e9e86861a4e78c9bfaccd7500d5ae`，137.4 秒
- `ffmpeg -lavfi ssim` → **All 1.000000 (inf)**；`-lavfi psnr` → **average inf**。逐像素相同。
- 耗时两次差 4.7 秒（3.4%）→ 时间数据要按 ±5% 读，别拿 0.1 秒当结论。

## 换配置：seed 不保证一致
同 seed 42、同 prompt、同分辨率，只改步数或采样器：
| 对比 | 全帧 SSIM All | 单帧 PSNR（第 0/60/120 帧） |
|---|---|---|
| dense 4 步 vs spark 4 步 | 0.727 | — |
| dense 2 步 vs dense 4 步 | 0.694 | 15.6 / 16.6 / 16.4 dB |
| dense 4 步 vs dense 8 步 | 0.689 | 16.3 / 16.3 / 15.7 dB |
| dense 2 步 vs dense 8 步 | — | 14.3 / 15.4 / 14.5 dB |

- 第 0 帧就差到 16 dB，说明不是「同一画面越跑越偏」，而是**不同 sigma 日程从头就走岔**。
- 口径：**seed 只保证同一配置内复现**；跨步数、跨采样器、跨分辨率都必须各自重测，不能拿 4 步的画面当 8 步的对照。

## 工具
- 重跑脚本 `/home/hunter/bench-h3/dup_run.py`（import bench，改 label/steps 即可）。
- 比帧用 `ffmpeg -lavfi ssim/psnr`，不要比 mp4 md5（编码非确定）；比单帧用 `select='eq(n\,K)'` 抽 PNG 再比。
