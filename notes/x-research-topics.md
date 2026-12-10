# X 上值得跟进的话题（2026-12-10 抓取）

筛选标准：能被我们用 3090 实测证伪或补数据；纯转发/纯教程不列。

## 1. 多参考图合成一张再进 Ref2VA（@PixelAigc，2026-12-10）
- 原帖：https://x.com/PixelAigc/status/2130682222696960214
- 说法：把所有参考图拼成一张再喂 Ref2VA，提示词按 H3 参考生视频格式写；「首 2 帧删除」，2 步跑。
- 我们的角度：**能不能用一张拼图替代多图参考**，会省多少显存/时间；「首 2 帧」是不是真的坏帧（可用逐帧 PSNR 对首帧比）。可证伪、成本 3 次生成。

## 2. ncnn-vulkan 跑 H3（@superfang119 转发 nihui，2026-12-10）
- 原帖：https://x.com/superfang119/status/2130881070270984224 （转 nihui）
- 说法：A 卡/老卡也能跑 H3，640×352 约 5 秒有声视频，显存预算 2.25 GiB。
- 我们的角度：跟 3090 的 23.3 GB / 544×960 构成「同一模型三档硬件」对照表；可问一句 640×352 出的片子能不能直接进 1080p 流程。

## 3. FLUX 3.1 Video 的「听话」之争（@calark2020，2026-12-10）
- 原帖：https://x.com/calark2020/status/2130829847782216023
- 我们的角度：我们有一组「提示词控制精度」数据（4 步 2.05× vs 2 步 1.47×），可以补一条：**听话程度也随步数掉**，不只是模型换代的问题。

## 4. Muse 六段式提示词 Skill（@DeepSeek1017，2026-12-10）
- 原帖：https://x.com/DeepSeek1017/status/2130885487162441925
- 我们的角度：六段式 vs 我们的「一句结论 + 数据 + 限制」写法，本质都是给模型稳定的槽位；可做一次 A/B（同 seed，六段式 vs 自由写法，比运动量与首帧符合度）。

## 5. 12GB 卡跑 1080p 124 帧（@superfang119，2026-12-09）
- 原帖：https://x.com/superfang119/status/2130874171727229128
- 已有交换：我们把 DWD 保真度实测给他（26.2/26.4/26.6 dB、拉普拉斯方差 4.2 vs 8.1、显存不变）。
- 下一步：他在拆 12GB 预算的遥测，我们可以在他把账发全后补 24GB 侧的对照。

## 渠道：Awesome MiniMax H3（2026-12-10 发现）
- 仓库 `ZeroLu/awesome-minimax-h3`，在 `ruanyf/weekly` issue #11185 自荐；收录「完整原始 prompt + 结果视频 + X 原帖链接」的社区案例，按 6 类归档，README 由 `scripts/build-readme.sh` 从 `data/community-x-minimax-h3-cases.json` 生成。
- 数据格式（每条）：`id / category / title.fallback.{zh,en} / prompt.originalLanguage + fallback / src(videos/generated/x.p4) / media / source{tweetUrl, author.name, author.username, archivedAt, promptStatus} / readmeVideoUrl`。
- 提交方式：fork → 放视频到 `videos/generated/`（长边 ≤1280、H.264+AAC、faststart）→ 追加 JSON → 跑 `scripts/build-readme.sh` → PR。已 fork 到 `yanbangqing-beep/awesome-minimax-h3`，本地副本 `tmp/awesome-minimax-h3`。
- 已备好案例包：`notes/x-case-awesome-h3.json`（id x-mm-h3-09，一句 vs 加细节同 seed 对照）+ `tmp/prompt-len/x-mm-h3-detail.mp4`（466,610 B，544×960，3.04 s）。**等明天的 X 帖发出后把 `tweetUrl` 填上再开 PR**——该库要求来源是公开原帖。
- 顺手发现的缺口：我们的 note 从来不存提示词原文，都是「一句话描述」。要进这类库、或让别人复现，必须存逐字 prompt。
