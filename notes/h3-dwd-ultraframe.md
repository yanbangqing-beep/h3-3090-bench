# DWD UltraFrame 在 3090 上省了多少显存？（2026-12-11）

社区说法（@rS_alonewolf，695 赞，`https://x.com/rS_alonewolf/status/2129962135891394704`）：
UltraFrame 让视频模型直接出像素，省掉 5B 参数的 VAE 解码器，峰值显存约降 10 GB，3 步可出 2K，3090 可用。

## 我们的对照

同一张图（fl2va、int8 剪枝主干、4 步、spark、544×960×124 帧、seed 42），只换解码：

| 解码方式 | 峰值显存 | 渲染 | 边缘强度 | 文件 |
|---|---|---|---|---|
| 默认 `DWD Decode`（我们的常规路径） | 23894 MiB | 30.0 s | 19.7 | `08-fl2va-4step-spark.mp4` |
| `LTXVSeparateAVLatent` + 标准 `VAEDecode` | 23144 MiB | 40.0 s | 19.7 | `decode-vae.mp4` |
| `DWDUltraFrameLoader` + `DWDUltraFrameDecode` | **23050 MiB** | **42.1 s** | **13.4** | `ultra-4step-sparse.mp4` |

结论：
1. **没省 10 GB**，只比常规路径低 844 MiB（23.89 → 23.05 G）。
2. 更慢：42.1 s vs 30.0 s。
3. 更软：边缘强度 13.4 vs 19.7（低 32%），文件也小（1.86 MB vs 2.3 MB）。
4. 原因很可能是我们这套本来就用剪枝过的 int8 VAE（1 GB 级），社区对比的是完整 5B 解码器。**省 10 G 的前提是先有那 10 G 可省。**
5. 另外发现：默认 `DWD Decode` 与标准 `VAEDecode` 的输出帧一致（边缘强度完全相同），说明这两个解码在我们栈上等价。

脚本 `/home/hunter/bench-h3/ultra_run.py <label> [sparse|dense]`，接法：
`UNETLoader → DWDUltraFrameLoader(model, adapter_name="DWD_Ultraframe.safetensors", adapter_strength=1.0, shift_video=12, shift_audio=3, enable_sparse_attention=true) → spark → pi-Flow Scheduler → SamplerCustomAdvanced`，解码用 `DWDUltraFrameDecode(samples)`，音频仍走 `VAEDecodeAudio`。
输出 md5 `462eed4870b7e1784a7ab4dfff110901`。

## 待验

- 官方主打的 3 步 / 2K 场景（我们测的是 4 步 544×960，属于偏用）。
- dense 版（`enable_sparse_attention=false`）对比。
- 斑点噪声指标：社区说降 96–100%，需要专门构造高噪场景才测得出来。

## 2K 场景（12:51 实测）

`ultra-2k-3step`：1920×1088、3 步、124 帧，`render_s 156.1`、峰值 **23105 MiB**（24 G 卡跑通）、4.45 MB、md5 `b7b7aea243f097bbd6563c98d4fa30f9`。

对照组没跑成：我们的常规 fl2va 路径按步数选适配器（`pi_h3_1_5_%dstep_dwd_adapter_int8_convrot.safetensors`），只有 2/4/8 步的，**3 步档缺文件**，标准路径在 2K/3 步这个组合上根本组不出图。所以「2K 只有 UltraFrame 能跑」严格说是「我们这栈没有 3 步适配器，UltraFrame 自带 3 步路径」。

注意：12:53 时队列里有别的客户端的任务（`queue_running` 1），时间数据带一点干扰。
