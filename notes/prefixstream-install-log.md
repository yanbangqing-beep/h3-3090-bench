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
