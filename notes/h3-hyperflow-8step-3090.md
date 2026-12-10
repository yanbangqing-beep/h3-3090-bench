# 第三方 HyperFlow 8 步 LoRA 在 3090 上（2026-12-10 实测）

背景：pi-H3 之外还有一条加速路线——Video Rebirth 的 HyperFlow 8 步 LoRA（经 drbaph 转 ComfyUI 版）。
用的文件是对应 pruned 基座的 `minimax_h3_hyperflow_8step_v1.0_comfyui_pruned_bf16.safetensors`（3.64 GiB），
基座沿用本地 pruned int8，`LoraLoaderModelOnly` + `BasicScheduler(simple)`，其余不变。

## 结论

| 步数 | 墙钟（常驻） | 运动能量（帧间差均值） |
|---|---|---|
| 8 | **60.0 s** | 6.61 |
| 4 | 36.0 s | 5.52 |
| 2 | 24.0 s | 2.97 |

544×960、124 帧、euler/simple、同 seed 1209、同 prompt。

- 时间基本线性：约 6 s/步 + 12 s 固定开销。
- 同样 2 步，pi-H3 2 步 + DWD 是 18.0 s，HyperFlow 是 24.0 s——**pi-H3 仍是最快的 2 步路线**。
- 运动能量随步数单调上升（2.97 → 5.52 → 6.61），说明低步数不是「不能动」，是幅度小；这和 pi-H3 2 步的结论一致。
- 陷阱：pi-H3 的 `DWD Decode` 节点要求模型被 LakonLab adapter 打过补丁，换 LoRA 后直接报
  `No DWD pixels for this latent: connect the sampler's output from a model patched with a LakonLab ...`，
  必须换回普通 `VAEDecode`（视频 VAE），解码路径不同，所以上表只比时间与运动能量，不比 PSNR。

复现：`tools/run-hyperflow.py`（改 LoRA、scheduler、解码三处，其余复用 2 步工作流）。
