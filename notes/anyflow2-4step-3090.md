# AnyFlow 2.0 四步在 3090 上的实测（2026-12-08）

环境：tela 0.5.8，checkpoint `minimax_h3_ref2va_pruned_int8_convrot.safetensors`，
`--lora anyflow2_h3_ref2va_33b_4step_bf16.safetensors:1.0:fold`，euler/cfg1.0/shift 12,3、
544×960×124f、seed 1007、`--vram-budget 24gb`。脚本 `/home/hunter/tela-0.5.8/run-anyflow.sh`。

| 档 | WALL | total | DiT | encode | decode | peak_mib |
|---|---|---|---|---|---|---|
| 4 步 AnyFlow（热跑） | 54.6 s | 41.03 s | 29.71 s | 3.95 s | 6.76 s | 22,259 |
| 4 步 AnyFlow（冷启） | 59.5 s | 41.79 s | 29.76 s | 4.27 s | 6.90 s | 22,259（外测 23,140） |
| 2 步 euler（无 LoRA） | 39.2 s | 27.45 s | 15.05 s | 4.24 s | 6.73 s | 22,259（外测 23,126） |

结论：
1. 4 步 = 2 步的近两倍采样时间，每步 ~7.4 s，与 LoRA 无关。
2. `spark=on` 未触发 DWD head，decode 稳定 6.7–6.9 s。
3. 峰值不随步数变化，仍由 DiT+TE 换入换出决定。
4. 与 v0.5.1 的 2 步 DWD（42 s WALL / 内部 29.0 s，decode 0.23 s）相比，四步路线的省时收益为负；
   它的收益只在画质侧。

产物：`/tmp/anyflow4-ref2va(-warm).mp4`、`/tmp/euler2-ref2va.mp4`，
对比帧 `output/h3-tela/stills/cmp-anyflow4-vs-euler2-f36.jpg`（左 4 步 / 右 2 步）。
