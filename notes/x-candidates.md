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
