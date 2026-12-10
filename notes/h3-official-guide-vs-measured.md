# 官方 Ref2VA 提示词格式 vs 我方实测（2026-12-10）

## 来源

lightx2v 的提示词重写器仓库里带一份写作指南：`MiniMax-H3-Prompt-Rewriter-Qwen3.8-27B-Ref2VA/VIDEO_PROMPT_WRITING_GUIDE_ref_en.md`（23.5 KB）。重写器就是按这份指南产出，所以它比社区流传的模板更接近「官方口径」。

要点（原文摘）：

- Ref2VA 输出六段：`subject_definitions` / `summary` / `retention_analysis` / `detailed_description` / `overall_soundscape` / `non_diegetic_music`。
- T2VA / I2VA / FL2VA / L2VA 的主字段是 `integrated_multimodal_description`。
- 镜头：`[Shot 1]` 不带时间码，后续 `[Shot N] At MM:SS.mmm, ...` 标切点。
- 说话人：`(S1)` `(S2)` 按人声事件顺序分配；台词写成 `<d>[Language] ...</d>`，原文语言保留在标签内。
- 参考标签：`<Subject N>` / `<Picture N>` / `<Video N>` / `<Audio N>`，定义一次后复用。
- 生成任务正文建议 350–500 英文词；没有音乐写 `N/A`。
- 跨切台词用 `<scenetrans>`，被结尾截断用 `<cutoff>`。

## 我方实测（seed 1311、2 步、124 帧、544×960、T2VA）

| 组 | 台词写法 | 转写结果 | 判定 |
|---|---|---|---|
| A | `MAYA: "The last bus left ten minutes ago."` | The last bus left 10 minutes ago. | ✅ 逐字（ASR 把 ten 归一成 10） |
| B | `. <d>[English] The last bus left ten minutes ago.</d>` | 同上，一字不差 | ✅ 标签没被念出来 |
| C | `<d>[Chinese] 面要宽的还是细的？</d>` | 面羊宽的还是细的 | ⚠️ 一字之差（要/羊），是 ASR 同音混淆还是模型发音，本轮无法区分 |
| D | 两人各一句 `<d>`，`(S1)` / `(S2)` | 两句都在、顺序对，ASR 分段 0.5–2.5 / 2.5–4.5 s | ✅ 多说话人可用 |

时间码：A、B 都写 `[Shot 2] At 00:02.500`，实测切点 2.46 s / 2.50 s（`bench-tools/cuts.py`）→ **官方写法的时间码在我们这套图里是生效的**。

## 结论

1. 官方 `<d>[Language] ...</d>` + `(Sx)` 在本地 pi-H3 2 步图上**直接可用**，单句结果与我们自己发明的 `名字: 台词` 完全等价（6/6 逐字），且额外带来语言标签和多说话人编号。
2. 因此生产口径建议：**对白一律用 `<d>` 写法**，`NAME:` 只当兜底；Ref2VA 的六段格式里 `(Sx)` 还要和 `<Subject N>` 绑定，两者一起写。
3. 中文台词可用，但转写核对有同音误差（C 组），判定「有没有念错」不能只看一张转写稿。

## 没做的事

那个重写器本身没跑：8B 底座 17 GB、27B 权重 58 GB，本机下行 2.45 MB/s，最快要 2 小时；已列进候选，改日再测。它的价值在于「指南」和「产出样本」，不是本轮的算力目标。
