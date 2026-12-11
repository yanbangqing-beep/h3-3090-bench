# H3 切点靠 Add Guide 锚帧控制（2026-12-11 实测）

## 结论

提示词和 seed 都管不住切点；**`MiniMaxH3AddGuide` 能把指定帧锚成指定画面，切点就落在你给的帧号上**。

实测（`guide-spark`）：10 张纯色带数字图，锚在第 0/24/48/72/96/120/144/168/192/216 帧（24 fps = 每整秒），
544×960、243 帧、4 步、spark，`render_s 90.0`，峰值 23863 MiB，md5 `e577a7a1c37e2291eaa0c015cbdf15bd`。

- `cuts.py` 检出 19 个切点，全部落在整秒：0.04 / 1.00 / 1.04 / 2.00 / 2.04 / … / 9.00 / 9.04（每个切点被记两次，是 1 帧过渡）。
- 逐帧取锚点帧的平均色：0 帧 211,72,71 → 24 帧 208,152,62 → 48 帧 194,196,71 → … → 216 帧 217,90,165，
  与 10 张图的 HSV 色相序列一一对应，说明锚帧真的按 frame_idx 落位，不是巧合。

## 做法

1. 图放进 `ComfyUI/input/`（这里：`/home/hunter/Documents/Codex/2026-12-04/hi/work/pi-h3/ComfyUI/input/gNN.jpg`）。
2. 图节点 `MiniMaxH3AddGuide`：输入 `positive`（上一个 conditioning）、`latent`（ImageToVideo 的 LATENT 输出）、`frame_idx`、`vae`（视频 VAE）、`image`。
   返回 CONDITIONING，串联：第一张挂 `[i2v,0]`，之后每张挂上一个 AddGuide 的输出。
3. 最后一个 AddGuide 的输出接 `BasicGuider.conditioning`；`SamplerCustomAdvanced.latent_image` 仍然用 `[i2v,1]`。
4. 脚本：`/home/hunter/bench-h3/guide_run.py`（monkeypatch `bench.build`，参数 `<label> [seed] [attention]`），锚点清单 `/tmp/guides.json`。

## 踩过的坑

- **链接槽位必须是 int**：`[node_key, 0]`。写成 `[node_key, "0"]` 会 400 `prompt_outputs_failed_validation`，报错落在 `BasicGuider` 的 `guider` 输入上、`TypeError: list indices must be integers or slices, not str`，完全看不出是槽位类型问题（ComfyUI `execution.py` 里 `received_type = r[val[1]]`）。
- 长视频的 `length` 会吸附到 17k+5 网格：给 240 实际 243 帧（10.12 秒）。
- 引导图不必是真实画面：纯色 + 数字足够验证落位；要出片再换成分镜图。

## 待验

- 锚点放在非整秒（如第 30 帧）时切点是否照样跟随。
- 锚帧同时给音频（`audio` + `audio_vae`）能否把台词钉在指定帧。
- 锚帧数量上限（这次 10 个没报错；`context_length`/显存上限未知）。
