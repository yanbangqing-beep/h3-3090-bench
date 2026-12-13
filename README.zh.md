# 单卡 RTX 3090（24 GB）跑 MiniMax H3

一台机器、一个提示词、一个 seed，pi-H3 1.5 步数蒸馏适配器在 ComfyUI 里：5 秒带音频的片 **18.0 秒**出片，15 秒 544×960 要 **94.1 秒**，峰值都在 **22 GB** 左右，而卡只有 24 GB。权重是冷的时候，同一条 5 秒片要 **36.0 秒**。

三条最容易看错、而下面每张表都依赖的事：

| 直觉 | 实测 |
|---|---|
| 稀疏注意力省显存 | 它省的是**时间**：8 步下 2.1 倍，显存峰值不变 |
| 重启 ComfyUI 就重置了计时 | 冷启动是热态的 **2.0 倍**——那是操作系统文件缓存，不是 ComfyUI |
| 16 GB 卡跑不了 | 压到约 16 GB 照样跑完：**38.0 秒**、峰值 17.4 GB，比冷启动基线只多 6% |

**唯一一个没预料到的结果：挂了参考视频，时间码就废。** seed 42 把硬切变成渐变染色（红 1.25 起升、2.0 到峰、2.75 退完）；seed 7 干脆完全不动。同样的提示词不挂参考视频：两刀落在 **2.04 / 4.12 秒**，目标是 2.0 / 4.0。两个 seed 加一个对照——要在拍子上卡点，就别同时挂参考视频。原始跑批在 [`notes/h3-timestamp-cuts.md`](notes/h3-timestamp-cuts.md)。

**English**：[README.md](./README.md)（完整表格、受控实验、逐节结论都在那边）

每天一条实测，中文：[X @xiyou392372](https://x.com/xiyou392372)

![5 秒那条的实际输出](docs/demo-5s.gif)

*这是 **18.0 秒**那一行的产出：5.17 秒、544×960、2 步 + 稀疏注意力、seed 42，带音频。GIF 压到 12 fps 是为了 README 别太重，原样 `h264` + `aac` 文件在 [`docs/demo-5s.mp4`](docs/demo-5s.mp4)（1.9 MB），也挂在 [release](https://github.com/yanbangqing-beep/h3-3090-bench/releases/tag/v1.0.0) 上。*

![一张图看全部配置与结论](h3-3090-cheat-sheet-v2.png)

*一张图：全部测过的配置、三条负结果、两个还开着的疑问。由 `make-cheat-sheet-v2.py` 生成。*

## 三分钟复现一个数字

不想逐个拿文件的话，直接下打包好的 **[复现工具包 v1.0.0](https://github.com/yanbangqing-beep/h3-3090-bench/releases/latest)**：4 个工作流 + 11 个脚本 + `results.jsonl` + 数字出处对照表。

1. 把 `workflow-544x960-124f-2step-spark.json` 载进 ComfyUI（API 格式，17 个节点，pi-H3 2 步适配器 + Spark 稀疏注意力）。
2. 命令行提交，脚本会打印实际耗时和输出文件：

   ```
   python3 tools/run-hyperflow.py --url http://127.0.0.1:8188 --steps 2 --prefix my2step --seed 1209
   ```

   脚本名是它最早适配的那个 LoRA，但它接受 `--lora` 和 `--steps`，任何 H3 LoRA 都能跑。第三方 LoRA 没有 DWD head，脚本会自动把解码换成普通 `VAEDecode`。
3. 逐帧对比两个输出（运动能量、响度、逐帧 PSNR、SSIM）：

   ```
   python3 tools/compare.py a.mp4 b.mp4 --motion --json
   ```

   这里的 PSNR 在 RGB 上算，比 `ffmpeg` 的 Y 通道 PSNR 低 1–2 dB。两种数不要混进同一张表。

## 跑之前先估一下

`tools/plan.py` 用 `results.jsonl` 里**干净的**那几行拟合「耗时 ~ (像素×帧数)^指数 × 步数^指数」，强制显存余量和模拟小卡的行会被剔除，因为它们测的不是尺寸：

```
$ python3 tools/plan.py --width 768 --height 1344 --frames 124 --steps 2 --backend spark
768x1344 124 frames, 2 steps, spark: about 58 s
fit: time ~ (pixels x frames)^1.31 x steps^0.68, on 17 clean runs
leave-one-out on our own runs: median +3%, worst 45%
```

它会把拟合在自己这批 run 上的留一误差一起打出来，目标超出实测范围时直接说「这是外推」。拟合不再能描述台账，CI 会失败。

## 一眼看数据

| 场景 | 实际耗时 | 显存峰值 |
|---|---|---|
| 5 秒 544×960，2 步 + 稀疏，权重已在显存 | **18.0 秒**（热）/ 36.0 秒（冷） | 23.3 GB |
| 5 秒 768×1344，2 步 | **58.0 秒** | 23.2 GB |
| 10 秒 544×960，2 步 | 54.9 秒 | 22.5 GB |
| 15 秒 544×960，2 步 | 94.1 秒 | 22.2 GB |
| 5 秒，压到约 16 GB 卡（软上限） | 38.0 秒 | 17.4 GB |

以上是 3090 的数。别的卡上的同类测量、以及怎么把自己的数加进去，在 [`HARDWARE.md`](./HARDWARE.md)：一行一张卡/一套栈，栈写在行里，数字才可比。

每一行都是 `results.jsonl` 里的一条 `label`，`render_s` 与 `vram_peak_gb` 原始值都在那；
`notes/claims-and-evidence.md` 记着每个对外数字出自哪一次 run。

三条容易在别处看错的地方：稀疏注意力在 8 步下是 2.1 倍加速，**省时间不省显存**；2 步适配器和 4-bit 量化权重不能同时用；16 GB 软上限的代价是 6% 耗时，不是跑不起来。

## 冷热缓存：两个耗时，不是一个

「重启 ComfyUI」不会清掉操作系统文件缓存，所以同一次运行的实际耗时差很多：

- **热**（权重已在显存或页缓存）：544×960、5 秒是 18.0 秒。
- **冷**（刚重启、磁盘没缓存）：同一次是 36.0 秒。

网上多数公开数字只有热缓存那一档，这就是各家报的耗时对不上的原因。拿新机器复现，请按冷启动看。

## 六条结论（2026-12-11）

每条都有两个 seed 或两套配置，单次的没写进来。

| 结论 | 数字 |
|---|---|
| 时间码准不准由**切点间隔**决定，不是点数 | 间隔 2.0 秒两个 seed 全中（偏 1–3 帧）；1.6 秒第三刀必丢；0.8 秒整体重排 |
| 声音锚点能钉在任意位置，误差不随时长放大 | 5 / 10 / 15 秒片起点误差 ≤0.03 秒 |
| 一条片能挂两个声音锚 | 目标 3.0 / 7.0 秒 → 实测 2.96 / 6.96，代价 +10 秒 |
| **挂了参考视频，时间码就废** | 两个 seed 都退化成渐变/不动；不挂参考视频时是硬切 |
| 同一 seed 是可复现的抽签号 | 同 seed 两次跑切点完全相同，md5 不同 |
| 省显存的加速器在 24 GB 卡上是买时间不是省钱 | CodecOPSD 剪枝 48.0 秒 vs 不启用 36.0 秒（同尺寸 5 秒 4 步） |

补充（2026-12-13）：**竖屏 1080p 不是按面积涨价**，长片比高分辨率更贵——720×1280 15 秒（362 帧）dense 4 步 837.1 秒、spark 340.2 秒（省 59%），峰值 23.9 G 不 OOM；帧数只 ×2.92，dense 时间却 ×5.89。详见 `notes/h3-vertical-720x1280.md`。

## 已确认的负结果

省得别人再踩一遍：

- 三锚大会链式接法报 `list index out of range`。
- DMAD 8 步是 4 步的 2.06 倍耗时（70.1 秒 vs 34.0 秒）。
- 把 32B 文本编码器换成 Qwen3VL-4B 直接失败：`mat1 and mat2 shapes cannot be multiplied (100x2560 and 5120x5376)`，缺投影层。
- 加提示词细节（衣摆、窗光、灰尘、房间声）会把帧间差从 8.52 压到 4.95（−42%）：细节既压运动也压 seed 方差。

## 文件与数据

- `results.jsonl`：每次 run 一条，`label` / `render_s` / `vram_peak_gb` / `secs` / `frames` / `steps`。
- `TROUBLESHOOTING.md`：十条踩过的坑，按报错/症状查——缺 8 步适配器、冷启动慢一倍、16 GB 上限、挂参考视频后时间码失效、S1/S2 不分声音。
- `notes/`：每条约 3000 字的单题笔记，含失败过程和产不出结论的尝试。
- `notes/claims-and-evidence.md`：对外引用过的每个数字 → 对应的 run。
- `workflow-*.json`：可直接载入 ComfyUI 的工作流。
- `tools/`：驱动、对比、出卡脚本。

## 引用这张表

做索引、写文章、做速查表要用的，直接抄下面这张，CC BY 4.0，唯一要求是带上引文那两行。

| 分辨率 | 帧 | 注意力 | 步数 | 耗时 | 峰值显存 | run |
| --- | --- | --- | --- | --- | --- | --- |
| 544×960 | 124 | dense | 2 | 48.0 秒 | 23.31 GB | `05-fl2va-2step-dense` |
| 544×960 | 124 | spark | 2 | 18.0 秒 | 23.33 GB | `06-fl2va-2step-spark` |
| 544×960 | 124 | dense | 4 | 66.0 秒 | 23.29 GB | `07-fl2va-4step-dense` |
| 544×960 | 124 | spark | 4 | 30.0 秒 | 23.33 GB | `08-fl2va-4step-spark` |
| 544×960 | 243 | spark | 2 | 54.9 秒 | 22.45 GB | `13-fl2va-2step-spark-10s-firstframe` |
| 544×960 | 362 | spark | 2 | 94.1 秒 | 22.17 GB | `15-fl2va-2step-spark-15s` |
| 768×1344 | 124 | spark | 4 | 70.0 秒 | 22.63 GB | `20-fl2va-4step-spark-768x1344` |
| 720×1280 | 124 | dense | 8 | 313.0 秒 | 23.30 GB | `10-ref2va-8step-dense-720x1280` |

表里空着的位置不是漏了：768×1344 只跑过 spark，720×1280 只跑过 dense。**留一个洞，好过填一个插值。**

```
来源：h3-3090-bench，单卡 RTX 3090（24 GB），ComfyUI 0.46.0，
INT8 ConvRot 权重 + pi-H3 1.5 DWD 适配器，页缓存已热。
https://github.com/yanbangqing-beep/h3-3090-bench （CC BY 4.0）
```

每一行对应 [`results.jsonl`](results.jsonl) 里 `run` 那一列的那一行，引 run 名即可定位。

## 许可

代码 MIT；数据与笔记 CC BY 4.0。
