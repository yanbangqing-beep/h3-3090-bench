# 20 镜模板的解剖：每镜一句「运镜 + 形变」（2026-12-10 21:36）

对 @aimikoda《Character Detail Montage》全文（`notes/prompts-inbox/aimikoda-character-detail-montage.md`，4977 字符）做的结构统计，零 GPU。

| 指标 | 数值 |
|---|---|
| 正文字符 / 词数 | 4977 / 802 |
| 编号镜头 | **20**（要求 15 秒、20 刀硬切） |
| 每镜词数（中位 / 均值 / 范围） | **22.5 / 25.1 / 14–71** |
| 每镜字符（中位） | 139 |
| 含显式运镜动词的镜 | **16 / 20**（push、whip、slide、snap、arc、locked） |
| 用同一个动词 `catches` 收动作的镜 | **16 / 20** |
| 显式写「不入画」的镜 | 3（其余用 `above the crop` / `outside the frame` 一类裁切语言） |
| 第 20 镜 | 唯一给正脸的一镜，`Hard cut to a frontal face close-up` |

## 结构

每镜是一句「哪块身体 + 景别」+「一个运镜动词」+「一个形变/连续性结果」：

```
3. Rear three-quarter shoulder detail: a tight camera arc catches the shoulder
   drawing back behind the turning head.
```

即：**一镜只写一个动作，动作收在切口那一刻**（`catches … as/beneath while …`），不留跨镜头的持续性动作。
前 19 镜全部用裁切语言把脸挡在画外，第 20 镜才硬切给正脸——这是整条片子的叙事钩子，也是我们对齐不了的部分。

## 跟我们的失败样本对照

同一作者的另一套模板（`x-mm-h3-07`，1711 字符）被我压到 9 镜、每镜一句话，实测**只给 7 镜**
（`notes/h3-shot-count-vs-beat.md`）。差别不在镜数写法，而在**每镜的细节密度**：20 镜版每镜 22.5 词、带运镜动词和形变结果；我那版每镜是一句概括。

**假设（未测）**：镜数能否兑现，跟每镜是否写足「运镜 + 形变」有关，而不是跟「要求几个镜头」有关。测试方案在 prompts-inbox 那篇里（A 原文 20 镜 vs B 压到 8 镜）。
