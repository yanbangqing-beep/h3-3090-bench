# CodecOPSD（参考视频 token 剪枝）候选实验

来源：@hiwise_aigc 的 8G 长文（12-10）提到「多参考任务开启 CodecOPSD（drop_rate=60~66，去掉 60% 以上冗余参考 token）」。

本机已有节点（`object_info` 确认）：

- `CodecOPSDLoRA`：`model`, `lora_name`（默认 `codecopsd_minimax_h3_ref2va.safetensors`）, `strength`, 可选 `sage_attention` → MODEL
- `CodecOPSDRef2VAEncode`：`clip`, `prompt`, `width`, `height`, `length`（17k+5 网格）, `codec_pruning`（`default`/`priority`/`threshold`/`off`）, `drop_rate`（5–95，默认 66）, `vlm_drop`（默认 true）；可选 `vae`, `audio_vae`, `picture_size`（`Adjusted (CodecOPSD)`/`Official setting`/`Exact input size`）, `video_size`, `vlm_precision`（`bf16` 比 fp32 快约 4 倍）, `ref_images`/`ref_videos`/`ref_video_audios`/`ref_audios`（COMFY_AUTOGROW_V3 自动生长接口）→ CONDITIONING + LATENT

## 为什么值得测

它真正省的是**参考视频**的 token（每个视频默认丢 66%）。我们目前 ref2va 用单张/三张定妆图，收益有限；但短剧里的「参考表演视频」场景（动作迁移、口型参考）会吃到这个红利。

## 待做

1. 先跑 0 参考的管线连通性（验证 LoRA + 编码节点 + 采样链），确认输出正常。
2. 用一段 5 秒参考视频（bench 里的成片即可），对比 `codec_pruning=off` 与 `default`：耗时、显存、人物一致性（边缘/SSIM）。
3. 再叠 `vlm_precision=bf16` vs `fp32`，验 4× 说法。
4. 参考 8G 长文的 `drop_rate=60~66` 建议，试 60 / 66 / 80。

坑：`ref_images` 是 COMFY_AUTOGROW_V3 接口，格式不是普通 dict，接线前要先在 ComfyUI 里手工接一次，导出 API 格式抄 key。

## 14:26–14:34 实测（8 步、544×960、124 帧、spark）

| 参考 | codec_pruning | 耗时 |
|---|---|---|
| 无 | off | 75.0 s |
| 1 张图 `adref1.png` | off | 69.0 s |
| 1 张图 `adref1.png` | default（66%） | 69.1 s |
| 参考视频 `cyber_fight.mp4`（1.87 MB） | off | 72.0 s |
| 参考视频 `cyber_fight.mp4` | default | 72.0 s |

**没测出加速。** 两种可能：一是参考视频太短，66% 剪枝省下的 token 在 60 秒采样面前可以忽略；二是瓶颈根本在采样阶段（spark 8 步约 60 秒），VLM 编码只占几秒。
下步要么换长参考视频（5–10 秒、720p 以上），要么只跑「编码节点」单独计时，把 VLM 那段时间从总时长里剥出来。

## 14:37 编码节点单独计时（关键）

新增 `/home/hunter/bench-h3/codec_enc_only.py <label> [off|default] [vid:file|img:file|none] [w] [h] [frames]`：只跑 `CodecOPSDRef2VAEncode` 并把 LATENT 存盘（`SaveLatent`），不采样。

参考视频 `cyber_fight.mp4`、544×960、124 帧：

| codec_pruning | 编码耗时 |
|---|---|
| off | 7.06 s |
| default（66%） | 1.02 s |

**剪枝确实生效，编码段快约 7 倍。** 但整条 8 步管线仍是 72.0 对 72.0，说明编码只占总时长约 8%，省下的 6 秒被 60 秒采样淹掉了。

⚠ 待验：第一轮 7.06 秒可能含 CLIPLoader 加载 15.7 GB 编码器的时间，必须按「default 先、off 后」的反序再测一次，排除首次加载把 off 那一轮拉长的可能（14:37 起连续被 `GPU is reserved for speech` 拦截，未完成）。

## 14:42 反序复测：7 倍是加载假象

按「default 先、off 后」交替四次（同一参考视频、544×960、124 帧）：

| 次序 | codec_pruning | 编码耗时 |
|---|---|---|
| 1 | default | 8.03 s |
| 2 | off | 1.02 s |
| 3 | default | 1.02 s |
| 4 | off | 1.02 s |

**第一轮的 8 秒是 CLIPLoader 加载 15.7 GB 编码器。** 暖机后 off 与 default 都是 1.02 秒，剪枝没有可测量的收益（至少在这个输入上）。

之前「off 7.06 → default 1.02」的 7 倍是假象，正是今天第二次踩的预热坑（第一次是 spark 首跑多 8 秒）。
