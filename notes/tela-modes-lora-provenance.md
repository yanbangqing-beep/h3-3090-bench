# tela 能力矩阵 / LoRA / 权重来源（2026-12-08，全部实机验证）

环境：3090 24 GB、tela v0.5.1、`TELA_MODELS=/media/hunter/文档/pi-H3/models/tela`、`COMFYUI_MODELS=/media/hunter/文档/pi-H3/models`。

## 1. 模式（`tela render --help` + 实跑）
| 模式 | 参数 | 状态 |
| --- | --- | --- |
| 文生视频+音频 T2VA | `--prompt` | 实测多条 |
| 首帧 I2VA / 首尾帧 FL2VA / 尾帧 L2VA | `--first-frame` / 再加 `--last-frame` / 仅 `--last-frame` | **实测首尾帧**：fl2va int8 + 2 步 adapter，544×960×124f **33.1 s**（DiT 16.9 / encode 6.5 / decode 0.3） |
| 参考生 Ref2VA | `--ref <path>[:size]` 可重复；`--ref-tokens full\|codec[:drop]\|pcrg[:drop[:sigma]]`、`--ref-mask`、`--ref-vlm-drop`、`--ref-cache off\|auto\|dna` | 参数齐，未逐项测 |
| 多镜头故事板 | `--shots @storyboard.json` | 未测 |
| 概念/模组参考 | `tela refmod ...` 生成到 `$TELA_MODELS/refmods/`，render 用 `--refmod name[:strength[:copies]]` | 未测 |
| 音频 | `--audio forced\|generate\|none\|<path>`、`--shift vid/aud` | 默认生成，已用 |
| 长视频分段 | `--window-frames/--window-overlap/--window-rope local\|global/--window-blend` | 未测 |
| 局部重绘/编辑 | `--canvas`、`--mask path[:invert\|:grow=px\|:feather=px]`、`--denoise`、`--pins f0,f1`、`--keyframe-until`、`--remake`、`--facefix`、`--diff-diffusion` | 未测 |
| 出图 | `-o out.png` + image 权重 | **失败**：`blocks.0.attn.qkv_proj.weight has shape [21504, 2688], expected [21504, 5376]`（本机 `minimax_h3_image_pruned_w4a8` 与 tela 期望架构不符） |
| 常驻服务 | `tela serve [--port] [--checkpoint]` | 未测 |
| 自量化 | `tela quantize --in bf16 -o out --format int4\|nvfp4 [--hadamard 16] [--hessians][--act-scales]` | 未测 |
| 采样/精度 | `--sampler lcm\|euler\|piflow`、`--knots`、`--cfg`+`--prompt-neg`、`--quant dit=bf16\|int8\|w4a4\|w4a8\|nvfp4`、`--cuda-graph`、`--vram-budget 6g..24g`、`--gpu-limit` | 部分已用 |

## 2. LoRA：两种挂载都通
`--lora file[:scale[:fold|branch|ref]]`，可重复。

| 方式 | 基座 | 实测 |
| --- | --- | --- |
| `:fold` | int8 / BF16 | `minimax_h3_flf2v_lora_v1:0.8:fold`，544×960×48f **18.6 s** |
| `:branch` | 预量化 W4A4 | `...:0.8:branch`，日志 `lora_branch attached 208 factor pairs (147.9 MiB VRAM)`，48f **14.4 s** |

**例外**：pi-H3 这类 DiT 权重重写 adapter 只能 `:fold` 到未量化基座；`self_contained=true` 的 W4A4 上 `:fold` 与 `:branch` 都被拒（见 tela-3090.md 互斥表）。

## 3. 权重来源（按字节核对，不靠文件名）
| 本地 | 字节 / 大小 | 来源 |
| --- | --- | --- |
| `diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors` | 20,970,379,616 | **Comfy-Org/MiniMax-H3**（同名同字节），MiniMax 原厂 convrot 量化方案的重打包 |
| `tela/diffusion_models/minimax-h3-ref2va-int4.safetensors` | 11,773,628,456 | **sfumato-ai/MiniMax-H3-INT4**（tela 作者）；header `format=tela_w4a4_v1, group_size=256, rank=32, hadamard=walsh, smooth_alpha=0.5, self_contained=true` |
| `tela/text_encoders/qwen3vl_32b_minimax_h3_int4.safetensors` | 14,725,124,160 | 同上仓库；header `format=tela_qwen3vl_w4a8_v1, calibrator=native_full_hessian_gptq, act_scales=qwen3vl-act-scales.safetensors` |

原厂全量：`MiniMaxAI/MiniMax-H3` ref2va transformer 13 分片 ≈ 66 GB + 视频 VAE 10.4 GB；Comfy-Org 另有 `ref2va_bf16` 66.3 GB、`pruned_bf16` 40.2 GB、**`pruned_w6a8` 15.98 GB**、`pruned_fp8_scaled` 20.96 GB。

3090 上的档位排序（按显存）：int4 11.0 GB（无 adapter）< w6a8 16.0 GB（未试用）< int8 21.0 GB（当前，可挂 2 步 adapter）。

**修正一个我先前说错的判断**：我说过「w6a8 在中间，理论能挂 adapter」。分引擎看要拆开：

- **tela**：fold 明确要求 *INT8/BF16 base*。w6a8 同样是预量化权重，按 `self_contained` 那一套逻辑，tela 上大概率会被同样拒绝——中间档救不了 tela 的 adapter 问题。
- **ComfyUI**：DWD adapter 是图里的 `Load LakonLab Adapter` 节点在 Python 侧打补丁，不是 tela 的 fold 机制。所以 ComfyUI 上 int8+adapter 能跑，w6a8+adapter **有可能也能跑**（未验证），这才是中间档真正可能的落点。

要验证只需两步：下 15.98 GB 的 `pruned_w6a8`，把 ComfyUI 图里的 UNETLoader 换掉、adapter 节点不动，跑 544×960×124f 2 步。

`sfumato-ai/tela` 仓库 API 返回 401（私有）；二进制来自 GitHub release。
