# 改时长 = 重抽，不是续写（3090 实测，2026-12-09）

- 同参考 `ast_1987df0c4d8c4f918246ae439e728749`、同 prompt、同 seed 1209、4 步、544×960。
- 3 秒版 `tmp/prompt-speed/slow.mp4`（73 帧）vs 6 秒版 `dur6.mp4`（158 帧），只比前 73 帧：

| 帧号 | PSNR (dB) |
|---|---|
| 0 | 12.32 |
| 12 | 11.58 |
| 24 | 11.35 |
| 36 | 10.84 |
| 48 | 10.91 |
| 72 | 10.91 |

- 与「换 seed」基线（12.60 dB）同量级 → 时长和步数一样是重抽：**开头就不同**，不存在「6 秒版的前 3 秒」。
- 生产含义：3 秒试片的结论只能用来判断「提示词会不会出东西」，不能当长片的预览；要长片就直接按目标时长跑。
- 另：`generate_video` 接口不允许 `first_frame` 与 `reference_images` 同时给（报 `Choose either first/last frames or reference images.`），所以「首帧 vs 参考谁占主导」没法在接口层做对照。
- 对比视频 `tmp/prompt-speed/cmp-dur.mp4`（左 3 秒版 / 右 6 秒版前 3 秒，drawtext 白色像素 897 / 1559 确认渲染）。
