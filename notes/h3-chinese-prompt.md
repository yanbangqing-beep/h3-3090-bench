# 中文提示词能不能用（3090 实测，2026-12-09）

- 对照：同参考、同 seed 1209、4 步、544×960×3 秒。
  - 英文：`A young man in a pale grey robe walks slowly and gently toward the camera, calm and deliberate steps, soft ambient courtyard sound.`
  - 中文：`一个穿浅灰色长袍的年轻人缓慢而平稳地朝镜头走来，脚步从容克制，庭院里安静的环境声。`
- 结果：

| 指标 | 英文 | 中文 |
|---|---|---|
| 相邻帧差均值 | 8.45 | **12.82** |
| 峰值 | 15.32 | 22.79 |
| 平均音量 | -14.0 dB | -14.0 dB |
| 两版画面 PSNR | — | 13.03 dB（≈ 换 seed 的 12.6 dB） |

- 结论：中文指令能执行（有明确运镜动作），运动幅度比同义英文高约 1.5 倍；但两版画面差异和「换 seed」同量级，不能视为等价重述。
- 生产含义：中文可写；但把英文提示重写成中文后要重新挑 seed，别沿用英文版的 seed 结果。
- 产物 `tmp/prompt-speed/cn-prompt.mp4`。
