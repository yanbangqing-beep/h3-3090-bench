# 2026-12-11 发布计划

## 顺序与节奏（按 2026-12-10 摸到的额度：新帖 3 条/天、回复共 ~9 次）
| 时间 | 内容 | 配图 | 稿 |
|---|---|---|---|
| 09:35 | HyperFlow 8 步 LoRA 实测（229 字，**已定稿勿改**） | 无（纯文字） | drafts #8 |
| 10:20 | 三条加速路线对比：pi-H3 2 步 18.0 s / HyperFlow 8 步 60.0 s / DMD 8 步 74.1 s | `three-accelerators-1210.png` | drafts #9 |
| 11:10 | 加细节压动作：8.52→4.95（−42%）、6.95→5.02（−28%），细节版两 seed 只差 1.3% | `prompt-detail-1210.png` | drafts #12 |
| 备选（当天额度用完就顺延） | 外来提示词复现系列开篇：同场景四版，镜头语言 +18%/+45% | `library-four-1210.png` | drafts #14 |

## 回复（每条间隔 ≥10 分钟，先回互动过的账号）
- 弹药库：`notes/x-reply-bank.md` 13 组。
- 优先级：@superfang119（在写 24GB 横评、会引用我们）> @JunjunAi123 > @ArosliON > 其他。
- 只回带数字的帖，低价值跳过——额度有限（今天 6 条回复后就被限）。

## 操作禁令（今天踩过的坑）
- 正文**一次 `insertText` 写整段**；发送前回读 `innerText` 前 24 字校验。
- 弹窗回复的按钮是 `tweetButton`，不是 `tweetButtonInline`。
- `tweetButton` disabled 超过 40 秒 = 今天额度用完，不重试、不删帖重发。
- 发帖前先 `git status -sb` 看有没有未推的提交。
