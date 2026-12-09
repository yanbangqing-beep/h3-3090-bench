# X 上待挖的候选（2026-12-07 夜，尚未实测）

目标方向的「有趣模型/提示词」排队，按可验证性排序：

1. **h3-ncnn-vulkan**（@nookwright 2129078320205537713 转述）：不用 PyTorch/CUDA，只用 Vulkan 跑 H3，给没 CUDA 的机子（AMD）。他自己给的数：384×256、2.3 秒带音频，全流程约 18 分钟，其中加载占 5 分钟。→ 对我们是纯负面对照：3090 同尺寸秒级。可做「同样 2 秒片，Vulkan 18 分钟 vs 3090 十几秒」的对比，但需先在 3090 上装 vulkan 版验证，成本不低。
2. **CodecOPSD-H3-Ref2VA LoRA**（@HuggingModels 2129752004864118997）：HF 上 9.6k 下载，Ref2VA 的 LoRA，宣称「精确可控」。→ 可查是否兼容我们的 int8 convrot + Spark 2 步栈。
3. **@PixelAigc pi-H3 1.5v 真机表**（2129379077337596413）：RTX 3060 12GB + i5-6500 + ComfyUI 0.45.3 + Python 3.13，4 步 768p、输出 1920×1080。→ 12 GB 卡的对照样本，可用来验证「我们 3090 的 23.3 GB 峰值不是配置问题」。
4. **@nagi_aiwatch 成本帖**（2129903933502202250）：4090 单卡 5 周 3686 本、电费 3.82 美元（图 2080 / 视频 749 段 93 分钟 / 配音音乐 857）。→ 可作为「本地成本」话题引子，但要注明是第三方数据。
5. **@superfang119 tela 宣传**（2129421209641332756、2128693062339903584）：12 GB 卡 40–86 秒、显存砍半、6 GB 可流式。→ 与我们实测（3090 上 MINIMINI 没省显存）有张力，等 tela A/B 出数再对照。

发帖口径：第三方数字必须标「他说的」，自己的数才当实测；同一个尺寸/步数/时长才做对比。

## 2026-12-08 外部来源扫到（未经我实测，引用时标来源）
- **`sfumato-ai/ComfyUI-Tela`**：`Load MiniMax-H3 W4A4 (Tela)` 节点，用 ctypes 直调 `libtela_w4a4`，不编译、不锁 libtorch ABI，**11.9 GB vs int8 21.0 GB（−43%）**，可直接塞进现有 H3 / Ref2VA / Spark-H3 / piFlow 工作流。→ 对「想在自己的 ComfyUI 里跑小显存」是现成解。https://huggingface.co/sfumato-ai/MiniMax-H3-INT4
- **W4A8 与 W4A4 共用同一个 11.77 GB 文件**：`--quant dit=w4a8` 只是切执行路径（INT4 权重 × INT8 激活），显存同样 ~11.9 GB，卖点是细节保真。所以我本地那份 int4 文件本来就支持两种执行。
- **`dit/minimax-h3-fl2va-int4.safetensors` 11.78 GB 存在**（per-modality 音视频校准，`H_bal = H_v/tr(H_v) + 0.15 * H_a/tr(H_a)`，`av15_c4` 对角缩放 ≤4×，晚段音频 SwiGLU 盲区 blocks.41..49.mlp.fc2 被补上）。我本地 FL2VA 只有 int8 19.5 GB 版。
- **量化保真代价（官方自测，4090）**：W4A8 Ref2VA 对 21 GB INT8 oracle 平均 **21.13 dB PSNR / 0.7214 SSIM**；NVFP4 出图 15.55 dB / 0.7351 SSIM。
- **TeaCache 音频安全版**：`--step-cache tea --step-cache-thresh 0.30`，护住 24% warmup + 20% cooldown、对 video/audio 双 gate，零额外显存，15.1 s FL2VA 语音镜头上 **1.62×（W4A8，27.85 dB）到 1.96×（W4A4）**。
- **3090 隔离 GEMM**：W4A4 在 3090 上 337.5+ TOPS（4090 为 1004 TOPS）。
- **第三方 5090 实测**（alfw.ai）：DiT 采样 26.5–27.4 s（5 次），server 模式带缓存全程 **31.17 s**；新 prompt 36.41 s（文本编码 4.7 s）；一次性模式 warm 40.28 s / cold 43.03 s。
- 注：`x_search` 这一轮仍是 degraded（返回「X was unreachable」，由网页检索代答），以上均来自 GitHub/HF/新闻页，不是 X 帖原文。

## 2026-12-08 少步数/加速方案盘点（H3 生态，外部资料，未自测）
同一件事现在有五家在抢：把 H3 的 32/50 步压到 4–8 步。差别在「能不能进 ComfyUI」和「要不要动基座」。

| 方案 | 步数 | 形态/大小 | 能否进 ComfyUI | 来源 |
| --- | --- | --- | --- | --- |
| pi-H3 1.5 DWD adapter | 2 / 4 | DiT 权重重写 adapter，只能 :fold 到未量化基座 | 能（本地在跑） | 本地实测 |
| larryvrh MiniMax-H3-Turbo-Lora | 4–8（推荐 6–8） | LoRA，v4 step600 EMA，strength 1.0，scheduler simple | 能 | https://huggingface.co/larryvrh/MiniMax-H3-Turbo-Lora |
| AnyFlow 2.0（NVIDIA dc-ai） | 4 | 5 个 BF16 LoRA，.pt，Apache 2.0 | **不能**（无 ComfyUI 节点/无 safetensors），要 py3.11 + cu128 + 多卡 torchrun | https://huggingface.co/dc-ai/AnyFlow2-LoRA-Collections |
| HyperFlow（Video Rebirth） | 8 | PEFT LoRA rank256/alpha256，316 模块，**2.8 GB**，双时间条件 (t,r) | 走 diffusers Modular Pipeline | https://github.com/Video-Rebirth/hyperflow |
| MiniMax-H3-PTD-LoRAs | 4 / 8 | 社区 LoRA，自称保运动/多样性、抗模糊 | 能（plug-and-play） | https://discuss.huggingface.co/t/community-release-minimax-h3-ptd-loras-4-step-8-step-video-generation-accelerators/190841.md |
| TaoMate-H3-FL2VA（Taolive） | 3 | 3 步 LoRA + 流式 KV cache，480p/768p/1080p 连续长生成 | 否（自家 runtime） | https://huggingface.co/TaoLiveAIGC/TaoMate-H3-FL2VA |

质量口径（都是厂商自报，别当实测）：AnyFlow 4 步 VBench 85.45 vs 32 步 teacher 84.95 vs PDMD 85.72；音频同步 JavisScore 0.1980 vs teacher 0.1871。

**其它值得注意的专用 LoRA**
- `LiconStudio/Minimax-H3-VBVR`：149 MB rank-16，I2V 用，专治多物体复制/穿插/动作顺序错乱；元数据基座写 `minimax_h3_fl2va_bf16`，要挂在 FL2VA 基座上。6 组同 seed 对照带首帧与提示词：https://huggingface.co/LiconStudio/Minimax-H3-VBVR
- `fal/MiniMax-H3-Realism-People-LoRA`：人像/皮肤/手持感，触发词 `r34l1sm`，1.0 强度（0.6–0.8 轻量），只动共享 attention，T2V/I2V/R2V 通用；19 组同 prompt 同 seed 对照：https://huggingface.co/fal/MiniMax-H3-Realism-People-LoRA
- `lightx2v/MiniMax-H3-Prompt-Rewriter-LoRA`：Qwen3.6-27B 上的提示词改写 LoRA，短文 → H3 结构化音视频描述（T2VA 已发，FL2VA/Ref2VA 在路上）：https://huggingface.co/lightx2v/MiniMax-H3-Prompt-Rewriter-LoRA

**选题库（可直接发）**
1. 「五家少步数方案对照」——只有一列是「能进 ComfyUI」，这个事实本身就是信息。
2. 「AnyFlow 2.0：指标最好看，但你现在装不上」——VBench 反超 teacher 却无 ComfyUI 节点，multi-GPU torchrun。
3. 「Licon VBVR 治的是哪种崩」——多物体复制/穿插/动作顺序，带 6 组同 seed 对照。
4. 「提示词改写 LoRA 值不值」——可以拿我本地 case50/46 的改写做对照。

## 2026-12-08 已互动
- 主帖（w6a8 中间档实测，配图同帧对照）：https://x.com/qing392372/status/2130121906624119211 ，仓库链接回帖 2130122046592233801。
- 回 @mschinamodel 的 tela 帖（2130115325257760795，他给 5070 Ti 129→45.51 s、4090D 31.62 s）：https://x.com/qing392372/status/2130122446233583740 —— 给 3090 的反例：ComfyUI int8 40–41.5 s、tela int8+adapter 42 s、tela int4 36 s，加速比到不了 2.8x。
- 观察：tela 相关讨论正在升温（@YuuriAmemiya 已改用 tela 为主、@superfang119 在回答 DWD adapter 来源、@HackCooking 发 tela 短视频）。@superfang119 那条「DWD 权重来自 pi-H3」的回复串是最可能的互动点。
- 回 @superfang119 的 DWD 回复串（**他不是 tela 作者**，见下） 2130102103972745542：https://x.com/qing392372/status/2130122738287226929 —— 3090 复现其 ComfyUI 40.5 s vs tela 39.8 s 的口径（我们 40–41.5 s / 42 s），并补 w6a8 中间档 34.3 s + tela 拒绝 w6a8 的 shape 证据。
- 回 @aigcgu 的提问（2129944994010304671，问「和满配满跑差在哪、短视频站看得出来吗」）：https://x.com/qing392372/status/2130123071042338833 —— 说明 bf16 满配没跑（62 GB 塞不进 24 GB），只给解码层（26.3 dB / 高频 4.1 vs 7.6）与量化层（w6a8 21.98 dB、int4 15.93 dB）的可比数据，并把「看不看得出」交给他自己按站内码率压一遍。
- 回 @fanju_ai（2129939912464163306，他给的建议「想要遵循度高用 int4 编码器」）：https://x.com/qing392372/status/2130123264303444404 —— 承认省时间有限（tela int4 36 s vs ComfyUI int8 40–41.5 s），指出两边编码器不同（tela qwen3vl int4 14.7 GB vs ComfyUI nvfp4），把遵循度差异归因到编码器精度的假设抛回去让他确认。

## 2026-12-08 10:24 发布后 20 分钟读数与置顶尝试
- 主帖 2130121906624119211：1 条回复（自己的仓库链接回帖）、0 赞、0 转发；粉丝仍 6。对 6 粉账号属于正常冷启，说明单发帖拉粉效率低，主要靠回复别人的串。
- 尝试把新帖置顶替换 2129883096484823220（旧的「3090 单卡全表」）：菜单项 `Pin to your profile` 可点、点后菜单关闭，但**无确认弹窗、刷新后仍是旧帖置顶**，`Edit profile → Pinned` 未变。结论：这条路径在自动化里不生效（可能需要先 unpin 再 pin，或确认框不在 role=dialog 内），别再重试同一操作。

## 2026-12-08 身份核对：@superfang119 不是 tela 作者
- tela 仓库是 `sfumato-ai/tela`（Bare-metal C++20/CUDA engine），实际作者是 **Francesco Saverio Zuppichini（GitHub `@FrancescoSaverioZuppichini`，X `@FraZuppichini`）**，PR #154（AnyFlow 2.0 4-step）、#117（FastH3 Omni）都由他提交；权重仓也是 `sfumato-ai/MiniMax-H3-INT4`。
- **@superfang119（方知微，3,190 关注者，3,279 帖）是第三方实测者**：bio 写「MiniMax H3 工业制片 & 本地全栈应用主理人，用 96GB 卡替你跑透百组极限压测」；他的帖子里说「反馈后作者 12 小时重写底层翻盘」，并致谢 `@FraZuppichini` —— 明确把自己放在使用者/测评者位置。
- 我此前把他称为「tela 作者」是错的，已在笔记与本条内更正；回复里的措辞本身没有问题（没有写「你们做的 tela」），但内部笔记口径要改。
- 2026-12-08 10:28 回 @fanju_ai 的两条新评论（2130125093028462746「影响的是提示词遵循度，已不用 nvfp4，视频解码器也能换更快的」+ 2130125214575177908「可以省几十秒」）：https://x.com/qing392372/status/2130127302163833342 —— 承认我全部 ComfyUI 数字都是 nvfp4 编码器跑的（换 int4 会慢、遵循度更好，这是我未对照的变量），并反问更快的视频解码器是哪个。
- 待办：**编码器精度对照实验**（ComfyUI nvfp4 TE vs int4 TE，同 seed）——能同时回答 @fanju_ai 与 @aigcgu，是最有价值的下一篇素材。
- 2026-12-08 10:30 编码器可用性核查（答复 @fanju_ai 的「用 int4 编码器」建议）：https://x.com/qing392372/status/2130127793933410458
  - Comfy-Org/MiniMax-H3 的 `text_encoders/` 只有三档：`qwen3vl_32b_minimax_h3_bf16` 51,506,295,256 B、`..._int8_convrot` 27,141,342,152 B、`..._nvfp4_awq` 15,687,142,551 B。
  - int4 那档 14,725,124,160 B 只在 `sfumato-ai/MiniMax-H3-INT4/text_encoders/`，是 tela 的 W4A8 布局，ComfyUI 读不了（同 qkv 布局问题）。
  - 结论：24 GB 卡上 ComfyUI 侧想换掉 nvfp4 只能上 int8_convrot，而它 27.1 GB 单独就超整卡 → **ComfyUI 侧不存在干净的「编码器精度 A/B」，int4 编码器是 tela 专属路径**，跨引擎比较必然混入引擎差异。此前的「待做对照实验」据此关闭为「受制品约束，不可做干净对照」。

## 2026-12-09 复核的回复目标池（按赞数，均已确认是 H3 相关）
| 账号 | 帖子 | 赞 | 已回复 | 可用角度 |
|---|---|---|---|---|
| @x_cassielcai | 2130142829896663449 | 789 | 是（接力动作拼接） | 接力里的机位与时间跳跃 |
| @PixelAigc | 2129963818218557735 | 596 | 是（4 vs 8 步熵差） | pi-H3 步数与画质 |
| @HanshengCh | 2128325425235730776 | 572 | 是（3090 ref-2step 基线） | pi-H3 1.5 端到端 |
| @LoveUolanda | 2130361798436294689 | 179 | 是（tela 3090 42 秒） | tela 量化与 adapter 互斥 |
| @goan999999 | 2130571440114262238 | 17 | 否 | 他用 Codex 从分镜到成片，可给 H3 单镜耗时对照 |
| @Superxppxpp | 2130578899948233131 | 2 | 是（道具连续性） | 道具左右手锁定 |
