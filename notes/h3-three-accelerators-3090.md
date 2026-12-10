# H3 的三条加速路线（3090，544×960×124 帧，seed 1209）

同基座、同尺寸、同 seed、同提示词与调度（`euler` + `simple`，shift 保持默认），只换加速器与步数。计时含整条提交到出片，不含首次模型加载。

| 路线 | 权重 | 步数 | 出片耗时 | 运动能量（帧差均值 / 峰值） |
|---|---|---|---|---|
| pi-H3 1.5 2-step adapter | `pi_h3_1_5_2step_dwd_adapter_int8_convrot` | 2 | **18.0 s** | 8.80 / 15.32（slowly 版） |
| Video Rebirth HyperFlow 8-step LoRA | `minimax_h3_hyperflow_8step_v1.0_comfyui_pruned_bf16` | 8 / 4 / 2 | 60.0 / 36.0 / 24.0 s | 6.61 / 5.52 / 2.97 |
| MiniMax DMD 8-step turbo | `minimax_h3_dmd_ref2va_8step_turbo_pruned` | 8 / 4 / 2 | 74.1 / 36.0 / 24.0 s | 8.48 / 7.11 / 7.51 |

## 结论
- **2 步冠军仍是 pi-H3**：18.0 s，比其余两条 2 步（24.0 s）快 6 s，且 6 s 正好是固定开销差，不是巧合 —— pi-H3 每步约 3 s，另两条每步约 6 s。
- **第三方 8 步 LoRA 按 2 步跑，掉的是运动**：DMD turbo 8 步 8.48 → 2 步 7.51（−11%，但峰值 16.9 比 8 步 17.82 只低 5%）；HyperFlow 8 步 6.61 → 2 步 2.97（−55%，画面基本停住）。**HyperFlow 不能用 2 步，DMD 勉强可以**。
- **同 8 步，HyperFlow 比 DMD turbo 快 14 s**（60.0 vs 74.1）。
- 按「每秒出片成本」算：2 步 18 s = 0.145 s 采样/帧；8 步 60 s = 0.484；DMD 8 步 74 s = 0.597。

## 复现
```
python3 tools/run-hyperflow.py --url http://127.0.0.1:8188 --steps 8 \
  --lora minimax_h3_dmd_ref2va_8step_turbo_pruned.safetensors --prefix dmd8 --seed 1209
```
（脚本名沿用 hyperflow，实际是「换任意第三方 LoRA + 指定步数」的通用跑法。）
运动能量：`av` 解码灰度帧后求相邻帧绝对差均值/峰值。
