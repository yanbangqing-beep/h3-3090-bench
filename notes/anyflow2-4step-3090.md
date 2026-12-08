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

## 发布（2026-12-08 11:27 +08）
- 目标：Han Cai @hancai_hm 的 AnyFlow 2.0 公告帖 https://x.com/hancai_hm/status/2128923120967016528 （2026-12-04）。
- 文字回复（权重 265）：https://x.com/qing392372/status/2130142108434788598
  「Ran the H3 Ref2VA 4-step adapter on one 3090 (24 GB) in tela 0.5.8, 544x960x124f, same int8 base: 4 steps 54.6 s / 2 steps 39.2 s, peak 22.3 GB both. Per-step cost unchanged, so on 24 GB it buys quality, not time.」
- 配图自回（对比帧，左 4 步 / 右 2 步，第 36/124 帧）：https://x.com/qing392372/status/2130142236633420080

## 同日扩展互动（2026-12-08 11:29–11:33）
- 回复 @niutonian（tela on 5080，15 s 640×384）：https://x.com/qing392372/status/2130142837383852497
- 回复 @video_rebirth（HyperFlow 8 步）：问 int8 基座能否 fold 8 步 LoRA：https://x.com/qing392372/status/2130142922188227025
- 回复 @moorluk921（純 prompt 打鬥戲）：動作分段/音效跟節拍：https://x.com/qing392372/status/2130142992782557260
- 回复 @aroslionfire（「瞄一下→12 秒」）：把停頓拆成一拍：https://x.com/qing392372/status/2130143317224747290
- **新系列「H3 提示詞雷達 #1」**（原创帖 + 模板卡）：https://x.com/qing392372/status/2130143484652712383
  自回模板链接：https://x.com/qing392372/status/2130143565627990509
- 读数：发帖前 6 关注 / 120 关注中；单条回复浏览个位数，说明「回复大号」在 6 粉阶段曝光有限，雷达/清单类原创帖是对的方向。
- 教训：Mac 上 `scp ubuntu-home:...` 可用（见 `notes/x-ui-gotchas.md`），传图不必再走 base64 中转。
