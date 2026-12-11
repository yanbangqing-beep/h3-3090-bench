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
