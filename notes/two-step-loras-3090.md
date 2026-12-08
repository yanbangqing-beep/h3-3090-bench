# 两个 2 步方案在 3090 上的同条件对照（2026-12-08）

同 prompt / seed 1007 / 544×960 / 124 帧 / euler / cfg 1.0 / pruned int8 ref2va 基座 / TE int4 + `--quant text=w4a8`。

| 方案 | 文件 | 耗时 | DiT | encode | decode | 峰值 |
|---|---|---:|---:|---:|---:|---:|
| Pika Flex Turbo 2-step draft | `pika_h3_flex_turbo_2step_draft_ref2va.safetensors`（3.91 GB，rank 拼接，card 称可直接落在 int8 上） | **26.2 s** | 14.2 | 3.6 | 6.7 | 22,226 MiB |
| pi-H3 1.5 2-step | `pi_h3_1_5_2step_dwd_adapter_int8_convrot.safetensors`（2.19 GB） | **26.6 s** | 14.5 | 3.9 | 6.7 | 22,226 MiB |

- 两者都能 `:fold` 进 pruned int8 基座，耗时差别在噪声内（每步 ~7.2 s）。
- 但画面完全不同：逐帧 PSNR `average 10.78 dB`（y 9.10 / u 21.51 / v 25.03）——同 seed 下运动与构图都对不齐，说明两个蒸馏目标本身就是两种「动作先验」。
- 结论：2 步档选型不看速度看画面风格；PSNR 在同 seed 不同蒸馏之间没有质量含义，不要拿来比「谁更准」。

## 发布
- https://x.com/qing392372/status/2130158424898011579 （权重 250，配图 `output/h3-tela/stills/pika2-vs-pih3-2step-f36.jpg`）
- 成片 `output/h3-tela/pika2step-124f.mp4`、`output/h3-tela/pih3-2step-124f.mp4`
