# 3090 上继续压 H3 的三条外部路线（2026-12-07 调研，尚未实测）

本机基线：ComfyUI 0.46.0，torch 2.12.1+cu130，sm_86，`/media/hunter/文档` 131 G 空闲；现网配置 `minimax_h3_fl2va_pruned_int8_convrot` 19.5 GB + Spark 2 步。

## 1. felipesztutman/MiniMax-H3-W4A4（最贴近本机）

50 个 transformer block 全部 W4A4（SVDQuant 血统，nunchaku 跑真 int4 GEMM），作者明说「跑的是一张 4090，落脚点是 3090」。作者给的读数：

| build | 单步去噪 | 整条 | 常驻显存 | 峰值 |
| --- | --- | --- | --- | --- |
| int8 weight-only + block offload（基线） | 14–15 s | ~950 s | 流式 | ~20 GB |
| W4A4，AdaLN 流式 | 8.0 s | 624 s | 13.0 GB | 18.6 GB |
| W4A4，AdaLN 折成查表 | 3.65 s | 408 s | 14.0 GB | 19.6 GB |

50 个 block 的校准在这张卡上花了 24 分钟；作者称 8 场景按眼看的画质没掉。

**卡点已解（2026-12-07 实测）**：

- PyPI 上的 `nunchaku 0.16.1` 只是 Python 包（`py3-none-any`），不带 kernel；kernel 在 GitHub Releases 的 wheel 里。
- release 列表要跟进 301 重定向（`api.github.com/repositories/884123664/releases`）。`v1.3.0dev20260306` 共 28 个 asset，**包含** `nunchaku-1.3.0.dev20260306+cu13.0torch2.12-cp312-cp312-linux_x86_64.whl`（132 MB），与本机 python 3.12.3 + torch 2.12.1+cu130 精确匹配。
- 下载走 `https://gh-proxy.com/https://github.com/...`（直连约 50–200 KB/s，代理 61 s 下完 132 MB）。
- 安装：`PYTHONPATH=/tmp/pipdst .venv/bin/python -m pip install --target /tmp/nunck --no-deps --no-index <wheel>`（本机 venv 无 pip，用解包出来的 pip 做引导）。
- 导入：`PYTHONPATH=/tmp/nunck:/tmp/minideps` 下 `import nunchaku` 成功，`_C.ops` 暴露 `gemm_w4a4` / `quantize_w4a4_act_fuse_lora` / `attention_fp16` 等；sm_86 通过（`setup.py` 的 `get_sm_targets()` 白名单里本就有 `86`）。
- 还差一步：跑真实模型要 W4A4 权重 + `sztlink/h3-consumer-bench` 的 loader（build diffusers 模块化 H3 pipeline 分支、替换 300 个 block linear、预计算 AdaLN 表、视频 VAE leaf-offload）。

## 2. Video Rebirth HyperFlow H3 Flash

第三方把 31B 基座压到 13.7B：fl2va 砍 3 个 block（6/21/22）+ 102 层低秩分解，ref2va 砍 1 个（block 9）+ 114 层分解；180 层做 W8A8 INT8 加块对角 Hadamard 旋转（convrot）；双时间条件 (t, r) 支持 4/6/8 步无 CFG。GGUF Q3_K_M 7.2 GB → Q8_0 14.9 GB，Q4_K_M 9.1 GB，24 GB 卡跑 768p。仓库带 `hyperflow-two-time.patch`，运行时三选一：ComfyUI / Unsloth Studio / stable-diffusion.cpp。

**注意**：权重继承 MiniMax H3 社区许可，协议把欧盟、英国、韩国、美国列为例外地区。

## 3. torenyx/minimax-h3-inference-lab

2 / 4 张 3090 或 4090 的 15 秒（362 帧 24fps）读数，INT8 ConvRot + SageAttention 2.2.0，Turbo 6 步 1344×768、PDD 8 步 768×1344：

| GPU | 栈 | Turbo 去噪 / 总 | PDD 去噪 / 总 |
| --- | --- | --- | --- |
| 2× 4090 | torch 2.5.1 · cu124 | 318.66 / 451.96 s | 421.14 / 538.73 s |
| 4× 4090 | torch 2.5.1 · cu124 | 246.73 / 330.19 s | 302.10 / 387.61 s |
| 2× 4090 | torch 2.9.1 · cu130 | 296.01 / 438.68 s | 391.83 / 513.16 s |

## 旁证：WhichH3 的 3090 表（含模型加载与文本编码，单条整条耗时）

416×256 10 秒约 1 分 36 秒；960×544 5 秒 2 分 41 秒；1920×1088 5 秒 16 分 42 秒——都按默认步数、无 Spark/无 DWD，所以比我们 2 步稀疏的数字慢一个量级，不矛盾。

帖：https://x.com/qing392372/status/2129924368926925125
