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

## 11:35–11:37 雷达 #2 与关注动作
- 雷达 #2（打鬥向）：https://x.com/qing392372/status/2130144182433964478
  1. reshot 用 depth/pose/canny 复刻参考动作 2. Wushu Action LoRA 触发词 wushu_action 3. HyperFlow 8 步 4×H200 175→60 s
- 回复 @l_ljq94913 的战斗 skill 长文（12K 浏览）补充模型侧数字：LoRA 在 tela `:fold` 进 int8 基座 48 帧 18.6 s，`:branch` 14.4 s / +148 MiB。
  https://x.com/qing392372/status/2130144109801115666
- 关注 11 个同赛道账号（hancai_hm / niutonian / moorluk921 / aroslionfire / ou_zhen599 / onlymake_ai / video_rebirth / l_ljq94913 / mschinamodel / HackCooking / divahere_ngl），均为已互动或已回复对象，等回关。
- 教训：X 的「关注」按钮在页面上会匹配到多个（推荐卡片），必须用 `button[data-testid$="-follow"] >> nth=0` 才是头部按钮；点完用 `button[data-testid$="-unfollow"]` 的内文（Following / 正在关注）确认。

## 11:56 发布：Wushu LoRA fold 实测（822 权重）
- https://x.com/qing392372/status/2130149535175635280 ，配图 `output/h3-tela/stills/wushu-lora-vs-base-f12.jpg`（左无 LoRA / 右 fold）
- 自回仓库笔记：https://x.com/qing392372/status/2130149597909602432

## 11:58–12:00 六连推（H3 小 LoRA 盘点）与两条回复
- 串首：https://x.com/qing392372/status/2130149862721130902
  1 https://x.com/qing392372/status/2130149897555050840 （Prompt-Rewriter，Qwen3-VL-8B，无 Ref2VA）
  2 https://x.com/qing392372/status/2130149931616743718 （Style-Transfer，触发词 Styl3_transf3r）
  3 https://x.com/qing392372/status/2130149965301231873 （360 Orbit，rank16 / 208 模块 / 固定 caption）
  4 https://x.com/qing392372/status/2130150000319774998 （Pika Flex Turbo 2/4/8 步）
  5 https://x.com/qing392372/status/2130150034431713654 （Wushu v7，唯一自测项）
- 回 @fanju_ai（int4 编码器 / 换 VAE 省 20 s）：tela 里 decode 只占 3.2 s，没有 20 s 可省，DiT 30.1 才是大头
  https://x.com/qing392372/status/2130150258219131378
- 回 @aigcgu（1080p 多少秒 / 和满配差在哪）：1080p 124 帧 163.6 s = 31.7 s/秒；满配差在量化（21.13 dB）
  https://x.com/qing392372/status/2130150288900112487
