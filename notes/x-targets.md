# X 互动对象清单（2026-12-11 整理）

## 已建立对话（回复过、被回过）

| 账号 | 他们的点 | 我们接的角度 |
|---|---|---|
| @GalkaMudzin | 台词/口型漂移、锚点 | 880 Hz 锚点 0.03 秒、画面与声音各自漂 |
| @superfang119 | 单点时间码 1.5 帧级命中 | 多刀误差 0.1–1.1 秒、每 seed 变形态 |
| @sep_is_heim | DiT keep 语义、LoRA | 编码 1.02 秒、剪枝零收益（已认错 keep 理解） |
| @eternityspring | UltraFrame 省显存 | 只省 0.85 G、慢 12 秒、更软 |
| @sunbaolong_2001 | CodecOPSD 376→156 秒 | 3090 上 72 vs 72，疑加速来自 4 步 turbo |
| @fanju_ai | 参考视频驱动 | 参考视频吃掉切点锐度，时间码失效 |
| @skywarmzz | — | 待观察 |

## 待接触（内容相关、粉丝量更大）

- @RyanLeeMiniMax（MiniMax 官方向，已关注）
- @Dlife2026（显存/VL 相关，已回过一次）
- 搜索词：`"MiniMax H3" (ComfyUI OR 3090) min_faves:40`、`H3 ref2va`、`H3 时间码`

## 规矩

- 只回复能补数据或纠正对照组问题的帖，不刷"太强了"。
- 每条回复必须带一个自己测过的数字。
- 回关只给真实互动过的人，Following 不再扩。

## 演示片传输通道（2026-12-11 打通）

1. 家里机器已挂 CloudFS：`~/阿里云盘`（fusermount，可写）。
2. 拷贝：`cp <mp4> ~/阿里云盘/影视/_x-media/`，等几秒同步。
3. Mac 端从 `/Volumes/dav/阿里云盘Open/影视/_x-media/` 取，落到 `output/x-media/`。
4. md5 与家里一致才算成：`tsG-3cut-wide.mp4` 52b004a4…、`tsQ-10s-3cut-s7.mp4` 259e8bb5…。
5. 发带视频帖：`/tmp/x-post.json` 的 `image` 直接填 mp4 路径，`tools/x-post.js` 已支持（`isVideo` 分支、最长等 150 秒转码）。发完用 DOM 的 `video` 元素确认真的挂上了。
