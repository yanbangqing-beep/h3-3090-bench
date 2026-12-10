# 2026-12-11 发布计划

## 已知约束（12-10 实测）
- 新帖触达≈0（近 6 条 0 回复 0 转推 0–1 赞）；关注来自回复。**新帖 2–3 条封顶，其余额度给回复。**
- 回复额度：一次窗口约 6–10 条，被限后 50–70 分钟恢复（13:11→14:18、15:36→16:28）。
- 正文权重上限 275（中文算 2），发前用 `sum(2 if ord(c)>0x2000 else 1 for c in text) <= 275` 自检。
- 卡片 1080×1350，用 `tools/card.py`；正文与卡上文字**全中文**。

## 09:00 先做（线程收尾）
- 续写线程第 3–11 段：打开 https://x.com/qing392372/status/2130992195364671742 → 回复 → 等 6–8 秒 →
  到 profile 确认新帖出现再发下一段；**间隔 ≥60 秒**，失败一次就停。
- 11 段全成链后 pin 这条线程（替换 12-07 的 `2129883096484823220`）。
- 然后按下面顺序发当日新帖（线程当天不再额外发第 2 条长内容）。

## 顺序
| 时间 | 内容 | 配图 | 稿 |
|---|---|---|---|
| 09:35 | HyperFlow 8 步实测（229 字，定稿勿改） | 无 | drafts #8 |
| 10:20 | 三条加速路线：2 步 18.0 s / HyperFlow 60.0 / DMD 74.1，榜单差 0.6% | `accelerators-5clips.png` | drafts #18（268 权重） |
| 11:10 | 无限接力接不上：接缝 2.2 倍、前缀没吃进去、旋钮无效 | `prefix-relay-fail.png` | drafts #19（262 权重） |
| 备选 | 第三方动漫 LoRA 挂 2 步适配器：画面变了风格没变、+50% 墙钟 | `third-party-lora.png` | drafts #25（267 权重） |
| 备选 | 多角色声音靠音色描述，不靠 (S1)(S2) 标签（125/124 对 182/115 Hz） | `voice-differentiation.png` | drafts #24（271 权重） |
| 备选 | 报时间码给 4 刀、位置漂 1.12 倍（计数不可靠但时间码可靠） | `timestamp-cuts.png` | drafts #23（269 权重） |
| 备选 | 官方对白写法 `<d>`+`(Sx)` 直接生效，与名字冒号等价 | 无（或 dialogue-block 卡） | drafts #22（275 权重） |
| 备选 | 3 秒试片不省时间：时长不是密度旋钮（B 组推翻了 A 组），只有成本结构稳定 | `duration-density.png` | drafts #21（275 权重） |
| 备选 | 写 9 镜给 7 镜，但切点踩拍 5/6（40 ms） | `shot-count-beat.png` | drafts #20（263 权重） |
| 备选 | 时间码只压实不搬（+18%，峰值没挪） | `timestamps-pacing-1210.png` | drafts #17（264 权重） |
| 备选 | 外来提示词复现开篇：只改镜头语言 +18%/+45% | `library-four-1210.png` | drafts #14 |

## 回复（间隔 ≥10 分钟）
1. 先补发 @alimehdi242 的 8GB 对比（12-10 没发出去）。
2. 目标池 `notes/x-targets.md`（5 条带草稿，第 1 条 @cc6pazpo 榜单帖最值）。
3. 优先级 @superfang119 > @JunjunAi123 > @ArosliON；只回带数字的帖。
4. 30 分钟内可回的新帖优先——12-10 那次 8 分钟回 @JunjunAi123 是唯一即时互动。

## 操作禁令
- 正文一次 `insertText` 写整段，发送前回读 `innerText` 前 24 字。
- 弹窗发送按钮 `button[data-testid="tweetButton"]`；`tweetButtonInline` 会一直 disabled。
- `tweetButton` disabled 超 40 秒 = 额度用完，不重试、不删帖重发。
- 发帖前 `git status -sb` 确认没有未提交改动。
