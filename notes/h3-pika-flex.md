# Pika-H3-Flex 在我们的栈上：不是速度档，是画质档（3090，2026-12-11）

社区说法（@eternityspring，4080）：原版 20 步 475 s，加 Pika-H3-Flex 6 步 162 s，快 3 倍且画质更好。

我们的环境不同：ref2va 底模是 int8 剪枝 + DMD 8 步 turbo LoRA，本来就不是 20 步档。所以直接测「DMD 栈 + Flex LoRA」：

| 组 | 步数 | 注意力 | 渲染 | 峰值显存 | 边缘强度均值 | 文件 |
|---|---|---|---|---|---|---|
| 8-step dense | 8 | dense | 132.1 s | 23910 MiB | 13.3 | `01-ref2va-8step-dense.mp4` |
| 8-step spark | 8 | spark | 62.0 s | 23926 MiB | 12.1 | `04-ref2va-8step-spark.mp4` |
| 4-step spark | 4 | spark | 36.0 s | 23926 MiB | 11.0 | `03-ref2va-4step-spark.mp4` |
| **+ Pika-Flex 6 步** | 6 | spark | **65.5 s** | 23103 MiB | **17.1** | `pika-flex-6step.mp4` |

- 同一 prompt（bench.P）、seed 42、544×960×124 帧。
- 边缘强度 = 4 帧灰度 FIND_EDGES 的标准差均值（PIL，无 numpy）。只作相对比较，绝对值无意义。
- 结论一：**6 步没提速**——65.5 s 比我们 8 步 spark 的 62.0 s 还慢一点。多叠一个 LoRA 的每步开销把省下的两步吃掉了。
- 结论二：**细节量明显更高**（17.1 vs 12.1，+41%），是画质档不是速度档。
- 注意：这是 Flex 叠在 DMD LoRA 上，不是「Flex 替换底模」的干净对照；@eternityspring 的 3 倍是相对 20 步原版。要复现他的结论，得去掉 DMD LoRA 单独跑 Flex，尚未做。
- flex 结果文件 md5 `781e6a8c0c392e252ab852637838320b`，2.13 MB。

## 待验

- 去掉 DMD LoRA，Flex 单独 6 步 vs 底模 20 步（真复现）。
- Flex 强度 0.5 / 0.8 的取舍（build 里写死 0.8）。
- Flex 会不会改人物一致性（ref2va 三图规则下再测）。
