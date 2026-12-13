# Claims and evidence

Every number the account quotes, with the run it came from. If a row says *author*, we did not measure it.

| Claim | Number | Source | Date |
|---|---|---|---|
| 3090, 544×960, 5.17 s (124f), 2-step FL2VA + sparse, weights resident | **18.0 s** | `24-fl2va-2step-spark-5s-warm-seed43` | 2026-12-07 |
| same, cold start (weights not yet in page cache) | **36.0 s** | `23-fl2va-2step-spark-5s-coldctl` | 2026-12-07 |
| same, capped to 16 GB via `--reserve-vram 8` | **38.0 s**, peak **17.42 GB** | `21-fl2va-2step-spark-16g-emul` | 2026-12-07 |
| 768×1344, 5 s, 2-step / 4-step | **58.0 / 70.0 s** | `19-…-768x1344`, `20-…-768x1344` | 2026-12 |
| 544×960, 15.08 s (362f) | **94.1 s** | `15-fl2va-2step-spark-15s` | 2026-12 |
| `--vram-headroom 1`, same clip | **18.0 s / 22912 MiB** (warm); 38.0 s / 22996 MiB (new process) | `26-…-headroom1-seed43`, `25-…-headroom1-seed42` | 2026-12-07 |
| `--reserve-vram 8` | **17.4 GB peak, 38.0 s** vs 36.0 s | `21-fl2va-2step-spark-16g-emul` | 2026-12-07 |
| prompt length 1466 chars vs 2 lines | **+2.1 s** (38.1 vs 36.0 cold) | `22-…-longprompt-5s` | 2026-12-07 |
| idle weights residency | **15.4 GB** | `/system_stats` after load | 2026-11 |
| peak during render | **23.19 GB** | same | 2026-11 |
| sparse attention, 5 s: 132.1 s → 62.0 s, VRAM 23.35 → 23.37 GB | 2.13× time, ~0 VRAM | `sparse counterfactual` run | 2026-11 |
| reference-video pixel cap | **258048 px** | provider schema + rejection test | 2026-12 |
| CodecOPSD vs standard, 3 s 448×576, same ref/prompt/seed | **58.3 s (6 steps) vs 56.9 s (8 steps)** | `ab-codecopsd-*` | 2026-12-07 |
| Helio sub-3-bit, 4080 laptop capped 7.80 GB, 5.88 s 1280×704 | **2.73 min**, 6.16 GB | *author* (HF model card) | 2026-12-07 |
| Helio flash4, 960×544, 5.88 s, 4 steps | **47 s**, ~5.6 GB | *author* | 2026-12-07 |
| ncnn Vulkan streaming, 3060, 3 GB VRAM | **138.9 s per DiT step** | *author* (@bebuu_ai) | 2026-12 |
| Gemma4-12B prompt extender, int8 | **13.0 GB** | *author* (HF model card) | 2026-12 |
| prompt rewriter needs | `TextGenerateV2` + `gemma4` clip type; absent in ComfyUI `a277b5b` | local node check | 2026-12-07 |
| 镜数要求 vs 实测切点，10.12 s（243f），4 步 | 要求 9 → **7 刀**；要求 20 → **7 刀**；要求 8 → **10 刀** | `notes/h3-montage-prompt-anatomy.md` | 2026-12-11 |
| 蒙太奇 20 镜原文（5151 字符）10 s 渲染 | **96.1 s**，峰值 **22.8 GB** | `montage20-10s` | 2026-12-11 |
| 蒙太奇 8 镜版（3387 字符）10 s 渲染 | **166.1 s**，峰值 **23.3 GB** | `montage8-10s` | 2026-12-11 |
| 2 / 3 / 4 步梯度能量（544×960×124f，同 seed） | **18.07 / 19.46 / 20.99**（3 步 = 4 步适配器少走一步） | `notes/h3-step-count-sharpness.md` | 2026-12-11 |
| 同参数两次跑（4 步 124f） | 空载 1980 MHz **36.0 s** vs 队列拥塞 1380 MHz **122.1 s**（3.4×） | 同上 | 2026-12-11 |
| 切点与提示词/shots 的关系（544×960×243f, 4 步） | 20 镜稿 seed1601 与 10 镜稿 seed1601 切点完全相同（7 刀）；同稿 seed1602 为 10 刀 | `notes/h3-montage-prompt-anatomy.md` | 2026-12-11 |
| 10 镜每秒一刀稿（1340 字符）10.12 s 渲染 | **92.2 s**，峰值 **23.2 GB**，seed 1601；seed 1602 **70.0 s** | `montage10-1s-seed1602` | 2026-12-11 |

## Rules the account follows
1. Warm and cold are never mixed in one comparison.
2. Anything marked *author* is quoted with the source, never presented as our measurement.
3. A claim that turns out wrong gets a public correction, not a silent edit.
4. Wall-clock numbers carry the GPU state: SM clock, power cap, peak VRAM, and whether another client was queueing (12-11 saw a 3.4× spread on identical settings).
5. Tweet ids and reply links are only written after reading them back from the profile page.

### 12-11 更正（撤回「切点跟 seed 走」）

| 结论 | 证据 | 边界 |
|---|---|---|
| H3 切点布局带随机性，同稿同 seed 重跑 7 刀 vs 8 刀 | 4 次运行（seed 1601×2、1602、1603），GPU 均空闲 1935–1980 MHz | 单卡 3090 INT8，544×960，10 秒，4 步；未测 ref2va/更长时间 |
| 请求镜数不被执行 | 要 9 镜得 7 刀、20 镜得 7 刀、8 镜得 10 刀、10 镜得 7–10 刀 | 同上 |
| 提示词控画面内容（镜头内），不控切点 | 20 镜稿与 10 镜稿在同 seed 下切点曾一致，但重跑不一致 → 该一致性不可复现 | 需要 ≥3 次重复才能下因果结论 |

规则 6：**A/B 对比每组至少 3 次重复**，单次相同/不同都不写进结论；同 seed 不等于可复现，md5 必须一起报。

规则 7：**判断两次生成是否相同用 `ffmpeg -f framemd5`，不用 mp4 md5**（容器时间戳会让同像素的两个 mp4 md5 不同；已实测 dense-a / dense-b 同帧哈希、md5 不同、字节数相同）。

### 12-11 11:57 Add Guide 锚帧控制切点（新增）

| 结论 | 证据 | 边界 |
|---|---|---|
| 用 AddGuide 把图锚到第 0/24/…/216 帧，切点全部落在整秒（1.00–9.00） | guide-spark：10 锚点、243 帧、4 步、spark，render 90.0 s；cuts 19 个全在整秒；锚点帧平均色与引导图色相序列一一对应 | 只测 10 锚点、544×960；非整秒锚点、音频锚点未测 |
| 不挂锚点时切点 7–10 个且位置随机 | 同日 5 次运行（seed 1601×3、1602、1603） | 同上 |

规则 8：判断「切点是否受控」必须同时报 (a) 检测到的切点时刻、(b) 锚点帧的实际像素与引导图是否对应；只看切点个数不够。

| 非整秒锚点同样生效（1–2 帧误差），但提示词里的整秒写在提示词不改时会残留整秒切点 | guide-irregular：锚 0/30/66/100/140/180/210 帧，cut 1.29/2.75/4.21/5.83/7.5/8.75 + 整秒 1.08…9.08 | 未测「去掉提示词切点」的对照组 |

| 整秒切点层来自提示词那句「每秒一刀」：删掉后整秒层消失，但模型仍自插约 4 刀 | guide-nocut（同一组 7 锚点，仅改提示词）：cut 1.25/2.79/4.17/5.83/7.5/8.71 + 2.58/5.33/6.5/9.54 | 单次运行，模型自插刀数是否稳定未测 |

| Pika-H3-Flex 叠在 DMD 栈上不提速，但细节显著更高 | 6 步 spark 65.5 s / 边缘强度 17.1 vs 8 步 spark 62.0 s / 12.1（同 prompt、seed 42、544×960×124） | 未做「Flex 单独替换底模」的干净对照；边缘强度只是相对指标 |

| 音频锚点会带动音轨，但有 0.7–1.1 秒滞后且不按比例 | 锚点 0/1/3 秒 → 880 Hz 峰 0.75/2.15/3.70 秒（Goertzel 50 ms 窗，每档 n=1） | 样本太薄，不能当结论；台词级未测 |

| 20 个锚点（每 0.5 秒一个）也逐点命中，但模型会在锚点之间补刀 | guide-20anchors：20 个锚点帧色按 g01–g10 严格循环；cuts 27 个，多出 0.58/1.5/2.58/…/9.5 的半秒层 | 单次运行；锚点上限未触到 |

| H3 在 3090 上的显存峰值与分辨率/时长基本无关（23.8–24.0 G），瓶颈是固定开销的文本编码器 | 544×960 23.87 G、720×1280 23.86 G、15 秒 362 帧 22.70 G、480×832 24.01 G；社区数据称 32B 编码器吃 15.7 G | 换 Qwen3VL-4B 直接失败：`mat1 and mat2 shapes cannot be multiplied (100x2560 and 5120x5376)`，缺投影层，未做成功替换 |
