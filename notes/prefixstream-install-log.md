# ComfyUI-MiniMaxH3-PrefixStream 安装记录（2026-12-10 19:15）

## 装在哪
家里 3090 的 ComfyUI：`/home/hunter/Documents/Codex/2026-12-04/hi/work/pi-h3/ComfyUI`
服务：`systemctl --user restart pi-h3-comfyui.service`（工作目录 `.../pi-h3`，venv `.../pi-h3/.venv`，端口 8188 仅本机）

```bash
cd ComfyUI/custom_nodes
git clone --depth 1 https://github.com/knoic/ComfyUI-MiniMaxH3-PrefixStream.git
# requirements.txt 只有 torch/safetensors/pillow，环境已满足，未动 pip
systemctl --user restart pi-h3-comfyui.service
```
重启后 `Import times … 0.0 seconds: …/ComfyUI-MiniMaxH3-PrefixStream`，`/object_info` 里出现 10 个节点：
`MiniMaxPrefixCacheConfig` / `MiniMaxPrefixCacheApplier` / `MiniMaxTrimPrefix` / `MiniMaxTrimPrefixLatent` /
`MiniMaxLongVideoStitcher` / `MiniMaxClipBinSaver` / `MiniMaxClipBinPicker` / `MiniMaxClipBinTreePicker` /
`MiniMaxSaveLatent` / `MiniMaxLoadLatent` / `MiniMaxCacheMonitor` / `MiniMaxVideoChunkSlicer` / `MiniMaxVideoPatchReassembler`

## 官方模板还差 6 个节点类型（跑不起来的原因）
`examples/MiniMaxH3_PrefixStream_v1.0.json` 用了 29 种节点，本机缺：
`VHS_VideoCombine`（VideoHelperSuite）、`LayerColor: Brightness & Contrast` 与 `LayerUtility: PurgeVRAM V2`（LayerStyle）、
`H3SLAAttention`、`MiniMaxH3MemoryEfficientSageAttentionPatch`、`GetImageRangeFromBatch`
→ 想用官方 42 节点模板，得先补 VideoHelperSuite + LayerStyle 两套（另三个是 H3 侧的注意力补丁，本机走的是 pi-H3 路径，可能不需要）。

## 文档里值得记的三件事（作者自述，非我方实测）
1. **它不做 KV 缓存加速**：`docs/DEGRADATION_ANALYSIS_CN.md` 明写「当前插件不启用 DiT KV 缓存，不能归因于本插件的 FP8 KV」。而 GitHub 简介写的是 "High-performance Prefix KV Caching"。名字与实现不符，别指望它提速。
2. **接缝斑纹是已知风险**：机制是「下一段误差 ≈ A × 历史误差 + 本轮新误差」，硬遮罩只是冻结旧值，不等于修正。作者给了单变量实验入口 `video_context_denoise`（0 / 0.03 / 0.06 软遮罩）。
3. **重叠窗口默认 39 帧**（1.625 s / 65 个音频 tick），可选 5 / 22 / 56 / … / 192；22 帧 = 7 个视频 latent + 37 tick。

## 下一步（明天做）
自建最小 2 段接力图（不走官方 42 节点模板），用 `/prompt` 提交，量三件事：
- 续写段的采样时间对比（验证「不提速」还是「其实省了一点」）；
- 接缝处帧差跳变与音量跳变（`tools/av_sync.py` + `ffmpeg signalstats`）；
- 纯色背景区域的局部方差按段递增情况（斑纹是否累积）。

## 实测：接上了，但前缀没被吃进去（pi-H3 2 步图）

自建 17 节点最小接力图（`bench-tools/run-prefix-relay.py`，提交 `/prompt` 给本机 8188）：
段 A = 正常采样 + `SaveMiniMaxH3AVLatentCache`；段 B = `LoadMiniMaxH3AVLatentCache` + `PrefixCacheApplier`
（`model=SparkAttentionSM86`, `conditioning=ImageToVideo`, `target_latent=同节点 latent`，
`cache_mode=Native Masked AV`, `continuation_frames=39`）+ `MiniMaxTrimPrefix(39)`。
跑法 544×960 / 124 帧 / 2 步 / seed 1301 / 同一提示词。

| 量 | 段 A | 段 B |
|---|---|---|
| 墙钟 | 38.05 s（冷启含加载） | 18.04 s（热） |
| 输出 | 124 帧 / 2,851,158 B | 85 帧（=124−39）/ 2,895,002 B |
| 帧差均值 | 19.25（p95 24.29） | 14.65（p95 29.19，前 5 帧 32.16 递减到 11.6） |
| 亮度均值 | 85.3 | **143.5（+68%）** |
| 高频（拉普拉斯方差，每 10 帧） | 325→222→98→50→23→16→12→10→9→11→17→28→44 | **414 / 677 / 697 / 719 / 721 / 711 / 714 / 695 / 670** |

判定三件事：

1. **接缝不平**：`seam_diff`（A 末帧 → B 首帧）41.56，是 A 段内帧差 18.85 的 **2.2 倍**；音量接缝 −2.29 dB。
2. **前缀没生效**：B[0] 与 A 第 39 帧（正是喂进去的重叠帧）差 76.5，
   反而与 A 末帧差 41.6 更小；B 全程亮度 130–135 而 A 第 39 帧只有 87。
   如果前缀真被吃进去，续写首帧应该最接近 A[39]，实测是**最远**的那一档 → 等价于又抽了一条独立片段。
3. **`video_context_denoise` 无效**：0.06 软遮罩跑出来与默认完全同指标（亮度 143.5、高频 414/677/697…逐位相同）→ 这个旋钮在当前路径没有作用，或者参数没接进去。

对照：同图不接前缀（`plainB`, seed 1302, 124 帧, 18.03 s）亮度 111.6、高频 292→66→152 →
**同图不同 seed 的片段本身就会在亮度/纹理上漂**，所以段间差异不能全记在接力头上；
但「B[0] 离 A[39] 比离 A 末帧更远」这条不受 seed 影响，是接线层面的问题。

结论：**这块插件在 pi-H3 2 步图上不成立**——官方验证的是 `fl2va` + turbo LoRA 4–8 步那条线，
且作者自己说不启 DiT KV 缓存。想继续就跟认它「消误差」的价值（要看 fl2va 图），别指望提速；
本机现有 2 步图的接缝还差得远，不做成片。

复现：`bench-tools/run-prefix-relay.py segA|segB|plainB --seed 1301 [--ctx-denoise 0.06]`，
量测：`bench-tools/seam-metrics.py A.mp4 B.mp4`、`bench-tools/hf-bins.py *.mp4`（都只用 venv 里的 `imageio_ffmpeg`，机器无系统 ffmpeg）。
