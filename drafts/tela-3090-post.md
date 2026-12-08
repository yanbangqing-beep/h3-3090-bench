# tela 3090 实测帖

**已发布 2026-12-08**：主帖 https://x.com/qing392372/status/2130121906624119211 （配图 `output/h3-tela/stills/cmp-full-36.png`，权重 267）；仓库链接回帖 https://x.com/qing392372/status/2130122046592233801 。A/B/D 版仍为备用草稿。

数据来源：`notes/tela-3090.md`（时间线）、`notes/tela-modes-lora-provenance.md`（能力矩阵）、3090 上 `/home/hunter/tela/*.log`。所有数字均为本机 3090 实跑；第三方数字另标来源。

## 版 A：主帖（带图/视频，建议 ≤260 权重）
```
3090 24 GB 上把 H3 拆成两条路跑了一遍。

同提示词、同 seed、544×960×124f、2 步：

· ComfyUI + int8 + Spark：40–41.5 s，峰值 23.4 GB
· tela + int8 + 2 步 DWD adapter：42 s（内部 29.0 s），峰值 23.2 GB
· tela + int4 W4A8 裸跑：36 s（内部 27.0 s），峰值 15.8 GB
· ComfyUI + w6a8 15.98 GB：34.3 s，峰值 23.5 GB

int8 那档要 text_evictions=1 才塞得下；省下的 7.6 GB 不是白给的——见下条。
```

## 版 B：机制帖（说明为什么 tela 没赢那么多）
```
tela 官方说 4090 上比 ComfyUI 快 2.4–3.2×，我在 3090 上量到的是 40–41.5 s 对 36–42 s，差距远小于宣传。

原因不在引擎，在栈：
· tela int8 那条我挂的是 pi-H3 2 步 DWD adapter，decode 用 SolH3DWDHead（0.23 s）
· tela int4 那条只能裸跑，decode 走完整 int8 VAE（6.67 s）
· ComfyUI 那条 decode 也不便宜

所以「tela 更快」在我这里只体现在 15.8 GB 这一档——省显存是真实的，省时间是场景相关的。
```

## 版 C：中间档实测（已自测，可直接发）
```
H3 在 3090 上到底该选哪档，我把中间那档试了。

同提示词/seed/544×960×124f/2 步，ComfyUI + pi-H3 2 步 adapter：

· int8 21.0 GB → 40–41.5 s
· w6a8 16.0 GB → 34.3 s（PSNR 21.98 dB vs int8）
· int4 11.8 GB 裸跑 → 36 s（PSNR 15.93 dB，无 adapter）

w6a8 能挂 adapter，也比 int8 快 15–18%；但峰值显存没降（23.5 GB）。原因不在 DiT：16 GB 文本编码器 + 任一档 DiT 都超过 24 GB，峰值是换入换出的水位。省显存要选 int4，省时间选 w6a8。
```

## 发布前检查
- [ ] 权重逐条数（CJK=2），≤280 否则按钮 disabled
- [ ] 画面用户已看过，明确同意发
- [ ] 数字与 log 一致（int4 的 15.93 dB 只作「有内容」证据；w6a8 的 21.98 dB 是同栈同 seed 相对值）
- [ ] 与已发互斥帖 2129942433429606647 不重复


## 版 D：五家少步数方案（277 权重，未发布）
```
H3 少步数加速，现在有五家。

pi-H3 DWD 2 步、Turbo-Lora 4–8 步、PTD-LoRA 4/8 步——这三个能直接进 ComfyUI。
AnyFlow 2.0 4 步，VBench 85.45 反超 32 步 teacher 的 84.95；HyperFlow 8 步 2.8 GB LoRA。
后两条要 .pt 和 diffusers，没有 ComfyUI 节点。

指标最能打的，今晚装不上。
```

数据来源：`notes/x-candidates.md` 的 2026-12-08 盘点表；AnyFlow 的 85.45/84.95 是厂商自报，不是实测。
